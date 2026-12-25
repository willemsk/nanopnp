"""A second calculation of Spike 2b's marks, and how its classes stand up to a random error.

Imports nothing of ``score.py`` and enters no mark. The trials were written after the scores were
seen, so they are exploratory. Run from the repository's root::

    uv run python <folder>/recheck.py    # to results/recheck.txt
"""

from __future__ import annotations

import csv
import logging
import math
from collections import Counter, defaultdict
from collections.abc import Callable, Sequence
from pathlib import Path
from statistics import fmean, median

import numpy as np
from scipy.stats import spearmanr

log = logging.getLogger("recheck")

RESULTS = Path(__file__).resolve().parent / "results"
KEYS = ("concentration_M", "radius_nm", "thickness_nm", "wall_charge_C_m2")
NAMES = ("V3", "W1", "W2")
REFERENCES = {
    "corrected": ("conductance_unbounded_S", "transport_number_unbounded"),
    "uncorrected": ("conductance_S", "transport_number"),
}
RANGES: dict[str, float] = {"the whole set": 0.0, "1 nm and above": 1.0}
SLACK = 1e-9
TRIALS = 150
# The random error put on each reference value: relative on G, absolute on t+. The first three
# bracket what the ladders and the pilot measured; the last is the brief's reference error on G.
ERRORS = ((0.001, 0.0001), (0.002, 0.0002), (0.003, 0.0005), (0.01, 0.0025))

Row = dict[str, float]


def rows(phase: str, against: str) -> list[Row]:
    """Return each design of a phase with the reference's and every model's values."""
    conductance, transport = REFERENCES[against]

    def read(name: str) -> dict[tuple[float, ...], dict[str, str]]:
        with (RESULTS / name).open(encoding="utf-8", newline="") as source:
            return {
                tuple(float(row[key]) for key in KEYS): row
                for row in csv.DictReader(source)
                if row["phase"] == phase and row.get("scored", "yes") == "yes"
            }

    solved, predicted = read("reference.csv"), read("rom.csv")
    found = []
    for key, model in predicted.items():
        bulk = float(model["V0_G_S"])
        row = dict(zip(("c", "R", "L", "q"), key, strict=True))
        row |= {"G": float(solved[key][conductance]), "t": float(solved[key][transport])}
        row |= {"bulk": bulk, "index": float(model["index_G"])}
        for name in NAMES:
            # Nine figures, so that values equal but for rounding tie.
            row[f"{name} G"] = float(model[f"{name}_G_S"])
            row[f"{name} G/V0"] = float(f"{row[f'{name} G'] / bulk:.9g}")
            row[f"{name} t"] = float(f"{float(model[f'{name}_t_plus']):.9g}")
        found.append(row)
    return found


def rho(first: Sequence[float], second: Sequence[float]) -> float:
    """Return SciPy's Spearman correlation."""
    return float(spearmanr(first, second).statistic)


def _error(observable: str, values: Sequence[float]) -> float:
    return 0.005 if observable == "t" else 0.01 * median(abs(value) for value in values)


def _best(designs: Sequence[Row], truth: Callable[[Row], float], kind: str) -> list[Row]:
    ordered = sorted((truth(row) for row in designs), reverse=True)
    last = ordered[math.ceil(len(ordered) / 10) - 1]
    return [row for row in designs if truth(row) >= last - _error(kind, ordered)]


