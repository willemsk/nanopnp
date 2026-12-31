"""The fields a case resolves to, read or derived, with their gates and what they are keyed by."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.charge.deposit import (
    SOLID_SHARE_MIN,
    UNCOVERED_TOL,
    DepositedCharge,
    deposit,
    mesh_geometry_digest,
)
from nanopnp.charge.dielectric import (
    DERIVED_CONSTANTS,
    DERIVED_SOURCE,
    DerivedSolidFraction,
    MaterialMean,
    SolidFractionField,
    derive_solid_fraction,
    derived_summary,
    load_solid_fraction,
    water_facing,
)
from nanopnp.charge.dielectric import summary as solid_fraction_summary
from nanopnp.charge.fields import (
    PLANE_SMOOTHING_NM,
    ChargeField,
    ChargeFieldError,
    ConservationReport,
    FieldDocumentError,
    case_field,
    check_conservation,
    conservation,
    load_field,
    placed_conservation,
)
from nanopnp.charge.kernel import KERNEL_ID, PLANE_COUNT, kernel_parameters
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import ComputedValueError, MissingFileError, UnknownNameError
from nanopnp.core.hashing import Canonicalisable, file_hash
from nanopnp.core.stages import CancelToken, Progress, check_cancelled, report
from nanopnp.density.grid import read_grid
from nanopnp.geometry.region import PAYLOAD_NAME as REGION_PAYLOAD
from nanopnp.geometry.region import (
    RegionRecord,
    build_region,
    distance_to_segments,
    protein_water_edges,
    read_region,
)
from nanopnp.io.artefact import REGION_SCHEMA, Artefact, ChargeGridArtefact
from nanopnp.io.case import stored_artefact_refused
from nanopnp.io.defaults import ContributedDeviation
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.numerics.measures import AXISYMMETRIC, Measures

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Mesh
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store

logger = logging.getLogger(__package__)

EPS_R_PAYLOAD = "eps_r"
"""The payload key of the solid fraction's lattice ``.npz``: a supplied field's archival
copy, or the lattice of a derived one."""


def smoothed_dielectric_deviations(*, smoothed: bool) -> tuple[ContributedDeviation, ...]:
    """Return the deviation a supplied smoothed dielectric field contributes, if any.

    Parameters
    ----------
    smoothed
        Whether a dielectric field replaces the per-domain constants.
    """
    if not smoothed:
        return ()
    return (
        ContributedDeviation(
            source="inputs.eps_r",
            description=(
                # PHY-20, §4.4
                "a smoothed dielectric field, where the validated model assigns "
                "eps_r per domain as a constant. No case-file switch "
                "selects it: a switch that could disagree with the presence of the input "
                "would be a second source of truth"
            ),
        ),
    )


@dataclass(frozen=True)
class ResolvedFields:
    """The supplied fields, gated, and what the gates measured.

    Parameters
    ----------
    charge
        The fixed-charge field, or None if the case has none.
    eps_r
        The solid-fraction field, or None if the case has none.
    placed
        A supplied charge map deposited on the mesh, where the case asks for that. ``charge`` then
        still holds the map, which the key is over.
    """

    charge: ChargeField | DepositedCharge | None
    conservation: ConservationReport | None
    eps_r: SolidFractionField | DerivedSolidFraction | None
    material_means: tuple[MaterialMean, ...]
    placed: DepositedCharge | None = None

    @property
    def source(self) -> ChargeField | DepositedCharge | None:
        """Return the fixed charge as a solve assembles it, or None if the case has none.

        Raises
        ------
        ComputedValueError
            If the case deposits a supplied map that is not on the mesh yet.
        """
        if self.placed is not None:
            return self.placed
        if isinstance(self.charge, ChargeField) and self.charge.deposit:
            raise ComputedValueError(
                "The case sets inputs.charge.deposit, and the supplied charge map is not on the "
                "mesh yet, so there is no fixed charge to assemble.",
                case_paths=("inputs.charge.deposit",),
            )
        return self.charge

    def parameters(self) -> dict[str, Canonicalisable]:
        """Return what keys the artefact: each field's contents and declarations, not its bytes."""
        entries: dict[str, Canonicalisable] = {}
        for name, field in (("charge", self.charge), ("eps_r", self.eps_r)):
            if field is None or isinstance(field, DepositedCharge | DerivedSolidFraction):
                continue
            entry: dict[str, Canonicalisable] = {
                "quantity": field.document.quantity,
                "units": field.document.units,
                "q_net_e": field.document.q_net_e,
                "grid": field.grid.descriptor(),
                "grid_digest": field.grid.digest(),
            }
            if isinstance(field, ChargeField) and field.deposit:
                # Neither the axis guard nor a sampling rule applies; the gates key the order.
                entry["deposit"] = True
                entries[name] = entry
                continue
            entry["axis_cutoff_nm"] = field.document.axis_cutoff_nm
            if isinstance(field, ChargeField):
                # The rule the solve assembles the source with (PHY-19): a change
                # of it moves the converged charge.
                entry["quadrature_order"] = field.quadrature_order
            entries[name] = entry
        return entries

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the manifest's Charge group for this run."""
        record: dict[str, Canonicalisable] = {}
        if isinstance(self.charge, DepositedCharge):
            record["charge"] = {"source": "deposited", **self.charge.deposit.summary()}
        elif self.charge is not None:
            source = self.charge.source
            # A form written in the case has no document; the case records it.
            document: dict[str, Canonicalisable] = (
                {}
                if source is None
                else {"document": source.name, "document_sha256": file_hash(source)}
            )
            record["charge"] = {
                **self.charge.document.summary(),
                **document,
                "grid": self.charge.grid.descriptor(),
                "grid_digest": self.charge.grid.digest(),
                "conservation": (
                    self.conservation.summary() if self.conservation is not None else None
                ),
                **({} if self.placed is None else {"deposit": self.placed.deposit.summary()}),
            }
        if isinstance(self.eps_r, DerivedSolidFraction):
            record["eps_r"] = derived_summary(self.eps_r, self.material_means)
        elif self.eps_r is not None:
            # Through ``charge.dielectric.summary`` rather than beside it: a second
            # literal dict here is a second place for the dielectric's FR-25
            # record to drift, and it already had — the copy written here carried
            # no ``interpolation`` key while the one under test did.
            record["eps_r"] = {
                **solid_fraction_summary(self.eps_r, self.material_means),
                "document": self.eps_r.source.name,
                "document_sha256": file_hash(self.eps_r.source),
            }
        return record

    def deviations(self) -> tuple[ContributedDeviation, ...]:
        """Return the deviations from the validated model these fields carry."""
        return smoothed_dielectric_deviations(smoothed=isinstance(self.eps_r, SolidFractionField))


