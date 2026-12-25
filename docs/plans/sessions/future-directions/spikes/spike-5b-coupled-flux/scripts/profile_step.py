"""Where one Newton step's time goes, for A, C+ and S on K1 at 0.1 M and +50 mV.

It reads the states that ``run.py --groups timed`` stored and solves nothing. It runs alone.
"""

from __future__ import annotations

import argparse
import logging
import statistics
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

from lab import MODELS, RESULTS, Setup, Walk, bias_path, require_one_thread, solution_of, store_of
from run import COMPARED
from score import write_table

from nanopnp.numerics.linear import DEFAULT_SOLVER, build_solver
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel
from nanopnp.physics.coupled import coupled_slots
from nanopnp.physics.registry import transport_model

if TYPE_CHECKING:
    from nanopnp.physics.interface import ModelSolution

log = logging.getLogger("spike5b.profile")

REPEATS = 5


def _median(act: Callable[[], object]) -> float:
    spent = []
    for _ in range(REPEATS):
        started = time.perf_counter()
        act()
        spent.append(time.perf_counter() - started)
    return float(statistics.median(spent))


def _slot_forms(solution: ModelSolution) -> list[tuple[str, Any]]:
    import ngsolve as ngs

    model: Any = transport_model(solution)
    space, state = solution.space, solution.state
    names = [each.name for each in model.fields]

    def by_name(functions: Any) -> dict[str, Any]:  # noqa: ANN401 - NGSolve's own types
        return dict(zip(names, functions, strict=True))

    context = model.context(
        space.mesh,
        AXISYMMETRIC.at_order(model.order),
        trial=by_name(space.TrialFunction()),
        tests=by_name(space.TestFunction()),
        lagged=by_name(state.components),
        wall_distance_nm=solution.wall_distance_nm,
    )
    slots = coupled_slots(model.species, names, None, ())
    forms = []
    for name, integral in kernel.integrals(context.terms, slots, context):
        form = ngs.BilinearForm(space)
        form += integral
        forms.append((name, form))
    return forms


def profile(solution: ModelSolution) -> dict[str, float]:
    """Return the median seconds of each part of a step on a converged state."""
    model: Any = transport_model(solution)
    space, state, residual = solution.space, solution.state, solution.residual
    assert residual is not None
    right, direction = state.vec.CreateVector(), state.vec.CreateVector()
    found = {"linearise": _median(lambda: residual.AssembleLinearization(state.vec))}
    found["residual"] = _median(lambda: residual.Apply(state.vec, right))
    solver = build_solver(DEFAULT_SOLVER, space)
    free = space.FreeDofs()
    found["factor_and_solve"] = _median(lambda: solver.solve(residual.mat, right, direction, free))
    gates, _ = model.gates(space.mesh, state, AXISYMMETRIC.at_order(model.order))

    def check() -> None:
        for gate in gates:
            gate.check()

    found["gates"] = _median(check)
    for name, form in _slot_forms(solution):
        family = name.split(":")[0]
        key = family if family in ("flux", "streamline", "crosswind", kernel.FORCE) else "other"
        spent = _median(lambda form=form: form.AssembleLinearization(state.vec))  # type: ignore[misc]
        found[f"slot {key}"] = found.get(f"slot {key}", 0.0) + spent
    return found


def main() -> None:
    """Profile every model under both timed modes and write ``results/profile.csv``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("nanopnp").setLevel(logging.WARNING)
    rows = []
    columns = ("linearise", "residual", "factor_and_solve", "gates")
    slots = ("flux", "streamline", "crosswind", kernel.FORCE, "other")
    for mode in ("none", "slcw"):
        for model in reversed(COMPARED):
            assert model in MODELS
            setup = Setup("k1", 0.1, "working", model, mode)
            # The store holds both points already, so this walks no solve.
            walk = Walk(setup, store_of(setup, given.work), measure=False)
            bias_path(walk, (0.05,))
            last = walk.points[-1]
            assert last.result is not None
            found = profile(solution_of(last.result))
            row = {"model": model, "mode": mode, **{name: found[name] for name in columns}}
            row |= {f"slot {name}": found.get(f"slot {name}") for name in slots}
            rows.append(row)
            log.info("%s", row)
    write_table(rows, RESULTS / "profile.csv")


if __name__ == "__main__":
    main()
