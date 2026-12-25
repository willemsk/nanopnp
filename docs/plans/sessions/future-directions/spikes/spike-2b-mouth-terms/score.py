"""The marks of Spike 2b: each 1D model's ranking against the 2D reference, and the verdicts.

A copy of ``spike2/score.py``, changed for the six things its brief names and nothing else.
Reads ``results/reference.csv`` and ``results/rom.csv`` and writes the report's tables to the
standard output as Markdown. Run from the repository's root, after ``terms.py evaluate`` and
``reference.py collect``::

    uv run python <folder>/score.py
    uv run python <folder>/score.py --figures
    uv run python <folder>/score.py --series    # the diagnosis, which enters no mark
"""

from __future__ import annotations

import argparse
import csv
import logging
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import designs
import numpy as np
import terms
from numpy.typing import NDArray
from scipy.stats import rankdata

log = logging.getLogger("score")

RESULTS = Path(__file__).resolve().parent / "results"
Array = NDArray[np.float64]
Flags = NDArray[np.bool_]

VARIANTS = terms.NAMES
MODELS = ("V0", "index", *VARIANTS)
OBSERVABLES = ("G/V0", "t+", "Q")

# The three limits of the pilot, the reference error from then on: relative to the median
# magnitude of the designs compared for G and Q, absolute for t+.
RELATIVE_ERROR = {"G/V0": 0.01, "Q": 0.03}
TRANSPORT_ERROR = 0.005

# The two references: corrected to an unbounded reservoir, which gives the verdict, and as solved.
REFERENCES = {
    "corrected": ("conductance_unbounded_S", "transport_number_unbounded"),
    "uncorrected": ("conductance_S", "transport_number"),
}
TOLERANCE = 1e-9  # on each limit of the marks
ADMITTED_SHARE = 0.8  # of a model's own median, in the fourth objective beside the marks

SEED = 2
RESAMPLES = 2000
TIE_BREAKS = 1000


@dataclass(frozen=True)
class Table:
    """The designs of the factorial, one entry each, and every model's value of each observable."""

    concentration_M: Array
    radius_nm: Array
    thickness_nm: Array
    charge_C_m2: Array
    feasible: Flags
    reference: dict[str, Array]
    models: dict[str, dict[str, Array]]
    lumen_share: dict[str, Array]


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def _tidy(values: Array) -> Array:
    # Nine figures, so that values equal but for rounding tie, as the uncharged pores of V1 do.
    return np.array([float(f"{value:.9g}") for value in values])


def load(against: str = "corrected", phase: str = "factorial") -> Table:
    """Read the two files and join them design by design, on one of the two references."""
    conductance, transport = REFERENCES[against]
    keys = ("concentration_M", "radius_nm", "thickness_nm", "wall_charge_C_m2")

    def key(row: dict[str, str]) -> tuple[float, ...]:
        return tuple(float(row[name]) for name in keys)

    solved = {
        key(row): row
        for row in _read(RESULTS / "reference.csv")
        if row["phase"] == phase and row["scored"] == "yes"
    }
    predicted = [row for row in _read(RESULTS / "rom.csv") if row["phase"] == phase]
    rows = [(solved[key(row)], row) for row in predicted]
    if len(solved) != len(predicted):
        raise ValueError(f"{len(solved)} reference designs for {len(predicted)} predictions.")

    def reference(name: str) -> Array:
        return np.array([float(solve[name]) if solve[name] else math.nan for solve, _ in rows])

    def model(name: str) -> Array:
        return np.array([float(found[name]) for _, found in rows])

    bulk = model("V0_G_S")
    models = {
        name: {
            "G": model(f"{name}_G_S"),
            "G/V0": _tidy(model(f"{name}_G_S") / bulk),
            "t+": _tidy(model(f"{name}_t_plus")),
            "Q": _tidy(model(f"{name}_Q_m3_s")),
        }
        for name in ("V0", *VARIANTS)
    }
    # The index states no conductance, so the last objective admits its designs on V0's.
    models["index"] = {
        "G": bulk,
        "G/V0": model("index_G"),
        "t+": model("index_t_plus"),
        "Q": model("index_Q"),
    }
    return Table(
        concentration_M=model("concentration_M"),
        radius_nm=model("radius_nm"),
        thickness_nm=model("thickness_nm"),
        charge_C_m2=model("wall_charge_C_m2"),
        feasible=np.array([solve["status"] == "ok" for solve, _ in rows]),
        reference={
            "G": reference(conductance),
            "G/V0": reference(conductance) / bulk,
            "t+": reference(transport),
            "Q": reference("eof_m3_s"),
        },
        models=models,
        lumen_share={name: model(f"{name}_lumen_share") for name in ("V0", *VARIANTS)},
    )


