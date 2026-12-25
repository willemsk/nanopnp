"""Locate what is left at rest: a diagnosis outside the brief's marks, on their stored solutions.

It splits each spread into the lumen's core's mean and the rest, and gives the share of the
velocity's squared norm within 0.5 nm of the two mouths' rims.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

from lab import (
    HALF_LENGTH_NM,
    RADIUS_NM,
    RESULTS,
    Task,
    _core_weight,
    build_case,
    excess_potentials,
    require_one_thread,
    solution_of,
)

from nanopnp import Session, Store
from nanopnp.numerics.measures import AXISYMMETRIC

RIM_NM = 0.5

TASKS = [
    Task(case, salt, level, model)
    for case in ("k1", "k2")
    for salt in (0.1, 1.0)
    for level in ("level3", "level4")
    for model in ("A", "C", "E")
]


def located(task: Task, work: Path) -> dict[str, Any]:
    """Return one stored solution's split spreads and the rims' share of its flow."""
    import ngsolve as ngs

    session = Session(Store(work / "store"))
    swept = session.sweep(
        build_case(task, work), axis="boundary_conditions.bias_V", values=[0.0], origin=0
    )
    row = swept.rows[0]
    if not row["cached"]:
        raise SystemExit(f"{task.name} is not in the store. Run scripts/run.py first.")
    solution = solution_of(session.open(row["directory"]))
    mesh = solution.space.mesh
    lumen, weight = mesh.Materials("electrolyte"), _core_weight()

    def core(value: Any) -> float:  # noqa: ANN401 - an NGSolve expression
        return AXISYMMETRIC.integrate(weight * value, mesh, definedon=lumen)

    volume = core(ngs.CF(1.0))
    found: dict[str, Any] = {
        "case": task.case,
        "concentration_M": task.concentration_M,
        "mesh": task.mesh,
        "model": task.model,
    }
    for ion, value in excess_potentials(solution).items():
        mean = core(value) / volume
        found[f"mean {ion}"] = mean
        found[f"about the mean {ion}"] = math.sqrt(core((value - mean) ** 2) / volume)
    height = ngs.IfPos(ngs.y, ngs.y, -ngs.y) - HALF_LENGTH_NM
    distance = (ngs.x - RADIUS_NM) ** 2 + height**2
    speed = ngs.InnerProduct(solution.velocity, solution.velocity)
    near = AXISYMMETRIC.integrate(ngs.IfPos(RIM_NM**2 - distance, 1.0, 0.0) * speed, mesh)
    found["rims' share of the squared velocity"] = near / AXISYMMETRIC.integrate(speed, mesh)
    return found


def main() -> None:
    """Write ``results/rims.csv``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=3)
    given = parser.parse_args()
    require_one_thread()
    with ProcessPoolExecutor(given.jobs) as pool:
        rows = list(pool.map(partial(located, work=given.work), TASKS))
    with (RESULTS / "rims.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()})
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
