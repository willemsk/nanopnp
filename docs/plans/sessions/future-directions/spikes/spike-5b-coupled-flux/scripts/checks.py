"""Spike 5b's checks, which pass before any mark is measured: three on the law, five on solves.

The checks on the law need no solve. The solves run K1 at 0.1 M and +50 mV on the working mesh,
reached from zero bias, in a store of their own. Spike 5a's C is its extension at ``aa1c4f6``,
installed beside this spike's.
"""

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
from lab import (
    ANION,
    CATION,
    IONS,
    MODELS,
    RESULTS,
    Point,
    Setup,
    Walk,
    bias_path,
    build_case,
    context_of,
    excess_potentials,
    law_measures,
    require_one_thread,
    rule_values,
    solution_of,
)

from nanopnp import Session, Store
from nanopnp.charge.stage import case_fields, read_fields
from nanopnp.io.vocabulary import POTENTIAL, VELOCITY, concentration_field_name
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES, CylinderGeometry
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel
from nanopnp.physics.backend import NGSOLVE_OPERATORS
from nanopnp.physics.coefficients import NondimensionalCoefficients, mesh_unit_scales
from nanopnp.physics.coupled import coupled_slots
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.nernst_planck import (
    ConcentrationVariables,
    borukhov_flux,
    excess_potential_gradient,
)
from nanopnp.physics.registry import create, transport_model
from nanopnp.solve.state import ladder, wall_distance_field

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression, Mesh
    from nanopnp.physics.interface import TransportModel

log = logging.getLogger("spike5b.checks")

LAW_TOLERANCE = 1.0e-12
"""The brief's, relative, on the friction equations and on the bulk's coefficients."""

FLUX_TOLERANCE = 1.0e-7
"""The brief's, the median relative difference of the assembled flux on a manufactured state."""

SOLVE_TOLERANCE = 1.0e-8
"""The brief's, relative, on the current, the transport number and the flow."""

SYMMETRY_TOLERANCE = 1.0e-14
"""This session's reading of "symmetric to rounding", relative."""

QUANTITIES = ("current_A", "transport_number", "eof_m3_s")

LAW_POINTS_M = ((1.0, 0.01), (0.01, 1.0), (2.0, 0.5), (0.1, 0.1))
LAW_DISTANCES_NM = (0.1, 3.0)
BULK_M = (0.01, 0.1, 0.5, 1.0, 3.0)

RUNS = (
    ("C", "none"),
    *((model, mode) for mode in ("none", "sl", "slcw") for model in ("C+", "S0")),
)
COMPARED = (
    ("C+ under none, against Spike 5a's C", ("C+", "none"), ("C", "none")),
    ("S0 under none, against C+", ("S0", "none"), ("C+", "none")),
    ("S0 under sl, against C+", ("S0", "sl"), ("C+", "sl")),
    ("S0 under slcw, against C+", ("S0", "slcw"), ("C+", "slcw")),
)

Array = np.ndarray


# -- the law, written again from the brief and evaluated by numpy ----------------------------------


def friction_data(
    electrolyte: Electrolyte, driver_M: Array, distance_nm: Array
) -> dict[str, Array]:
    """Return the brief's ``a``, ``b``, ``x`` and v1's data at a driver, in the solve's units.

    ``x`` is over the driver in mol/L; a caller whose concentrations are in units of ``c_0``
    multiplies it by ``c_0``. Nothing of the extension is read.
    """
    scales = mesh_unit_scales(electrolyte, 1.0)
    d = {
        name: electrolyte.diffusivity(name, driver_M, distance_nm) / scales.diffusivity_m2_s
        for name in IONS
    }
    m = {
        name: electrolyte.mobility(name, driver_M, distance_nm)
        * scales.potential_V
        / scales.diffusivity_m2_s
        for name in IONS
    }
    total = m[CATION] + m[ANION]
    t = {name: m[name] / total for name in IONS}
    salt = t[ANION] * d[CATION] + t[CATION] * d[ANION]
    friction = 1.0 / total - 2.0 * t[CATION] * t[ANION] / salt
    return {
        "a": 2.0 * t[ANION] / salt,
        "b": 2.0 * t[CATION] / salt,
        "x": friction / driver_M,
        "total": total,
        "t": t[CATION],
        "salt": salt,
    }


