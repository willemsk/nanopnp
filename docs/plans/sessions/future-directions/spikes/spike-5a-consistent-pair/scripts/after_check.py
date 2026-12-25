"""Answer the independent check, after the verdict and outside every mark.

``--solve`` adds a fifth level to K1 for A, C and E at zero bias and writes
``results/after-check.csv``. ``--source`` splits the body force at rest of C and E into a gradient
and the part out of equilibrium, ``-S sum_i c~_i grad(mu~_i)``. It writes how much of that part
lies beside the mouths' rims, and the flow it drives alone, to ``results/after-check-source.csv``.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Any

from lab import (
    HALF_LENGTH_NM,
    RADIUS_NM,
    RESULTS,
    Task,
    build_case,
    require_one_thread,
    solution_of,
    timed,
    write_points,
)
from score import _flat

from nanopnp import Session, Store
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel
from nanopnp.physics.coupled import coupled_slots
from nanopnp.physics.registry import transport_model

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression
    from nanopnp.physics.interface import ModelSolution

log = logging.getLogger("spike5a.after_check")

RIM_NM = 0.05
"""The check's distance from a rim."""

SOLVES = [Task("k1", salt, "level5", model) for model in ("C", "E", "A") for salt in (0.1, 1.0)]

SOURCES = [
    *(Task("k1", s, f"level{n}", m) for n in (5, 4, 3) for m in ("C", "E") for s in (0.1, 1.0)),
    *(Task("k2", salt, level, "C") for level in ("level4", "level3") for salt in (0.1, 1.0)),
]


def _stored(task: Task, stores: list[Path]) -> ModelSolution:
    for work in stores:
        session = Session(Store(work / "store"))
        if not (work / "records" / f"{task.name}.json").exists():
            continue
        swept = session.sweep(
            build_case(task, work), axis="boundary_conditions.bias_V", values=[0.0], origin=0
        )
        return solution_of(session.open(swept.rows[0]["directory"]))
    raise SystemExit(f"No store holds {task.name}. Run scripts/run.py, or --solve, first.")


def _forces(solution: ModelSolution) -> tuple[Expression, Expression]:
    # The part out of equilibrium, and the whole force the model assembles. c~_i grad(mu~_i) is the
    # flux bracket without the advection, over the mobility, for a model whose relation is exact on
    # the mobility.
    model = transport_model(solution)
    context = model.context(
        solution.space.mesh,
        AXISYMMETRIC,
        trial={each.name: solution.component(each.name) for each in model.fields},
        wall_distance_nm=solution.wall_distance_nm,
        solid_fraction=solution.solid_fraction,
        solid_fraction_gradient=solution.solid_fraction_gradient,
    )
    terms = tuple(term for term in context.terms if term.name != "Advection")
    coefficients = context.trial.coefficients
    total = None
    for slot in coupled_slots(model.species, [each.name for each in model.fields], None, ()):
        if slot.family != kernel.FLUX:
            continue
        bracket = kernel.contributions(terms, slot, context)
        part = bracket / coefficients.mobility(str(slot.species))
        total = part if total is None else total + part
    whole = kernel.force_density(context, context.trial)
    return (
        (-coefficients.screening * total).Compile(realcompile=False),
        whole.Compile(realcompile=False),
    )


def _driven_norms(solution: ModelSolution, forces: tuple[Expression, ...]) -> list[float]:
    # The Stokes flow of each force at the solution's viscosity, on the solution's own mesh, space
    # and boundary conditions. The whole force's must give the rest norm back.
    import ngsolve as ngs

    mesh = solution.space.mesh
    model = transport_model(solution)
    fluid = mesh.Materials(model.fluid)
    velocity = ngs.VectorH1(
        mesh, order=2, dirichlet="wall|membrane", dirichletx="axis", definedon=fluid
    )
    space = velocity * ngs.H1(mesh, order=1, definedon=fluid)
    (u, p), (v, q) = space.TnT()
    functions = {each.name: solution.component(each.name) for each in model.fields}
    viscosity = model.coefficients(
        model.concentration_variables(functions), solution.wall_distance_nm
    ).viscosity()

    def strain(w: Expression) -> Expression:
        return 0.5 * (ngs.grad(w) + ngs.grad(w).trans)

    def divergence(w: Expression) -> Expression:
        return ngs.Trace(ngs.grad(w)) + w[0] / ngs.x

    form = ngs.BilinearForm(space)
    form += AXISYMMETRIC.volume(
        2.0 * viscosity * (ngs.InnerProduct(strain(u), strain(v)) + u[0] * v[0] / ngs.x**2)
        - p * divergence(v)
        - q * divergence(u),
        singular=True,
        definedon=fluid,
    )
    form.Assemble()
    inverse = form.mat.Inverse(space.FreeDofs(), inverse="umfpack")
    flow = ngs.GridFunction(space)
    moved = flow.components[0]
    norms = []
    for force in forces:
        load = ngs.LinearForm(space)
        load += AXISYMMETRIC.volume(force * v, definedon=fluid)
        load.Assemble()
        flow.vec.data = inverse * load.vec
        squared = ngs.InnerProduct(moved, moved)
        norms.append(math.sqrt(AXISYMMETRIC.integrate(squared, mesh, definedon=fluid)))
    return norms


