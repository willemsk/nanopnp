"""Stage 6's generator: the stage-5 region meshed under the section 5.2.2 size fields (FR-10)."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError, listed, numbered
from nanopnp.core.hashing import Canonicalisable
from nanopnp.geometry.pore import IdealisedRegionRecord
from nanopnp.geometry.region import RegionRecord
from nanopnp.io.case import SuppliedArtefact
from nanopnp.mesh.adapter import write_msh41
from nanopnp.mesh.idealised import idealised_parameters, mesh_idealised
from nanopnp.mesh.ingest import IngestedMesh, ingest
from nanopnp.mesh.meshers import MESHERS, create_mesher
from nanopnp.mesh.sizing import (
    EVEN_WALL_RULE,
    EXCLUSION_SIZE,
    GATE_CONSTANTS,
    GRADING,
    WALL_MAX_BOUND,
    WALL_MEAN_BOUND,
    SizeTable,
    WallSize,
    case_sizes,
    corrected_debye_ratio,
    cuts_even_wall,
    debye_record,
    resolve_wall_size,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.mesh.adapter import MeshData

logger = logging.getLogger(__name__)

COMMON_RECIPE_KEYS: frozenset[str] = frozenset(
    {"backend", "wall", "table", "grading", "gate", "exclusion", "even_wall"}
)
"""The stage-6 recipe's entries every backend shares; a mesher's own settings name none of them."""

MESH_FILENAME = "mesh.msh"
"""The generated mesh's file in the stage-6 workspace, and its payload file name."""


class WallSizeGateError(NanopnpError):
    """A generated mesh's ``wall`` is coarser than its size field asked for."""

    exit_code = EXIT_GATE

    rule = ("FR-10", "§5.3.1")

    def __init__(
        self,
        criterion: str,
        measured: str,
        threshold: str,
        where: str,
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
        numbers: Mapping[str, float] | None = None,
    ) -> None:
        self.criterion = criterion
        self.numbers = numbered(numbers)
        self.measured = measured
        self.threshold = threshold
        self.where = where
        super().__init__(
            f"Stage 6 wall-size gate, {criterion}: {measured}, {where}. The gate asks for "
            f"{threshold}. The wall segments must keep within their size bounds.",
            case_paths=case_paths,
            file=file,
            rule=rule,
        )


@dataclass(frozen=True)
class WallStatistics:
    """The ``wall`` segment lengths of a mesh, against the target."""

    target_nm: float
    count: int
    mean_ratio: float
    p95_ratio: float
    max_ratio: float
    longest: int
    longest_midpoint_nm: tuple[float, float]

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the statistics the manifest's ``sizing`` block records."""
        return {
            "target_nm": self.target_nm,
            "segments": self.count,
            "mean_ratio": self.mean_ratio,
            "p95_ratio": self.p95_ratio,
            "max_ratio": self.max_ratio,
            "longest_midpoint_nm": list(self.longest_midpoint_nm),
        }


def wall_statistics(data: MeshData, target_nm: float) -> WallStatistics:
    """Measure the ``wall`` segments of ``data`` against ``target_nm``."""
    import numpy as np

    # MeshData refuses a group no edge uses, so a mesh without wall segments has no wall group.
    if "wall" not in data.boundaries:
        raise WallSizeGateError(
            criterion="wall segments",
            measured="none",
            threshold="at least one",
            where=f"as the mesh has no wall group among its groups {listed(data.boundaries)}",
        )
    segments = data.edges_of("wall")
    ends = data.vertices[segments]
    lengths = np.linalg.norm(ends[:, 1] - ends[:, 0], axis=1)
    longest = int(np.argmax(lengths))
    midpoint = ends[longest].mean(axis=0)
    return WallStatistics(
        target_nm=target_nm,
        count=len(lengths),
        mean_ratio=float(lengths.mean() / target_nm),
        p95_ratio=float(np.percentile(lengths, 95.0) / target_nm),
        max_ratio=float(lengths[longest] / target_nm),
        longest=longest,
        longest_midpoint_nm=(float(midpoint[0]), float(midpoint[1])),
    )


