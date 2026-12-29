"""A region derived from a profile or from a named shape, and stage 5 (FR-09)."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, MissingFileError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.geometry.gate import RegionGateError
from nanopnp.geometry.pore import CYLINDER_REVISION, MOUTH, IdealisedRegionRecord
from nanopnp.geometry.profile import PoreProfile, check_loop, load_profile, profile_digest
from nanopnp.geometry.region.faces import (
    CHORD_DIVISIONS,
    EXCLUSION_CONSTANTS,
    _check_inside_reservoir,
    best_chord,
    build_region,
    exclusion_shell,
    lumen_interval,
)
from nanopnp.geometry.region.graph import check_junction, measure
from nanopnp.geometry.region.record import (
    GRID_NM,
    MembraneRecord,
    RegionRecord,
    on_grid,
    to_model_frame,
    write_region,
)
from nanopnp.geometry.shapes import PORE_SHAPES, numbers_of, wall_of
from nanopnp.geometry.tolerance import TOL_NM
from nanopnp.io.artefact import RegionArtefact
from nanopnp.io.case import Membrane, Pore, Reservoir, UnsupportedCaseSection
from nanopnp.io.manifest import ManifestRecord
from nanopnp.io.workspace import scratch_directory

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__package__)

JUNCTION_CLEARANCE_NM = 0.01

MEMBRANE_OVERSHOOT = "half_thickness"

KEY_CONSTANTS: Mapping[str, Canonicalisable] = {
    "chord_divisions": CHORD_DIVISIONS,
    "grid_nm": GRID_NM,
    "junction_clearance_nm": JUNCTION_CLEARANCE_NM,
    "junction_tolerance_nm": TOL_NM,
    "membrane_overshoot": MEMBRANE_OVERSHOOT,
}

PAYLOAD_NAME = "region"


def derive_region(
    profile: PoreProfile,
    membrane: Membrane,
    reservoir: Reservoir,
    *,
    exclusion_offset_nm: float = 0.0,
    h_c_nm: float | None = None,
) -> RegionRecord:
    """Assemble ``profile`` into the tagged region and return its record.

    Raises
    ------
    RegionGateError
        At the first junction criterion the region fails.
    InvalidValueError
        If an exclusion offset is set and ``h_c_nm`` is not.
    """
    import numpy as np

    half = 0.5 * membrane.thickness_nm
    radius = reservoir.radius_nm
    # Netgen's mesh can change at a round-off move of a vertex (section 5.2.2 NOTE on the
    # region's grid), so every coordinate stage 5 hands the mesher sits on the grid. The
    # chord's ends among them: the pore face cuts the chord away, but OCC's cut of the
    # bilayer planes still reads them at round-off.
    points = on_grid(to_model_frame(profile.as_array(), membrane.centre_z_nm))
    try:
        check_loop(points)
    except ValueError as error:
        raise RegionGateError(
            criterion="profile on the grid",
            measured=str(error),
            threshold="a simple loop with no repeated vertex",
            where=f"after rounding every vertex to {GRID_NM:g} nm",
        ) from error
    _check_inside_reservoir(points, radius)
    trans = lumen_interval(points, -half, centre_z_nm=membrane.centre_z_nm)
    cis = lumen_interval(points, half, centre_z_nm=membrane.centre_z_nm)
    *ends, clearance = best_chord(points, trans, cis, half)
    r_trans, r_cis = (float(r) for r in on_grid(np.asarray(ends)))
    if not clearance >= JUNCTION_CLEARANCE_NM:
        raise RegionGateError(
            criterion="chord clearance",
            measured=f"the inner edge clears the profile by {clearance:.4f} nm",
            threshold=f"a clearance of at least {JUNCTION_CLEARANCE_NM:g} nm",
            where=(
                f"from (r, z) = ({r_trans:.4f}, {-half:.4f}) to ({r_cis:.4f}, {half:.4f}) nm. "
                "The membrane is not representable as a quadrilateral with a slanted inner edge"
            ),
            numbers={"clearance_nm": clearance, "needed_nm": JUNCTION_CLEARANCE_NM},
        )
    record = RegionRecord(
        profile=[(float(r), float(z)) for r, z in points],
        membrane=MembraneRecord(
            thickness_nm=membrane.thickness_nm,
            centre_z_nm=membrane.centre_z_nm,
            inner_trans_nm=r_trans,
            inner_cis_nm=r_cis,
            clearance_nm=clearance,
        ),
        reservoir_radius_nm=radius,
        axis_split_nm=(float(points[:, 1].min()), float(points[:, 1].max())),
        junction_nm={"trans": trans[1], "cis": cis[1]},
    )
    if exclusion_offset_nm > 0.0:
        if h_c_nm is None:
            raise InvalidValueError("An exclusion shell needs h_c_nm, the contour's size target.")
        shell = exclusion_shell(points, exclusion_offset_nm, h_c_nm, reservoir_radius_nm=radius)
        loop = [(float(r), float(z)) for r, z in on_grid(shell.points())]
        record = record.model_copy(update={"exclusion": shell.model_copy(update={"loop": loop})})
    shape = build_region(record)
    check_junction(record, shape)
    areas, counts = measure(shape)
    return record.model_copy(update={"face_areas_nm2": areas, "edge_counts": counts})


def _wall(pore: Pore, membrane: Membrane, reservoir: Reservoir) -> list[tuple[float, float]] | None:
    # An outline's wall, which the record keeps so that it is drawn again with no extension.
    if PORE_SHAPES.get(pore.shape).outline is None:
        return None
    return wall_of(pore, membrane.thickness_nm, reservoir.radius_nm)


def derive_idealised_region(
    pore: Pore, membrane: Membrane, reservoir: Reservoir
) -> IdealisedRegionRecord:
    """Build an idealised pore's region and return its record.

    Raises
    ------
    InvalidValueError
        If the pore's radius is not below the reservoir's.
    """
    radius_nm = numbers_of(pore).get("radius_nm")
    if radius_nm is not None and not radius_nm < reservoir.radius_nm:
        raise InvalidValueError(
            f"geometry.pore.radius_nm {radius_nm} nm is not below "
            f"geometry.reservoir.radius_nm {reservoir.radius_nm} nm. Set it below the "
            "reservoir radius.",
            case_paths=("geometry.pore.radius_nm", "geometry.reservoir.radius_nm"),
        )
    record = IdealisedRegionRecord(
        pore=pore,
        membrane_thickness_nm=membrane.thickness_nm,
        reservoir_radius_nm=reservoir.radius_nm,
        wall_nm=_wall(pore, membrane, reservoir),
    )
    areas, counts = measure(record.shape())
    return record.model_copy(update={"face_areas_nm2": areas, "edge_counts": counts})


def _profile_identity(inputs: StageInputs, resolved: ResolvedCase) -> str:
    # The contour's hash, not its payload: the key must not need the contour built.
    if resolved.profile is not None:
        path = resolved.profile.path
        assert path is not None  # the resolver refuses artefact: on inputs.profile
        if not path.exists():
            raise MissingFileError(
                f"inputs.profile.path '{path}' does not exist.",
                case_paths=("inputs.profile.path",),
            )
        return profile_digest(load_profile(path))
    if resolved.structure is None:
        raise UnsupportedCaseSection(
            f"The case {inputs.resolved.name!r} supplies inputs.mesh, so there is no region for "
            "stage 5 to assemble.",
            case_paths=("inputs.mesh",),
        )
    return inputs.require("contour").hash


def _profile_input(inputs: StageInputs, resolved: ResolvedCase) -> tuple[str, Path]:
    identity = _profile_identity(inputs, resolved)
    if resolved.profile is not None:
        path = resolved.profile.path
        assert path is not None
        return identity, path
    return identity, inputs.require("contour").payload["profile"]


def region_parameters(
    membrane: Membrane,
    reservoir: Reservoir,
    *,
    exclusion_offset_nm: float = 0.0,
    h_c_nm: float | None = None,
) -> dict[str, Canonicalisable]:
    """Return the stage-5 key's parameters: the membrane, the reservoir and the constants."""
    parameters: dict[str, Canonicalisable] = {
        "membrane": membrane.model_dump(mode="json"),
        "reservoir": reservoir.model_dump(mode="json"),
        "constants": dict(KEY_CONSTANTS),
    }
    if exclusion_offset_nm > 0.0:
        parameters["exclusion"] = {
            "offset_nm": exclusion_offset_nm,
            "h_c_nm": h_c_nm,
            "constants": dict(EXCLUSION_CONSTANTS),
        }
    return parameters


