"""The conservation gate: each leg of a field's integral against the charge it stands for."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.charge.fields.document import DEFAULT_AXIS_CUTOFF_NM, ChargeFieldError
from nanopnp.charge.fields.forms import DEFAULT_RAMP_NM, QUADRATURE_REFINEMENT, ChargeField
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.typing import Expression, Mesh
from nanopnp.density.grid import RadialGrid, RingMaximum

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.charge.kernel import SourceAtoms
    from nanopnp.numerics.measures import Measures

CONSERVATION_TOL = 1.0e-3
"""QR-03's budget on each leg of the conservation check."""

QUADRATURE_TOL = 1.0e-4
"""Budget on the order / order + 3 agreement of the mesh integral.

A tenth of QR-03's, because this is not a physical error but a statement about
whether the deployed mesh resolves the field: without it the gate reports a
number it cannot defend. NUM-07's order floor is about ``1/r`` and says nothing
about a Gaussian of width 0.085 nm on 0.05 nm elements.
"""

RING_TOL = 1.0e-4
"""Budget on the boundary ring against the grid's interior maximum.

The interpolant is padded to zero outside its box, which hides truncation; this
is the gate that refuses to hide it. PHY-16 step 4's ">= 4 sigma beyond the
protein" delivers ``exp(-16) = 1.1e-7`` of peak, three decades of headroom, and
the reference grid clears it by twenty [tested].
"""

DEFAULT_PLANE_COUNT = 12
"""Planes the per-``z`` cumulative is evaluated at when a caller names none."""

NEUTRAL_Q_NET_E = 1e-6
"""``|Q_net|`` at or below which a deposited charge is net-neutral, in e.

The protonation gate holds every frame's ``Q_net`` to within this of an integer
(``charge.protonation.base.Q_NET_TOLERANCE_E``), so a frame mean this small is a
zero summed in floating point: ``fsum`` of CHARMM's decimal charges is ~1e-17 e,
not 0, and every relative leg against it is round-off over round-off.
"""

PLANE_SMOOTHING_NM = 0.5
"""``s`` of the producer path's per-plane weight ``1/2 erfc((z - p)/s)``, in nm.

The consumer path keeps its 0.2 nm ramp. A polynomial of the deposit's order
approximates this smooth weight to about ``0.064 h^3 |W'''|`` on an element of
size ``h``, 6e-4 on ClyA's 0.1 nm protein elements, where the ramp's kinks leave
``h/(16 s) = 0.03`` (§4.4 NOTE on the producer path).
"""

SMOOTH_WEIGHT = "1/2 erfc((z - p)/s)"
"""The per-plane weight of a deposited charge, as its record names it."""


def _relative(deviation: float, reference: float) -> float:
    if reference == 0.0:
        return 0.0 if deviation == 0.0 else float("inf")
    return deviation / reference