def _field_path(supplied: object, *, key: str) -> Path:
    path = getattr(supplied, "path", None)
    if path is None:
        raise stored_artefact_refused(key)
    if not Path(path).is_file():
        # Quoted rather than ``!r``, which doubles a Windows path's separators.
        raise MissingFileError(
            f"inputs.{key}.path '{path}' does not exist.", case_paths=(f"inputs.{key}.path",)
        )
    return Path(path)


def _element_order(resolved: ResolvedCase) -> int:
    return int(resolved.model_options.get("order", AXISYMMETRIC.element_order))


def gate_parameters(resolved: ResolvedCase, fields: ResolvedFields) -> dict[str, Canonicalisable]:
    """Return what the gates are evaluated at, for the stage-7 key."""
    gates: dict[str, Canonicalisable] = {"element_order": _element_order(resolved)}
    if fields.eps_r is not None or resolved.derives_eps_r:
        gates["solids"] = sorted(resolved.document.physics.solid_permittivities)
    return gates


def read_fields(resolved: ResolvedCase) -> ResolvedFields:
    """Read the fields a case supplies, without gating them on the mesh."""
    supplied = resolved.charge
    charge = (
        None
        if supplied is None
        else case_field(supplied.form)
        if supplied.form is not None
        else load_field(_field_path(supplied, key="charge"))
    )
    if charge is not None and supplied is not None:
        charge = replace(charge, deposit=supplied.deposit)
    eps_r = (
        None
        if resolved.eps_r is None
        else load_solid_fraction(_field_path(resolved.eps_r, key="eps_r"))
    )
    fields = ResolvedFields(charge=charge, conservation=None, eps_r=eps_r, material_means=())
    if resolved.generates_mesh and resolved.membrane is not None:
        _check_frames(
            fields,
            resolved.membrane.centre_z_nm,
            frame="geometry.membrane.centre_z_nm is",
            mesh="the mesh stage 5 generates",
            remedy="Export the field from this case, or correct the declaration.",
        )
    return fields