def friction_residual(
    data: Mapping[str, Array],
    c: Mapping[str, Array],
    drive: Mapping[str, Array],
    n: Mapping[str, Array],
) -> float:
    """Return the largest relative residual of the brief's two friction equations.

    ``drive`` is ``c_i grad(mu~_i)`` and ``n`` the fluxes, each with the components last; each
    residual is taken over the largest term of its equation.
    """
    worst = 0.0
    for one, other, solvent in ((CATION, ANION, data["a"]), (ANION, CATION, data["b"])):
        terms = [
            drive[one],
            (n[one].T * solvent).T,
            (n[one].T * (data["x"] * c[other])).T,
            -(n[other].T * (data["x"] * c[one])).T,
        ]
        size = np.max([np.linalg.norm(term, axis=-1) for term in terms], axis=0)
        missed = np.linalg.norm(np.sum(terms, axis=0), axis=-1)
        worst = max(worst, float(np.max(missed / size)))
    return worst


def _flux_slots(species: Sequence[str], fields: Sequence[str]) -> dict[str, kernel.Slot]:
    slots = coupled_slots(species, fields, None, ())
    return {str(slot.species): slot for slot in slots if slot.family == kernel.FLUX}


def assembled_fluxes(context: kernel.Context, model: TransportModel) -> dict[str, Expression]:
    """Return each ion's flux relative to the solvent, from the kernel's flux slot."""
    slots = _flux_slots(model.species, [each.name for each in model.fields])
    found = {}
    for name in model.species:
        bracket = kernel.contributions(context.terms, slots[name], context)
        assert bracket is not None
        trial = context.trial
        convected = trial.coefficients.peclet * trial.functions[VELOCITY]
        found[name] = -(bracket + trial.variables.values[name] * convected)
    return found


def v1_drives(solution: ModelSolution) -> dict[str, Expression]:
    """Return ``c~_i grad(mu~_i)`` per ion, from v1's own functions and coefficients."""
    model = transport_model(solution)
    ops = NGSOLVE_OPERATORS
    values = {name: solution.concentration(name) for name in model.species}
    variables = ConcentrationVariables.primitive(values, ops)
    v1 = NondimensionalCoefficients(
        model.electrolyte, model.scales, values, solution.wall_distance_nm
    )
    found = {}
    for name in model.species:
        valence = float(model.electrolyte.ion(name).valence)
        gradient = (
            valence * ops.grad(solution.potential)
            + borukhov_flux(variables, v1, name)
            + excess_potential_gradient(
                name, ops=ops, coefficients=v1, variables=variables, potential=solution.potential
            )
        )
        found[name] = variables.gradients[name] + values[name] * gradient
    return found


# -- the checks on the law -------------------------------------------------------------------------


def law_check(work: Path) -> dict[str, Any]:
    """Check the friction equations by substitution at the brief's eight points.

    Three states with one gradient each, ``c_+``'s, ``c_-``'s and the potential's, drive the
    assembled fluxes; ``L`` itself, as the terms read it, is driven by each unit force.
    """
    import ngsolve as ngs

    del work
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    model = create(
        MODELS["S"].model,
        electrolyte=electrolyte,
        concentration_M=1.0,
        dielectric_gradient_forces=True,
    )
    mesh = CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=1.0)
    space = model.space(mesh, DEFAULT_BOUNDARIES)
    here = mesh(0.77, 0.31)
    assembled, coefficients = 0.0, 0.0
    for c_plus, c_minus in LAW_POINTS_M:
        for distance in LAW_DISTANCES_NM:
            for driven in range(3):
                state = ngs.GridFunction(space)
                slope = 0.1 * (ngs.x - 0.77) + 0.2 * (ngs.y - 0.31)
                shapes = (
                    2.0 * slope if driven == 2 else ngs.CF(0.0),
                    c_plus * (1.0 + (slope if driven == 0 else 0.0)),
                    c_minus * (1.0 + (slope if driven == 1 else 0.0)),
                )
                for component, shape in zip(state.components[:3], shapes, strict=True):
                    component.Set(shape)
                solution = ModelSolution(
                    model=model, space=space, state=state, wall_distance_nm=distance
                )
                c = {name: np.array([solution.concentration(name)(here)]) for name in IONS}
                context = context_of(solution)
                law: Any = context.trial.coefficients
                driver = np.array([law.driver_M(here)])
                data = friction_data(electrolyte, driver, np.array([distance]))
                fluxes = assembled_fluxes(context, transport_model(model))
                n = {name: np.array([fluxes[name](here)]) for name in IONS}
                drive = {name: np.array([v(here)]) for name, v in v1_drives(solution).items()}
                assembled = max(assembled, friction_residual(data, c, drive, n))
                across = law.coupling()(here)
                for one, other in ((CATION, ANION), (ANION, CATION)):
                    # A unit c_i grad(mu~_i) of one ion alone.
                    unit = {one: np.array([[1.0]]), other: np.array([[0.0]])}
                    answer = {
                        one: np.array([[-law.diffusivity(one)(here)]]),
                        other: -c[other][:, None] * across,
                    }
                    residual = friction_residual(data, c, unit, answer)
                    coefficients = max(coefficients, residual)
    return {"assembled_flux": assembled, "coefficients": coefficients}


