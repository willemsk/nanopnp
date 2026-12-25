"""Spike 5b's runs and measures: the models, modes and cases, one path of solves, one record.

The spread, the rest norm and the concentration at the wall are measured as Spike 5a measured them
(its ``scripts/lab.py`` at ``aa1c4f6``).
"""

from __future__ import annotations

import functools
import json
import logging
import math
import os
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp import Case, Store
from nanopnp.core.errors import NanopnpError
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.artefact import FIELD_NORMS
from nanopnp.io.vocabulary import VELOCITY
from nanopnp.numerics.gates import FieldSampler
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.distance import wall_distance
from nanopnp.physics.nernst_planck import packing_fraction
from nanopnp.physics.registry import transport_model
from nanopnp.physics.stabilisation import cell_peclet, crosswind_viscosity, transport_state
from nanopnp.pipeline.run import run_document
from nanopnp.post.indicator import axial_indicator, lumen_band
from nanopnp.post.qoi import (
    RouteAgreement,
    current_densities,
    indicator_currents,
    indicator_eof,
    reaction_flux_currents,
    total_current,
)
from nanopnp.solve import state
from nanopnp.solve.state import restore

if TYPE_CHECKING:
    import numpy as np

    from nanopnp.core.typing import Expression, GridFunction, Mesh
    from nanopnp.io.artefact import Artefact
    from nanopnp.numerics.measures import Measures
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.physics.kernel import Context
    from nanopnp.pipeline.run import RunResult

SPIKE = Path(__file__).resolve().parents[1]
CASES = SPIKE / "cases"
RESULTS = SPIKE / "results"

CATION, ANION = "Na+", "Cl-"
IONS = (CATION, ANION)

K1_HALF_LENGTH_NM = 3.0
"""Half K1's membrane, as ``cases/k1.case.yaml`` declares it."""

RADIUS_NM = 2.0
"""The radius of every pore of the spike."""

P_HALF_LENGTH_NM = 6.5
"""Half P's membrane, as ``cases/p.case.yaml`` declares it."""

P_RESERVOIR_NM = 25.0
"""P's reservoir radius, as ``cases/p.case.yaml`` declares it."""

CORE_HALF_NM = K1_HALF_LENGTH_NM - 0.5
"""The lumen's core: the lumen with ``|z|`` at most this (Spike 5a's brief, *The cases*)."""

NEAR_WALL_NM = 0.5
"""The layer beside the wall whose share of the current is reported."""

CHARGE_STEP_C_M2 = 0.02
"""The largest step of the wall charge on P's path."""

BIAS = "boundary_conditions.bias_V"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"


@dataclass(frozen=True)
class Choice:
    """How a case selects one of the brief's models."""

    model: str
    dielectric: bool = False


MODELS: Mapping[str, Choice] = {
    "A": Choice("epnp-ns"),
    "C+": Choice("spike5b-cplus", dielectric=True),
    "S": Choice("spike5b-s", dielectric=True),
    # The checks' two, which no mark reads: S without friction, and Spike 5a's own C.
    "S0": Choice("spike5b-s0", dielectric=True),
    "C": Choice("spike5a-c", dielectric=True),
}

MODES: Mapping[str, str] = {"none": "none", "sl": "supg", "slcw": "slcw"}
"""``numerics.stabilisation`` by the brief's name of the mode."""

MESHES: Mapping[str, tuple[float, float | str]] = {
    # Spike 5a's K1 meshes: (maxh_nm, wall_h_nm).
    "working": (4.0, "auto"),
    "level3": (1.0, 0.05),
    "level4": (0.5, 0.025),
}


@dataclass(frozen=True)
class Setup:
    """One model and mode on one case, salt and mesh.

    ``case`` is ``k1``, ``u``, ``k3`` or ``p``; ``p-own`` is P on the program's own wall distance.
    ``mesh`` is a name of :data:`MESHES`; P names its wall size instead, as ``wall-0.8``, and its
    path's last wall charge.
    """

    case: str
    concentration_M: float
    mesh: str
    model: str
    mode: str = "none"
    wall_charge_C_m2: float | None = None

    @property
    def name(self) -> str:
        """The setup's name, which its record and its log carry."""
        model = self.model.replace("+", "plus")
        mesh = self.mesh
        if self.wall_charge_C_m2 is not None:
            mesh = f"{mesh}-charge{abs(self.wall_charge_C_m2):g}"
        return f"{self.case}-{self.concentration_M:g}M-{mesh}-{model}-{self.mode}"


