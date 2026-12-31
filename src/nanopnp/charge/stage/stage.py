"""The second half of stage 7: the fields that a case's solve is given, and the stage itself."""

from __future__ import annotations

import logging
import time
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.charge.deposit import (
    DEPOSIT_PAYLOAD,
    Deposit,
    DepositedCharge,
    check_solid_share,
    deposit,
)
from nanopnp.charge.dielectric import (
    DERIVED_SOURCE,
    DerivedSolidFraction,
    MaterialMean,
    SolidFractionField,
)
from nanopnp.charge.fields import ChargeField, check_deposit_conservation, deposit_conservation
from nanopnp.charge.kernel import (
    PATCH_HALF_WIDTHS,
    KernelLattice,
    SourceAtoms,
    check_charged,
    source_atoms,
    sum_kernel,
)
from nanopnp.charge.protonation import PAYLOAD_NAME as PROTONATION_PAYLOAD
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.charge.stage.resolved import (
    EPS_R_PAYLOAD,
    ResolvedFields,
    _element_order,
    _missing_derived,
    charge_grid_key,
    check_stored_frame,
    derive_fields,
    derived_solid_fraction,
    frame_shift_nm,
    gate_fields,
    gate_parameters,
    load_fields,
    place,
    produced_gates,
    produced_parameters,
    read_fields,
    smoothed_dielectric_deviations,
)
from nanopnp.charge.stage.written import (
    CHARGE_DOCUMENT_PAYLOAD,
    CHARGE_PAYLOAD,
    _derived_entries,
    _region,
    write_field_document,
)
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.density.grid import read_grid, write_grid
from nanopnp.geometry.region import PAYLOAD_NAME as REGION_PAYLOAD
from nanopnp.geometry.region import RegionRecord, read_region
from nanopnp.io.artefact import Artefact, ChargeGridArtefact, FieldsArtefact, StageInputs
from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.defaults import ContributedDeviation
from nanopnp.io.manifest import ManifestRecord
from nanopnp.io.workspace import scratch_directory
from nanopnp.mesh.ingest import IngestedMesh, deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC, Measures

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Expression, Mesh
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store

logger = logging.getLogger(__package__)

LATTICE_PAYLOAD = "lattice"
"""The charge-grid artefact's payload key: the export lattice as ``.npz``."""

CHARGE_DOCUMENT = "charge.yaml"
CHARGE_GRID_FILE = "charge.npz"
DEPOSIT_FILE = "deposit.npz"

EPS_R_FILE = "eps_r.npz"


def _missing_stage(resolved: ResolvedCase) -> UnknownNameError:
    return UnknownNameError(
        f"case {resolved.name!r} deposits its fixed charge in stage 7 ('charge'), and this stage "
        "was handed no stage-7 artefact to read it from; run the pipeline through 'charge' "
        "first. A consumer reads the deposited charge and never solves a producer case "
        "uncharged",
        rule=("WP28 D9",),
    )


def deposited_charge(
    resolved: ResolvedCase, artefact: Artefact | None, mesh: Mesh
) -> DepositedCharge:
    """Return the deposited charge of a producer case, bound to mesh."""
    if artefact is None or DEPOSIT_PAYLOAD not in artefact.payload:
        raise _missing_stage(resolved)
    return DepositedCharge.bind(Deposit.read(Path(artefact.payload[DEPOSIT_PAYLOAD])), mesh)


def case_fields(
    resolved: ResolvedCase,
    supplied: ResolvedFields | None,
    charge_artefact: Artefact | None,
    mesh: Mesh,
    *,
    measures: Measures = AXISYMMETRIC,
    cancel: CancelToken | None = None,
) -> ResolvedFields:
    """Return the fields a solve, a restore or an export assembles, on mesh."""
    fields = (
        ResolvedFields(charge=None, conservation=None, eps_r=None, material_means=())
        if supplied is None
        else gate_fields(resolved, supplied, mesh, measures=measures, cancel=cancel)
    )
    if resolved.deposits_charge:
        fields = replace(fields, charge=deposited_charge(resolved, charge_artefact, mesh))
    if resolved.derives_eps_r:
        # Gated by stage 7 on this mesh, whose hash keys that artefact.
        # Its means come from that gate's record, so that a solve's record of
        # this chi does not claim no material was measured.
        fields = replace(
            fields,
            eps_r=derived_solid_fraction(resolved, charge_artefact, mesh),
            material_means=_recorded_means(charge_artefact),
        )
    return fields