def _declared_frames(fields: ResolvedFields) -> list[tuple[str, float]]:
    declared: list[tuple[str, float]] = []
    for key, field in (("charge", fields.charge), ("eps_r", fields.eps_r)):
        if isinstance(field, ChargeField | SolidFractionField):
            centre = field.document.model_frame_centre_z_nm
            if centre is not None:
                declared.append((key, centre))
    return declared


def _check_frames(
    fields: ResolvedFields, centre: float, *, frame: str, mesh: str, remedy: str
) -> None:
    for key, declared in _declared_frames(fields):
        if declared != centre:
            offset = centre - declared
            raise FieldDocumentError(
                f"inputs.{key} declares model_frame_centre_z_nm {declared:g} nm, and {frame} "
                f"{centre:g} nm. The field was written in another model frame than {mesh}. "
                f"Every feature then sits {offset:+g} nm along z from where it was written. "
                f"{remedy}",
                case_paths=(f"inputs.{key}",),
                rule=("§5.3.1",),
            )


def check_stored_frame(
    resolved: ResolvedCase, fields: ResolvedFields, mesh: Artefact, store: Store | None
) -> None:
    """Refuse a supplied field declaring another frame than the stored generated mesh's region.

    Raises
    ------
    FieldDocumentError
        A declared ``model_frame_centre_z_nm`` differs from the region's membrane centre.
    MissingFileError
        The store holds no region for the stored mesh, so the declaration cannot be checked.
    """
    region_hash = mesh.inputs.get("region")
    if resolved.mesh is None or resolved.mesh.artefact is None or region_hash is None:
        return
    if not _declared_frames(fields):
        return
    found = store.get(REGION_SCHEMA, region_hash) if store is not None else None
    if found is None:
        where = f"the store at {store.root}" if store is not None else "no store"
        raise MissingFileError(
            f"inputs.mesh.artefact {resolved.mesh.artefact[:12]} was generated from the region "
            f"{region_hash[:12]}, which {where} holds. The model frame a supplied field declares "
            "cannot be checked against it. Run the generating case through 'region' against "
            "this store, or drop model_frame_centre_z_nm from the field.",
            case_paths=("inputs.mesh.artefact",),
        )
    record = read_region(Path(found.payload[REGION_PAYLOAD]))
    _check_frames(
        fields,
        record.membrane_centre_z_nm,
        frame=f"the stored mesh {resolved.mesh.artefact[:12]} was generated centred at",
        mesh="that mesh's",
        remedy=(
            "Export the field from the case that generated the mesh, or correct the declaration."
        ),
    )


def place(
    charge: ChargeField, mesh: Mesh, order: int, *, cancel: CancelToken | None = None
) -> DepositedCharge:
    """Return a supplied charge map deposited on the mesh, each grid point's charge kept whole.

    Raises
    ------
    ChargeFieldError
        If a grid point that carries charge lies on no element of the mesh.
    """
    found = deposit(charge.areal_grid(), from_ngsolve(mesh), order, cancel=cancel)
    # The arrays put a vertex within round-off of the axis on it, which moves their digest.
    return DepositedCharge.bind(replace(found, geometry_digest=mesh_geometry_digest(mesh)), mesh)