def exact_wall_distance(
    mesh: Mesh, sources: str, *, order: int, max_distance_nm: float
) -> GridFunction:
    """Return P's distance to the pore wall, interpolated at the nodes of the program's own space.

    It stands in for the program's computed field on P alone (the parent session's ruling of
    22 December 2026). The wall is ``r = R`` over the membrane's thickness; its faces are no source.
    """
    import ngsolve as ngs

    height = ngs.IfPos(ngs.y, ngs.y, -ngs.y) - P_HALF_LENGTH_NM
    beyond = ngs.IfPos(height, height, 0.0)
    squared = (ngs.x - RADIUS_NM) ** 2 + beyond**2
    exact = ngs.IfPos(squared - max_distance_nm**2, max_distance_nm, ngs.sqrt(squared))
    space = ngs.H1(mesh, order=order, dirichlet=sources)
    distance = ngs.GridFunction(space, name="wall_distance")
    # The dual functionals interpolate at the nodes; the plain projection misses by up to 0.03 nm.
    distance.Set(exact, dual=True)
    on_wall = space.GetDofs(mesh.Boundaries(sources))
    distance.vec.data = ngs.Projector(on_wall, False) * distance.vec
    return distance


def choose_wall_distance(setup: Setup) -> None:
    """Have the solve stage of this process take the exact distance on P, and its own elsewhere.

    The stage's key does not hold the choice, so the two never share a store (:func:`store_of`).
    """
    chosen = exact_wall_distance if setup.case == "p" else wall_distance
    state.wall_distance = chosen  # type: ignore[assignment, attr-defined]


def store_of(setup: Setup, work: Path) -> Store:
    """Return the store of a setup's solves: P's own, another for P on the program's field."""
    return Store(work / {"p": "store-p", "p-own": "store-p-own"}.get(setup.case, "store"))


@dataclass
class Point:
    """One point of a path: where it is, whether it was reached, and what was recorded there."""

    setup: Setup
    bias_V: float
    wall_charge_C_m2: float | None
    status: str
    record: dict[str, Any] = field(default_factory=dict)
    result: RunResult | None = None

    def row(self) -> dict[str, Any]:
        """Return the point as one flat mapping."""
        return {
            "setup": self.setup.name,
            "case": self.setup.case,
            "concentration_M": self.setup.concentration_M,
            "mesh": self.setup.mesh,
            "model": self.setup.model,
            "mode": self.setup.mode,
            "bias_V": self.bias_V,
            "wall_charge_C_m2": self.wall_charge_C_m2,
            "status": self.status,
            **self.record,
        }


@dataclass
class StepClock:
    """Times each Newton step of the rung last announced: the solve stage's own hook."""

    marks: list[float] = field(default_factory=list)
    trials: list[int] = field(default_factory=list)

    def rung(
        self, name: str, stage: int, index: int, total: int, reporting: bool, tolerance: float
    ) -> None:
        """Start the clock of a rung."""
        del name, stage, index, total, reporting, tolerance
        self.marks, self.trials = [time.perf_counter()], []

    def step(
        self,
        iteration: int,
        residual: float,
        update: float,
        damping: float,
        trials: int,
        forced: bool,
    ) -> None:
        """Mark the end of one accepted step."""
        del iteration, residual, update, damping, forced
        self.marks.append(time.perf_counter())
        self.trials.append(trials)

    def rung_solved(self, name: str, seconds: float, iterations: int) -> None:
        """Take no notice of the rung's end."""
        del name, seconds, iterations

    @property
    def seconds(self) -> list[float]:
        """Each step's wall time; the first carries the form's building too."""
        return [later - earlier for earlier, later in zip(self.marks, self.marks[1:], strict=False)]


class FailedStart(logging.Handler):
    """Keeps what stopped a solve from a neighbour's state, which the stage logs and goes on from.

    The stage then solves the point cold, and raises that solve's own error where it fails too.
    """

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.error: BaseException | None = None

    def emit(self, record: logging.LogRecord) -> None:
        """Keep the error of a warm start that failed."""
        if str(record.msg).startswith("The solve from the warm start") and record.args:
            found = record.args[1] if isinstance(record.args, tuple) else None
            self.error = found if isinstance(found, BaseException) else None