def _recorded_means(artefact: Artefact | None) -> tuple[MaterialMean, ...]:
    record = artefact.summary.get(EPS_R_PAYLOAD) if artefact is not None else None
    recorded = record.get("material_means") if isinstance(record, dict) else None
    if not isinstance(recorded, list):
        return ()
    return tuple(
        MaterialMean(
            material=str(entry["material"]),
            mean=float(entry["mean"]),
            branch=str(entry["branch"]),
        )
        for entry in recorded
        if isinstance(entry, dict)
    )


def require_charge_artefact(resolved: ResolvedCase, artefact: Artefact | None) -> None:
    """Refuse a producer or deriving case handed no stage-7 artefact."""
    if resolved.deposits_charge and artefact is None:
        raise _missing_stage(resolved)
    if resolved.derives_eps_r and artefact is None:
        raise _missing_derived(resolved)


def fixed_charge_density(
    resolved: ResolvedCase,
    supplied: ResolvedFields | None,
    charge_artefact: Artefact | None,
    mesh: Mesh,
) -> Expression | None:
    """Return the volume charge density a run carried, on mesh, or None."""
    if resolved.deposits_charge:
        return deposited_charge(resolved, charge_artefact, mesh).volume_density_C_m3()
    if supplied is None or supplied.charge is None:
        return None
    charge = supplied.charge
    if supplied.placed is None and isinstance(charge, ChargeField) and charge.deposit:
        return place(charge, mesh, _element_order(resolved)).volume_density_C_m3()
    source = supplied.source
    return None if source is None else source.volume_density_C_m3()