def gate_fields(
    resolved: ResolvedCase,
    supplied: ResolvedFields,
    mesh: Mesh,
    *,
    measures: Measures = AXISYMMETRIC,
    cancel: CancelToken | None = None,
    progress: Progress | None = None,
) -> ResolvedFields:
    """Assemble and gate fields that read_fields already read.

    Parameters
    ----------
    mesh
        The deployed mesh; the conservation check is evaluated here and nowhere else.
    """
    charge = supplied.charge
    report_: ConservationReport | None = None
    placed: DepositedCharge | None = None
    # A deposited charge was gated by the stage that deposited it, against its
    # source atoms; only a supplied one is gated here.
    if isinstance(charge, ChargeField):
        check_cancelled(cancel, "the charge conservation gate")
        report(progress, 0.2, "assembling the fixed charge and checking its conservation")
        if charge.deposit:
            placed = place(charge, mesh, measures.element_order, cancel=cancel)
            measured = placed_conservation(charge, placed.volume_density_C_m3(), mesh, measures)
        else:
            measured = conservation(charge, mesh, measures)
        report_ = check_conservation(measured)
        logger.info(
            "fixed charge %r: Q_grid %.6g e, Q_mesh %.6g e, consumer leg %.3g, producer leg %s",
            charge.document.name,
            report_.q_grid_C / ELEMENTARY_CHARGE,
            report_.q_mesh_C / ELEMENTARY_CHARGE,
            report_.consumer_error,
            "not run" if report_.producer_error is None else f"{report_.producer_error:.3g}",
        )

    eps_r = supplied.eps_r
    means: tuple[MaterialMean, ...] = ()
    # A derived chi was gated by the stage that derived it, on this mesh.
    if isinstance(eps_r, SolidFractionField):
        check_cancelled(cancel, "the dielectric range gate")
        report(progress, 0.6, f"checking the dielectric field from {eps_r.source.name}")
        eps_r.check_range()
        check_cancelled(cancel, "the dielectric registration gate")
        report(progress, 0.8, "checking the solid fraction against the mesh materials")
        means = eps_r.check_materials(
            mesh,
            measures,
            solids=resolved.document.physics.solid_permittivities,
        )
    report(progress, 1.0, "the supplied fields passed their gates")
    return ResolvedFields(
        charge=charge, conservation=report_, eps_r=eps_r, material_means=means, placed=placed
    )


def load_fields(
    resolved: ResolvedCase,
    mesh: Mesh,
    *,
    measures: Measures = AXISYMMETRIC,
    cancel: CancelToken | None = None,
    progress: Progress | None = None,
) -> ResolvedFields:
    """Read, assemble and gate the fields a case supplies."""
    report(progress, 0.0, "reading the supplied fields")
    return gate_fields(
        resolved,
        read_fields(resolved),
        mesh,
        measures=measures,
        cancel=cancel,
        progress=progress,
    )


def held_solids(resolved: ResolvedCase) -> tuple[str, ...]:
    """Return the solids a derived chi holds at 1: every one but protein."""
    return tuple(sorted(set(resolved.document.physics.solid_permittivities) - {"protein"}))


def derived_parameters(resolved: ResolvedCase) -> dict[str, Canonicalisable]:
    """Return the stage-7 fields entry of a derived chi."""
    return {
        "source": DERIVED_SOURCE,
        "transition_nm": resolved.dielectric_transition_nm,
        "held_at_one": list(held_solids(resolved)),
        "constants": dict(DERIVED_CONSTANTS),
    }


def _missing_derived(resolved: ResolvedCase) -> UnknownNameError:
    return UnknownNameError(
        f"case {resolved.name!r} derives its solid fraction in stage 7 ('charge') from "
        "charge.dielectric_transition_nm, and this stage was handed no stage-7 artefact holding "
        "it; run the pipeline through 'charge' first. A consumer reads the derived chi and never "
        "solves with a sharp permittivity in its place",
        case_paths=("charge.dielectric_transition_nm",),
        rule=("WP30 D5",),
    )


def derived_solid_fraction(
    resolved: ResolvedCase, artefact: Artefact | None, mesh: Mesh
) -> DerivedSolidFraction:
    """Return the derived chi of a case, read from stage 7 and bound to mesh."""
    if artefact is None or EPS_R_PAYLOAD not in artefact.payload:
        raise _missing_derived(resolved)
    return DerivedSolidFraction(
        grid=read_grid(Path(artefact.payload[EPS_R_PAYLOAD]), format="npz"),
        transition_nm=resolved.dielectric_transition_nm,
        held=held_solids(resolved),
        mesh=mesh,
    )


