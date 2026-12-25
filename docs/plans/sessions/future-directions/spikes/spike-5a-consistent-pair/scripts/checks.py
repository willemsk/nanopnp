"""Spike 5a's checks, which pass before any mark is measured: four on solves, two on the operator.

The solves run K1 at 0.1 M and +50 mV on the working mesh, reached from zero bias, in a store of
their own, and report the current, the transport number and the flow alone. The operator checks
read no solve: they evaluate K2's operator at a smooth manufactured state.
"""

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Any

from lab import (
    BAND_NM,
    MODELS,
    RESULTS,
    Task,
    build_case,
    excess_potentials,
    require_one_thread,
    timed,
)

from nanopnp import Session, Store
from nanopnp.io.vocabulary import POTENTIAL, concentration_field_name
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel
from nanopnp.physics.coupled import coupled_slots
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import transport_model
from nanopnp.solve.state import case_fields, ladder, read_fields, wall_distance_field

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression, Mesh

log = logging.getLogger("spike5a.checks")

TOLERANCE = 1.0e-8
"""The brief's, relative, on the current, the transport number and the flow."""

OPERATOR_TOLERANCE = 1.0e-5
"""This session's, relative, on a central difference of ``mu~_i`` against the assembled flux."""

QUANTITIES = ("current_A", "transport_number", "eof_m3_s")

PAIRS = (
    ("C with its changes switched off, against B", "C-off", "B"),
    ("C with its changes and the switch off, against A", "C-off-switch-off", "A"),
    ("C with change 1 alone switched off, against B", "C-no-relation", "B"),
    ("The log branch's C in the primitive branch, against C", "C_L-primitive", "C"),
)


def _task(model: str) -> Task:
    return Task("k1", 0.1, "working", model, (0.0, 0.05))


def solve_one(model: str, work: Path) -> None:
    """Solve one model's two points and write its quantities at +50 mV."""
    points, wall, cpu = timed(_task(model), work, measure=False)
    record: dict[str, Any] = {"model": model, "wall_s": wall, "cpu_s": cpu}
    for point in points:
        if point.status != "ok":
            record["error"] = f"{point.bias_V:+.3f} V: {point.record['error']}"
        elif point.bias_V == 0.05:
            record["manifest"] = point.record["manifest"]
            record["warm_start"] = point.record["warm_start"]
            record.update({name: point.record[name] for name in QUANTITIES})
    (work / f"{model}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")


def _pooled(work: Path, jobs: int) -> dict[str, Any]:
    # The dearest first, so that the pool ends together.
    names = [
        "C",
        "C_L-primitive",
        "C-off",
        "C-no-relation",
        "B",
        "C-off-switch-off",
        "A",
        *OPERATOR,
    ]

    def one(name: str) -> tuple[str, Any]:
        command = [sys.executable, __file__, "--work", str(work), "--job", name]
        with (work / f"{name}.log").open("w", encoding="utf-8") as stream:
            subprocess.run(command, stdout=stream, stderr=stream, check=True)
        return name, json.loads((work / f"{name}.json").read_text(encoding="utf-8"))

    with ThreadPoolExecutor(jobs) as pool:
        return dict(pool.map(one, names))


