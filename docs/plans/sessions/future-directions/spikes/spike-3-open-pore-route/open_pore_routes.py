"""The routes of Spike 3: the unit solve, the mobility, and the open pore's force and current."""

from __future__ import annotations

import logging
import math
import pickle
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import netgen.occ as occ
import ngsolve as ngs
import numpy as np
from blocked_pore import (
    ANALYTE_PERMITTIVITY,
    BASE_MESH,
    CONCENTRATION_M,
    CORRECTIONS,
    HALF_LENGTH_NM,
    MEMBRANE_THICKNESS_NM,
    PORE_RADIUS_NM,
    Condition,
    MeshSizes,
    Solved,
    quantities,
    smeared_charge_C_m3,
    solve,
    sphere_mesh,
)

from nanopnp.core.constants import ELEMENTARY_CHARGE, FARADAY, VACUUM_PERMITTIVITY
from nanopnp.core.scaling import NM_PER_M, Scales, debye_length_nm
from nanopnp.core.typing import Expression
from nanopnp.geometry.analyte import (
    ANALYTE_BOUNDARY,
    ANALYTE_DOMAIN,
    AnalyteInBoxGeometry,
    SphereBody,
)
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.primitives import CoupledBoundaries
from nanopnp.mesh.sizing import GRADING
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.coefficients import NondimensionalCoefficients, mesh_unit_scales
from nanopnp.physics.interface import ModelSolution
from nanopnp.solve.continuation import default_ladder, run_ladder

logger = logging.getLogger(__name__)

FLUID = "electrolyte"
TWO_PI = 2.0 * math.pi

# The bias whose viscosity every unit solve takes (the brief, *The routes compared*).
VISCOSITY_BIAS_V = 0.05

# The insulating sphere in a uniform field: C2's factor on C1's resistance.
C2_FACTOR = 1.5

_GAUSS_POINTS = 48


def electrolyte() -> Electrolyte:
    """Return the corrections file's electrolyte with every correction on."""
    return Electrolyte.from_parameter_file(CORRECTIONS)


# -- the open pore's fields -----------------------------------------------------------------------


@dataclass
class OpenPore:
    """The open pore's fields at one bias, dimensionless on nanometres, with its current."""

    bias_V: float
    current_A: float
    eof_m3_s: float
    potential: ngs.GridFunction
    velocity: ngs.GridFunction
    concentrations: dict[str, ngs.GridFunction]
    distance_nm: ngs.GridFunction

    @property
    def mesh(self) -> ngs.Mesh:
        return self.potential.space.mesh

    @cached_property
    def scales(self) -> Scales:
        return mesh_unit_scales(electrolyte(), CONCENTRATION_M)

    def lumen_drop_V(self) -> float:
        """Return the potential's drop between the lumen's end sections, each averaged by area."""
        return section_mean_V(self, -HALF_LENGTH_NM) - section_mean_V(self, HALF_LENGTH_NM)

    def conductivity_S_m(self) -> float:
        """Return ``kappa = I L / (pi R^2 dV)``, the lumen's effective conductivity."""
        length_m, radius_m = MEMBRANE_THICKNESS_NM / NM_PER_M, PORE_RADIUS_NM / NM_PER_M
        return self.current_A * length_m / (math.pi * radius_m**2 * self.lumen_drop_V())


def _copy(source: ngs.GridFunction, space: ngs.FESpace) -> ngs.GridFunction:
    copied = ngs.GridFunction(space)
    copied.vec.data = source.vec
    return copied


def open_pore_of(solved: Solved, bias_V: float) -> OpenPore:
    """Return the fields of a converged open-pore solve, free of its solver."""
    solution = solved.solution
    found = quantities(solved, bias_V)
    assert found.eof_m3_s is not None

    species = solution.model.species
    return OpenPore(
        bias_V=bias_V,
        current_A=found.current_A,
        eof_m3_s=found.eof_m3_s,
        potential=standalone(solution.potential, solved.mesh, None),
        velocity=standalone(solution.velocity, solved.mesh, FLUID, vector=True),
        concentrations={
            name: standalone(solution.concentration(name), solved.mesh, FLUID) for name in species
        },
        distance_nm=solved.distance_nm,
    )