@dataclass(frozen=True)
class ConservationReport:
    """The PHY-19 conservation check, decomposed.

    Parameters
    ----------
    q_net_C
        Declared net charge in C, or None when none was declared.
    ramp_nm
        The width of the per-plane weight: of the ramp, or the ``s`` of ``1/2 erfc((z - p)/s)``
        where the map is ``deposited``.
    charge_key
        The document key of the charge the field's form states, if it states one.
    deposited
        Whether the mesh side is the map deposited, rather than sampled.
    """

    q_net_C: float | None
    q_grid_C: float
    q_mesh_C: float
    q_mesh_refined_C: float
    guard_deficit_C: float
    ring: RingMaximum
    interior_maximum: float
    planes_nm: tuple[float, ...]
    grid_cumulative_C: tuple[float, ...]
    mesh_cumulative_C: tuple[float, ...]
    ramp_nm: float
    charge_key: str | None = None
    deposited: bool = False

    @property
    def reference_C(self) -> float:
        """Return the magnitude every absolute tolerance is taken against."""
        return abs(self.q_net_C if self.q_net_C is not None else self.q_grid_C)

    @property
    def producer_error(self) -> float | None:
        """Return (Q_grid - Q_net) / |Q_net|, or None if none was declared."""
        if self.q_net_C is None:
            return None
        return _relative(self.q_grid_C - self.q_net_C, abs(self.q_net_C))

    @property
    def consumer_error(self) -> float:
        """Return (Q_mesh - Q_grid) / |Q_grid|."""
        return _relative(self.q_mesh_C - self.q_grid_C, abs(self.q_grid_C))

    @property
    def quadrature_error(self) -> float:
        """Return |Q_mesh(order) - Q_mesh(order + 3)| / reference."""
        return _relative(abs(self.q_mesh_C - self.q_mesh_refined_C), self.reference_C)

    @property
    def ring_ratio(self) -> float:
        """Return the boundary ring against the grid's interior maximum."""
        return self.ring.value / self.interior_maximum if self.interior_maximum else 0.0

    @property
    def worst_plane(self) -> tuple[float, float]:
        """Return the plane with the largest cumulative error, and that error; NaN ranks highest."""
        if not self.planes_nm:
            return (float("nan"), 0.0)
        errors = [
            (_relative(abs(mesh - grid), self.reference_C), plane)
            for plane, grid, mesh in zip(
                self.planes_nm, self.grid_cumulative_C, self.mesh_cumulative_C, strict=True
            )
        ]
        error, plane = max(errors, key=lambda item: math.inf if math.isnan(item[0]) else item[0])
        return (plane, error)

    def summary(self) -> dict[str, object]:
        """Return the manifest's record of this check."""
        plane, plane_error = self.worst_plane
        return {
            "q_net_e": None if self.q_net_C is None else self.q_net_C / ELEMENTARY_CHARGE,
            "q_grid_e": self.q_grid_C / ELEMENTARY_CHARGE,
            "q_mesh_e": self.q_mesh_C / ELEMENTARY_CHARGE,
            "producer": (
                {"status": "not run", "reason": "the field document declares no q_net_e"}
                if self.producer_error is None
                else {"relative_error": self.producer_error, "tolerance": CONSERVATION_TOL}
            ),
            "consumer": {
                "relative_error": self.consumer_error,
                "tolerance": CONSERVATION_TOL,
            },
            "quadrature_agreement": {
                "relative_error": self.quadrature_error,
                "tolerance": QUADRATURE_TOL,
            },
            "axis_guard_deficit_e": self.guard_deficit_C / ELEMENTARY_CHARGE,
            "boundary_ring": {**self.ring.summary(), "ratio": self.ring_ratio},
            "per_plane": {
                "weight": SMOOTH_WEIGHT if self.deposited else "linear ramp",
                "smoothing_nm" if self.deposited else "ramp_nm": self.ramp_nm,
                "count": len(self.planes_nm),
                "worst_plane_z_nm": plane,
                "worst_relative_error": plane_error,
            },
            "interpolation": "deposited" if self.deposited else "bilinear",
        }


def default_planes(field: ChargeField, count: int = DEFAULT_PLANE_COUNT) -> tuple[float, ...]:
    """Return a ladder of z planes spanning the grid, ends excluded."""
    (_, _), (z_min, z_max) = field.grid.extent_nm
    step = (z_max - z_min) / (count + 1)
    return tuple(z_min + step * (index + 1) for index in range(count))


def conservation(
    field: ChargeField,
    mesh: Mesh,
    measures: Measures,
    *,
    planes_nm: Sequence[float] | None = None,
    ramp_nm: float = DEFAULT_RAMP_NM,
) -> ConservationReport:
    """Measure the conservation check on the deployed mesh, without gating it."""
    planes = tuple(planes_nm) if planes_nm is not None else default_planes(field)
    return ConservationReport(
        q_net_C=field.document.q_net_C,
        q_grid_C=field.planar_integral_C(),
        q_mesh_C=field.mesh_integral_C(mesh, measures),
        q_mesh_refined_C=field.mesh_integral_C(mesh, measures, refined=True),
        guard_deficit_C=field.guard_deficit_C(),
        ring=field.grid.boundary_ring_maximum(),
        interior_maximum=field.grid.interior_maximum(),
        planes_nm=planes,
        grid_cumulative_C=field.grid_cumulative_C(planes, ramp_nm=ramp_nm),
        mesh_cumulative_C=field.mesh_cumulative_C(mesh, measures, planes, ramp_nm=ramp_nm),
        ramp_nm=ramp_nm,
        charge_key=field.document.form_charge_key,
    )