def source_of(task: Task, stores: list[Path]) -> dict[str, Any]:
    """Return where one stored solution's force out of equilibrium lies and what it drives."""
    import ngsolve as ngs

    solution = _stored(task, stores)
    mesh = solution.space.mesh
    fluid = mesh.Materials(transport_model(solution).fluid)
    force, assembled = _forces(solution)
    squared = ngs.InnerProduct(force, force)
    height = ngs.IfPos(ngs.y, ngs.y, -ngs.y) - HALF_LENGTH_NM
    near = ngs.IfPos(RIM_NM**2 - (ngs.x - RADIUS_NM) ** 2 - height**2, 1.0, 0.0)
    whole = AXISYMMETRIC.integrate(squared, mesh, definedon=fluid)
    speed = ngs.InnerProduct(solution.velocity, solution.velocity)
    driven, given_back = _driven_norms(solution, (force, assembled))
    return {
        "case": task.case,
        "concentration_M": task.concentration_M,
        "mesh": task.mesh,
        "model": task.model,
        "norm of the force out of equilibrium": math.sqrt(whole),
        "share within 0.05 nm of a rim": AXISYMMETRIC.integrate(
            near * squared, mesh, definedon=fluid
        )
        / whole,
        "norm of the flow it drives": driven,
        "norm of the flow the whole force drives": given_back,
        "rest norm": math.sqrt(AXISYMMETRIC.integrate(speed, mesh, definedon=fluid)),
    }


def _pooled(given: argparse.Namespace, tasks: list[Task], action: str) -> list[Any]:
    folder = given.work / f"after-check-{action}"
    folder.mkdir(parents=True, exist_ok=True)

    def one(task: Task) -> Any:  # noqa: ANN401 - a record
        command = [sys.executable, __file__, "--work", str(given.work), "--runs", str(given.runs)]
        with (folder / f"{task.name}.log").open("w", encoding="utf-8") as stream:
            subprocess.run(
                [*command, f"--{action}", "--task", task.name],
                stdout=stream,
                stderr=stream,
                check=True,
            )
        return json.loads((folder / f"{task.name}.json").read_text(encoding="utf-8"))

    with ThreadPoolExecutor(given.jobs) as pool:
        return list(pool.map(one, tasks))


def _write(rows: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()})


def main() -> None:
    """Solve the fifth level, or locate the force out of equilibrium."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="this script's own store")
    parser.add_argument("--runs", type=Path, required=True, help="the store of scripts/run.py")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--task")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--solve", action="store_true")
    action.add_argument("--source", action="store_true")
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    name, tasks = ("solve", SOLVES) if given.solve else ("source", SOURCES)
    if given.task is None:
        rows = _pooled(given, tasks, name)
        if given.solve:
            _write(rows, RESULTS / "after-check.csv")
        else:
            _write(rows, RESULTS / "after-check-source.csv")
        return
    task = next(each for each in tasks if each.name == given.task)
    if given.solve:
        points, wall, cpu = timed(task, given.work)
        write_points(points, given.work / "records" / f"{task.name}.json")
        row = {
            "measured": "after the verdict, outside every mark",
            **_flat(points[0].row()),
            "cpu_s": cpu,
            "wall_s": wall,
        }
    else:
        row = source_of(task, [given.runs, given.work])
    folder = given.work / f"after-check-{name}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{task.name}.json").write_text(json.dumps(row, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