def bulk_check(work: Path) -> dict[str, Any]:
    """Check that S's coefficients return v1's conduction, transport number and ``D_s`` in bulk."""
    import ngsolve as ngs

    del work
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    model = create(
        MODELS["S"].model,
        electrolyte=electrolyte,
        concentration_M=1.0,
        dielectric_gradient_forces=True,
    )
    mesh = CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=2.0)
    here = mesh(0.77, 0.31)
    worst = {"total": 0.0, "t": 0.0, "salt": 0.0}
    for salt_M in BULK_M:
        values = {name: ngs.CF(salt_M) for name in IONS}
        variables = ConcentrationVariables(values, {}, values)
        law: Any = transport_model(model).coefficients(variables, 3.0)
        first, second = (law.diffusivity(name)(here) for name in IONS)
        across = salt_M * law.coupling()(here)
        total = first + second - 2.0 * across
        found = {
            "total": total,
            "t": (first - across) / total,
            "salt": 2.0 * (first * second - across * across) / total,
        }
        data = friction_data(electrolyte, np.array(salt_M), np.array(3.0))
        for name, value in found.items():
            worst[name] = max(worst[name], abs(value / float(data[name]) - 1.0))
    return worst


def _manufactured(work: Path) -> tuple[ModelSolution, Mesh]:
    import ngsolve as ngs

    setup = Setup("k1", 0.1, "level3", "S")
    inputs = Session(Store(work / "store-flux")).inputs(build_case(setup), "solve")
    resolved = inputs.resolved
    mesh = deployed_mesh(resolved, inputs.upstream["mesh"]).mesh
    fields = case_fields(
        resolved, read_fields(resolved), inputs.upstream.get("charge"), mesh, measures=AXISYMMETRIC
    )
    distance = wall_distance_field(resolved, mesh, order=AXISYMMETRIC.element_order)
    top = ladder(resolved, mesh, AXISYMMETRIC, distance, fields)[-1]
    state = ngs.GridFunction(top.model.space(mesh, top.boundaries))
    names = [each.name for each in top.model.fields]
    # Spike 5a's state: smooth, unequal and of the double layer's size, no solution of any model.
    r, z = ngs.x, ngs.y
    values = {
        POTENTIAL: -1.5 * ngs.exp((r - 2.0) / 0.9) * ngs.exp(-z * z / 20.0) + 0.05 * z,
        concentration_field_name(CATION): 1.0
        + 3.0 * ngs.exp((r - 2.0) / 0.8) * ngs.exp(-z * z / 25.0)
        + 0.02 * z,
        concentration_field_name(ANION): 1.0
        - 0.7 * ngs.exp((r - 2.0) / 1.1) * ngs.exp(-z * z / 30.0)
        - 0.01 * z,
    }
    for name, component in zip(names, state.components, strict=True):
        if name in values:
            on = mesh.Materials(".*" if name == POTENTIAL else "electrolyte")
            component.Set(values[name], definedon=on)
    solution = ModelSolution(
        model=top.model, space=state.space, state=state, wall_distance_nm=distance
    )
    return solution, mesh


def _lumen_points(mesh: Mesh, count: int) -> list[tuple[float, float]]:
    found = []
    for element in mesh.Materials("electrolyte").Elements():
        corners = np.array([mesh[vertex].point for vertex in element.vertices])
        r, z = corners.mean(axis=0)
        if 0.05 < r < 1.98 and abs(z) < 2.5:
            found.append((float(r), float(z)))
    order = np.random.default_rng(5).permutation(len(found))
    return [found[index] for index in order[:count]]


