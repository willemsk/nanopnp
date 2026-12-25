"""Draw spike 5a's two figures from ``results/runs.csv``: the spreads and the rest norms."""

from __future__ import annotations

import csv
import math
from typing import TYPE_CHECKING

from lab import MESHES, RESULTS

if TYPE_CHECKING:
    from collections.abc import Sequence

    from matplotlib.axes import Axes

INK, SECOND, GRID = "#191919", "#666666", "#e4e4e4"

STYLE = {
    "A": ("#257de0", "o"),
    "C": ("#f47230", "s"),
    "E": ("#00b894", "^"),
    "C_S": ("#6a4ce2", "D"),
    "B": ("#ee7fac", "v"),
}
"""Each model's colour and marker, the same in both figures."""

LEVELS = ("level1", "level2", "level3", "level4")

Rows = dict[tuple[str, float, str, str], dict[str, str]]


def _rest_rows() -> Rows:
    with (RESULTS / "runs.csv").open(encoding="utf-8") as stream:
        return {
            (row["case"], float(row["concentration_M"]), row["mesh"], row["model"]): row
            for row in csv.DictReader(stream)
            if float(row["bias_V"]) == 0.0 and row["status"] == "ok"
        }


def _line(axes: Axes, rows: Rows, case: str, salt: float, model: str, column: str) -> None:
    levels = [level for level in LEVELS if (case, salt, level, model) in rows]
    sizes = [float(MESHES[level][1]) for level in levels]
    values = [float(rows[(case, salt, level, model)][column]) for level in levels]
    colour, marker = STYLE[model]
    axes.plot(
        sizes,
        values,
        color=colour,
        marker=marker,
        markersize=7,
        markeredgecolor="white",
        linewidth=2,
        label=model.replace("C_S", "C$_S$"),
    )


def _finish(axes: Axes, title: str, sizes: Sequence[float]) -> None:
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.invert_xaxis()
    axes.set_xticks(sizes, [f"{size:g}" for size in sizes])
    axes.minorticks_off()
    axes.set_title(title, fontsize=9, color=INK, loc="left")
    axes.grid(axis="y", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(colors=SECOND, labelsize=8, length=0)
    for side in ("top", "right", "left"):
        axes.spines[side].set_visible(False)
    axes.spines["bottom"].set_color(GRID)
    axes.set_xlabel("Wall element size (nm), finer to the right", fontsize=8, color=SECOND)


def main() -> None:
    """Write ``results/spread.png`` and ``results/rest-norm.png``."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = _rest_rows()
    figure, panels = plt.subplots(1, 4, figsize=(11, 3.2), sharey=True)
    places = [("k1", 0.1), ("k1", 1.0), ("k2", 0.1), ("k2", 1.0)]
    for axes, (case, salt) in zip(panels, places, strict=True):
        for model in ("A", "E", "C"):
            _line(axes, rows, case, salt, model, "spread Na+")
        axes.axhline(0.01, color=SECOND, linewidth=1.5, linestyle=(0, (6, 4)), zorder=1)
        sizes = [float(MESHES[level][1]) for level in (LEVELS if case == "k1" else LEVELS[2:])]
        _finish(axes, f"{case.upper()}, {salt:g} M", sizes)
    panels[1].text(0.2, 0.0105, "S1's ceiling, 0.01", fontsize=8, color=SECOND)
    panels[0].set_ylabel("Spread of Na⁺ potential (RT)", fontsize=8, color=SECOND)
    handles, labels = panels[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper right", ncols=3, frameon=False, fontsize=9)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    figure.savefig(RESULTS / "spread.png", dpi=150)
    plt.close(figure)

    figure, panels = plt.subplots(1, 4, figsize=(11, 3.2), sharey=True)
    for axes, (case, salt) in zip(panels, places, strict=True):
        models = ("A", "C", "E", "C_S", "B") if case == "k2" else ("A", "C", "E", "B")
        for model in models:
            _line(axes, rows, case, salt, model, "velocity_l2")
        sizes = [float(MESHES[level][1]) for level in (LEVELS if case == "k1" else LEVELS[2:])]
        _finish(axes, f"{case.upper()}, {salt:g} M", sizes)
    panels[0].set_ylabel("Velocity norm at zero bias (solve's units)", fontsize=8, color=SECOND)
    handles, labels = panels[2].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper right", ncols=5, frameon=False, fontsize=9)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    figure.savefig(RESULTS / "rest-norm.png", dpi=150)
    plt.close(figure)
    if not all(math.isfinite(float(row["velocity_l2"])) for row in rows.values()):
        raise SystemExit("A rest norm is not a finite number.")


if __name__ == "__main__":
    main()