def on_p(setup: Setup) -> bool:
    """Return whether a setup is on P's pore, whose walk ends at the solve stage.

    The quantities stage refuses A at 0.8 nm: the two routes to the current differ by 0.16 %
    there, against its fixed 0.1 %. :func:`p_quantities` measures on P in its place.
    """
    return setup.case in ("p", "p-own")


def build_case(setup: Setup) -> Case:
    """Return a setup's case at zero bias and with the case file's wall charge."""
    choice = MODELS[setup.model]
    edits: dict[str, Any] = {
        "name": f"spike5b-{setup.name}".replace(".", "p").lower(),
        "electrolyte.concentration_M": setup.concentration_M,
        "physics.model": choice.model,
        "physics.dielectric_gradient_forces": choice.dielectric,
        "numerics.stabilisation": MODES[setup.mode],
    }
    if on_p(setup):
        edits["numerics.mesh.wall_h_nm"] = float(setup.mesh.removeprefix("wall-"))
    else:
        maxh_nm, wall_h_nm = MESHES[setup.mesh]
        edits |= {"numerics.mesh.maxh_nm": maxh_nm, "numerics.mesh.wall_h_nm": wall_h_nm}
    if setup.case == "u":
        edits[WALL_CHARGE] = 0.0
    file = {"k1": "k1", "u": "k1", "k3": "k3", "p": "p", "p-own": "p"}[setup.case]
    return Case.load(CASES / f"{file}.case.yaml").with_(edits)


# -- one solve and one path ------------------------------------------------------------------------


@dataclass
class Walk:
    """Solves a setup's points one after another, each from the state of the one before."""

    setup: Setup
    store: Store
    measure: bool = True
    points: list[Point] = field(default_factory=list)

    def __post_init__(self) -> None:
        choose_wall_distance(self.setup)

    def solve(self, start: Point | None, **at: float | None) -> Point:
        """Solve one point from ``start``'s state, or cold from None, and record it."""
        bias_V, wall_charge = float(at["bias_V"] or 0.0), at.get("wall_charge_C_m2")
        edits: dict[str, Any] = {BIAS: bias_V}
        if wall_charge is not None:
            edits[WALL_CHARGE] = wall_charge
        case = build_case(self.setup).with_(edits)
        point = Point(self.setup, bias_V, wall_charge, "ok")
        self.points.append(point)
        clock = StepClock()
        warm: dict[str, Artefact] = {}
        if start is not None:
            assert start.result is not None
            warm = {"warm_start": start.result.artefacts["solve"]}
        failed = FailedStart()
        logging.getLogger("nanopnp.solve.stage").addHandler(failed)
        try:
            result = run_document(
                case,
                case_text=case.source.text,
                base=case.source.base,
                store=self.store,
                arguments={"solve": warm},
                on_solve=clock,
                upto="solve" if on_p(self.setup) else None,
            )
        except NanopnpError as error:
            first = failed.error or error
            point.status = "aborted"
            point.record = {"error": f"{type(first).__name__}: {first}"}
            return point
        finally:
            logging.getLogger("nanopnp.solve.stage").removeHandler(failed)
        begun = result.artefacts["solve"].summary["warm_start"]
        if start is not None and begun["status"] != "warm":
            # The program then solved the point cold. The path asked for the neighbour's state, so
            # the step from it is what failed.
            reason = failed.error or begun.get("reason")
            point.status = "aborted"
            point.record = {"error": f"{type(reason).__name__}: {reason}"}
            return point
        point.record = {**solve_record(result), "step_seconds": clock.seconds}
        point.record["step_trials"] = clock.trials
        point.result = result
        if self.measure:
            point.record |= measures_of(self.setup, point)
        return point


def bias_path(path: Walk, biases_V: Sequence[float], step_V: float = 0.05) -> None:
    """Solve zero bias cold, then outwards on each side in steps of ``step_V``, each step warm."""
    rest = path.solve(None, bias_V=0.0)
    for sign in (1.0, -1.0):
        reached = rest
        furthest = max((sign * bias for bias in biases_V), default=0.0)
        for index in range(1, round(furthest / step_V) + 1):
            if reached.status != "ok":
                break
            reached = path.solve(reached, bias_V=round(sign * index * step_V, 6))