def standalone(
    source: Expression,
    mesh: ngs.Mesh,
    domains: str | None,
    *,
    vector: bool = False,
    order: int = 2,
) -> ngs.GridFunction:
    """Return ``source`` on a space of its own, from its own mesh or by position from another."""
    kind = ngs.VectorH1 if vector else ngs.H1
    options = {} if domains is None else {"definedon": mesh.Materials(domains)}
    carried = ngs.GridFunction(kind(mesh, order=order, **options))
    carried.Set(source)
    return carried


def solve_open_pore(bias_V: float, sizes: MeshSizes = BASE_MESH) -> OpenPore:
    """Solve the open pore at one bias and return its fields."""
    return open_pore_of(solve(sphere_mesh(sizes), Condition(bias_V, 0.0)), bias_V)


def store(path: Path, pores: Mapping[float, OpenPore]) -> None:
    """Pickle the open pores, so that every process reads one set of solves."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as stream:
        pickle.dump(dict(pores), stream)


def load(path: Path) -> dict[float, OpenPore]:
    """Read back what :func:`store` wrote."""
    with path.open("rb") as stream:
        found: dict[float, OpenPore] = pickle.load(stream)
    return found


def _sample(field: Expression, mesh: ngs.Mesh, r: np.ndarray, z: np.ndarray) -> np.ndarray:
    return np.asarray(field(mesh(r.ravel(), z.ravel()))).reshape(r.size, -1)


def section_mean_V(pore: OpenPore, z_nm: float) -> float:
    """Return the potential averaged over the lumen's cross-section at ``z_nm``, in volts."""
    nodes, weights = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    r = 0.5 * PORE_RADIUS_NM * (nodes + 1.0)
    values = _sample(pore.potential, pore.mesh, r, np.full_like(r, z_nm))[:, 0]
    mean = float(np.sum(weights * values * r) / np.sum(weights * r))
    return mean * pore.scales.potential_V


def sphere_averages(pore: OpenPore, body: SphereBody) -> tuple[float, float]:
    """Return ``u_z`` in m/s and ``E_z`` in V/m averaged over the volume of ``body``."""
    nodes, weights = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    radial = 0.5 * body.radius_nm * (nodes + 1.0)
    s, cosine = np.meshgrid(radial, nodes, indexing="ij")
    weight = (np.outer(weights, weights) * s**2).ravel()
    r = s * np.sqrt(1.0 - cosine**2)
    z = body.z_nm + s * cosine
    velocity = _sample(pore.velocity, pore.mesh, r, z)[:, 1]
    slope = _sample(ngs.grad(pore.potential), pore.mesh, r, z)[:, 1]
    total = weight.sum()
    scales = pore.scales
    return (
        float(weight @ velocity / total) * scales.velocity_m_s,
        -float(weight @ slope / total) * scales.potential_V / scales.length_m,
    )


@dataclass(frozen=True)
class Carried:
    """The open pore's fields on another mesh, over its fluid and the volume of the sphere.

    Each is set by position on third-order elements, so the sphere's own elements hold it too.
    """

    potential: ngs.GridFunction
    velocity: ngs.GridFunction
    concentrations: dict[str, ngs.GridFunction]
    distance_nm: ngs.GridFunction

    def charge_density(self, scales: Scales) -> Expression:
        """Return the mobile charge density in C/m^3."""
        valences = {ion.name: float(ion.valence) for ion in electrolyte().species}
        total = ngs.CF(0.0)
        for name, value in self.concentrations.items():
            total = total + valences[name] * value
        return FARADAY * scales.concentration_mol_m3 * total

    def field_V_m(self, scales: Scales) -> Expression:
        """Return the electric field in V/m."""
        return -(scales.potential_V / scales.length_m) * ngs.grad(self.potential)

    def viscosity(self, scales: Scales) -> Expression:
        """Return the corrected viscosity over its value in pure water, far from the wall."""
        return NondimensionalCoefficients(
            electrolyte=electrolyte(),
            scales=scales,
            concentrations=self.concentrations,
            wall_distance_nm=self.distance_nm,
        ).viscosity()


