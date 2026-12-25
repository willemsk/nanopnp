"""Run spike 5b's solves, one process a setup and one thread a process, and log the core-hours."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lab import (
    RESULTS,
    Setup,
    Walk,
    bias_path,
    charge_path,
    require_one_thread,
    reversal_path,
    store_of,
    write_points,
)

from nanopnp import Store

log = logging.getLogger("spike5b.run")

SALTS_M = (0.1, 1.0)
BIASES_V = (-0.15, 0.15)
REST_MESHES = ("level4", "level3", "working")
COMPARED = ("S", "C+", "A")
STABILISED = ("slcw", "sl")
P_WALLS_NM = (0.2, 0.4, 0.8)
P_CHARGE_C_M2 = -0.05

HOURS = RESULTS / "core-hours.csv"
"""One row per setup: its wall and processor seconds, the solves and the measures together."""


def _p(wall_h_nm: float, charge: float, model: str, mode: str) -> Setup:
    return Setup("p", 0.5, f"wall-{wall_h_nm:g}", model, mode, charge)


def groups(pinned: tuple[float, float] | None) -> Mapping[str, Sequence[Setup]]:
    """Return the setups of each group, the dearest first so that the pool ends together.

    ``pinned`` is the pilot's configuration, a wall size in nm and a wall charge in C/m^2.
    """
    modes = (*STABILISED, "none")
    rescue = []
    if pinned is not None:
        rescue = [_p(*pinned, model, mode) for model in ("S", "C+") for mode in modes]
        # The pilot has A under the other two modes.
        rescue.append(_p(*pinned, "A", "sl"))
    return {
        "pilot-bias": [_p(wall, P_CHARGE_C_M2, "A", mode) for wall in P_WALLS_NM for mode in modes],
        # A on the program's own wall distance, where its gate accepts it: the ruling's comparison.
        "p-own": [
            Setup("p-own", 0.5, f"wall-{wall:g}", "A", "none", P_CHARGE_C_M2)
            for wall in P_WALLS_NM[:2]
        ],
        "path": [Setup("k1", salt, "working", model) for model in COMPARED for salt in SALTS_M],
        "rest": [
            Setup("k1", salt, mesh, model)
            for mesh in REST_MESHES[:2]
            for model in COMPARED
            for salt in SALTS_M
        ],
        "u": [Setup("u", salt, "working", model) for model in COMPARED for salt in SALTS_M],
        "k3": [Setup("k3", 1.0, "working", model) for model in COMPARED],
        "bias": [
            _p(wall, P_CHARGE_C_M2, model, mode)
            for wall in P_WALLS_NM
            for model in ("S", "C+")
            for mode in modes
        ],
        "rescue": rescue,
        # T4's, run by themselves with ``--jobs 1`` and in a work folder of their own.
        "timed": [
            each
            for mode in ("none", "slcw")
            for model in COMPARED
            for each in (
                Setup("k1", 0.1, "working", model, mode),
                _p(P_WALLS_NM[0], P_CHARGE_C_M2, model, mode),
            )
        ],
        "rest-modes": [
            Setup("k1", salt, mesh, model, mode)
            for mesh in REST_MESHES
            for model in COMPARED
            for mode in STABILISED
            for salt in SALTS_M
        ],
    }


def walk_setup(setup: Setup, store: Store, group: str) -> Walk:
    """Solve a setup's path in its group and return it."""
    # The timed group records the solves alone: nothing measured on a state is read from it.
    walk = Walk(setup, store, measure=group != "timed")
    if setup.case in ("p", "p-own"):
        charge_path(walk)
    elif setup.case == "k3":
        reversal_path(walk)
    elif setup.case == "u":
        bias_path(walk, (0.05,))
    else:
        # The rest marks and the modes' rest need zero bias alone; N1 needs the whole path.
        reach = {"rest": (), "rest-modes": (), "timed": (0.05,)}
        bias_path(walk, reach.get(group, BIASES_V))
    return walk


def _timed(setup: Setup, work: Path, act: Callable[[], Walk]) -> None:
    wall, cpu = time.perf_counter(), time.process_time()
    walk = act()
    write_points(walk.points, work / "records" / f"{setup.name}.json")
    spent = [time.perf_counter() - wall, time.process_time() - cpu]
    (work / "records" / f"{setup.name}.time").write_text(json.dumps(spent), encoding="utf-8")


def log_hours(rows: Sequence[tuple[str, float, float]]) -> None:
    """Append each setup's wall and processor seconds to the tally."""
    fresh = not HOURS.exists()
    HOURS.parent.mkdir(exist_ok=True)
    with HOURS.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        if fresh:
            writer.writerow(["setup", "wall_s", "cpu_s"])
        writer.writerows((name, f"{wall:.1f}", f"{cpu:.1f}") for name, wall, cpu in rows)


def pinned_configuration(work: Path) -> tuple[float, float] | None:
    """Return the configuration the pilot pinned, or None where it pinned none or has not run."""
    found = work / "pinned.json"
    if not found.exists():
        return None
    pinned = json.loads(found.read_text(encoding="utf-8"))["pinned"]
    return None if pinned is None else (float(pinned[0]), float(pinned[1]))


def main() -> None:
    """Run the groups asked for, or one setup in this process."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--groups", nargs="+", default=[])
    parser.add_argument("--group")
    parser.add_argument("--setup")
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    known = groups(pinned_configuration(given.work))
    if given.setup is not None:
        setup = next(each for each in known[given.group] if each.name == given.setup)
        store = store_of(setup, given.work)
        _timed(setup, given.work, lambda: walk_setup(setup, store, given.group))
        return

    records, logs = given.work / "records", given.work / "logs"
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    writing = threading.Lock()

    def one(chosen: tuple[str, str]) -> None:
        group, name = chosen
        if (records / f"{name}.json").exists():
            log.info("%s is recorded already", name)
            return
        command = [sys.executable, __file__, "--work", str(given.work)]
        command += ["--group", group, "--setup", name]
        with (logs / f"{name}.log").open("w", encoding="utf-8") as stream:
            code = subprocess.run(command, stdout=stream, stderr=stream, check=False).returncode
        if code != 0:
            log.error("%s ended with exit code %d; its log says why", name, code)
            return
        wall, cpu = json.loads((records / f"{name}.time").read_text(encoding="utf-8"))
        with writing:
            log_hours([(name, wall, cpu)])
        log.info("%s took %.0f s, %.0f s of processor time", name, wall, cpu)

    chosen = [(group, each.name) for group in given.groups for each in known[group]]
    with ThreadPoolExecutor(given.jobs) as pool:
        list(pool.map(one, chosen))


if __name__ == "__main__":
    main()