def charge_path(path: Walk) -> None:
    """Solve P's path: the wall charge from zero at zero bias, then +25 and +50 mV."""
    wall_charge_C_m2 = path.setup.wall_charge_C_m2
    assert wall_charge_C_m2 is not None
    steps = math.ceil(abs(wall_charge_C_m2) / CHARGE_STEP_C_M2 - 1e-9)
    stops = [(0.0, round(wall_charge_C_m2 * k / steps, 6)) for k in range(steps + 1)]
    stops += [(0.025, wall_charge_C_m2), (0.05, wall_charge_C_m2)]
    reached: Point | None = None
    for bias_V, charge in stops:
        reached = path.solve(reached, bias_V=bias_V, wall_charge_C_m2=charge)
        if reached.status != "ok":
            return


def reversal_path(path: Walk, *, share: float = 1.0e-3, most: int = 12) -> None:
    """Find the bias at which the total current vanishes, by a secant from 0 and +10 mV."""

    def total(point: Point) -> float:
        return math.fsum(point.record["reaction_currents_A"].values())

    before = path.solve(None, bias_V=0.0)
    if before.status != "ok":
        return
    scale = abs(total(before))
    here = path.solve(before, bias_V=0.01)
    while here.status == "ok" and abs(total(here)) >= share * scale and len(path.points) < most:
        slope = (total(here) - total(before)) / (here.bias_V - before.bias_V)
        before, here = here, path.solve(here, bias_V=here.bias_V - total(here) / slope)
    here.record["reversal"] = here.status == "ok" and abs(total(here)) < share * scale


def write_points(points: Sequence[Point], path: Path) -> None:
    """Write a path's points as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [point.row() for point in points]
    path.write_text(json.dumps(rows, indent=1, sort_keys=False) + "\n", encoding="utf-8")


def read_points(folder: Path) -> list[dict[str, Any]]:
    """Return every point recorded under ``folder``."""
    return [
        row
        for path in sorted(folder.glob("*.json"))
        for row in json.loads(path.read_text(encoding="utf-8"))
    ]


# -- what the run's own record says ----------------------------------------------------------------


def solve_record(result: RunResult) -> dict[str, Any]:
    """Return what the run's own record says: the quantities, the norms and the Newton path."""
    solve = result.artefacts["solve"].summary
    quantities = result.quantities if "qoi" in result.artefacts else {}
    rungs = solve["rungs"]
    return {
        "manifest": result.manifest.hash,
        "elements": result.artefacts["mesh"].summary.get("elements"),
        "current_A": quantities.get("current_A"),
        "transport_number": quantities.get("transport_number"),
        "eof_m3_s": quantities.get("eof_m3_s"),
        "currents_A": quantities.get("currents_A"),
        "velocity_l2": solve[FIELD_NORMS][VELOCITY]["l2"],
        "iterations": solve["iterations"],
        "newton_seconds": solve["seconds"],
        "minimum_damping": solve["minimum_damping_used"],
        "forced_steps": sum((rung["newton"] or {}).get("forced_steps", 0) for rung in rungs),
        "peclet": solve.get("peclet"),
        "wall_distance": solve.get("wall_distance"),
        "warm_start": solve["warm_start"]["status"],
        "cold_reason": solve["warm_start"].get("reason"),
    }


def solution_of(result: RunResult) -> ModelSolution:
    """Return a finished run's converged state on its own operator."""
    solve = result.artefacts["solve"]
    assert result.resolved is not None
    return restore(
        Path(solve.payload["state"]),
        resolved=result.resolved,
        mesh_artefact=result.artefacts.get("mesh"),
        charge_artefact=result.artefacts.get("charge"),
    )


# -- measures on a state ---------------------------------------------------------------------------


def context_of(solution: ModelSolution, build: Callable[..., Context] | None = None) -> Context:
    """Return the kernel context of a converged state, on both sides.

    ``build`` is a class's own ``context`` where the model's is not wanted.
    """
    model = transport_model(solution)
    bound = model.context if build is None else functools.partial(build, model)
    return bound(
        solution.space.mesh,
        AXISYMMETRIC.at_order(model.order),
        trial={each.name: solution.component(each.name) for each in model.fields},
        wall_distance_nm=solution.wall_distance_nm,
        solid_fraction=solution.solid_fraction,
        solid_fraction_gradient=solution.solid_fraction_gradient,
    )