def carry(pore: OpenPore, mesh: ngs.Mesh) -> Carried:
    """Return the open pore's fields on ``mesh``."""
    domains = f"{FLUID}|{ANALYTE_DOMAIN}"
    return Carried(
        potential=standalone(pore.potential, mesh, domains, order=3),
        velocity=standalone(pore.velocity, mesh, domains, vector=True, order=3),
        concentrations={
            name: standalone(value, mesh, domains, order=3)
            for name, value in pore.concentrations.items()
        },
        distance_nm=standalone(pore.distance_nm, mesh, domains, order=3),
    )


def transfer_errors(pore: OpenPore, carried: Carried) -> tuple[float, float]:
    """Return the relative errors of the carried flow rate and of the carried lumen drop.

    The flow rate is the mean of ``Q(z)`` over the lumen, by volume; the drop is that between the
    end sections.
    """
    mesh = carried.potential.space.mesh
    domains = mesh.Materials(f"{FLUID}|{ANALYTE_DOMAIN}")
    half = 0.8 * HALF_LENGTH_NM
    # A cosine window of unit area: smooth across the elements, and its integral of u_z is Q.
    window = ngs.IfPos(half - ngs.sqrt(ngs.y**2), (1.0 + ngs.cos(math.pi * ngs.y / half)), 0.0) / (
        2.0 * half
    )
    inside = ngs.IfPos(PORE_RADIUS_NM - ngs.x, 1.0, 0.0)
    flow = TWO_PI * AXISYMMETRIC.integrate(
        carried.velocity[1] * window * inside, mesh, extra_order=6, definedon=domains
    )
    flow_m3_s = flow * pore.scales.volumetric_flow_m3_s
    moved = OpenPore(
        bias_V=pore.bias_V,
        current_A=pore.current_A,
        eof_m3_s=flow_m3_s,
        potential=carried.potential,
        velocity=carried.velocity,
        concentrations=carried.concentrations,
        distance_nm=carried.distance_nm,
    )
    return flow_m3_s / pore.eof_m3_s - 1.0, moved.lumen_drop_V() / pore.lumen_drop_V() - 1.0


# -- the unit solve ------------------------------------------------------------------------------


@dataclass(frozen=True)
class UnitSolve:
    """Stokes flow about the sphere moving along the axis at unit velocity."""

    velocity: ngs.GridFunction
    # The drag per unit velocity, in N s/m.
    drag_N_s_m: float

    @property
    def mesh(self) -> ngs.Mesh:
        return self.velocity.space.mesh

    def work_N(self, force_density_N_m3: Expression) -> float:
        """Return ``int f . u^ dV`` over the fluid: the force ``f`` puts on the held sphere."""
        work = AXISYMMETRIC.integrate(
            ngs.InnerProduct(force_density_N_m3, self.velocity),
            self.mesh,
            extra_order=3,
            definedon=self.mesh.Materials(FLUID),
        )
        return TWO_PI * work / NM_PER_M**3