def reference_error(observable: str, values: Array) -> float:
    """Return the reference error over the designs compared, whose values are given."""
    if observable == "t+":
        return TRANSPORT_ERROR
    return RELATIVE_ERROR[observable] * float(np.median(np.abs(values)))


def spearman(first: Array, second: Array) -> float:
    """Return Spearman's rho with average ranks for ties; NaN where one is constant."""
    a, b = rankdata(first), rankdata(second)
    a, b = a - a.mean(), b - b.mean()
    scale = math.sqrt(float(a @ a) * float(b @ b))
    return float(a @ b) / scale if scale > 0.0 else math.nan


def compared(table: Table, observable: str, within: Flags) -> Flags:
    """Return the designs a measure on ``observable`` reads: the flow leaves out zero charge."""
    chosen = within & table.feasible
    return chosen & (table.charge_C_m2 != 0.0) if observable == "Q" else chosen


Turned = tuple[str, float, float]  # a cell by its observable, concentration and radius


@dataclass(frozen=True)
class Cell:
    """One concentration and one radius on one observable.

    ``turned`` reverses the rule of five reference errors, to give a class both ways.
    """

    concentration_M: float
    radius_nm: float
    feasible: int
    ratio: float
    rho: dict[str, float]
    turned: bool = False

    @property
    def scored(self) -> bool:
        """Whether ten designs are feasible and the range is five reference errors or more."""
        return self.feasible >= 10 and (self.ratio >= 5.0) != self.turned


def cells(table: Table, observable: str, within: Flags, turned: Turned | None = None) -> list[Cell]:
    """Return every cell of the range judged, each model's rho in it."""
    found = []
    for c in np.unique(table.concentration_M[within]):
        for radius in np.unique(table.radius_nm[within]):
            here = within & (table.concentration_M == c) & (table.radius_nm == radius)
            chosen = compared(table, observable, here)
            values = table.reference[observable][chosen]
            ratio = (
                float(np.ptp(values)) / reference_error(observable, values) if values.size else 0.0
            )
            rho = {
                name: spearman(table.models[name][observable][chosen], values) if values.size else 0
                for name in MODELS
            }
            here_turned = turned == (observable, float(c), float(radius))
            found.append(Cell(float(c), float(radius), int(chosen.sum()), ratio, rho, here_turned))
    return found


def coverage(
    table: Table, within: Flags, turned: Turned | None = None
) -> tuple[bool, dict[str, int], int]:
    """Return whether the range may be judged, the scored cells per observable, and the cells."""
    counts, judged, total = {}, True, 0
    for observable in OBSERVABLES:
        found = cells(table, observable, within, turned)
        scored = [cell for cell in found if cell.scored]
        counts[observable], total = len(scored), len(found)
        if observable == "Q":
            continue
        judged &= len(scored) >= 0.8 * len(found)
        for level in ("concentration_M", "radius_nm"):
            judged &= {getattr(cell, level) for cell in scored} == {
                getattr(cell, level) for cell in found
            }
    return judged, counts, total


@dataclass(frozen=True)
class Outcome:
    """A filter's recall and regret on one objective at one concentration."""

    concentration_M: float
    recall: float
    regret: float


OBJECTIVES = (
    ("largest G/V0", "G/V0", False),
    ("largest t+", "t+", False),
    ("largest Q", "Q", False),
    ("largest t+ at G >= median", "t+", True),
)