def check_water_facing(record: RegionRecord, segments: np.ndarray) -> None:
    """Abort unless the water-facing pieces are the region's protein-to-water boundary."""
    import numpy as np

    edges = np.asarray(protein_water_edges(build_region(record)), dtype=np.float64)
    expected = float(np.hypot(*(edges[:, 1] - edges[:, 0]).T).sum()) if edges.size else 0.0
    found = float(np.hypot(*(segments[:, 1] - segments[:, 0]).T).sum()) if segments.size else 0.0
    if not abs(found - expected) <= 1e-9 * max(1.0, expected):
        raise ChargeFieldError(
            gate="the water-facing profile is not the region's protein-to-water boundary",
            quantity=f"W is {found:.9g} nm long, and the region's protein-to-water edges "
            f"{expected:.9g} nm.",
            criterion="water-facing boundary",
            numbers={"length_nm": found, "edges_nm": expected},
            rule=("§4.4",),
        )
    if not segments.size:
        return
    midpoints = 0.5 * (segments[:, 0] + segments[:, 1])
    off = distance_to_segments(midpoints, edges)
    worst = int(np.argmax(off))
    if not off[worst] <= 1e-9:
        raise ChargeFieldError(
            gate="the water-facing profile is not the region's protein-to-water boundary",
            quantity=f"A piece of W has its midpoint {float(off[worst]):.3e} nm off every protein "
            "edge facing the electrolyte or the shell. W must lie on those edges.",
            location=(
                f"(r, z) = ({float(midpoints[worst, 0]):.4f}, {float(midpoints[worst, 1]):.4f}) nm"
            ),
            criterion="water-facing boundary",
            numbers={
                "off_nm": float(off[worst]),
                "r_nm": float(midpoints[worst, 0]),
                "z_nm": float(midpoints[worst, 1]),
            },
            rule=("§4.4",),
        )


def derive_fields(
    resolved: ResolvedCase,
    record: RegionRecord,
    mesh: Mesh,
    *,
    measures: Measures,
    cancel: CancelToken | None = None,
    progress: Progress | None = None,
) -> tuple[DerivedSolidFraction, tuple[MaterialMean, ...]]:
    """Derive chi from stage 5's record, bind it to mesh and gate it."""
    started = time.perf_counter()
    check_cancelled(cancel, "deriving the solid fraction")
    report(progress, 0.0, "deriving the solid fraction from the profile")
    points = record.points()
    membrane = record.membrane
    shape = {
        "half_thickness_nm": membrane.half_thickness_nm,
        "inner_trans_nm": membrane.inner_trans_nm,
        "inner_cis_nm": membrane.inner_cis_nm,
    }
    water, _ = water_facing(points, **shape)
    check_water_facing(record, water)
    grid = derive_solid_fraction(points, transition_nm=resolved.dielectric_transition_nm, **shape)
    seconds = time.perf_counter() - started
    field = DerivedSolidFraction(
        grid=grid,
        transition_nm=resolved.dielectric_transition_nm,
        held=held_solids(resolved),
        mesh=mesh,
    )
    check_cancelled(cancel, "the derived solid fraction's gates")
    report(progress, 0.5, "checking the derived solid fraction against the mesh materials")
    field.check_range()
    means = field.check_materials(
        mesh, measures, solids=resolved.document.physics.solid_permittivities
    )
    logger.info(
        "derived chi: delta %g nm on a %d x %d lattice in %.3f s; means %s",
        resolved.dielectric_transition_nm,
        grid.shape[1],
        grid.shape[0],
        seconds,
        ", ".join(f"{mean.material} {mean.mean:.4f}" for mean in means),
    )
    return field, means


def frame_shift_nm(resolved: ResolvedCase) -> float:
    """Return the shift into the model frame, in nm."""
    if resolved.generates_mesh and resolved.membrane is not None:
        return float(resolved.membrane.centre_z_nm)
    return 0.0


def charge_grid_key(resolved: ResolvedCase, protonation: Artefact) -> ChargeGridArtefact:
    """Return the export lattice's key: the protonation artefact and the kernel's settings."""
    return ChargeGridArtefact(
        parameters=kernel_parameters(
            sharpness=resolved.smearing.sharpness,
            spacing_nm=resolved.smearing.grid_spacing_nm,
            shift_z_nm=frame_shift_nm(resolved),
        ),
        protonation_hash=protonation.hash,
    )


def produced_parameters(resolved: ResolvedCase) -> dict[str, Canonicalisable]:
    """Return the stage-7 fields entry of a deposited charge."""
    return {"source": "deposited", "order": _element_order(resolved), "kernel": KERNEL_ID}


def produced_gates(resolved: ResolvedCase) -> dict[str, Canonicalisable]:
    """Return what a deposited charge's gates are evaluated at, for the stage-7 key."""
    return {
        "planes": PLANE_COUNT,
        "plane_smoothing_nm": PLANE_SMOOTHING_NM,
        "solids": sorted(resolved.document.physics.solid_permittivities),
        "solid_share_min": SOLID_SHARE_MIN,
        "uncovered_tol": UNCOVERED_TOL,
    }