def p_quantities(
    solution: ModelSolution, measures: Measures, reaction_A: Mapping[str, float]
) -> dict[str, Any]:
    """Return P's quantities: the current by the reaction flux, and how far the other route is."""
    pore = CylinderPore(
        pore_radius_nm=RADIUS_NM,
        membrane_thickness_nm=2.0 * P_HALF_LENGTH_NM,
        reservoir_radius_nm=P_RESERVOIR_NM,
    )
    lower_nm, upper_nm = lumen_band(pore)
    order = transport_model(solution).order
    indicator = axial_indicator(
        solution.space.mesh, lower_nm=lower_nm, upper_nm=upper_nm, order=order
    )
    other = total_current(indicator_currents(solution, measures, indicator))
    current = total_current(reaction_A)
    routes = RouteAgreement(indicator_A=other, reaction_A=current)
    return {
        "current_A": current,
        "transport_number": reaction_A[CATION] / current,
        "eof_m3_s": indicator_eof(solution, measures, indicator),
        "currents_A": dict(reaction_A),
        "indicator_current_A": other,
        "route_disagreement": routes.relative_difference,
    }


def _core_weight() -> Expression:
    import ngsolve as ngs

    return ngs.IfPos(CORE_HALF_NM - ngs.IfPos(ngs.y, ngs.y, -ngs.y), 1.0, 0.0)


def excess_potentials(solution: ModelSolution) -> dict[str, Expression]:
    """Return ``mu~_i`` less its reservoir's value per ion, by Spike 5a's one expression."""
    import ngsolve as ngs

    model = transport_model(solution)
    functions = {each.name: solution.component(each.name) for each in model.fields}
    variables = model.concentration_variables(functions)
    coefficients = model.coefficients(variables, solution.wall_distance_nm)
    permittivity = coefficients.relative_permittivity()
    potential = solution.potential
    squared = ngs.InnerProduct(ngs.grad(potential), ngs.grad(potential))
    fluid_share = 1.0 if solution.solid_fraction is None else 1.0 - solution.solid_fraction
    packing = coefficients.packing_coefficients
    occupied = packing_fraction(variables.values, packing)
    bulk = math.fsum(packing.values())
    found: dict[str, Expression] = {}
    for name in model.species:
        concentration = variables.values[name]
        sensitivity = permittivity.Diff(variables.variables[name])
        ratio = coefficients.steric_volume_ratio(name)
        steric = -ratio * (ngs.log(1.0 - occupied) - math.log(1.0 - bulk))
        dielectric = -squared * fluid_share * sensitivity / (2.0 * coefficients.screening)
        valence = float(model.electrolyte.ion(name).valence)
        found[name] = ngs.log(concentration) + valence * potential + steric + dielectric
    return found


def rest_measures(solution: ModelSolution, measures: Measures) -> dict[str, Any]:
    """Return each ion's spread over the lumen's core at zero bias."""
    import ngsolve as ngs

    mesh = solution.space.mesh
    lumen = mesh.Materials("electrolyte")
    weight = _core_weight()

    def over_core(integrand: Expression) -> float:
        return measures.integrate(weight * integrand, mesh, definedon=lumen)

    volume = over_core(ngs.CF(1.0))
    return {
        "spread": {
            name: math.sqrt(over_core(value * value) / volume)
            for name, value in excess_potentials(solution).items()
        }
    }


def wall_measures(solution: ModelSolution, measures: Measures) -> dict[str, Any]:
    """Return each ion's mean concentration on the core's wall and the current's near-wall share.

    The share is that of the axial current over the lumen's core, from the assembled flux.
    """
    import ngsolve as ngs

    mesh = solution.space.mesh
    weight = _core_weight()
    model = transport_model(solution)
    wall = mesh.Boundaries("wall")
    area = measures.integrate(weight * ngs.CF(1.0), mesh, definedon=wall)
    scale = model.scales.concentration_mol_m3 / 1000.0
    concentrations = {
        name: scale
        * measures.integrate(weight * solution.concentration(name), mesh, definedon=wall)
        / area
        for name in model.species
    }
    density = sum(current_densities(solution).values(), start=ngs.CF((0.0, 0.0)))[1]
    lumen = mesh.Materials("electrolyte")
    # High order: the layer's edge cuts elements.
    near = weight * ngs.IfPos(ngs.x - (RADIUS_NM - NEAR_WALL_NM), 1.0, 0.0)
    inner, whole = (
        measures.integrate(part * density, mesh, definedon=lumen, extra_order=10)
        for part in (near, weight * ngs.CF(1.0))
    )
    return {"wall_concentration_M": concentrations, "near_wall_current_share": inner / whole}