def check_wall_size(statistics: WallStatistics) -> None:
    """Abort unless the ``wall`` segments meet the size bounds."""
    target = statistics.target_nm
    r_mid, z_mid = statistics.longest_midpoint_nm
    where = (
        f"longest segment {statistics.longest} of {statistics.count} at "
        f"(r, z) = ({r_mid:.4f}, {z_mid:.4f}) nm"
    )
    if not statistics.mean_ratio <= WALL_MEAN_BOUND:
        raise WallSizeGateError(
            criterion="mean wall segment length",
            measured=(
                f"{statistics.mean_ratio * target:.5f} nm, {statistics.mean_ratio:.3f} x target"
            ),
            threshold=f"at most {WALL_MEAN_BOUND} x the {target:.5f} nm target",
            where=where,
            numbers={
                "length_nm": statistics.mean_ratio * target,
                "target_nm": target,
                "ratio": statistics.mean_ratio,
                "bound": WALL_MEAN_BOUND,
                "r_nm": r_mid,
                "z_nm": z_mid,
            },
        )
    if not statistics.max_ratio <= WALL_MAX_BOUND:
        raise WallSizeGateError(
            criterion="longest wall segment",
            measured=(
                f"{statistics.max_ratio * target:.5f} nm, {statistics.max_ratio:.3f} x target"
            ),
            threshold=f"at most {WALL_MAX_BOUND} x the {target:.5f} nm target",
            where=where,
            numbers={
                "length_nm": statistics.max_ratio * target,
                "target_nm": target,
                "ratio": statistics.max_ratio,
                "bound": WALL_MAX_BOUND,
                "r_nm": r_mid,
                "z_nm": z_mid,
            },
        )


def sizing_parameters(
    document_wall: WallSize,
    sizes: SizeTable,
    backend: str = "netgen",
    *,
    exclusion: bool = False,
    even_wall: bool = False,
) -> dict[str, Canonicalisable]:
    """Return the stage-6 recipe's ``sizing`` parameter: everything that moves a generated mesh.

    Parameters
    ----------
    even_wall
        Whether the wall is cut into equal segments (:func:`cuts_even_wall`), which netgen alone
        does, so that no other backend's key holds it.
    """
    settings = create_mesher(backend).settings(exclusion=exclusion)
    clash = sorted(set(settings) & COMMON_RECIPE_KEYS)
    if clash:
        raise InvalidValueError(
            f"The mesher {backend!r} returns the settings {', '.join(clash)}, which the common "
            "stage-6 recipe already keys. A mesher's settings carry only its own entries."
        )
    recipe: dict[str, Canonicalisable] = {
        "backend": backend,
        "wall": document_wall.key(),
        "table": sizes.summary(),
        "grading": GRADING,
        **settings,
        "gate": dict(GATE_CONSTANTS),
    }
    if exclusion:
        recipe["exclusion"] = EXCLUSION_SIZE
    if even_wall and backend == "netgen":
        recipe["even_wall"] = EVEN_WALL_RULE
    registration = MESHERS.used(backend)
    if registration is not None:
        # An installed mesher's code and version key its meshes, as they key the solve; the
        # library's own keys none of its code.
        recipe["extension"] = registration.summary()
    return recipe


def mesh_region(
    record: RegionRecord, wall_h_nm: float | None, sizes: SizeTable, backend: str
) -> tuple[MeshData, str]:
    """Mesh stage 5's region with the named backend; return the mesh and the version."""
    return create_mesher(backend).mesh(record, wall_h_nm, sizes)