def _manufactured(model: str, work: Path) -> tuple[ModelSolution, Mesh]:
    import ngsolve as ngs

    task = Task("k2", 0.1, "level3", model)
    inputs = Session(Store(work / "store")).inputs(build_case(task, work), "solve")
    resolved = inputs.resolved
    mesh = deployed_mesh(resolved, inputs.upstream["mesh"]).mesh
    fields = case_fields(
        resolved, read_fields(resolved), inputs.upstream["charge"], mesh, measures=AXISYMMETRIC
    )
    distance = wall_distance_field(resolved, mesh, order=AXISYMMETRIC.element_order)
    top = ladder(resolved, mesh, AXISYMMETRIC, distance, fields)[-1]
    state = ngs.GridFunction(top.model.space(mesh, top.boundaries))
    names = [each.name for each in top.model.fields]
    # Smooth, unequal and of the double layer's size: no solution of any model.
    r, z = ngs.x, ngs.y
    values = {
        POTENTIAL: -1.5 * ngs.exp((r - 2.0) / 0.9) * ngs.exp(-z * z / 20.0) + 0.05 * z,
        concentration_field_name("Na+"): 1.0
        + 3.0 * ngs.exp((r - 2.0) / 0.8) * ngs.exp(-z * z / 25.0)
        + 0.02 * z,
        concentration_field_name("Cl-"): 1.0
        - 0.7 * ngs.exp((r - 2.0) / 1.1) * ngs.exp(-z * z / 30.0)
        - 0.01 * z,
    }
    for name, component in zip(names, state.components, strict=True):
        if name in values:
            component.Set(
                values[name], definedon=mesh.Materials(".*" if name == POTENTIAL else "electrolyte")
            )
    return (
        ModelSolution(
            model=top.model,
            space=state.space,
            state=state,
            wall_distance_nm=distance,
            solid_fraction=top.solve_kwargs["solid_fraction"],
            solid_fraction_gradient=top.solve_kwargs["solid_fraction_gradient"],
        ),
        mesh,
    )


def _bound(solution: ModelSolution) -> kernel.Context:
    model = transport_model(solution)
    return model.context(
        solution.space.mesh,
        AXISYMMETRIC,
        trial={each.name: solution.component(each.name) for each in model.fields},
        wall_distance_nm=solution.wall_distance_nm,
        solid_fraction=solution.solid_fraction,
        solid_fraction_gradient=solution.solid_fraction_gradient,
    )


def _band_points(mesh: Mesh, count: int) -> list[tuple[float, float]]:
    # Element centroids in the half of the transition band that lies in the lumen. A difference
    # that straddles a line of the solid fraction's grid is wrong, so the median is held.
    import numpy as np

    found = []
    for element in mesh.Materials("electrolyte").Elements():
        corners = np.array([mesh[vertex].point for vertex in element.vertices])
        r, z = corners.mean(axis=0)
        if 2.0 - 0.5 * BAND_NM + 0.005 < r < 1.995 and abs(z) < 2.5:
            found.append((float(r), float(z)))
    generator = np.random.default_rng(5)
    return [found[index] for index in generator.permutation(len(found))[:count]]


def _difference(value: Expression, mesh: Mesh, r: float, z: float, h: float) -> tuple[float, float]:
    return (
        (value(mesh(r + h, z)) - value(mesh(r - h, z))) / (2.0 * h),
        (value(mesh(r, z + h)) - value(mesh(r, z - h))) / (2.0 * h),
    )


def flux_check(work: Path) -> dict[str, float]:
    """Compare C's assembled flux with ``mu~_i c~_i grad(mu~_i)``, the gradient by differences.

    The potential differenced is the one the spread is measured by, so the check binds the
    measure to the operator across the blend band.
    """
    import numpy as np

    solution, mesh = _manufactured("C", work)
    context = _bound(solution)
    model = transport_model(solution)
    slots = {
        slot.species: slot
        for slot in coupled_slots(model.species, [each.name for each in model.fields], None, ())
        if slot.family == kernel.FLUX
    }
    points = _band_points(mesh, 200)
    worst: dict[str, float] = {}
    for name, potential in excess_potentials(solution).items():
        flux = kernel.contributions(context.terms, slots[name], context)
        carried = context.trial.coefficients.mobility(name) * solution.concentration(name)
        errors = []
        for r, z in points:
            here = mesh(r, z)
            assembled = np.array(flux(here))
            expected = carried(here) * np.array(_difference(potential, mesh, r, z, 1.0e-5))
            errors.append(float(np.linalg.norm(assembled - expected) / np.linalg.norm(expected)))
        worst[name] = float(np.median(errors))
        log.info("flux of %s: median %.2e, worst %.2e", name, np.median(errors), max(errors))
    return worst


