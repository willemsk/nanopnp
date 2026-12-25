"""Spike 5a's runs and measures: the models, cases and meshes, one path of solves, one record."""

from __future__ import annotations

import json
import logging
import math
import os
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp import Case, Session, Store
from nanopnp.core.constants import FARADAY
from nanopnp.io.artefact import FIELD_NORMS
from nanopnp.io.vocabulary import VELOCITY
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.nernst_planck import packing_fraction
from nanopnp.physics.registry import transport_model
from nanopnp.post.qoi import current_densities
from nanopnp.solve.state import restore

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression
    from nanopnp.numerics.measures import Measures
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.pipeline.run import RunResult

log = logging.getLogger("spike5a")

SPIKE = Path(__file__).resolve().parents[1]
CASES = SPIKE / "cases"
RESULTS = SPIKE / "results"

HALF_LENGTH_NM = 3.0
"""Half K1's membrane, as ``cases/k1.case.yaml`` declares it."""

RADIUS_NM = 2.0
"""K1's pore radius, as ``cases/k1.case.yaml`` declares it."""

CORE_HALF_NM = HALF_LENGTH_NM - 0.5
"""The lumen's core: the lumen with ``|z|`` at most this (the brief, *The cases*)."""

BAND_NM = 0.15
"""K2's transition width, centred on the wall and the membrane's faces."""

GRID_NM = 0.01
"""K2's grid spacing."""

PATH_V = (-0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15)
"""N1's path: 0, then outwards on each side, each step warm from the one inside it."""


@dataclass(frozen=True)
class Choice:
    """How a case selects one of the brief's models."""

    model: str
    dielectric: bool = False
    log_variables: bool = False


MODELS: Mapping[str, Choice] = {
    "A": Choice("epnp-ns"),
    "B": Choice("epnp-ns", dielectric=True),
    "C": Choice("spike5a-c", dielectric=True),
    "E": Choice("spike5a-e"),
    "C_S": Choice("spike5a-cs", dielectric=True),
    "C_D": Choice("spike5a-cd", dielectric=True),
    "C_L": Choice("spike5a-cl", log_variables=True),
    # The checks' four, which no mark reads.
    "C-off": Choice("spike5a-c-off", dielectric=True),
    "C-off-switch-off": Choice("spike5a-c-off"),
    "C-no-relation": Choice("spike5a-c-no-relation", dielectric=True),
    "C_L-primitive": Choice("spike5a-cl"),
}

MESHES: Mapping[str, tuple[float, float | str]] = {
    "working": (4.0, "auto"),
    "level1": (4.0, 0.2),
    "level2": (2.0, 0.1),
    "level3": (1.0, 0.05),
    "level4": (0.5, 0.025),
    # After the independent check, and outside every mark: scripts/after_check.py alone reads it.
    "level5": (0.25, 0.0125),
}


@dataclass(frozen=True)
class Task:
    """One model on one case, salt and mesh, over a path of biases that starts at zero."""

    case: str
    concentration_M: float
    mesh: str
    model: str
    biases_V: tuple[float, ...] = (0.0,)

    @property
    def name(self) -> str:
        """The task's name, which its record and its log carry."""
        return f"{self.case}-{self.concentration_M:g}M-{self.mesh}-{self.model}"


@dataclass
class Point:
    """One point of a task: what the solve recorded and what was measured on it."""

    task: str
    case: str
    model: str
    concentration_M: float
    mesh: str
    bias_V: float
    status: str
    record: dict[str, Any] = field(default_factory=dict)

    def row(self) -> dict[str, Any]:
        """Return the point as one flat mapping."""
        head = {
            "task": self.task,
            "case": self.case,
            "model": self.model,
            "concentration_M": self.concentration_M,
            "mesh": self.mesh,
            "bias_V": self.bias_V,
            "status": self.status,
        }
        return {**head, **self.record}


