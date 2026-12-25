"""Run spike 5a's solves, one process a task and one thread a process, and log the core-hours."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import subprocess
import sys
import threading
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lab import PATH_V, RESULTS, Task, require_one_thread, timed, write_points, write_solid_fraction

log = logging.getLogger("spike5a.run")

SALTS_M = (0.1, 1.0)

REST_LEVELS = ("level4", "level3", "level2", "level1")

HOURS = RESULTS / "core-hours.csv"
"""One row per task: its wall and processor seconds, the solves and the measures together."""


def _tasks() -> Mapping[str, Sequence[Task]]:
    # The dearest first in each group, so that the pool ends together.
    path = [Task("k1", salt, "working", "C", PATH_V) for salt in SALTS_M]
    path += [Task("k1", salt, "working", "A", PATH_V) for salt in SALTS_M]
    shift = [Task("k1", salt, "working", m, PATH_V) for m in ("C_D", "B", "E") for salt in SALTS_M]
    rest = [
        Task("k1", salt, level, model)
        for level in REST_LEVELS
        for model in ("C", "B", "A", "E")
        for salt in SALTS_M
    ]
    band = [
        Task("k2", salt, level, model)
        for level in REST_LEVELS[:2]
        for model in ("C", "C_S", "B", "A", "E")
        for salt in SALTS_M
    ]
    unequal = [
        Task("k3", 1.0, mesh, model)
        for model in ("C", "B", "A", "E")
        for mesh in ("level3", "working")
    ]
    return {
        "path": path,
        "shift": shift,
        "rest": rest,
        "k2": band,
        "k3": unequal,
        "log": [Task("k1", 0.1, "working", "C_L", (0.0, 0.05))],
        # Under the sharp split C_S adds nothing C does not: one path shows the two are one model.
        "cs": [Task("k1", 0.1, "working", "C_S", (0.0, 0.05))],
    }


def _solve(name: str, work: Path) -> None:
    task = next(each for group in _tasks().values() for each in group if each.name == name)
    points, wall, cpu = timed(task, work)
    write_points(points, work / "records" / f"{name}.json")
    (work / "records" / f"{name}.time").write_text(json.dumps([wall, cpu]), encoding="utf-8")


def _log_hours(rows: Sequence[tuple[str, float, float]]) -> None:
    fresh = not HOURS.exists()
    HOURS.parent.mkdir(exist_ok=True)
    with HOURS.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        if fresh:
            writer.writerow(["task", "wall_s", "cpu_s"])
        writer.writerows((name, f"{wall:.1f}", f"{cpu:.1f}") for name, wall, cpu in rows)


def main() -> None:
    """Run the groups asked for, or one task in this process."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--groups", nargs="+", choices=sorted(_tasks()), default=[])
    parser.add_argument("--task")
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    if given.task is not None:
        _solve(given.task, given.work)
        return

    records, logs = given.work / "records", given.work / "logs"
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    write_solid_fraction(given.work / "fields")
    writing = threading.Lock()

    def one(name: str) -> None:
        if (records / f"{name}.json").exists():
            log.info("%s is recorded already", name)
            return
        command = [sys.executable, __file__, "--work", str(given.work), "--task", name]
        with (logs / f"{name}.log").open("w", encoding="utf-8") as stream:
            code = subprocess.run(command, stdout=stream, stderr=stream, check=False).returncode
        if code != 0:
            log.error("%s ended with exit code %d; its log says why", name, code)
            return
        wall, cpu = json.loads((records / f"{name}.time").read_text(encoding="utf-8"))
        with writing:
            _log_hours([(name, wall, cpu)])
        log.info("%s took %.0f s, %.0f s of processor time", name, wall, cpu)

    names = [each.name for group in given.groups for each in _tasks()[group]]
    with ThreadPoolExecutor(given.jobs) as pool:
        list(pool.map(one, names))


if __name__ == "__main__":
    main()