@dataclass(frozen=True)
class GeneratedMesh:
    """A generated mesh that passed every gate, and the record of how it was sized.

    Parameters
    ----------
    wall
        The resolved wall size, in nm.
    exclusion
        Whether the region carries an ion-exclusion shell, which keys its size.
    even_wall
        Whether the region's outline has edges so even that its wall is cut into equal segments.
    """

    ingested: IngestedMesh
    wall: WallSize
    sizes: SizeTable
    statistics: WallStatistics
    corrected_ratio: float
    backend: str
    backend_version: str
    exclusion: bool = False
    even_wall: bool = False
    recipe: Mapping[str, Canonicalisable] | None = None

    def sizing(self) -> dict[str, Canonicalisable]:
        """Return the manifest's ``sizing`` block, the mesher's version beside it."""
        recipe = (
            dict(self.recipe)
            if self.recipe is not None
            else sizing_parameters(
                self.wall,
                self.sizes,
                self.backend,
                exclusion=self.exclusion,
                even_wall=self.even_wall,
            )
        )
        return {
            **recipe,
            **debye_record(self.wall, self.corrected_ratio),
            "backend_version": self.backend_version,
            "wall_statistics": self.statistics.summary(),
        }

    def summary(self) -> dict[str, Canonicalisable]:
        """Return what the manifest's geometry-and-mesh group records."""
        summary: dict[str, Canonicalisable] = {
            "generated": True,
            "source": self.ingested.source.name,
            "source_sha256": self.ingested.source_hash,
            "content_hash": self.ingested.content_hash,
            **self.ingested.data.summary(),
            "groups": {},
            "quality": self.ingested.quality.summary(),
            "sizing": self.sizing(),
        }
        return summary


def idealised_recipe(resolved: ResolvedCase) -> tuple[WallSize, float, dict[str, Canonicalisable]]:
    """Return an idealised pore's wall size, its scaled global size and its stage-6 recipe."""
    wall = resolve_wall_size(resolved.document, permittivity_0=resolved.electrolyte.permittivity_0)
    maxh_nm = case_sizes(resolved.document).global_nm * wall.size_scale
    return wall, maxh_nm, idealised_parameters(wall, maxh_nm)


def _warn_if_coarse(wall: WallSize) -> None:
    if wall.coarser_than_num30:
        logger.warning(
            # §5.3.1
            "The wall size %.4f nm is coarser than lambda_D/5 = %.4f nm. The run "
            "records it and goes on.",
            wall.wall_h_nm,
            wall.debye_target_nm,
            extra={"rule": ("NUM-30",)},
        )


def generate(
    record: RegionRecord | IdealisedRegionRecord, resolved: ResolvedCase, directory: Path
) -> GeneratedMesh:
    """Mesh the region, write it, read it back through the gate and check its wall.

    Raises
    ------
    MeshVocabularyError, MeshQualityError, WallSizeGateError
        On the naming, quality and wall-size gates.
    """
    recipe: Mapping[str, Canonicalisable] | None = None
    backend = resolved.document.numerics.mesh.backend
    table = case_sizes(resolved.document)
    match record:
        case IdealisedRegionRecord():
            from netgen import config

            wall, maxh_nm, recipe = idealised_recipe(resolved)
            sizes = table.scaled(wall.size_scale)
            _warn_if_coarse(wall)
            data = mesh_idealised(record, maxh_nm=maxh_nm, wall_h_nm=wall.wall_h_nm)
            version = str(config.version).lstrip("v").split("-")[0]
        case RegionRecord():
            wall = resolve_wall_size(
                resolved.document, permittivity_0=resolved.electrolyte.permittivity_0
            )
            sizes = table.scaled(wall.size_scale)
            _warn_if_coarse(wall)
            data, version = mesh_region(record, wall.wall_h_nm, sizes, backend)

    directory.mkdir(parents=True, exist_ok=True)
    path = write_msh41(data, directory / MESH_FILENAME)
    ingested = ingest(SuppliedArtefact(path=path, format="msh41"), resolved)
    statistics = wall_statistics(ingested.data, wall.wall_h_nm)
    check_wall_size(statistics)
    logger.info(
        "generated mesh (%s %s): %d elements, wall %.4f nm (%s), wall segments mean %.3f and max "
        "%.3f x the target",
        backend,
        version,
        ingested.data.element_count,
        wall.wall_h_nm,
        wall.source,
        statistics.mean_ratio,
        statistics.max_ratio,
    )
    return GeneratedMesh(
        ingested=ingested,
        wall=wall,
        sizes=sizes,
        statistics=statistics,
        corrected_ratio=corrected_debye_ratio(resolved, wall),
        backend=backend,
        backend_version=version,
        exclusion=record.has_exclusion,
        even_wall=isinstance(record, RegionRecord) and cuts_even_wall(record, wall.wall_h_nm),
        recipe=recipe,
    )