def placed_conservation(
    field: ChargeField,
    density_C_m3: Expression,
    mesh: Mesh,
    measures: Measures,
    *,
    planes_nm: Sequence[float] | None = None,
) -> ConservationReport:
    """Measure the conservation check of a map deposited on the mesh, without gating it.

    Parameters
    ----------
    density_C_m3
        The deposited charge, as the solve assembles it.
    """
    planes = tuple(planes_nm) if planes_nm is not None else default_planes(field)
    return ConservationReport(
        q_net_C=field.document.q_net_C,
        q_grid_C=field.planar_integral_C(),
        q_mesh_C=_mesh_charge_C(density_C_m3, mesh, measures),
        q_mesh_refined_C=_mesh_charge_C(density_C_m3, mesh, measures, refined=True),
        guard_deficit_C=field.guard_deficit_C(),
        ring=field.grid.boundary_ring_maximum(),
        interior_maximum=field.grid.interior_maximum(),
        planes_nm=planes,
        grid_cumulative_C=_smooth_grid_C(field.areal_grid(), planes, PLANE_SMOOTHING_NM),
        mesh_cumulative_C=_smooth_mesh_C(density_C_m3, mesh, measures, planes, PLANE_SMOOTHING_NM),
        ramp_nm=PLANE_SMOOTHING_NM,
        charge_key=field.document.form_charge_key,
        deposited=True,
    )


def _mesh_charge_C(
    density_C_m3: Expression,
    mesh: Mesh,
    measures: Measures,
    *,
    refined: bool = False,
    what: str = "the deposited fixed charge",
) -> float:
    extra = measures.bonus_order() + QUADRATURE_REFINEMENT if refined else 0
    # nm^3 -> m^3 for the (r dr dz) of the measure, and the 2 pi of the volume element.
    return (
        2.0 * math.pi * 1e-27 * measures.integrate(density_C_m3, mesh, extra_order=extra, what=what)
    )


def _smooth_mesh_C(
    density_C_m3: Expression,
    mesh: Mesh,
    measures: Measures,
    planes_nm: Sequence[float],
    smoothing_nm: float,
) -> tuple[float, ...]:
    import ngsolve as ngs

    return tuple(
        _mesh_charge_C(
            density_C_m3 * 0.5 * (1.0 - ngs.erf((ngs.y - plane) / smoothing_nm)),
            mesh,
            measures,
            what=f"the deposited charge below z = {plane:g} nm",
        )
        for plane in planes_nm
    )


def _smooth_grid_C(
    grid: RadialGrid, planes_nm: Sequence[float], smoothing_nm: float
) -> tuple[float, ...]:
    import numpy as np
    from scipy.special import erfc

    return tuple(
        grid.integral(z_weight=0.5 * erfc((np.asarray(grid.z_nm) - plane) / smoothing_nm))
        for plane in planes_nm
    )