class FieldStage:
    """Stage 7: a deposited or supplied charge, and a supplied or derived dielectric, gated."""

    name = "charge"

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
        """Return the fields' summary, which the manifest records whole."""
        return ManifestRecord(charge=dict(inputs.require(self.name).summary))

    def deviations(self, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
        """Return the departures the supplied fields contribute."""
        fields = inputs.require(self.name).parameters["fields"]
        assert isinstance(fields, dict)  # FieldsArtefact writes it as one
        # A derived chi is the switch charge.dielectric_transition_nm, which the
        # case-file diff already records; only a supplied one is told here.
        entry = fields.get("eps_r")
        supplied = isinstance(entry, dict) and entry.get("source") != DERIVED_SOURCE
        return smoothed_dielectric_deviations(smoothed=supplied)

    def key(self, inputs: StageInputs) -> FieldsArtefact:
        """Return the artefact key, without depositing or gating anything."""
        resolved, ingested, mesh_artefact = self._prepare(inputs, ingest_mesh=False)
        del ingested
        supplied = read_fields(resolved)
        check_stored_frame(resolved, supplied, mesh_artefact, self._store)
        if resolved.deposits_charge:
            return self._produced_artefact(resolved, supplied, inputs, mesh_artefact.hash)
        return self.artefact(
            supplied, mesh_artefact.hash, resolved=resolved, region=_region(resolved, inputs)
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> FieldsArtefact:
        """Deposit or read the fields, gate them, archive them, and emit the artefact."""
        check_cancelled(cancel, "reading the fields")
        resolved, ingested, mesh_artefact = self._prepare(inputs, ingest_mesh=True)
        assert ingested is not None  # ``ingest_mesh=True`` admits no other case
        region = _region(resolved, inputs)
        derived: tuple[DerivedSolidFraction, tuple[MaterialMean, ...]] | None = None
        if region is not None:
            record = read_region(Path(region.payload[REGION_PAYLOAD]))
            # An idealised pore cannot derive a dielectric: the case refuses its transition.
            assert isinstance(record, RegionRecord)
            derived = derive_fields(
                resolved,
                record,
                ingested.mesh,
                measures=self._measures(resolved),
                cancel=cancel,
            )
        if not resolved.deposits_charge:
            fields = load_fields(
                resolved,
                ingested.mesh,
                measures=self._measures(resolved),
                cancel=cancel,
                progress=progress,
            )
            check_stored_frame(resolved, fields, mesh_artefact, self._store)
            if derived is not None:
                fields = replace(fields, eps_r=derived[0], material_means=derived[1])
            check_cancelled(cancel, "writing the archival field copies")
            payload = self._write(fields)
            report(progress, 1.0, "the fields passed their gates")
            return self.artefact(
                fields, mesh_artefact.hash, resolved=resolved, payload=payload, region=region
            )
        return self._produce(
            resolved,
            inputs,
            ingested,
            mesh_artefact,
            derived=derived,
            progress=progress,
            cancel=cancel,
        )

    def artefact(
        self,
        fields: ResolvedFields,
        mesh_hash: str,
        *,
        resolved: ResolvedCase,
        payload: dict[str, Path] | None = None,
        region: Artefact | None = None,
    ) -> FieldsArtefact:
        """Return the artefact for already-loaded supplied fields, with or without payload."""
        derived, upstream = _derived_entries(resolved, region)
        return FieldsArtefact(
            fields={**fields.parameters(), **derived},
            gates=gate_parameters(resolved, fields),
            mesh_hash=mesh_hash,
            upstream=upstream,
            payload=payload or {},
            summary=fields.summary(),
        )

    def _produced_artefact(
        self,
        resolved: ResolvedCase,
        supplied: ResolvedFields,
        inputs: StageInputs,
        mesh_hash: str,
        *,
        payload: dict[str, Path] | None = None,
        summary: dict[str, Canonicalisable] | None = None,
    ) -> FieldsArtefact:
        protonation = inputs.require("protonation")
        grid_key = charge_grid_key(resolved, protonation)
        derived, region = _derived_entries(resolved, _region(resolved, inputs))
        return FieldsArtefact(
            fields={**supplied.parameters(), "charge": produced_parameters(resolved), **derived},
            gates={**gate_parameters(resolved, supplied), **produced_gates(resolved)},
            mesh_hash=mesh_hash,
            upstream={"protonation": protonation.hash, "charge_grid": grid_key.hash, **region},
            payload=payload or {},
            summary=summary or {},
        )

    def _produce(
        self,
        resolved: ResolvedCase,
        inputs: StageInputs,
        ingested: IngestedMesh,
        mesh_artefact: Artefact,
        *,
        derived: tuple[DerivedSolidFraction, tuple[MaterialMean, ...]] | None,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> FieldsArtefact:
        started = time.perf_counter()
        protonation = inputs.require("protonation")
        table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
        atoms = source_atoms(
            table, sharpness=resolved.smearing.sharpness, shift_z_nm=frame_shift_nm(resolved)
        )
        data = ingested.data
        mesh = ingested.mesh
        measures = self._measures(resolved)
        solids = tuple(sorted(resolved.document.physics.solid_permittivities))
        # Before the sum: the frame check reads only the atoms and the mesh, so a
        # structure in another frame than its mesh is refused without first paying
        # for every frame's kernel sum. With no charged atom at all it would
        # report a share of nothing, so that cause is refused first.
        check_charged(atoms)
        check_cancelled(cancel, "the solid-share gate")
        report(progress, 0.0, "checking that the atoms sit in the mesh's solids")
        share_started = time.perf_counter()
        share = check_solid_share(atoms, data, solids, cell_nm=resolved.smearing.grid_spacing_nm)
        checked = time.perf_counter()

        directory = self._directory()
        grid_artefact, lattice, cached = self._lattice(
            resolved, protonation, atoms, directory, progress=progress, cancel=cancel
        )
        summed = time.perf_counter()
        report(progress, 0.6, f"depositing on P{measures.element_order}")
        found = deposit(lattice.grid, data, measures.element_order, cancel=cancel)
        charge = DepositedCharge.bind(found, mesh)
        deposited = time.perf_counter()
        check_cancelled(cancel, "the conservation gates")
        report(progress, 0.8, "checking the deposited charge's conservation")
        conserved = check_deposit_conservation(
            deposit_conservation(atoms, lattice.grid, charge.volume_density_C_m3(), mesh, measures)
        )
        logger.info(
            "deposited charge: Q_net %.6g e, producer leg %.3g, consumer leg %.3g, worst plane "
            "%.3g (lattice) and %.3g (mesh), solid share %.3f",
            atoms.q_net_e(),
            conserved.producer_error,
            conserved.consumer_error,
            conserved.worst_plane("grid")[1],
            conserved.worst_plane("mesh")[1],
            share.share,
        )

        supplied = read_fields(resolved)
        eps_r: SolidFractionField | DerivedSolidFraction | None = supplied.eps_r
        means: tuple[MaterialMean, ...] = ()
        if derived is not None:
            eps_r, means = derived[0], derived[1]
        elif isinstance(eps_r, SolidFractionField):
            check_cancelled(cancel, "the dielectric gates")
            report(progress, 0.9, f"checking the dielectric field from {eps_r.source.name}")
            gated = gate_fields(resolved, supplied, mesh, measures=measures, cancel=cancel)
            eps_r, means = gated.eps_r, gated.material_means
        fields = ResolvedFields(charge=None, conservation=None, eps_r=eps_r, material_means=means)
        gated_at = time.perf_counter()

        check_cancelled(cancel, "writing the deposit")
        lattice_file = Path(grid_artefact.payload[LATTICE_PAYLOAD])
        payload = {
            CHARGE_PAYLOAD: lattice_file,
            CHARGE_DOCUMENT_PAYLOAD: write_field_document(
                lattice, lattice_file, directory / CHARGE_DOCUMENT
            ),
            DEPOSIT_PAYLOAD: found.write(directory / DEPOSIT_FILE),
        }
        if eps_r is not None:
            payload[EPS_R_PAYLOAD] = write_grid(eps_r.grid, directory / EPS_R_FILE, format="npz")
        record: dict[str, Canonicalisable] = {
            **fields.summary(),
            "charge": {
                "source": "deposited",
                "q_net_e": atoms.q_net_e(),
                "order": found.order,
                "document": CHARGE_DOCUMENT,
                "lattice": {**dict(grid_artefact.summary), "cached": cached},
                "deposit": found.summary(),
                "solid_share": share.summary(),
                "material_charge_e": dict(found.material_charges_e(data)),
                "conservation": conserved.summary(),
            },
        }
        # The log, not the record: a summary that moved with the clock would give
        # every charged run its own manifest. The stage's total
        # stays in the run record's per-stage seconds; the parts ride on the log
        # record as ``timings``, for a benchmark's handler to collect.
        timings = {
            "sum": (share_started - started) + (summed - checked),
            "deposit": deposited - summed,
            "gates": (checked - share_started) + (gated_at - deposited),
        }
        logger.info(
            "stage 7 timings: sum %.3f s, deposit %.3f s, gates %.3f s",
            timings["sum"],
            timings["deposit"],
            timings["gates"],
            extra={"timings": timings},
        )
        report(progress, 1.0, "the deposited charge passed its gates")
        return self._produced_artefact(
            resolved, supplied, inputs, mesh_artefact.hash, payload=payload, summary=record
        )

    def _lattice(
        self,
        resolved: ResolvedCase,
        protonation: Artefact,
        atoms: SourceAtoms,
        directory: Path,
        *,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> tuple[Artefact, KernelLattice, bool]:
        key = charge_grid_key(resolved, protonation)
        stored = self._store.get(key.schema, key.hash) if self._store is not None else None
        if stored is not None:
            grid = read_grid(Path(stored.payload[LATTICE_PAYLOAD]), format="npz")
            lattice = KernelLattice(
                grid=grid,
                atoms=atoms,
                spacing_nm=resolved.smearing.grid_spacing_nm,
                half_widths=PATCH_HALF_WIDTHS,
                renormalised=True,
                raw_deviation=(0.0, 0),
            )
            report(progress, 0.55, "the export lattice was in the store")
            return stored, lattice, True
        lattice = sum_kernel(
            atoms,
            resolved.smearing.grid_spacing_nm,
            cancel=cancel,
            progress=None if progress is None else (lambda f, m: progress(0.05 + 0.5 * f, m)),
        )
        written = write_grid(lattice.grid, directory / CHARGE_GRID_FILE, format="npz")
        produced: Artefact = ChargeGridArtefact(
            parameters=key.parameters,
            protonation_hash=protonation.hash,
            payload={LATTICE_PAYLOAD: written},
            summary=lattice.summary(),
        )
        if self._store is not None:
            produced = self._store.put(produced)
        return produced, lattice, False

    def _measures(self, resolved: ResolvedCase) -> Measures:
        return AXISYMMETRIC.at_order(_element_order(resolved))

    def _prepare(
        self, inputs: StageInputs, *, ingest_mesh: bool
    ) -> tuple[ResolvedCase, IngestedMesh | None, Artefact]:
        resolved = inputs.resolved
        if (
            resolved.charge is None
            and resolved.eps_r is None
            and not resolved.deposits_charge
            and not resolved.derives_eps_r
        ):
            raise UnsupportedCaseSection(
                f"The case {resolved.name!r} supplies neither inputs.charge nor inputs.eps_r, "
                "deposits no charge and derives no solid fraction. It carries no structure: "
                "section and no inputs.pqr, and charge.dielectric_transition_nm is 0. Stage 7 "
                "has nothing to read.",
                case_paths=("inputs.charge", "inputs.eps_r", "charge.dielectric_transition_nm"),
                rule=("FR-12", "FR-13", "FR-14", "FR-15"),
            )
        mesh = inputs.require("mesh")
        ingested = deployed_mesh(resolved, mesh) if ingest_mesh else None
        return resolved, ingested, mesh

    def _directory(self) -> Path:
        return scratch_directory(self._workspace, self.name, overwrite=self._overwrite)

    def _write(self, fields: ResolvedFields) -> dict[str, Path]:
        directory = self._directory()
        payload: dict[str, Path] = {}
        if isinstance(fields.charge, ChargeField):
            payload["charge"] = write_grid(
                fields.charge.grid, directory / "charge.npz", format="npz"
            )
        if fields.eps_r is not None:
            payload[EPS_R_PAYLOAD] = write_grid(
                fields.eps_r.grid, directory / EPS_R_FILE, format="npz"
            )
        return payload