def judge(designs: Sequence[Row], name: str) -> tuple[str, list[str], list[str]]:
    """Return the model's numbers, the marks it misses and the best designs it loses on M4."""
    truths: dict[str, Callable[[Row], float]] = {
        "G/V0": lambda row: row["G"] / row["bulk"],
        "t": lambda row: row["t"],
    }
    cells: dict[tuple[float, float], list[Row]] = defaultdict(list)
    for row in designs:
        cells[row["c"], row["R"]].append(row)
    shown, missed, lost = [], [], []
    for mark, kind in (("M1", "G/V0"), ("M2", "t")):
        truth = truths[kind]
        pooled = rho([row[f"{name} {kind}"] for row in designs], [truth(row) for row in designs])
        scored = []
        for cell in cells.values():
            values = [truth(row) for row in cell]
            if max(values) - min(values) >= 5.0 * _error(kind, values):
                scored.append(rho([row[f"{name} {kind}"] for row in cell], values))
        shown.append(f"{mark} {pooled:.3f}/{median(scored):.3f}/{min(scored):.3f} ({len(scored)})")
        if pooled < 0.9 - SLACK:
            missed.append(f"{mark} pooled")
        if median(scored) < 0.8 - SLACK:
            missed.append(f"{mark} median")
        if mark == "M1" and min(scored) < 0.5 - SLACK:
            missed.append("M1 floor")
    for number, kind, floor in ((1, "G/V0", False), (2, "t", False), (4, "t", True)):
        truth, recalls, regrets = truths[kind], [], []
        for c in sorted({row["c"] for row in designs}):
            here = [row for row in designs if row["c"] == c]
            half, mine = (median(row[key] for row in here) for key in ("G", f"{name} G"))
            admitted = [row for row in here if not floor or row["G"] >= half]
            guessed = [row for row in here if not floor or row[f"{name} G"] >= mine]
            ordered = sorted(guessed, key=lambda row: -row[f"{name} {kind}"])
            kept = [
                row
                for row in ordered[: math.ceil(3 * len(ordered) / 10)]
                if not floor or row["G"] >= half
            ]
            near = _best(admitted, truth, kind)
            hits = sum(any(row is other for other in kept) for row in near)
            values = [truth(row) for row in admitted]
            recalls.append(min(1.0, hits / math.ceil(len(admitted) / 10)))
            top = max((truth(row) for row in kept), default=min(values))
            regrets.append((max(values) - top) / (max(values) - min(values)))
            lost += [
                f"{c:g} M, R {row['R']:g}, L {row['L']:g}, {row['q']:g} C/m2: "
                f"G {row['G'] / half:.3f} of the reference's median, "
                f"{row[f'{name} G'] / mine:.3f} of the model's"
                for row in near
                if number == 4 and not any(row is other for other in kept)
            ]
        shown.append(f"M4.{number} {fmean(recalls):.2f}, {max(regrets):.3f}")
        if fmean(recalls) < 0.9 - SLACK or max(regrets) > 0.05 + SLACK:
            missed.append(f"M4 objective {number}")
    truth = truths["G/V0"]
    values = [truth(row) for row in designs]
    gain = rho([row[f"{name} G/V0"] for row in designs], values)
    gain -= rho([row["index"] for row in designs], values)
    shown.append(f"M5 {gain:+.3f}")
    if gain < 0.03 - SLACK:
        missed.append("M5")
    return "  ".join(shown), missed, lost


def trials(designs: Sequence[Row]) -> list[str]:
    """Return how often each model misses no mark with a random error on every reference value."""
    lines = []
    for on_g, on_t in ERRORS:
        rng = np.random.default_rng(2)
        held: Counter[tuple[str, str]] = Counter()
        why: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        for _ in range(TRIALS):
            g, t = rng.normal(0.0, on_g, len(designs)), rng.normal(0.0, on_t, len(designs))
            noisy = [
                {**row, "G": row["G"] * (1.0 + x), "t": row["t"] + y}
                for row, x, y in zip(designs, g, t, strict=True)
            ]
            for title, least in RANGES.items():
                within = [row for row in noisy if row["R"] >= least]
                for name in NAMES:
                    _, missed, _ = judge(within, name)
                    held[title, name] += not missed
                    why[title, name].update(missed)
        for title in RANGES:
            for name in NAMES:
                reasons = ", ".join(f"{mark} {n}" for mark, n in why[title, name].most_common(3))
                lines.append(
                    f"error of {on_g:.1%} on G, {on_t:g} on t+, {title}, {name}: no mark missed "
                    f"in {held[title, name]} of {TRIALS}" + (f" ({reasons})" if reasons else "")
                )
    return lines


def main() -> None:
    """Write the second calculation and the trials to ``results/recheck.txt``."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for against in REFERENCES:
        designs = rows("factorial", against)
        for title, least in RANGES.items():
            for name in NAMES:
                shown, missed, lost = judge([row for row in designs if row["R"] >= least], name)
                lines.append(f"{against}, {title}, {name}: {shown}  misses: {missed or 'none'}")
                lines += [f"    loses {design}" for design in lost if against == "corrected"]
        for c in (0.06, 0.2):
            here = [row for row in rows("block", against) if row["c"] == c]
            g, t = [row["G"] / row["bulk"] for row in here], [row["t"] for row in here]
            found = [
                f"{name} {rho([row[f'{name} G/V0'] for row in here], g):.3f} and "
                f"{rho([row[f'{name} t'] for row in here], t):.3f}"
                for name in NAMES
            ]
            lines.append(f"{against}, the block at {c:g} M, G/V0 and t+: {'; '.join(found)}")
    lines += trials(rows("factorial", "corrected"))
    (RESULTS / "recheck.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


if __name__ == "__main__":
    main()