def unit_solve(
    mesh: ngs.Mesh,
    viscosity: Expression | float,
    *,
    held: str = "wall|membrane",
    order: int = 3,
    enclosed: bool = False,
) -> UnitSolve:
    """Solve Stokes with ``e_z`` on the sphere, at rest on ``held``, free of traction elsewhere.

    Parameters
    ----------
    viscosity
        The viscosity over that of pure water.
    enclosed
        Whether every boundary holds the fluid, so that the pressure needs its constant fixed.
    """
    fluid = mesh.Materials(FLUID)
    space = ngs.VectorH1(
        mesh,
        order=order,
        definedon=fluid,
        dirichlet=f"{ANALYTE_BOUNDARY}|{held}",
        dirichletx="axis",
    ) * ngs.H1(mesh, order=order - 1, definedon=fluid)
    (u, p), (v, q) = space.TnT()
    r = ngs.x

    def strain_work(a: Expression, b: Expression) -> Expression:
        strain_a, strain_b = ngs.Sym(ngs.grad(a)), ngs.Sym(ngs.grad(b))
        # The hoop strain u_r / r, under the measure's r.
        return ngs.InnerProduct(strain_a, strain_b) * r + a[0] * b[0] / r

    def divergence(a: Expression) -> Expression:
        return (ngs.grad(a)[0, 0] + ngs.grad(a)[1, 1]) * r + a[0]

    dx = ngs.dx(definedon=fluid, bonus_intorder=4)
    form = ngs.BilinearForm(space, symmetric=True)
    form += (2.0 * viscosity * strain_work(u, v) - p * divergence(v) - q * divergence(u)) * dx
    if enclosed:
        # Fixes the pressure's constant; at 1e-10 of the viscosity it moves no digit reported.
        form += -1e-10 * p * q * r * dx
    form.Assemble()

    state = ngs.GridFunction(space)
    velocity = state.components[0]
    velocity.Set(ngs.CF((0.0, 1.0)), definedon=mesh.Boundaries(ANALYTE_BOUNDARY))
    residual = state.vec.CreateVector()
    residual.data = -form.mat * state.vec
    state.vec.data += form.mat.Inverse(space.FreeDofs(), inverse="umfpack") * residual

    finer = ngs.dx(definedon=fluid, bonus_intorder=6)
    # With no traction on the free boundaries, the drag's work is the whole dissipation.
    dissipation = float(
        ngs.Integrate(
            2.0 * viscosity * strain_work(velocity, velocity) * finer,
            mesh,
        )
    )
    drag = TWO_PI * electrolyte().viscosity_0 * dissipation / NM_PER_M
    held_velocity = _copy(velocity, velocity.space)
    return UnitSolve(velocity=held_velocity, drag_N_s_m=drag)


def stokes_drag_N_s_m(radius_nm: float) -> float:
    """Return ``6 pi eta_0 a``."""
    return 6.0 * math.pi * electrolyte().viscosity_0 * radius_nm / NM_PER_M


def tube_mesh(
    ratio: float, *, length_nm: float = 40.0, maxh_nm: float = 0.6, body_h_nm: float = 0.04
) -> ngs.Mesh:
    """Return the drag check's tube: closed at both ends, the sphere at its middle."""
    tube = occ.MoveTo(0.0, -0.5 * length_nm).Rectangle(PORE_RADIUS_NM, length_nm).Face()
    body = SphereBody(ratio * PORE_RADIUS_NM).face(maxh_nm=body_h_nm)
    fluid = tube - body
    fluid.name = FLUID
    for edge in fluid.edges:
        if edge.name is None:
            edge.name = "axis" if abs(edge.center[0]) < 1e-9 else "wall"
    return ngs.Mesh(occ.OCCGeometry(fluid, dim=2).GenerateMesh(maxh=maxh_nm, grading=GRADING))


# -- the mobility --------------------------------------------------------------------------------


def henry_function(kappa_a: float) -> float:
    """Return Ohshima's form of Henry's function, as ``VER-21`` takes it."""
    return 1.0 + 1.0 / (2.0 * (1.0 + 2.5 / (kappa_a * (1.0 + 2.0 * math.exp(-kappa_a)))) ** 3)


def bulk_permittivity() -> float:
    """Return the corrections file's relative permittivity at the salt, with no wall factor."""
    return float(electrolyte().relative_permittivity(CONCENTRATION_M, math.inf))


def bulk_viscosity_Pa_s() -> float:
    """Return the corrections file's viscosity at the salt, with no wall factor."""
    return float(electrolyte().viscosity(CONCENTRATION_M, math.inf))


def bulk_debye_length_nm() -> float:
    """Return the Debye length at the salt, on that permittivity."""
    return debye_length_nm(CONCENTRATION_M, relative_permittivity=bulk_permittivity())