def write_solid_fraction(folder: Path) -> Path:
    """Write K2's solid fraction into ``folder`` and return its header's path.

    The transition is ``S(s / delta + 1/2)`` with ``S = 3 x^2 - 2 x^3`` and ``s`` the signed
    distance to the membrane's body, the construction the program derives a solid fraction by
    (SPECIFICATION.md section 4.4, the NOTE on the derived solid fraction).
    """
    import numpy as np
    import yaml

    from nanopnp.density.grid import RadialGrid, write_grid

    header = folder / "k2-solid-fraction.field.yaml"
    data = folder / "k2-solid-fraction.npz"
    if header.exists() and data.exists():
        return header
    folder.mkdir(parents=True, exist_ok=True)
    margin = 10
    r_nm = RADIUS_NM + GRID_NM * np.arange(-margin, round(18.0 / GRID_NM) + margin + 1)
    reach = round(HALF_LENGTH_NM / GRID_NM) + margin
    z_nm = GRID_NM * np.arange(-reach, reach + 1)
    radial, axial = np.meshgrid(r_nm - RADIUS_NM, HALF_LENGTH_NM - np.abs(z_nm))
    inside = np.minimum(radial, axial)
    outside = np.hypot(np.minimum(radial, 0.0), np.minimum(axial, 0.0))
    signed = np.where(inside >= 0.0, inside, -outside)
    x = np.clip(signed / BAND_NM + 0.5, 0.0, 1.0)
    write_grid(RadialGrid.from_axes(r_nm, z_nm, x * x * (3.0 - 2.0 * x)), data)
    header.write_text(
        yaml.safe_dump(
            {
                "schema": "nanopnp/field/v0.5",
                "name": "spike5a-k2-solid-fraction",
                "quantity": "solid_fraction",
                "units": "1",
                "provenance": {"source": "spike 5a, scripts/lab.py write_solid_fraction"},
                "data": {"path": data.name, "format": "npz"},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return header


def build_case(task: Task, work: Path) -> Case:
    """Return a task's case at zero bias."""
    choice = MODELS[task.model]
    maxh_nm, wall_h_nm = MESHES[task.mesh]
    edits: dict[str, Any] = {
        "name": task.name.replace("_", "").replace(".", "p").lower(),
        "electrolyte.concentration_M": task.concentration_M,
        "physics.model": choice.model,
        "physics.dielectric_gradient_forces": choice.dielectric,
        "numerics.mesh.maxh_nm": maxh_nm,
        "numerics.mesh.wall_h_nm": wall_h_nm,
    }
    if choice.log_variables:
        edits["numerics.log_variables"] = True
    if task.case == "k2":
        header = write_solid_fraction(work / "fields")
        edits["inputs.eps_r"] = {"path": str(header), "format": "field1"}
    return Case.load(CASES / f"{'k3' if task.case == 'k3' else 'k1'}.case.yaml").with_(edits)


def _core_weight() -> Expression:
    import ngsolve as ngs

    return ngs.IfPos(CORE_HALF_NM - ngs.IfPos(ngs.y, ngs.y, -ngs.y), 1.0, 0.0)


def excess_potentials(solution: ModelSolution) -> dict[str, Expression]:
    """Return ``mu~_i`` less its reservoir's value per ion, by the brief's one expression.

    The reservoir's value is the one its essential data give at rest: ``c~_i`` = 1, no potential
    and no field, so the steric part alone.
    """
    import ngsolve as ngs

    model = transport_model(solution)
    functions = {each.name: solution.component(each.name) for each in solution.model.fields}
    variables = model.concentration_variables(functions)
    coefficients = model.coefficients(variables, solution.wall_distance_nm)
    permittivity = coefficients.relative_permittivity()
    potential = solution.potential
    squared = ngs.InnerProduct(ngs.grad(potential), ngs.grad(potential))
    fluid_share = 1.0
    if solution.solid_fraction is not None:
        fluid_share = 1.0 - solution.solid_fraction
    packing = coefficients.packing_coefficients
    occupied = packing_fraction(variables.values, packing)
    bulk = math.fsum(packing.values())
    found: dict[str, Expression] = {}
    for name in model.species:
        concentration = variables.values[name]
        sensitivity = permittivity.Diff(variables.variables[name])
        if variables.logarithmic:
            sensitivity = sensitivity / concentration
        ratio = coefficients.steric_volume_ratio(name)
        steric = -ratio * (ngs.log(1.0 - occupied) - math.log(1.0 - bulk))
        dielectric = -squared * fluid_share * sensitivity / (2.0 * coefficients.screening)
        valence = float(model.electrolyte.ion(name).valence)
        found[name] = ngs.log(concentration) + valence * potential + steric + dielectric
    return found


def rest_measures(solution: ModelSolution, measures: Measures) -> dict[str, Any]:
    """Return each ion's spread and current-density norm over the lumen's core at zero bias."""
    import ngsolve as ngs

    mesh = solution.space.mesh
    lumen = mesh.Materials("electrolyte")
    weight = _core_weight()

    def over_core(integrand: Expression) -> float:
        return measures.integrate(weight * integrand, mesh, definedon=lumen)

    volume = over_core(ngs.CF(1.0))
    spreads = {
        name: math.sqrt(over_core(value * value) / volume)
        for name, value in excess_potentials(solution).items()
    }
    model = transport_model(solution)
    unit = {name: abs(float(model.electrolyte.ion(name).valence)) * FARADAY for name in spreads}
    squares = {
        name: over_core(ngs.InnerProduct(value, value))
        for name, value in current_densities(solution).items()
    }
    return {
        "spread": spreads,
        "core_volume_nm3": volume,
        "current_density_rms_A_m2": {
            name: math.sqrt(value / volume) for name, value in squares.items()
        },
        "flux_l2": {
            name: math.sqrt(value) / (unit[name] * model.scales.flux_mol_m2_s)
            for name, value in squares.items()
        },
    }


def wall_concentrations_M(solution: ModelSolution, measures: Measures) -> dict[str, float]:
    """Return each ion's mean concentration on the wall beside the lumen's core, in M."""
    import ngsolve as ngs

    mesh = solution.space.mesh
    wall = mesh.Boundaries("wall")
    weight = _core_weight()
    model = transport_model(solution)
    area = measures.integrate(weight * ngs.CF(1.0), mesh, definedon=wall)
    scale = model.scales.concentration_mol_m3 / 1000.0
    return {
        name: scale
        * measures.integrate(weight * solution.concentration(name), mesh, definedon=wall)
        / area
        for name in model.species
    }


def solution_of(result: RunResult) -> ModelSolution:
    """Return a finished run's converged state on its own operator."""
    solve = result.artefacts["solve"]
    return restore(
        Path(solve.payload["state"]),
        resolved=result.resolved,
        mesh_artefact=result.artefacts.get("mesh"),
        charge_artefact=result.artefacts.get("charge"),
    )


def solve_record(result: RunResult) -> dict[str, Any]:
    """Return what the run's own record says: the quantities, the norms and the Newton path."""
    solve = result.artefacts["solve"].summary
    quantities = result.quantities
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
        "forced_steps": sum(
            # A linear rung has no Newton record.
            (rung["newton"] or {}).get("forced_steps", 0)
            for rung in rungs
        ),
        "warm_start": solve["warm_start"]["status"],
        "cold_reason": solve["warm_start"].get("reason"),
    }


def run_task(task: Task, work: Path, *, measure: bool = True) -> list[Point]:
    """Solve a task's path by one sweep from zero bias, and measure every point that converged."""
    session = Session(Store(work / "store"))
    biases = sorted(task.biases_V)
    swept = session.sweep(
        build_case(task, work),
        axis="boundary_conditions.bias_V",
        values=biases,
        origin=biases.index(0.0),
    )
    points: list[Point] = []
    for row in swept.rows:
        assigned: Mapping[str, Any] = row["assignments"]
        bias_V = float(next(iter(assigned.values())))
        point = Point(
            task.name,
            task.case,
            task.model,
            task.concentration_M,
            task.mesh,
            bias_V,
            str(row["status"]),
        )
        if point.status == "ok":
            opened = session.open(row["directory"])
            point.record = solve_record(opened)
            if measure:
                solution = solution_of(opened)
                measures = AXISYMMETRIC.at_order(transport_model(solution).order)
                point.record["wall_concentration_M"] = wall_concentrations_M(solution, measures)
                if bias_V == 0.0 and task.case != "k3":
                    point.record.update(rest_measures(solution, measures))
        else:
            point.record = {"error": row["error"]}
        points.append(point)
    return points


def write_points(points: Sequence[Point], path: Path) -> None:
    """Write a task's points as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([point.row() for point in points], indent=1, sort_keys=False) + "\n",
        encoding="utf-8",
    )


def timed(task: Task, work: Path, *, measure: bool = True) -> tuple[list[Point], float, float]:
    """Run a task and return its points with its wall and processor seconds."""
    wall, cpu = time.perf_counter(), time.process_time()
    points = run_task(task, work, measure=measure)
    return points, time.perf_counter() - wall, time.process_time() - cpu


def require_one_thread() -> None:
    """Refuse to solve unless the environment pins every run to one thread."""
    pinned = {
        name: os.environ.get(name)
        for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
    }
    loose = [name for name, value in pinned.items() if value != "1"]
    if loose:
        raise SystemExit(
            f"Set {', '.join(loose)} to 1. Every solve of the spike runs on one thread."
        )