def flux_check(work: Path) -> dict[str, Any]:
    """Compare S's assembled flux with ``-sum_j L_ij grad(mu~_j)``, the gradients by differences.

    ``L`` is the numerical inverse of the brief's friction matrix, and the potential differenced is
    the one the spread is measured by, so neither side reads the extension's closed form.
    """
    solution, mesh = _manufactured(work)
    model = transport_model(solution)
    fluxes = assembled_fluxes(context_of(solution), model)
    law: Any = context_of(solution).trial.coefficients
    potentials = excess_potentials(solution)
    distance = solution.wall_distance_nm
    h = 1.0e-5
    errors: dict[str, list[float]] = {name: [] for name in IONS}
    for r, z in _lumen_points(mesh, 200):
        here = mesh(r, z)
        c = [solution.concentration(name)(here) for name in IONS]
        driver, wall = np.array(law.driver_M(here)), np.maximum(distance(here), 0.0)
        data = friction_data(model.electrolyte, driver, wall)
        a, b = float(data["a"]), float(data["b"])
        x = float(data["x"]) * model.scales.concentration_M
        friction = np.array([[a + x * c[1], -x * c[0]], [-x * c[1], b + x * c[0]]])
        gradients = np.array(
            [
                [
                    (potentials[name](mesh(r + h, z)) - potentials[name](mesh(r - h, z))) / (2 * h),
                    (potentials[name](mesh(r, z + h)) - potentials[name](mesh(r, z - h))) / (2 * h),
                ]
                for name in IONS
            ]
        )
        expected = -np.linalg.inv(friction) @ (np.array(c)[:, None] * gradients)
        for row, name in enumerate(IONS):
            missed = np.linalg.norm(np.array(fluxes[name](here)) - expected[row])
            errors[name].append(float(missed / np.linalg.norm(expected[row])))
    for name, found in errors.items():
        log.info("flux of %s: median %.2e, worst %.2e", name, np.median(found), max(found))
    return {name: float(np.median(found)) for name, found in errors.items()}


LAW_CHECKS = {"law": law_check, "bulk": bulk_check, "flux": flux_check}


# -- the checks on solves --------------------------------------------------------------------------


def _reached(model: str, mode: str, work: Path) -> Point:
    walk = Walk(Setup("k1", 0.1, "working", model, mode), Store(work / "store"), measure=False)
    bias_path(walk, (0.05,))
    last = walk.points[-1]
    if last.status != "ok" or last.bias_V != 0.05:
        raise SystemExit(f"{last.setup.name} at {last.bias_V:+g} V: {last.record}")
    return last


def solve_check(model: str, mode: str, work: Path) -> dict[str, Any]:
    """Solve one model and mode at +50 mV and return its quantities."""
    point = _reached(model, mode, work)
    return {name: point.record[name] for name in (*QUANTITIES, "iterations", "manifest")}


def onsager_check(work: Path) -> dict[str, Any]:
    """Check S's ``L`` at every integration point of its state on K1 at 0.1 M and +50 mV.

    The off-diagonal coefficients are taken from the two assembled fluxes, each differentiated in
    the other ion's driving force. The assembled fluxes also satisfy the friction equations there.
    """
    import ngsolve as ngs

    point = _reached("S", "none", work)
    assert point.result is not None
    solution = solution_of(point.result)
    model = transport_model(solution)
    # v1's own context: the extension's hands a finished state compiled terms, which have no
    # driving force left to differentiate in.
    context = context_of(solution, CoupledModel.context)
    fluxes = assembled_fluxes(context, model)
    law: Any = context.trial.coefficients
    c = law.concentrations
    unit = ngs.CF((1.0, 0.0))
    upper, lower = (
        -c[other] * fluxes[one].Diff(law.kept(f"drive {other}", _absent), unit)[0]
        for one, other in ((CATION, ANION), (ANION, CATION))
    )
    drives = v1_drives(solution)
    sampled = rule_values(
        solution,
        upper,
        lower,
        c[CATION],
        c[ANION],
        law.driver_M,
        ngs.CF(solution.wall_distance_nm),
        *(fluxes[name] for name in IONS),
        *(drives[name] for name in IONS),
    )
    first, second, cp, cm, driver, wall = (each[:, 0] for each in sampled[:6])
    data = friction_data(model.electrolyte, driver, np.maximum(wall, 0.0))
    data["x"] = data["x"] * model.scales.concentration_M
    residual = friction_residual(
        data,
        {CATION: cp, ANION: cm},
        dict(zip(IONS, sampled[8:10], strict=True)),
        dict(zip(IONS, sampled[6:8], strict=True)),
    )
    return {
        "asymmetry": float(np.max(np.abs(first - second) / np.abs(first))),
        "friction_equations": residual,
        **law_measures(solution)["law"],
        "manifest": point.record["manifest"],
    }