def rule_values(solution: ModelSolution, *values: Expression) -> list[np.ndarray]:
    """Evaluate ``values`` at the points of every triangle rule of order 3 to 12 in the fluid.

    NGSolve picks the order of each slot's rule itself, so all the orders it could pick are taken.
    """
    import ngsolve as ngs
    import numpy as np

    mesh = solution.space.mesh
    fluid = mesh.Materials(transport_model(solution).fluid)
    compiled = [value.Compile(realcompile=False) for value in values]
    found: list[list[np.ndarray]] = [[] for _ in values]
    for order in range(3, 13):
        points = mesh.MapToAllElements(ngs.IntegrationRule(ngs.TRIG, order), fluid)
        for kept, value in zip(found, compiled, strict=True):
            kept.append(np.asarray(value(points)).reshape(len(points), -1))
    return [np.concatenate(kept) for kept in found]


def law_measures(solution: ModelSolution) -> dict[str, Any]:
    """Return S's least friction and least eigenvalue of ``L`` at the integration points; gate both.

    Raises
    ------
    ValueError
        Where the friction, or the smaller eigenvalue, is not positive.
    """
    import numpy as np

    law: Any = context_of(solution).trial.coefficients
    c = law.concentrations
    cp, cm, own_p, own_m, coupling, friction = (
        each[:, 0]
        for each in rule_values(
            solution,
            c[CATION],
            c[ANION],
            law.diffusivity(CATION),
            law.diffusivity(ANION),
            law.coupling(),
            law.friction(),
        )
    )
    first, second, across = cp * own_p, cm * own_m, cp * cm * coupling
    # det / trace-sided form: the plain difference of the two roots loses the smaller to rounding.
    larger = 0.5 * (first + second) + np.hypot(0.5 * (first - second), across)
    smaller = (first * second - across * across) / larger
    found = {
        "points": int(cp.size),
        "least_friction": float(friction.min()),
        "least_eigenvalue": float(smaller.min()),
        "least_eigenvalue_over_larger": float((smaller / larger).min()),
    }
    if not (found["least_friction"] > 0.0 and found["least_eigenvalue"] > 0.0):
        raise ValueError(f"The coupled law is not positive on this state: {found}")
    return {"law": found}


def crosswind_measures(solution: ModelSolution) -> dict[str, Any]:
    """Return where the crosswind viscosity acts against the model's own cell Peclet number."""
    context = context_of(solution)
    sampler = FieldSampler.shared(solution.space.mesh, materials=transport_model(solution).fluid)
    found: dict[str, Any] = {}
    for name in transport_model(solution).species:
        one = transport_state(context, context.trial, name)
        viscosity = sampler.evaluate(crosswind_viscosity(one).Compile(realcompile=False))
        peclet = sampler.evaluate(cell_peclet(one).Compile(realcompile=False))
        active = viscosity > 0.0
        found[name] = {
            "samples": int(viscosity.size),
            "active": int(active.sum()),
            "exceeding": int((peclet > 1.0).sum()),
            "stray": int((active & (peclet <= 1.0)).sum()),
            "largest_viscosity": float(viscosity.max()),
            "largest_peclet": float(peclet.max()),
        }
    return {"crosswind": found}


def measures_of(setup: Setup, point: Point) -> dict[str, Any]:
    """Return every measure the brief takes on a point of this setup."""
    assert point.result is not None
    solution = solution_of(point.result)
    measures = AXISYMMETRIC.at_order(transport_model(solution).order)
    reaction_A = reaction_flux_currents(solution, "cis", measures=measures)
    record: dict[str, Any] = {"reaction_currents_A": reaction_A}
    if on_p(setup) and point.bias_V != 0.0:
        record |= p_quantities(solution, measures, reaction_A)
    if setup.case == "k1":
        record |= wall_measures(solution, measures)
        if point.bias_V == 0.0:
            record |= rest_measures(solution, measures)
    if setup.model == "S":
        record |= law_measures(solution)
    if setup.mode == "slcw":
        record |= crosswind_measures(solution)
    return record


# -- the machine -----------------------------------------------------------------------------------


def require_one_thread() -> None:
    """Refuse to solve unless the environment pins every run to one thread."""
    names = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
    loose = [name for name in names if os.environ.get(name) != "1"]
    if loose:
        raise SystemExit(f"Set {', '.join(loose)} to 1. Every solve runs on one thread.")
