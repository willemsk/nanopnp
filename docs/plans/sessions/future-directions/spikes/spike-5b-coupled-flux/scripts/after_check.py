"""Confirm the independent check's numbers, and write T4's raw step times, after the marks.

``--act rescue`` solves P at two more of the brief's candidate configurations. ``--act repeat``
runs T4's timed solves once more, one at a time. ``--act tables`` writes what the folders hold to
new files of ``results/``. It changes no table that the marks or the report's tables were read from.
"""

from __future__ import annotations

import argparse
import logging
import multiprocessing
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from lab import RESULTS, Setup, Walk, read_points, require_one_thread, store_of, write_points
from run import COMPARED, STABILISED, groups, walk_setup
from score import write_table

log = logging.getLogger("spike5b.after_check")

CONFIGURATIONS = ((1.0, -0.16), (1.2, -0.12))
"""The second and third of the brief's candidates: a wall size in nm and a charge in C/m^2."""


def rescue_setups() -> list[Setup]:
    """Return every model under both modes at :data:`CONFIGURATIONS`."""
    return [
        Setup("p", 0.5, f"wall-{wall_h_nm:g}", model, mode, charge)
        for wall_h_nm, charge in CONFIGURATIONS
        for mode in STABILISED
        for model in COMPARED
    ]


def solve(setup: Setup, work: Path, group: str) -> str:
    """Solve one setup's path in a process of its own and record it."""
    require_one_thread()
    record = work / "records" / f"{setup.name}.json"
    if not record.exists():
        walk: Walk = walk_setup(setup, store_of(setup, work), group)
        write_points(walk.points, record)
    return setup.name


def run(setups: Sequence[Setup], work: Path, group: str, jobs: int) -> None:
    """Solve the setups, ``jobs`` at a time, each in a fresh process."""
    fresh = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(jobs, mp_context=fresh, max_tasks_per_child=1) as pool:
        for done in [pool.submit(solve, setup, work, group) for setup in setups]:
            log.info("%s is recorded", done.result())


def rescue_rows(work: Path) -> list[dict[str, Any]]:
    """Return one row for each point of the added rescues."""
    return [
        {
            "wall_h_nm": float(row["mesh"].removeprefix("wall-")),
            "model": row["model"],
            "mode": row["mode"],
            "last_wall_charge_C_m2": float(row["setup"].split("charge")[1].split("-")[0]) * -1.0,
            "wall_charge_C_m2": row["wall_charge_C_m2"],
            "bias_V": row["bias_V"],
            "status": row["status"],
            "iterations": row.get("iterations"),
            "error": row.get("error"),
        }
        for row in read_points(work / "records")
    ]


def step_rows(folders: Sequence[Path]) -> list[dict[str, Any]]:
    """Return one row for each Newton step of each run of T4's timed solves.

    A solve's step 1 carries the building of its form, and T4's medians leave it out.
    """
    return [
        {
            "run": number,
            "case": row["case"],
            "mesh": row["mesh"],
            "mode": row["mode"],
            "model": row["model"],
            "wall_charge_C_m2": row["wall_charge_C_m2"],
            "bias_V": row["bias_V"],
            "step": step,
            "seconds": seconds,
        }
        for number, folder in enumerate(folders, start=1)
        for row in read_points(folder / "records")
        for step, seconds in enumerate(row["step_seconds"], start=1)
    ]


def main() -> None:
    """Run what is asked for."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescue", type=Path, help="the work folder of the added rescues")
    parser.add_argument("--timed", type=Path, help="the work folder of T4's timed runs")
    parser.add_argument("--repeat", type=Path, help="the work folder of T4's repeat")
    parser.add_argument("--act", choices=("rescue", "repeat", "tables"), required=True)
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    if given.act == "rescue":
        run(rescue_setups(), given.rescue, "rescue", jobs=4)
    elif given.act == "repeat":
        run(groups(None)["timed"], given.repeat, "timed", jobs=1)
    else:
        write_table(rescue_rows(given.rescue), RESULTS / "after-check-rescue.csv")
        write_table(step_rows([given.timed, given.repeat]), RESULTS / "after-check-step-times.csv")


if __name__ == "__main__":
    main()