@dataclass(frozen=True)
class DepositConservation:
    """The conservation check for a deposited charge, against the source atoms.

    Parameters
    ----------
    q_net_C
        Declared net charge, in C.
    planes_nm, smoothing_nm
        The planes and the smoothing width of their weight, in nm.
    """

    q_net_C: float
    q_grid_C: float
    q_mesh_C: float
    q_mesh_refined_C: float
    guard_deficit_C: float
    ring: RingMaximum
    interior_maximum: float
    planes_nm: tuple[float, ...]
    smoothing_nm: float
    source_cumulative_C: tuple[float, ...]
    grid_cumulative_C: tuple[float, ...]
    mesh_cumulative_C: tuple[float, ...]

    @property
    def reference_C(self) -> float:
        """Return |Q_net|, the magnitude every relative error is taken against."""
        return abs(self.q_net_C)

    @property
    def producer_error(self) -> float:
        """Return (Q_grid - Q_net) / |Q_net|."""
        return _relative(self.q_grid_C - self.q_net_C, abs(self.q_net_C))

    @property
    def consumer_error(self) -> float:
        """Return (Q_mesh - Q_grid) / |Q_grid|."""
        return _relative(self.q_mesh_C - self.q_grid_C, abs(self.q_grid_C))

    @property
    def quadrature_error(self) -> float:
        """Return |Q_mesh(order) - Q_mesh(order + 3)| / |Q_net|."""
        return _relative(abs(self.q_mesh_C - self.q_mesh_refined_C), self.reference_C)

    @property
    def ring_ratio(self) -> float:
        """Return the lattice's boundary ring against its interior maximum."""
        return self.ring.value / self.interior_maximum if self.interior_maximum else 0.0

    def worst_plane(self, side: str) -> tuple[float, float]:
        """Return the plane where side is furthest from the atoms, and that error."""
        values = self.grid_cumulative_C if side == "grid" else self.mesh_cumulative_C
        if not self.planes_nm:
            return (float("nan"), 0.0)
        errors = [
            (_relative(abs(found - source), self.reference_C), plane)
            for plane, source, found in zip(
                self.planes_nm, self.source_cumulative_C, values, strict=True
            )
        ]
        error, plane = max(errors, key=lambda item: math.inf if math.isnan(item[0]) else item[0])
        return (plane, error)

    def summary(self) -> dict[str, object]:
        """Return the manifest's record of this check."""
        grid_plane, grid_error = self.worst_plane("grid")
        mesh_plane, mesh_error = self.worst_plane("mesh")
        return {
            "q_net_e": self.q_net_C / ELEMENTARY_CHARGE,
            "q_grid_e": self.q_grid_C / ELEMENTARY_CHARGE,
            "q_mesh_e": self.q_mesh_C / ELEMENTARY_CHARGE,
            "producer": {"relative_error": self.producer_error, "tolerance": CONSERVATION_TOL},
            "consumer": {"relative_error": self.consumer_error, "tolerance": CONSERVATION_TOL},
            "quadrature_agreement": {
                "relative_error": self.quadrature_error,
                "tolerance": QUADRATURE_TOL,
            },
            "axis_guard_deficit_e": self.guard_deficit_C / ELEMENTARY_CHARGE,
            "boundary_ring": {**self.ring.summary(), "ratio": self.ring_ratio},
            "per_plane": {
                "reference": "source atoms, in closed form",
                "weight": SMOOTH_WEIGHT,
                "smoothing_nm": self.smoothing_nm,
                "count": len(self.planes_nm),
                "planes_nm": list(self.planes_nm),
                "grid_worst_plane_z_nm": grid_plane,
                "grid_worst_relative_error": grid_error,
                "mesh_worst_plane_z_nm": mesh_plane,
                "mesh_worst_relative_error": mesh_error,
                "tolerance": CONSERVATION_TOL,
            },
            "interpolation": "deposited",
        }


def deposit_conservation(
    atoms: SourceAtoms,
    grid: RadialGrid,
    density_C_m3: Expression,
    mesh: Mesh,
    measures: Measures,
    *,
    planes_nm: Sequence[float] | None = None,
    smoothing_nm: float | None = None,
) -> DepositConservation:
    """Measure the conservation check for a deposited charge, without gating it."""
    smoothing = PLANE_SMOOTHING_NM if smoothing_nm is None else smoothing_nm
    planes = tuple(planes_nm) if planes_nm is not None else atoms.planes_nm()
    return DepositConservation(
        q_net_C=atoms.q_net_e() * ELEMENTARY_CHARGE,
        q_grid_C=grid.planar_integral(),
        q_mesh_C=_mesh_charge_C(density_C_m3, mesh, measures),
        q_mesh_refined_C=_mesh_charge_C(density_C_m3, mesh, measures, refined=True),
        guard_deficit_C=grid.integral(
            weights={"r": grid.truncated_weights("r", DEFAULT_AXIS_CUTOFF_NM)}
        ),
        ring=grid.boundary_ring_maximum(),
        interior_maximum=grid.interior_maximum(),
        planes_nm=planes,
        smoothing_nm=smoothing,
        source_cumulative_C=tuple(
            value * ELEMENTARY_CHARGE
            for value in atoms.cumulative_e(planes, smoothing_nm=smoothing)
        ),
        grid_cumulative_C=_smooth_grid_C(grid, planes, smoothing),
        mesh_cumulative_C=_smooth_mesh_C(density_C_m3, mesh, measures, planes, smoothing),
    )