@dataclass(frozen=True)
class LoneSphere:
    """The sphere alone in the electrolyte, at equilibrium."""

    radius_nm: float
    charge_e: float
    zeta_V: float
    ball_radius_nm: float
    # The double layer's charge density over distance from the centre, in nm and C/m^3.
    shell_nm: np.ndarray
    cloud_C_m3: np.ndarray

    @property
    def kappa_a(self) -> float:
        return self.radius_nm / bulk_debye_length_nm()

    @property
    def mobility_m2_V_s(self) -> float:
        """Return Henry's mobility, ``(2 eps zeta / 3 eta) f(kappa a)``."""
        permittivity = bulk_permittivity() * VACUUM_PERMITTIVITY
        return (
            2.0
            * permittivity
            * self.zeta_V
            / (3.0 * bulk_viscosity_Pa_s())
            * henry_function(self.kappa_a)
        )

    @property
    def cloud_charge_e(self) -> float:
        """Return the double layer's whole charge, in elementary charges."""
        shell = 4.0 * math.pi * self.shell_nm**2 * self.cloud_C_m3
        return float(np.trapezoid(shell, self.shell_nm)) / NM_PER_M**3 / ELEMENTARY_CHARGE

    def cloud(self, z_nm: float) -> Expression:
        """Return the double layer's charge density about a sphere at ``z_nm``, in C/m^3."""
        distance = ngs.sqrt(ngs.x**2 + (ngs.y - z_nm) ** 2)
        inner, outer = float(self.shell_nm[0]), float(self.shell_nm[-1])
        knots = [inner, *self.shell_nm.tolist(), outer]
        spline = ngs.BSpline(2, knots, self.cloud_C_m3.tolist())
        # The mesh's sphere lies inside the true one, by the sagitta of its chords.
        within = ngs.IfPos(distance - inner, distance, inner * (1.0 + 1e-9))
        return ngs.IfPos(outer * (1.0 - 1e-9) - distance, spline(within), 0.0)


def lone_sphere(radius_nm: float, charge_e: float, *, refine: float = 1.0) -> LoneSphere:
    """Solve the sphere alone, at equilibrium under ``epnp-ns``, in the brief's ball."""
    screening = bulk_debye_length_nm()
    outer = max(10.0 * radius_nm, radius_nm + 15.0 * screening)
    geometry = AnalyteInBoxGeometry(SphereBody(radius_nm), outer_radius_nm=outer)
    shape = geometry.shape(wall_h_nm=0.04 * refine)
    for edge in shape.edges:
        if edge.name == "outer":
            # The ladder's own electrode; there is one, and no bias on it.
            edge.name = "cis"
    mesh = ngs.Mesh(occ.OCCGeometry(shape, dim=2).GenerateMesh(maxh=0.6 * refine, grading=GRADING))
    ladder = run_ladder(
        default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=0.0,
            corrections=CORRECTIONS,
            fixed_charge_C_m3=smeared_charge_C_m3(mesh, charge_e),
            fixed_charge_domain=ANALYTE_DOMAIN,
            solid_permittivities={ANALYTE_DOMAIN: ANALYTE_PERMITTIVITY},
            boundaries=CoupledBoundaries(
                potential="cis", concentration="cis", velocity=ANALYTE_BOUNDARY
            ),
        )
    )
    solution = ladder.solution
    region = mesh.Boundaries(ANALYTE_BOUNDARY)
    lifted = ngs.BoundaryFromVolumeCF(solution.potential)
    area = float(ngs.Integrate(ngs.x, mesh, definedon=region))
    mean = float(ngs.Integrate(lifted * ngs.x, mesh, definedon=region)) / area
    shells = np.concatenate(
        [
            np.linspace(radius_nm, radius_nm + 3.0, 301),
            np.linspace(radius_nm + 3.0, 0.999 * outer, 101)[1:],
        ]
    )
    return LoneSphere(
        radius_nm=radius_nm,
        charge_e=charge_e,
        zeta_V=mean * solution.model.scales.potential_V,
        ball_radius_nm=outer,
        shell_nm=shells,
        cloud_C_m3=_cloud_profile(solution, mesh, shells),
    )


