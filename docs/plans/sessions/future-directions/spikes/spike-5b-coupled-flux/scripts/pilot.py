"""Spike 5b's pilot on A alone: the bias of the current on P, then the pinned configuration.

It runs before C+ or S is solved on P. ``run.py --groups pilot-bias`` solves its first half.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from lab import RESULTS, Setup, Walk, charge_path, require_one_thread, store_of, write_points
from run import P_CHARGE_C_M2, P_WALLS_NM, log_hours

log = logging.getLogger("spike5b.pilot")

CANDIDATES = ((1.0, -0.12), (1.0, -0.16), (1.2, -0.12), (1.2, -0.16), (1.5, -0.16))
"""The brief's, a wall size in nm and a wall charge in C/m^2, in its order."""

MODES = ("none", "slcw")


def _setup(wall_h_nm: float, charge: float, mode: str) -> Setup:
    return Setup("p", 0.5, f"wall-{wall_h_nm:g}", "A", mode, charge)


def _read(work: Path, setup: Setup) -> list[dict[str, Any]]:
    path = work / "records" / f"{setup.name}.json"
    rows: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    return rows


def _solve(work: Path, setup: Setup) -> None:
    import time

    wall, cpu = time.perf_counter(), time.process_time()
    walk = Walk(setup, store_of(setup, work))
    charge_path(walk)
    write_points(walk.points, work / "records" / f"{setup.name}.json")
    spent = (setup.name, time.perf_counter() - wall, time.process_time() - cpu)
    (work / "records" / f"{setup.name}.time").write_text(json.dumps(spent[1:]), encoding="utf-8")


def _candidate(work: Path, wall_h_nm: float, charge: float) -> dict[str, Any]:
    # The two modes of one candidate at once, each in a process of its own.
    def one(mode: str) -> None:
        setup = _setup(wall_h_nm, charge, mode)
        if (work / "records" / f"{setup.name}.json").exists():
            return
        command = [sys.executable, __file__, "--work", str(work), "--mode", mode]
        command += ["--candidate", str(wall_h_nm), str(charge)]
        with (work / "logs" / f"{setup.name}.log").open("w", encoding="utf-8") as stream:
            subprocess.run(command, stdout=stream, stderr=stream, check=True)
        wall, cpu = json.loads((work / "records" / f"{setup.name}.time").read_text("utf-8"))
        log_hours([(setup.name, wall, cpu)])

    with ThreadPoolExecutor(len(MODES)) as pool:
        list(pool.map(one, MODES))
    plain, stabilised = (_read(work, _setup(wall_h_nm, charge, mode)) for mode in MODES)
    last = plain[-1]
    gated = last["status"] == "aborted" and last["error"].startswith("GateViolationError")
    return {
        "wall_h_nm": wall_h_nm,
        "wall_charge_C_m2": charge,
        "none": last["status"],
        "none_at": f"{last['wall_charge_C_m2']:g} C/m2, {1000 * last['bias_V']:g} mV",
        "none_error": last.get("error", "")[:200],
        "slcw": stabilised[-1]["status"],
        "slcw_iterations": sum(row.get("iterations", 0) for row in stabilised),
        "serves": gated and stabilised[-1]["status"] == "ok",
    }


def biases(work: Path) -> list[dict[str, Any]]:
    """Return A's bias of the current under each mode at each wall size."""
    rows = []
    for wall in sorted(P_WALLS_NM, reverse=True):
        found = {
            mode: _read(work, _setup(wall, P_CHARGE_C_M2, mode))[-1]
            for mode in ("none", "sl", "slcw")
        }
        if any(each["status"] != "ok" for each in found.values()):
            raise SystemExit(f"A aborts on P at {wall:g} nm: {found}")
        plain = found["none"]
        for mode in ("sl", "slcw"):
            rows.append(
                {
                    "wall_h_nm": wall,
                    "elements": plain["elements"],
                    "mode": mode,
                    "current_none_A": plain["current_A"],
                    "current_A": found[mode]["current_A"],
                    "bias_of_current": abs(found[mode]["current_A"] / plain["current_A"] - 1.0),
                    "route_disagreement": found[mode]["route_disagreement"],
                    "route_disagreement_none": plain["route_disagreement"],
                    "least_wall_distance_nm": plain["wall_distance"]["minimum_nm"],
                }
            )
    return rows


def main() -> None:
    """Score the bias, then try the candidates in order until one serves."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--candidate", type=float, nargs=2)
    parser.add_argument("--mode", choices=MODES)
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    if given.candidate is not None:
        wall_h_nm, charge = given.candidate
        _solve(given.work, _setup(wall_h_nm, charge, given.mode))
        return
    lines = ["The pilot, on A alone: P at 0.5 M and +50 mV", "", "Bias of the current:"]
    found = biases(given.work)
    for row in found:
        lines.append(
            f"  wall {row['wall_h_nm']:g} nm  {row['mode']:5s} "
            f"{100 * row['bias_of_current']:6.3f} %  ({row['current_none_A']:.6e} A under none; "
            f"routes differ by {row['route_disagreement']:.1e})"
        )
    lines += ["", "The pinned configuration:"]
    tried, pinned = [], None
    for wall_h_nm, charge in CANDIDATES:
        tried.append(_candidate(given.work, wall_h_nm, charge))
        last = tried[-1]
        lines.append(
            f"  ({wall_h_nm:g} nm, {charge:g} C/m2): none {last['none']} at {last['none_at']}; "
            f"slcw {last['slcw']} in {last['slcw_iterations']} iterations"
        )
        if last["serves"]:
            pinned = (wall_h_nm, charge)
            break
    lines.append(f"Pinned: {pinned if pinned else 'none; T2 is not testable'}")
    (given.work / "pinned.json").write_text(json.dumps({"pinned": pinned}), encoding="utf-8")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "pilot.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for name, rows in (("pilot-bias.csv", found), ("pilot-candidates.csv", tried)):
        with (RESULTS / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    log.info("\n".join(lines))


if __name__ == "__main__":
    main()
