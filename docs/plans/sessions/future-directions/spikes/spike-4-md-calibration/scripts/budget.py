"""Recomputes the plan in T4-hours from Stage 0's timings and applies the brief's order of drops.

``budget.py single`` counts one job at a time on a GPU, and ``budget.py paired`` two at a time under
NVIDIA's MPS, at the summed speed of the pair, where a pair of that box was timed. A third word,
``use``, writes that mode's speeds to ``results/speeds.json``, from which the costs are counted.
``budget.py L4`` counts the pairs on an L4 and in compute units, by the parent session's ruling 2.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from drive import RESULTS, UNITS, load

LIMIT_H = 100.0
# Nanoseconds of each box, production and settling, from the brief's table; equilibration apart.
LENGTH_NS = {
    ("M", "water"): 30.6,
    ("O", "water"): 30.6,
    ("M", "b1"): 201.0,
    ("O", "b1"): 201.0,
    ("M", "b01"): 201.0,
    ("O", "b01"): 201.0,
    ("M", "large"): 20.2,
    ("M", "stress"): 15.6,
    ("M", "wall"): 153.0,
}
WALL_EQUILIBRATION_NS = 3 * 2.0 + 3 * 0.35
START_H = 0.03  # a job's own start: building, compiling the kernels, writing its result


def speed(name: str) -> float | None:
    """Return a timing job's sampled speed in ns/day."""
    path = RESULTS / "jobs" / f"{name}.json"
    if not path.exists():
        return None
    return float(json.loads(path.read_text())["found"]["sampled_ns_per_day"])


def speeds(paired: bool) -> dict[tuple[str, str], float]:
    """Return the ns/day that one GPU turns out on each box."""
    found = {}
    for model, system in LENGTH_NS:
        value = speed(f"again-{model}-{system}") or speed(f"time-{model}-{system}")
        if value is None:
            raise SystemExit(f"{model} {system} is not timed yet")
        found[model, system] = value
    if paired:
        for system, box in (("b1", "b1"), ("b01", "b01"), ("wall", "wall-W1")):
            both = [speed(f"mps{k}-{box}") for k in (0, 1)]
            if None not in both:
                gain = sum(x for x in both if x) / found["M", system]
                for model in ("M", "O"):
                    if (model, system) in found:
                        found[model, system] *= gain
                if system == "b1":  # the water's box is as small
                    found["M", "water"] *= gain
                    found["O", "water"] *= gain
    return found


def on_l4() -> dict[tuple[str, str], float]:
    """Return the ns/day of an L4 with two jobs, from the L4's own timings of each kind of box."""
    gain = {}
    for system, box in (("b1", "b1"), ("b01", "b01"), ("wall", "wall-W1")):
        l4, t4 = (sum(speed(f"{g}{k}-{box}") or 0.0 for k in (0, 1)) for g in ("L4-mps", "mps"))
        gain[system] = l4 / t4
    gain["water"] = gain["stress"] = gain["b1"]  # as small a box, and not timed on the L4
    gain["large"] = (speed("time-L4-large") or 0.0) / (speed("time-M-large") or 1.0)
    return {box: value * gain[box[1]] for box, value in speeds(True).items()}


def main() -> None:
    """Print the plan, box by box, and what the drops leave of it."""
    paired = sys.argv[1] != "single"
    l4 = sys.argv[1] == "L4"
    fast = on_l4() if l4 else speeds(paired)
    hours = {f"{m} {s}": LENGTH_NS[m, s] / fast[m, s] * 24 for m, s in LENGTH_NS}
    pieces = {"water": 6, "b1": 20, "b01": 20, "large": 2, "stress": 3, "wall": 15}
    hours["starts"] = START_H * sum(pieces.values()) / (2 if paired else 1)
    boxes = [("M", s) for s in ("water", "b1", "b01", "large")]
    boxes += [("O", s) for s in ("water", "b1", "b01")]
    hours["equilibration"] = sum(2.0 / fast[box] * 24 for box in boxes)
    hours["equilibration"] += WALL_EQUILIBRATION_NS / fast["M", "wall"] * 24
    if l4:
        units = {name: value * UNITS["L4"] for name, value in hours.items()}
        units["spent"] = load()["units"]
        for name, value in units.items():
            print(f"{name:20s} {hours.get(name, 0.0):7.2f} h {value:7.2f} units")
        print(f"{'total':20s} {sum(hours.values()):7.2f} h {sum(units.values()):7.2f} units")
        rates = {f"{m}-{s}": v for (m, s), v in fast.items()}
        plan = {"ns_per_day": rates, "l4_hours": hours, "units": units}
        (RESULTS / "plan-L4.json").write_text(json.dumps(plan, indent=1) + "\n")
        return
    spent = load().get("t4_hours", 0.0)
    hours["Stage 0, spent and still planned"] = max(3.0, spent + 2.8)
    total = sum(hours.values())
    for name, value in hours.items():
        print(f"{name:36s} {value:7.2f} h")
    print(f"{'total':36s} {total:7.2f} T4-hours")
    third = hours["M wall"] / 3 + WALL_EQUILIBRATION_NS / 3 / fast["M", "wall"] * 24
    large = hours["M large"] + 2.0 / fast["M", "large"] * 24
    for name, value in (("the 8 nm run", large), ("W2", third), ("Green-Kubo", hours["M stress"])):
        if total <= LIMIT_H:
            break
        total -= value
        print(f"drop {name:31s} {-value:7.2f} h, leaving {total:.2f}")
    Path(RESULTS / f"plan-{'paired' if paired else 'single'}.json").write_text(
        json.dumps(
            {"ns_per_day": {f"{m}-{s}": v for (m, s), v in fast.items()}, "hours": hours}, indent=1
        )
        + "\n"
    )

    if sys.argv[2:] == ["use"]:
        rates = {f"{m}-{s}": v / 24 for (m, s), v in fast.items()}
        (RESULTS / "speeds.json").write_text(
            json.dumps({"mode": sys.argv[1], "ns_per_t4_hour": rates}, indent=1) + "\n"
        )


if __name__ == "__main__":
    main()