def force_check(work: Path) -> dict[str, float]:
    """Compare C's assembled dielectric force with ``S sum_i mu~_i^diel grad(c~_i)`` over the lumen.

    The force of C_S is compared too: it must miss the composition's, or the check sees nothing.
    """
    import ngsolve as ngs

    found: dict[str, float] = {}
    for model_name in ("C", "C_S"):
        solution, mesh = _manufactured(model_name, work)
        context = _bound(solution)
        coefficients = context.trial.coefficients
        field = ngs.grad(solution.potential)
        squared = ngs.InnerProduct(field, field)
        permittivity = coefficients.relative_permittivity()
        expected = ngs.CF((0.0, 0.0))
        for name in transport_model(solution).species:
            concentration = solution.concentration(name)
            dielectric = (
                -squared
                * (1.0 - solution.solid_fraction)
                * permittivity.Diff(concentration)
                / (2.0 * coefficients.screening)
            )
            expected = expected + coefficients.screening * dielectric * ngs.grad(concentration)
        ionic = -coefficients.screening * coefficients.ionic_charge_density() * field
        assembled = kernel.force_density(context, context.trial) - ionic
        lumen = mesh.Materials("electrolyte")

        missed, whole = (
            AXISYMMETRIC.integrate(ngs.InnerProduct(value, value), mesh, definedon=lumen) ** 0.5
            for value in (assembled - expected, expected)
        )
        found[model_name] = missed / whole
        log.info("force of %s: relative L2 difference %.2e", model_name, found[model_name])
    return found


OPERATOR = {"flux": flux_check, "force": force_check}
"""The checks on the operator, by the name of their job."""


def _relative(value: float, reference: float) -> float:
    return abs(value - reference) / abs(reference)


def main() -> None:
    """Run every check and write ``results/checks.json`` and ``results/checks.txt``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--job", choices=sorted({*MODELS, *OPERATOR}))
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    given.work.mkdir(parents=True, exist_ok=True)
    if given.job in OPERATOR:
        found = OPERATOR[given.job](given.work / f"store-{given.job}")
        (given.work / f"{given.job}.json").write_text(json.dumps(found), encoding="utf-8")
        return
    if given.job is not None:
        solve_one(given.job, given.work)
        return

    solved = _pooled(given.work, given.jobs)
    flux, force = solved.pop("flux"), solved.pop("force")

    lines = ["Checks on solves: K1, 0.1 M, +50 mV from zero bias, the working mesh, tolerance 1e-8"]
    passed = True
    compared = []
    for title, model, reference in PAIRS:
        one, other = solved[model], solved[reference]
        problem = one.get("error") or other.get("error")
        entry: dict[str, Any] = {"check": title, "error": problem}
        if problem is None:
            entry["relative"] = {name: _relative(one[name], other[name]) for name in QUANTITIES}
            entry["passed"] = max(entry["relative"].values()) <= TOLERANCE
        else:
            entry["passed"] = False
        passed &= entry["passed"]
        compared.append(entry)
        shown = problem or ", ".join(f"{k} {v:.2e}" for k, v in entry["relative"].items())
        lines.append(f"  {'pass' if entry['passed'] else 'FAIL'}  {title}: {shown}")
    lines.append("Checks on the operator: K2, a manufactured state, no solve")
    flux_passed = max(flux.values()) <= OPERATOR_TOLERANCE
    force_passed = force["C"] <= 1.0e-10 and force["C_S"] > 1.0e-2
    lines.append(
        f"  {'pass' if flux_passed else 'FAIL'}  C's flux is mu_i c_i grad(mu~_i), the measure's "
        f"potential differenced: median {', '.join(f'{k} {v:.2e}' for k, v in flux.items())}"
    )
    lines.append(
        f"  {'pass' if force_passed else 'FAIL'}  C's dielectric force is sum_i mu_i^diel "
        f"grad(c_i): {force['C']:.2e}; C_S's differs by {force['C_S']:.2e}"
    )
    passed &= flux_passed and force_passed
    lines.append(f"All checks {'pass' if passed else 'DO NOT pass'}.")
    for line in lines:
        log.info(line)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (RESULTS / "checks.json").write_text(
        json.dumps({"solved": solved, "compared": compared, "flux": flux, "force": force}, indent=1)
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