def _absent() -> Expression:
    raise KeyError("the assembled flux read no such driving force")


# -- the run ---------------------------------------------------------------------------------------


def _job(name: str, work: Path) -> dict[str, Any]:
    if name in LAW_CHECKS:
        return LAW_CHECKS[name](work)
    if name == "onsager":
        return onsager_check(work)
    model, mode = name.split(":")
    return solve_check(model, mode, work)


def _pooled(work: Path, jobs: int) -> dict[str, Any]:
    names = ["onsager", *(f"{model}:{mode}" for model, mode in reversed(RUNS)), *LAW_CHECKS]

    def one(name: str) -> tuple[str, Any]:
        stem = name.replace(":", "-").replace("+", "plus")
        command = [sys.executable, __file__, "--work", str(work), "--job", name]
        with (work / f"{stem}.log").open("w", encoding="utf-8") as stream:
            subprocess.run(command, stdout=stream, stderr=stream, check=True)
        return name, json.loads((work / f"{stem}.json").read_text(encoding="utf-8"))

    with ThreadPoolExecutor(jobs) as pool:
        return dict(pool.map(one, names))


def _report(found: Mapping[str, Any]) -> tuple[list[str], bool]:
    rows: list[tuple[bool, str]] = []
    law, bulk, flux, onsager = (found[name] for name in ("law", "bulk", "flux", "onsager"))
    lines = ["Checks on the law, no solve"]
    rows.append(
        (
            max(law.values()) <= LAW_TOLERANCE,
            "the friction equations hold by substitution at the eight points: the assembled "
            f"fluxes {law['assembled_flux']:.2e}, the coefficients {law['coefficients']:.2e}",
        )
    )
    rows.append(
        (
            max(flux.values()) <= FLUX_TOLERANCE,
            "the assembled flux is -sum_j L_ij grad(mu~_j) on a manufactured state: median "
            + ", ".join(f"{name} {value:.2e}" for name, value in flux.items()),
        )
    )
    rows.append(
        (
            max(bulk.values()) <= LAW_TOLERANCE,
            f"the bulk returns v1's m_+ + m_- {bulk['total']:.2e}, t_+ {bulk['t']:.2e} and "
            f"D_s {bulk['salt']:.2e}",
        )
    )
    split = len(rows)
    for title, (model, mode), (other, other_mode) in COMPARED:
        one, reference = found[f"{model}:{mode}"], found[f"{other}:{other_mode}"]
        apart = {name: abs(one[name] / reference[name] - 1.0) for name in QUANTITIES}
        shown = ", ".join(f"{name} {value:.2e}" for name, value in apart.items())
        rows.append((max(apart.values()) <= SOLVE_TOLERANCE, f"{title}: {shown}"))
    rows.append(
        (
            onsager["asymmetry"] <= SYMMETRY_TOLERANCE and onsager["least_eigenvalue"] > 0.0,
            f"S's L at {onsager['points']} integration points: asymmetry "
            f"{onsager['asymmetry']:.2e}, least eigenvalue {onsager['least_eigenvalue']:.3e}, "
            f"least friction {onsager['least_friction']:.3e}; the friction equations hold to "
            f"{onsager['friction_equations']:.2e}",
        )
    )
    texts = [f"  {'pass' if passed else 'FAIL'}  {text}" for passed, text in rows]
    lines += texts[:split]
    lines.append("Checks on solves: K1, 0.1 M, +50 mV from zero bias, the working mesh")
    lines += texts[split:]
    passed = all(each for each, _ in rows)
    lines.append(f"All checks {'pass' if passed else 'DO NOT pass'}.")
    return lines, passed


def main() -> None:
    """Run every check and write ``results/checks.json`` and ``results/checks.txt``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--job")
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    given.work.mkdir(parents=True, exist_ok=True)
    if given.job is not None:
        started = time.process_time()
        found = _job(given.job, given.work)
        found["cpu_s"] = time.process_time() - started
        stem = given.job.replace(":", "-").replace("+", "plus")
        (given.work / f"{stem}.json").write_text(json.dumps(found), encoding="utf-8")
        return
    found = _pooled(given.work, given.jobs)
    seconds = {name: record.pop("cpu_s") for name, record in found.items()}
    lines, _ = _report(found)
    for line in lines:
        log.info(line)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (RESULTS / "checks.json").write_text(
        json.dumps({"found": found, "cpu_s": seconds}, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
