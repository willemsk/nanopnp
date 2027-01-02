"""Stage 6 of section 5.2 as a stage: a supplied mesh, or stage 5's region, to a gated mesh."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, MissingFileError, listed
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.geometry.region import PAYLOAD_NAME, RegionRecord, read_region
from nanopnp.io.artefact import MESH_ARTEFACT_SCHEMA, MeshArtefact
from nanopnp.io.defaults import ContributedDeviation
from nanopnp.io.manifest import ManifestRecord
from nanopnp.io.workspace import scratch_directory
from nanopnp.mesh.adapter import write_msh41
from nanopnp.mesh.generate import generate, idealised_recipe, sizing_parameters
from nanopnp.mesh.ingest import (
    MESH_PAYLOAD,
    IngestedMesh,
    MeshVocabularyError,
    exclusion_deviations,
    ingest,
)
from nanopnp.mesh.sizing import (
    case_debye_record,
    case_sizes,
    cuts_even_wall,
    resolve_wall_size,
    run_debye_record,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.artefact import Artefact, StageInputs
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store

__all__ = ["MeshStage"]


class MeshStage:
    """Stage 6: a supplied mesh file, or stage 5's region, to a tagged, gated mesh."""

    name = "mesh"

    def __init__(
        self,
        *,
        workspace: Path | None = None,
        overwrite_workspace: bool = False,
        store: Store | None = None,
    ) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace
        self._store = store

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the mesh's summary, with the Debye length of this run's case beside it."""
        record = dict(inputs.require(self.name).summary)
        resolved = inputs.resolved
        if resolved.generates_mesh:
            # Members whose salts size the wall alike share one stored mesh, so its summary
            # holds the Debye length of whichever member meshed first, not this run's.
            sizing = record["sizing"]
            assert isinstance(sizing, dict)  # a generated mesh's summary carries its sizing block
            record["sizing"] = {**sizing, **case_debye_record(resolved)}
        elif isinstance(record.get("sizing"), dict):
            # A stored generated mesh keeps the sizing it was made with; this run's own Debye
            # length sits beside it, so neither is read for the other.
            record["run_debye"] = run_debye_record(resolved)
        return ManifestRecord(mesh=record)

    def deviations(self, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
        """Return the departures a supplied mesh contributes, from its artefact's materials."""
        materials = inputs.require(self.name).parameters["materials"]
        assert isinstance(materials, list)  # MeshArtefact writes it as one
        return exclusion_deviations(str(name) for name in materials)

    def key(self, inputs: StageInputs) -> Artefact:
        """Return the artefact key this mesh will produce, without writing it."""
        resolved = inputs.resolved
        if resolved.generates_mesh:
            return self._recipe(inputs, resolved)
        if resolved.mesh is not None and resolved.mesh.artefact is not None:
            return self._stored(resolved.mesh.artefact)
        return self.artefact(self._ingest(inputs))

    def _stored(self, digest: str) -> Artefact:
        if self._store is None:
            raise InvalidValueError(
                f"inputs.mesh.artefact names the stored mesh {digest[:12]}, and this stage was "
                "built without a store to read it from.",
                case_paths=("inputs.mesh.artefact",),
            )
        found = self._store.get(MESH_ARTEFACT_SCHEMA, digest)
        if found is None:
            raise MissingFileError(
                f"inputs.mesh.artefact {digest} is not in the store at {self._store.root}. Run "
                "the case that generated this mesh through 'mesh' there, or supply "
                "inputs.mesh.path: instead.",
                case_paths=("inputs.mesh.artefact", "inputs.mesh.path"),
            )
        return found

    def _recipe(
        self,
        inputs: StageInputs,
        resolved: ResolvedCase,
        *,
        payload: dict[str, Path] | None = None,
        summary: dict[str, object] | None = None,
    ) -> MeshArtefact:
        region = inputs.require("region")
        record = read_region(region.payload[PAYLOAD_NAME])
        sizing = self._sizing(
            resolved,
            idealised=record.is_idealised,
            exclusion=record.has_exclusion,
            outline=record if isinstance(record, RegionRecord) else None,
        )
        return MeshArtefact(
            region=region.hash,
            materials=tuple(sorted(record.face_areas_nm2)),
            boundaries=tuple(sorted(record.edge_counts)),
            groups={},
            sizing=sizing,
            payload=payload,
            summary=summary,
        )

    def _sizing(
        self,
        resolved: ResolvedCase,
        *,
        idealised: bool,
        exclusion: bool,
        outline: RegionRecord | None = None,
    ) -> dict[str, Canonicalisable]:
        if idealised:
            return idealised_recipe(resolved)[2]
        wall = resolve_wall_size(
            resolved.document, permittivity_0=resolved.electrolyte.permittivity_0
        )
        return sizing_parameters(
            wall,
            case_sizes(resolved.document).scaled(wall.size_scale),
            resolved.document.numerics.mesh.backend,
            exclusion=exclusion,
            even_wall=outline is not None and cuts_even_wall(outline, wall.wall_h_nm),
        )

    def forecast_parameters(self, inputs: StageInputs) -> Mapping[str, Canonicalisable]:
        """Return what a generated mesh keys by: its region's hash and its sizing.

        The region's names, and whether its wall is cut evenly, follow from its hash and the
        sizes, so the key reads nothing else of it.
        """
        resolved = inputs.resolved
        if not resolved.generates_mesh:
            return {}
        return {
            "region": inputs.require("region").hash,
            "sizing": self._sizing(
                resolved,
                idealised=resolved.pore is not None,
                exclusion=resolved.exclusion_offset_nm > 0.0,
            ),
        }

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Artefact:
        """Ingest the mesh, write the archival copy and emit the stage-6 artefact.

        Raises
        ------
        Cancelled
            If ``cancel`` turns true; no artefact is written.
        """
        resolved = inputs.resolved
        if resolved.generates_mesh:
            return self._generate(inputs, resolved, progress=progress, cancel=cancel)
        if resolved.mesh is not None and resolved.mesh.artefact is not None:
            return self._stored(resolved.mesh.artefact)
        check_cancelled(cancel, "reading the mesh")
        report(progress, 0.0, "reading and gating the mesh")
        ingested = self._ingest(inputs)

        check_cancelled(cancel, "writing the archival mesh")
        report(progress, 0.6, "writing the archival MSH 4.1 copy")
        payload = self._write(ingested)
        report(progress, 1.0, f"{ingested.data.element_count} elements, gates passed")
        return self.artefact(ingested, payload=payload)

    def _generate(
        self,
        inputs: StageInputs,
        resolved: ResolvedCase,
        *,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> MeshArtefact:
        check_cancelled(cancel, "meshing the region")
        report(progress, 0.0, "meshing the region")
        record = read_region(inputs.require("region").payload[PAYLOAD_NAME])
        generated = generate(record, resolved, self._directory())
        found = (set(generated.ingested.data.materials), set(generated.ingested.data.boundaries))
        wanted = (set(record.face_areas_nm2), set(record.edge_counts))
        if found != wanted:
            raise MeshVocabularyError(
                f"The generated mesh carries the domains {listed(sorted(found[0]))} and the "
                f"boundaries {listed(sorted(found[1]))}. Its region named the domains "
                f"{listed(sorted(wanted[0]))} and the boundaries {listed(sorted(wanted[1]))}. "
                "The mesher lost or invented a name.",
                rule=("VER-27",),
            )
        report(
            progress,
            1.0,
            f"{generated.ingested.data.element_count} elements generated, gates passed",
        )
        return self._recipe(
            inputs,
            resolved,
            payload={MESH_PAYLOAD: generated.ingested.source},
            summary=generated.summary(),
        )

    def _ingest(self, inputs: StageInputs) -> IngestedMesh:
        resolved = inputs.resolved
        assert resolved.mesh is not None  # only reached for a supplied mesh
        return ingest(resolved.mesh, resolved)

    def artefact(
        self, ingested: IngestedMesh, *, payload: dict[str, Path] | None = None
    ) -> MeshArtefact:
        """Return the artefact for an already-gated mesh, with or without its payload."""
        return MeshArtefact(
            content_hash=ingested.content_hash,
            materials=ingested.data.materials,
            boundaries=ingested.data.boundaries,
            groups=ingested.applied,
            payload=payload or {},
            summary=ingested.summary(),
        )

    def _write(self, ingested: IngestedMesh) -> dict[str, Path]:
        directory = self._directory()
        return {MESH_PAYLOAD: write_msh41(ingested.data, directory / "mesh.msh")}

    def _directory(self) -> Path:
        return scratch_directory(self._workspace, "mesh", overwrite=self._overwrite)