def check_deposit_conservation(report: DepositConservation) -> DepositConservation:
    """Gate a deposit's conservation report, aborting on the first failure."""
    if not report.reference_C > NEUTRAL_Q_NET_E * ELEMENTARY_CHARGE:
        raise ChargeFieldError(
            gate="the protonation artefact carries no net charge",
            quantity=f"|Q_net| is {report.reference_C / ELEMENTARY_CHARGE:.3g} e, a "
            f"net-neutral structure to within {NEUTRAL_Q_NET_E:g} e. Every leg of this check is "
            "relative to it, so no tolerance means anything.",
            criterion="net charge",
            numbers={
                "q_net_e": report.reference_C / ELEMENTARY_CHARGE,
                "limit_e": NEUTRAL_Q_NET_E,
            },
            rule=("QR-03",),
        )
    if not report.ring_ratio <= RING_TOL:
        raise ChargeFieldError(
            gate="the export lattice is truncated",
            quantity=f"Its boundary ring reaches {report.ring_ratio:.3g} of its interior maximum, "
            f"against {RING_TOL:g}. The lattice must extend 6 w beyond every atom.",
            location=f"(r, z) = ({report.ring.r_nm:.4g}, {report.ring.z_nm:.4g}) nm",
            criterion="lattice extent",
            numbers={
                "ratio": report.ring_ratio,
                "tolerance": RING_TOL,
                "widths": 6.0,
                "r_nm": report.ring.r_nm,
                "z_nm": report.ring.z_nm,
            },
            rule=("PHY-16",),
        )
    if not report.quadrature_error <= QUADRATURE_TOL:
        raise ChargeFieldError(
            gate="the deposited field's integral depends on the quadrature order",
            quantity=f"It moves by {report.quadrature_error:.3g} of Q_net between the solve's "
            f"order and three orders above it, against {QUADRATURE_TOL:g}.",
            criterion="quadrature",
            numbers={
                "error": report.quadrature_error,
                "orders": 3.0,
                "tolerance": QUADRATURE_TOL,
            },
        )
    if not abs(report.producer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the export lattice does not carry Q_net (producer leg)",
            quantity=f"It integrates to {report.q_grid_C / ELEMENTARY_CHARGE:.9g} e against Q_net "
            f"{report.q_net_C / ELEMENTARY_CHARGE:.9g} e, a relative error of "
            f"{report.producer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "kernel's: its per-atom renormalisation and its patches.",
            criterion="producer leg",
            numbers={
                "q_grid_e": report.q_grid_C / ELEMENTARY_CHARGE,
                "q_net_e": report.q_net_C / ELEMENTARY_CHARGE,
                "error": report.producer_error,
                "tolerance": CONSERVATION_TOL,
            },
            rule=("QR-03",),
        )
    if not abs(report.consumer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the deposited charge is not conserved on the deployed mesh (consumer leg)",
            quantity=f"The mesh carries {report.q_mesh_C / ELEMENTARY_CHARGE:.9g} e against the "
            f"lattice's {report.q_grid_C / ELEMENTARY_CHARGE:.9g} e, a relative error of "
            f"{report.consumer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "projection's: its r weight and the mesh's coverage of the lattice.",
            criterion="consumer leg",
            numbers={
                "q_mesh_e": report.q_mesh_C / ELEMENTARY_CHARGE,
                "q_grid_e": report.q_grid_C / ELEMENTARY_CHARGE,
                "error": report.consumer_error,
                "tolerance": CONSERVATION_TOL,
            },
            rule=("QR-03",),
        )
    for side, what, named in (
        ("grid", "the export lattice", "lattice"),
        ("mesh", "the deployed field", "mesh"),
    ):
        plane, error = report.worst_plane(side)
        if not error <= CONSERVATION_TOL:
            raise ChargeFieldError(
                gate=(
                    f"the cumulative charge of {what} disagrees with the source atoms at a z plane"
                ),
                quantity=f"{what[:1].upper()}{what[1:]} carries {error:.3g} of |Q_net| more or "
                "less than the atoms below this plane, under 1/2 erfc((z - p)/"
                f"{report.smoothing_nm:g} nm), against {CONSERVATION_TOL:g}. A globally conserved "
                "charge can hide a compensating Jacobian error, and this check finds it.",
                location=f"z = {plane:.4g} nm",
                criterion=f"cumulative charge ({named})",
                numbers={
                    "error": error,
                    "smoothing_nm": report.smoothing_nm,
                    "tolerance": CONSERVATION_TOL,
                    "z_nm": plane,
                },
                rule=("PHY-19",),
            )
    return report