def _tenths(count: int, share: int) -> int:
    return -(-count * share // 10)  # rounded up, in integers


def filtered(
    table: Table,
    model: str,
    observable: str,
    admitted: bool,
    within: Flags,
    share: float = 1.0,
) -> list[Outcome]:
    """Return the filter's outcome at each concentration; ties are averaged over random orders."""
    outcomes = []
    rng = np.random.default_rng(SEED)
    for c in np.unique(table.concentration_M[within]):
        chosen = np.flatnonzero(compared(table, observable, within & (table.concentration_M == c)))
        truth = table.reference[observable][chosen]
        guess = table.models[model][observable][chosen]
        by_reference = by_model = np.ones(chosen.size, dtype=bool)
        if admitted:
            g_reference, g_model = table.reference["G"][chosen], table.models[model]["G"][chosen]
            by_reference = g_reference >= np.median(g_reference)
            by_model = g_model >= share * np.median(g_model)
        allowed = truth[by_reference]
        best = _tenths(allowed.size, 1)
        last = np.sort(allowed)[::-1][best - 1]
        near = by_reference & (truth >= last - reference_error(observable, allowed))
        candidates = np.flatnonzero(by_model)
        keep = _tenths(candidates.size, 3)
        tied = np.unique(guess[candidates]).size < candidates.size
        recalls, regrets = [], []
        for _ in range(TIE_BREAKS if tied else 1):
            shuffled = rng.permutation(candidates) if tied else candidates
            kept = shuffled[np.argsort(-guess[shuffled], kind="stable")][:keep]
            counted = kept[by_reference[kept]]
            recalls.append(min(1.0, int(near[counted].sum()) / best))
            regrets.append(
                float((allowed.max() - truth[counted].max()) / np.ptp(allowed))
                if counted.size
                else 1.0
            )
        outcomes.append(Outcome(float(c), float(np.mean(recalls)), float(np.mean(regrets))))
    return outcomes


def pooled(table: Table, model: str, observable: str, within: Flags) -> float:
    """Return rho over every feasible design of the range."""
    chosen = compared(table, observable, within)
    return spearman(table.models[model][observable][chosen], table.reference[observable][chosen])


def advantage(
    table: Table, model: str, observable: str, within: Flags
) -> tuple[float, float, float]:
    """Return the model's pooled rho less the index's, and its paired bootstrap's 95 % interval."""
    chosen = compared(table, observable, within)
    truth = table.reference[observable][chosen]
    mine, index = (table.models[name][observable][chosen] for name in (model, "index"))
    rng = np.random.default_rng(SEED)
    differences = []
    for _ in range(RESAMPLES):
        drawn = rng.integers(0, truth.size, truth.size)
        differences.append(
            spearman(mine[drawn], truth[drawn]) - spearman(index[drawn], truth[drawn])
        )
    low, high = np.percentile(differences, [2.5, 97.5])
    return spearman(mine, truth) - spearman(index, truth), float(low), float(high)


@dataclass(frozen=True)
class Marks:
    """One model's marks on one range: each mark's numbers and whether it passes."""

    model: str
    numbers: dict[str, str]
    passed: dict[str, bool]

    @property
    def verdict(self) -> str:
        """Return the class the marks reach."""
        if all(self.passed[mark] for mark in ("M1", "M2", "M4", "M6")):
            return "pass" if self.passed["M5"] else "pass without advantage"
        return "fail"


def ranking(
    table: Table, model: str, within: Flags, turned: Turned | None = None
) -> tuple[dict[str, str], dict[str, bool]]:
    """Return the numbers and the passes of M1 to M3, the marks that read cells."""
    numbers, passed = {}, {}
    limits = {"G/V0": ("M1", 0.90, 0.80), "t+": ("M2", 0.90, 0.80), "Q": ("M3", 0.85, 0.70)}
    for observable, (mark, over_all, per_cell) in limits.items():
        rho = pooled(table, model, observable, within)
        scored = [c for c in cells(table, observable, within, turned) if c.scored]
        found = np.array([cell.rho[model] for cell in scored])
        median = float(np.median(found)) if found.size else math.nan
        least = float(np.min(found)) if found.size else math.nan
        numbers[mark] = f"{rho:.3f} / {median:.3f} / {least:.3f}"
        passed[mark] = rho >= over_all - TOLERANCE and median >= per_cell - TOLERANCE
        if mark == "M1":
            passed[mark] &= least >= 0.50 - TOLERANCE
    return numbers, passed


def marks(table: Table, model: str, within: Flags, seconds: float) -> Marks:
    """Return the model's marks on the range."""
    numbers, passed = ranking(table, model, within)
    parts, holds = [], True
    for _, observable, admitted in OBJECTIVES:
        outcomes = filtered(table, model, observable, admitted, within)
        recall = float(np.mean([outcome.recall for outcome in outcomes]))
        regret = max(outcome.regret for outcome in outcomes)
        met = recall >= 0.90 - TOLERANCE and regret <= 0.05 + TOLERANCE
        parts.append(f"{recall:.2f}, {regret:.3f}")
        if observable != "Q":
            holds &= met
    numbers["M4"], passed["M4"] = "; ".join(parts), holds
    if model in VARIANTS:
        for mark, observable in (("M5", "G/V0"), ("M5 on t+", "t+"), ("M5 on Q", "Q")):
            difference, low, high = advantage(table, model, observable, within)
            numbers[mark] = f"{difference:+.3f} [{low:+.3f}, {high:+.3f}]"
            passed[mark] = difference >= 0.03 - TOLERANCE and low > 0.0
        numbers["M6"], passed["M6"] = f"{1e3 * seconds:.2f} ms", seconds <= 0.050 + TOLERANCE
    return Marks(model, numbers, passed)


def _row(cells_: Sequence[object]) -> str:
    return "| " + " | ".join(str(cell) for cell in cells_) + " |"


def _rule(columns: int) -> str:
    return "|" + "---|" * columns


def marks_table(found: Sequence[Marks]) -> list[str]:
    """Return the marks as Markdown, a failed mark in bold."""
    names = ("M1", "M2", "M3", "M4", "M5", "M5 on t+", "M5 on Q", "M6")
    lines = [_row(["Model", *names]), _rule(len(names) + 1)]
    for entry in found:
        shown = [entry.model]
        for name in names:
            text = entry.numbers.get(name, "—")
            judged = name in entry.passed and entry.model in VARIANTS
            shown.append(f"**{text}**" if judged and not entry.passed[name] else text)
        lines.append(_row(shown))
    return lines


def cell_map(table: Table, observable: str, model: str | None) -> list[str]:
    """Return the map of cells: designs feasible and range over error, or one model's rho."""
    everything = np.ones_like(table.feasible)
    found = cells(table, observable, everything)
    radii = sorted({cell.radius_nm for cell in found})
    lines = [_row(["c₀ (M)", *(f"{radius:g} nm" for radius in radii)]), _rule(len(radii) + 1)]
    for c in sorted({cell.concentration_M for cell in found}):
        shown: list[str] = [f"{c:g}"]
        for cell in found:
            if cell.concentration_M == c:
                text = (
                    f"{cell.feasible}, {cell.ratio:.0f}"
                    if model is None
                    else f"{cell.rho[model]:.2f}"
                )
                shown.append(text if cell.scored else f"({text})")
        lines.append(_row(shown))
    return lines


def error_table(table: Table, within: Flags) -> list[str]:
    """Return each model's log-ratio to the reference, by its own lumen share of the resistance."""
    bins: tuple[tuple[str, Callable[[Array], Flags]], ...] = (
        ("all", lambda share: np.ones_like(share, dtype=bool)),
        ("< 1/3", lambda share: share < 1 / 3),
        ("1/3 to 2/3", lambda share: (share >= 1 / 3) & (share < 2 / 3)),
        ("≥ 2/3", lambda share: share >= 2 / 3),
    )
    lines = [_row(["Model", "Lumen share", "Designs", "G", "t₊", "Q"]), _rule(6)]
    for name in ("V0", *VARIANTS):
        for label, chosen_by in bins:
            chosen = within & table.feasible & chosen_by(table.lumen_share[name])
            shown: list[object] = [name, label, int(chosen.sum())]
            for observable in ("G", "t+", "Q"):
                here = compared(table, observable, chosen)
                ratio = table.models[name][observable][here] / table.reference[observable][here]
                usable = ratio > 0.0
                if not usable.any():
                    shown.append("—")
                    continue
                found = np.log(ratio[usable])
                text = f"{np.median(found):+.3f}, {np.percentile(np.abs(found), 95):.3f}"
                lost = int((~usable).sum())
                shown.append(f"{text} ({lost} of the other sign)" if lost else text)
            lines.append(_row(shown))
    return lines


INK, MUTED, GREY = "#191919", "#666666", "#efefef"
DIVERGING = ("#dc3c3d", GREY, "#2370cd")
SALTS = ("#84b9f3", "#519ced", "#257de0", "#1757ac")


def series_table(table: Table, model: str, charge_C_m2: float) -> list[str]:
    """Return the model's lumen and mouth resistances over the reference's, as Markdown.

    Both follow from ``1/G = a L + b`` through the two thicker membranes; the thinnest tests the
    line. The mouths' share is the reference's at the middle one.
    """
    thin, middle, thick = designs.THICKNESSES_NM

    def line(values: Array, here: Flags) -> tuple[float, float, float]:
        found = dict(zip(table.thickness_nm[here], 1.0 / values[here], strict=True))
        slope = (found[thick] - found[middle]) / (thick - middle)
        mouths = found[middle] - slope * middle
        return slope, mouths, (slope * thin + mouths) / found[thin] - 1.0

    lines = [_row(["c₀ (M)", *(f"{radius:g} nm" for radius in designs.RADII_NM)])]
    lines.append(_rule(len(designs.RADII_NM) + 1))
    bend = 0.0
    for c in designs.CONCENTRATIONS_M:
        shown = [f"{c:g}"]
        for radius in designs.RADII_NM:
            here = (table.concentration_M == c) & (table.radius_nm == radius)
            here &= table.feasible & (table.charge_C_m2 == charge_C_m2)
            slope, mouths, off = line(table.reference["G"], here)
            mine = line(table.models[model]["G"], here)
            share = mouths / (slope * middle + mouths)
            shown.append(f"{mine[0] / slope:.2f}, {mine[1] / mouths:.2f} ({share:.2f})")
            bend = max(bend, abs(off))
        lines.append(_row(shown))
    return [
        *lines,
        "",
        f"The reference leaves its line by {bend:.1%} at most at {thin:g} nm.",
    ]


def draw(table: Table) -> None:
    """Draw the map of each cell's rho, and each variant's G/V0 against the reference's."""
    import matplotlib as mpl

    mpl.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    plt.rcParams.update({"font.size": 8, "text.color": INK, "axes.edgecolor": MUTED})
    everything = np.ones_like(table.feasible)
    ramp = LinearSegmentedColormap.from_list("rho", DIVERGING).with_extremes(bad="white")
    shown = ("index", *VARIANTS)
    figure, axes = plt.subplots(3, 4, figsize=(8.4, 6.0), sharex=True, sharey=True)
    for line, observable in zip(axes, OBSERVABLES, strict=True):
        found = cells(table, observable, everything)
        for panel, model in zip(line, shown, strict=True):
            # An unscored cell keeps the surface's colour, so that it reads as absent.
            grid = np.array([cell.rho[model] if cell.scored else math.nan for cell in found])
            grid = grid.reshape(len(designs.CONCENTRATIONS_M), len(designs.RADII_NM))
            panel.pcolormesh(grid, cmap=ramp, vmin=-1, vmax=1, edgecolor="white", linewidth=2)
            for k, cell in enumerate(found):
                value = cell.rho[model]
                panel.text(
                    k % 6 + 0.5,
                    k // 6 + 0.5,
                    f"{value:.2f}" if cell.scored else "-",
                    ha="center",
                    va="center",
                    fontsize=6.5,
                    color="white" if cell.scored and abs(value) > 0.6 else INK,
                )
            panel.set_xticks(np.arange(6) + 0.5, [f"{r:g}" for r in designs.RADII_NM])
            panel.set_yticks(np.arange(4) + 0.5, [f"{c:g}" for c in designs.CONCENTRATIONS_M])
            panel.tick_params(length=0, colors=MUTED)
            panel.spines[:].set_visible(False)
            if observable == OBSERVABLES[0]:
                panel.set_title({"index": "One-line index"}.get(model, model))
        name = {"G/V0": "G / V0", "t+": "t₊", "Q": "Q"}[observable]
        line[0].set_ylabel(f"{name}\nc₀ (M)")
    for panel in axes[-1]:
        panel.set_xlabel("R (nm)")
    title = r"Spearman's $\rho$ against 2D ePNP-NS in each cell (a dash: not scored)"
    figure.suptitle(title, fontsize=9)
    figure.tight_layout()
    figure.savefig(RESULTS / "cells.png", dpi=150)
    plt.close(figure)

    figure, axes = plt.subplots(1, 3, figsize=(8.4, 3.2), sharex=True, sharey=True)
    truth = table.reference["G/V0"]
    ends = [0.8 * np.nanmin(truth), 1.25 * np.nanmax(truth)]
    for panel, model in zip(axes, VARIANTS, strict=True):
        panel.plot(ends, ends, color=MUTED, linewidth=0.8, zorder=1)
        for c, colour in zip(designs.CONCENTRATIONS_M, SALTS, strict=True):
            here = table.feasible & (table.concentration_M == c)
            panel.scatter(
                truth[here],
                table.models[model]["G/V0"][here],
                s=16,
                color=colour,
                edgecolor="white",
                linewidth=0.4,
                label=f"{c:g} M",
                zorder=2,
            )
        panel.set_xscale("log")
        panel.set_yscale("log")
        panel.set_title(model)
        panel.set_xlabel("G / V0, 2D ePNP-NS")
        panel.tick_params(colors=MUTED)
        panel.grid(color=GREY, linewidth=0.6)
        panel.set_axisbelow(True)
        panel.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("G / V0, 1D model")
    axes[0].legend(frameon=False, loc="upper left", handletextpad=0.2, borderpad=0)
    figure.tight_layout()
    figure.savefig(RESULTS / "conductance.png", dpi=150)
    plt.close(figure)


def judge(
    table: Table, within: Flags, seconds: dict[str, float]
) -> tuple[list[str], dict[str, str]]:
    """Return one range's tables against one reference, and each model's class."""
    judged, counts, total = coverage(table, within)
    lines = [
        f"Designs {int(within.sum())}, infeasible {int((within & ~table.feasible).sum())}. "
        f"Cells scored of {total}: "
        + ", ".join(f"{count} on {name}" for name, count in counts.items())
        + f". Coverage: {'met' if judged else 'NOT met'}."
    ]
    found = [marks(table, name, within, seconds.get(name, math.nan)) for name in MODELS]
    lines += ["", *marks_table(found), ""]
    classes = {
        entry.model: entry.verdict if judged else "inconclusive"
        for entry in found
        if entry.model in VARIANTS
    }
    lines += [f"Classes: {', '.join(f'{k} {v}' for k, v in classes.items())}.", ""]
    lines += both_ways(table, within, found, classes)
    lines += ["", "Recall and regret at each concentration:", ""]
    lines += [_row(["Objective", "Model", *(f"{c:g} M" for c in designs.CONCENTRATIONS_M)])]
    lines += [_rule(2 + len(designs.CONCENTRATIONS_M))]
    tolerant = f"{OBJECTIVES[-1][0]}, the model at {ADMITTED_SHARE:g} of its own"
    means = []
    for name, observable, admitted, share in (
        *((*objective, 1.0) for objective in OBJECTIVES),
        (tolerant, "t+", True, ADMITTED_SHARE),
    ):
        for model in MODELS:
            outcomes = filtered(table, model, observable, admitted, within, share)
            shown = [f"{o.recall:.2f}, {o.regret:.3f}" for o in outcomes]
            lines.append(_row([name, model, *shown]))
            if share != 1.0:
                mean = float(np.mean([o.recall for o in outcomes]))
                means.append(f"{model} {mean:.2f}, {max(o.regret for o in outcomes):.3f}")
    lines += ["", f"The last objective, mean recall and largest regret: {'; '.join(means)}."]
    lines += ["", "Errors, median and 95th percentile of the magnitude of ln(model/reference):"]
    return [*lines, "", *error_table(table, within), ""], classes


def both_ways(
    table: Table, within: Flags, found: Sequence[Marks], classes: dict[str, str]
) -> list[str]:
    """Name each cell of four to six reference errors, and any class that turns on it."""
    lines = []
    for observable in ("G/V0", "t+"):
        for cell in cells(table, observable, within):
            if cell.feasible < 10 or not 4.0 <= cell.ratio <= 6.0:
                continue
            turned = (observable, cell.concentration_M, cell.radius_nm)
            judged, _, _ = coverage(table, within, turned)
            changed = []
            for entry in found:
                if entry.model not in VARIANTS:
                    continue
                passed = {**entry.passed, **ranking(table, entry.model, within, turned)[1]}
                other = replace(entry, passed=passed).verdict if judged else "inconclusive"
                if other != classes[entry.model]:
                    changed.append(f"{entry.model} is {other} the other way")
            lines.append(
                f"- The cell at {cell.concentration_M:g} M and {cell.radius_nm:g} nm on "
                f"{observable} spans {cell.ratio:.2f} reference errors and is "
                f"{'scored' if cell.scored else 'not scored'}: "
                f"{', '.join(changed) or 'no class turns on it'}."
            )
    return lines or ["No cell's range lies between four and six reference errors."]


def outside(table: Table) -> list[str]:
    """Return rho on the block outside at each concentration, and which models hold there."""
    if any(row["met"] != "yes" for row in _read(RESULTS / "ladders.csv")):
        return ["NOT RESOLVED: a mesh ladder misses a reference error, so nothing is scored."]
    lines = [_row(["Model", "c₀ (M)", "Feasible", "G/V0", "t₊"]), _rule(5)]
    enough, least = True, dict.fromkeys(MODELS, math.inf)
    for c in np.unique(table.concentration_M):
        chosen = table.feasible & (table.concentration_M == c)
        enough &= int(chosen.sum()) >= 20
        for model in MODELS:
            rho = [
                spearman(table.models[model][o][chosen], table.reference[o][chosen])
                for o in ("G/V0", "t+")
            ]
            least[model] = min(least[model], *(-1.0 if math.isnan(x) else x for x in rho))
            lines.append(_row([model, f"{c:g}", int(chosen.sum()), *(f"{x:.3f}" for x in rho)]))
    holds = [name for name in VARIANTS if least[name] >= 0.80 - TOLERANCE]
    lines += ["", f"Holds outside: {', '.join(holds) or 'none'}."]
    return lines if enough else [*lines, "NOT RESOLVED: fewer than 20 designs are feasible."]


def verdicts(classes: dict[str, dict[str, dict[str, str]]]) -> list[str]:
    """Return each model's verdict on each range, inconclusive where the references differ."""
    lines = [_row(["Range", "Model", *REFERENCES, "Verdict"]), _rule(5)]
    for title, found in classes.items():
        for model in VARIANTS:
            each = [found[against][model] for against in REFERENCES]
            verdict = each[0] if len(set(each)) == 1 else "inconclusive, by the reservoir"
            lines.append(_row([title, model, *each, verdict]))
    return lines


def main() -> None:
    """Score every model on both ranges and print the report's tables."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", action="store_true", help="only draw the report's figures")
    parser.add_argument("--series", action="store_true", help="only print the diagnosis")
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    table = load()
    if options.figures:
        draw(table)
        return
    if options.series:
        for charge in (-0.1, -0.06, 0.0):
            for name in VARIANTS:
                log.info("%s over the reference at %g C/m2: lumen, mouths (share)\n", name, charge)
                log.info("%s\n", "\n".join(series_table(table, name, charge)))
        return
    sample = designs.factorial()
    seconds = {name: terms.seconds_per_evaluation(name, sample) for name in VARIANTS}
    everything = np.ones_like(table.feasible)
    ranges = {"The whole set": everything, "Radii of 1 nm and above": table.radius_nm >= 1.0}
    tables = {against: load(against) for against in REFERENCES}
    lines: list[str] = []
    classes: dict[str, dict[str, dict[str, str]]] = {}
    for title, within in ranges.items():
        classes[title] = {}
        for against, solved in tables.items():
            shown, classes[title][against] = judge(solved, within, seconds)
            lines += [f"## {title}, against the {against} reference", "", *shown]
    lines += ["## The cells, against the corrected reference", ""]
    for observable in OBSERVABLES:
        lines += [f"{observable}: designs feasible and range over reference error", ""]
        lines += [*cell_map(table, observable, None), ""]
        for model in ("index", *VARIANTS):
            lines += [f"{observable}: rho of {model}", "", *cell_map(table, observable, model), ""]
    lines += ["## The block outside", ""]
    for against in REFERENCES:
        lines += [f"Against the {against} reference:", "", *outside(load(against, "block")), ""]
    lines += ["## The verdicts", "", *verdicts(classes)]
    for line in lines:
        log.info(line)


if __name__ == "__main__":
    main()