def _cloud_profile(solution: ModelSolution, mesh: ngs.Mesh, shells: np.ndarray) -> np.ndarray:
    nodes, weights = np.polynomial.legendre.leggauss(16)
    # A hair outside the first shell: the sphere's chords lie inside it, and no point is a solid's.
    s, cosine = np.meshgrid(shells * (1.0 + 1e-9), nodes, indexing="ij")
    r, z = s * np.sqrt(1.0 - cosine**2), s * cosine
    model = solution.model
    total = np.zeros_like(s)
    for name in model.species:
        valence = float(model.electrolyte.ion(name).valence)
        values = _sample(solution.concentration(name), mesh, r, z)[:, 0].reshape(s.shape)
        total += valence * values
    mean: np.ndarray = total @ weights / weights.sum()
    return FARADAY * model.scales.concentration_mol_m3 * mean


# -- the routes ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class ForceRoutes:
    """The parts of the force by each route at one position, bias and charge, in newtons."""

    drag_N_s_m: float
    mean_velocity_m_s: float
    mean_field_V_m: float
    flow_O1_N: float
    flow_O2_N: float
    charge_N: float
    charge_diagnostic_N: float

    @property
    def O1_N(self) -> float:
        """The drift route: the drag on the sphere at the open pore's mean drift velocity."""
        return self.flow_O1_N + self.charge_N

    @property
    def O2_N(self) -> float:
        """The reciprocal route: the open pore's body force weighted by the unit solve."""
        return self.flow_O2_N + self.charge_N


def force_routes(
    pore: OpenPore, carried: Carried, unit: UnitSolve, body: SphereBody, lone: LoneSphere | None
) -> ForceRoutes:
    """Return both force routes and the diagnostic; ``lone`` is None for an uncharged sphere."""
    velocity, field = sphere_averages(pore, body)
    scales = pore.scales
    electric = carried.field_V_m(scales)
    drag = unit.drag_N_s_m
    charge = diagnostic = 0.0
    if lone is not None:
        charge = drag * lone.mobility_m2_V_s * field
        diagnostic = lone.charge_e * ELEMENTARY_CHARGE * field + unit.work_N(
            lone.cloud(body.z_nm) * electric
        )
    return ForceRoutes(
        drag_N_s_m=drag,
        mean_velocity_m_s=velocity,
        mean_field_V_m=field,
        flow_O1_N=drag * velocity,
        flow_O2_N=unit.work_N(carried.charge_density(scales) * electric),
        charge_N=charge,
        charge_diagnostic_N=diagnostic,
    )


def added_resistance_ohm(body: SphereBody, conductivity_S_m: float) -> float:
    """Return C1's resistance: the volume of the sphere inside the lumen taken from its section."""
    low = max(body.z_nm - body.radius_nm, -HALF_LENGTH_NM)
    high = min(body.z_nm + body.radius_nm, HALF_LENGTH_NM)
    if not high > low:
        return 0.0
    nodes, weights = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    z = low + 0.5 * (high - low) * (nodes + 1.0)
    taken = np.maximum(body.radius_nm**2 - (z - body.z_nm) ** 2, 0.0)
    whole = PORE_RADIUS_NM**2
    integrand = 1.0 / (math.pi * (whole - taken)) - 1.0 / (math.pi * whole)
    per_nm = 0.5 * (high - low) * float(weights @ integrand)
    return per_nm * NM_PER_M / conductivity_S_m


def blockade(pore: OpenPore, body: SphereBody, factor: float) -> float:
    """Return one less the current over the open pore's, ``factor`` on C1's resistance."""
    added = factor * added_resistance_ohm(body, pore.conductivity_S_m())
    return added / (pore.bias_V / pore.current_A + added)


CURRENT_ROUTES: Mapping[str, Callable[[OpenPore, SphereBody], float]] = {
    "C1": lambda pore, body: blockade(pore, body, 1.0),
    "C2": lambda pore, body: blockade(pore, body, C2_FACTOR),
}