def check_conservation(report: ConservationReport) -> ConservationReport:
    """Gate a conservation report, aborting on the first failure; return the report."""
    if report.reference_C == 0.0:
        raise ChargeFieldError(
            gate="the supplied field carries no reference charge",
            quantity="Every leg of this check is a relative error, and its reference "
            f"({'the declared q_net_e' if report.q_net_C is not None else 'the grid integral'}) "
            "is zero, so no tolerance means anything. A field with no net charge cannot be "
            "gated against the relative budget. Omit q_net_e if the producer declared "
            "it wrongly, or supply a field that carries charge.",
            rule=("QR-03",),
        )
    if not report.ring_ratio <= RING_TOL:
        raise ChargeFieldError(
            gate="the supplied grid is truncated",
            quantity=f"Its boundary ring reaches {report.ring.value:.6g} against an interior "
            f"maximum of {report.interior_maximum:.6g}, a ratio of {report.ring_ratio:.3g} "
            f"against the {RING_TOL:g} this gate allows. "
            + (
                "Only the grid's own nodes are handed to the mesh"
                if report.deposited
                else "The interpolant is zero outside the grid box"
            )
            + ", so the charge beyond the grid is discarded in silence. Extend the grid at least "
            "4 sigma beyond the structure.",
            location=f"(r, z) = ({report.ring.r_nm:.4g}, {report.ring.z_nm:.4g}) nm",
            rule=("PHY-16",),
        )
    if not report.quadrature_error <= QUADRATURE_TOL:
        raise ChargeFieldError(
            gate="the deployed mesh under-resolves the supplied field",
            quantity=f"The charge integral moves by {report.quadrature_error:.3g} of the "
            "reference charge between the assembly order and three orders above it, against "
            f"the {QUADRATURE_TOL:g} this gate allows. The conservation check below it then "
            "measures the quadrature on this mesh, and its number cannot be defended."
            + (
                ""
                if report.deposited
                else " Set inputs.charge.deposit: true, which hands each grid point's charge to "
                "the mesh cell that holds it, or refine the mesh."
            ),
        )
    producer = report.producer_error
    declared_C = report.q_net_C
    if producer is not None and declared_C is not None and not abs(producer) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            rule=("QR-03",),
            gate="the supplied field does not carry the charge it declares (producer leg)",
            quantity=f"Its grid integrates to {report.q_grid_C / ELEMENTARY_CHARGE:.6g} e against "
            f"a declared q_net_e of {declared_C / ELEMENTARY_CHARGE:.6g}"
            f", a relative error of {producer:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "producer's: smearing, projection and the annular volumes."
            + (
                ""
                if report.charge_key is None
                else f" The form states its charge as {report.charge_key}. q_net_e is the "
                "field's integral over r >= 0, planar for an areal density and 2 pi r-weighted "
                "for a volume density. An areal ring on the axis carries half its charge. Set "
                "q_net_e to that integral, or omit it."
            ),
        )
    if not abs(report.consumer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            rule=("QR-03",),
            gate="the assembled charge is not conserved on the deployed mesh (consumer leg)",
            quantity=f"The mesh carries {report.q_mesh_C / ELEMENTARY_CHARGE:.6g} e against the "
            f"grid's {report.q_grid_C / ELEMENTARY_CHARGE:.6g} e, a relative error of "
            f"{report.consumer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "consumer's: "
            + (
                "the projection of each grid point's charge onto its mesh cell, and the mesh's "
                "coverage of the grid."
                if report.deposited
                else "interpolation, quadrature, the mesh's coverage of the grid and the axis "
                f"guard, which deletes {report.guard_deficit_C / ELEMENTARY_CHARGE:.3g} e."
            ),
        )
    plane, plane_error = report.worst_plane
    if not plane_error <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the cumulative charge disagrees with the source grid at a z plane",
            quantity=f"The mesh carries {plane_error:.3g} of the reference charge more or less "
            f"than the grid below this plane, against {CONSERVATION_TOL:g}. A globally satisfied "
            "check can hide compensating local errors, and this one finds them.",
            location=f"z = {plane:.4g} nm",
            rule=("PHY-19",),
        )
    return report