class RegionStage:
    """Stage 5: a pore profile to the tagged, gated region record."""

    name = "region"

    def __init__(self, *, workspace: Path | None = None, overwrite_workspace: bool = False) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the region's summary, which the manifest records whole."""
        return ManifestRecord(region=dict(inputs.require(self.name).summary))

    def key(self, inputs: StageInputs) -> RegionArtefact:
        """Return the key: the membrane, the reservoir, the constants and the profile."""
        resolved = inputs.resolved
        if resolved.pore is not None:
            return self._idealised_key(resolved)
        return self._key(resolved, _profile_identity(inputs, resolved))

    def _idealised_key(self, resolved: ResolvedCase) -> RegionArtefact:
        assert resolved.pore is not None
        assert resolved.membrane is not None and resolved.reservoir is not None
        parameters: dict[str, Canonicalisable] = {
            "pore": resolved.pore.model_dump(mode="json"),
            "membrane": resolved.membrane.model_dump(mode="json"),
            "reservoir": resolved.reservoir.model_dump(mode="json"),
            "constants": {"junction_tolerance_nm": TOL_NM, "mouth": MOUTH},
        }
        wall = _wall(resolved.pore, resolved.membrane, resolved.reservoir)
        if wall is not None:
            parameters["wall_nm"] = [list(point) for point in wall]
        entry = PORE_SHAPES.get(resolved.pore.shape)
        if entry.outline is None and entry.draw is None:
            parameters["cylinder_revision"] = CYLINDER_REVISION
        drawn = PORE_SHAPES.used(resolved.pore.shape)
        if drawn is not None and entry.draw is not None:
            # A drawing has no serial form, so its code keys the region in its place.
            parameters["extension"] = drawn.summary()
        return RegionArtefact(parameters=parameters, inputs={})

    def _key(self, resolved: ResolvedCase, identity: str) -> RegionArtefact:
        assert resolved.membrane is not None and resolved.reservoir is not None
        return RegionArtefact(
            parameters=region_parameters(
                resolved.membrane,
                resolved.reservoir,
                exclusion_offset_nm=resolved.exclusion_offset_nm,
                h_c_nm=resolved.shell_spacing_nm,
            ),
            inputs={"profile": identity},
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> RegionArtefact:
        """Assemble and gate the region, and emit the stage-5 artefact.

        Raises
        ------
        RegionGateError
            At the first junction criterion the region fails.
        """
        directory = scratch_directory(self._workspace, self.name, overwrite=self._overwrite)
        resolved = inputs.resolved
        if resolved.pore is not None:
            return self._run_idealised(resolved, directory, progress=progress, cancel=cancel)
        check_cancelled(cancel, "reading the profile")
        report(progress, 0.0, "reading the profile")
        identity, path = _profile_input(inputs, resolved)
        key = self._key(resolved, identity)
        assert resolved.membrane is not None and resolved.reservoir is not None
        profile = load_profile(path)

        check_cancelled(cancel, "assembling the region")
        report(progress, 0.2, f"assembling the region around {len(profile.vertices)} vertices")
        record = derive_region(
            profile,
            resolved.membrane,
            resolved.reservoir,
            exclusion_offset_nm=resolved.exclusion_offset_nm,
            h_c_nm=resolved.shell_spacing_nm,
        )

        written = write_region(record, directory / f"{PAYLOAD_NAME}.yaml")
        logger.info(
            "region: inner edge (%.4f, %.4f) nm, clearance %.4f nm, junction %.4f and %.4f nm, "
            "shift %g nm",
            record.membrane.inner_trans_nm,
            record.membrane.inner_cis_nm,
            record.membrane.clearance_nm,
            record.junction_nm["trans"],
            record.junction_nm["cis"],
            record.membrane.centre_z_nm,
        )
        report(progress, 1.0, "region written")
        return RegionArtefact(
            parameters=key.parameters,
            inputs=key.inputs,
            payload={PAYLOAD_NAME: written},
            summary=record.summary(),
        )

    def _run_idealised(
        self,
        resolved: ResolvedCase,
        directory: Path,
        *,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> RegionArtefact:
        assert resolved.pore is not None
        assert resolved.membrane is not None and resolved.reservoir is not None
        check_cancelled(cancel, "assembling the region")
        report(progress, 0.0, f"assembling the {resolved.pore.shape} pore")
        record = derive_idealised_region(resolved.pore, resolved.membrane, resolved.reservoir)
        written = write_region(record, directory / f"{PAYLOAD_NAME}.yaml")
        report(progress, 1.0, "region written")
        key = self._idealised_key(resolved)
        return RegionArtefact(
            parameters=key.parameters,
            inputs=key.inputs,
            payload={PAYLOAD_NAME: written},
            summary=record.summary(),
        )
