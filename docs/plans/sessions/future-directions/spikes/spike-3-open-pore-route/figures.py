"""The figures of Spike 3, drawn from its result tables."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from blocked_pore import (
    CONDITIONS,
    HALF_LENGTH_NM,
    POSITIONS_NM,
    RATIOS,
    RESULTS,
    Condition,
    conditions_at,
    read_table,
)
from compare import CURRENT_ROUTES, FORCE_ROUTES, Tables
from marks import landscape
from matplotlib.axes import Axes
from matplotlib.figure import Figure

mpl.use("Agg")

INK, MUTED, GRID, LUMEN = "#191919", "#666666", "#e4e4e4", "#f4f4f4"
FIRST, SECOND = "#257de0", "#f47230"


def _frame(axes: Axes) -> None:
    axes.axvspan(-HALF_LENGTH_NM, HALF_LENGTH_NM, color=LUMEN, zorder=0)
    axes.axhline(0.0, color=GRID, linewidth=1.0, zorder=1)
    axes.tick_params(colors=MUTED, labelsize=7, length=2)
    axes.set_xticks([-14, -6.5, 0, 6.5, 14], ["-14", "-6.5", "0", "6.5", "14"])
    for side in ("top", "right"):
        axes.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axes.spines[side].set_color(GRID)


def _curves(axes: Axes, curves: Sequence[tuple[str, Sequence[float], str, str]]) -> None:
    for label, values, colour, marker in curves:
        axes.plot(
            POSITIONS_NM,
            values,
            color=colour,
            marker=marker,
            markersize=3.0,
            linewidth=1.5,
            label=label,
            solid_capstyle="round",
        )


def _finish(figure: Figure, axes: Axes, title: str, x: str, y: str, path: Path) -> None:
    handles, labels = axes.get_legend_handles_labels()
    figure.legend(
        handles,
        labels,
        loc="upper right",
        ncols=len(labels),
        frameon=False,
        fontsize=8,
        labelcolor=INK,
    )
    figure.suptitle(title, x=0.01, ha="left", fontsize=10, color=INK)
    figure.supxlabel(x, fontsize=8, color=MUTED)
    figure.supylabel(y, fontsize=8, color=MUTED)
    figure.savefig(path, dpi=130, facecolor="white")
    plt.close(figure)


def draw_landscapes(tables: Tables, ratios: Sequence[float], path: Path) -> None:
    """Draw every landscape: the ratios down, the conditions across, one scale to a row."""
    figure, grid = plt.subplots(
        len(ratios),
        len(CONDITIONS),
        figsize=(10.0, 1.7 * len(ratios) + 0.8),
        sharex=True,
        sharey="row",
        layout="constrained",
        squeeze=False,
    )
    for row, ratio in enumerate(ratios):
        for column, condition in enumerate(CONDITIONS):
            axes = grid[row, column]
            if condition not in conditions_at(ratio):
                axes.set_axis_off()
                axes.text(0.5, 0.5, "left out", ha="center", color=MUTED, fontsize=8)
                axes.set_title(condition.label, fontsize=8, color=MUTED)
                continue
            _frame(axes)
            curves = [("reference", "F", INK, "o")]
            curves += [
                (name, name, colour, marker)
                for name, colour, marker in zip(
                    FORCE_ROUTES, (FIRST, SECOND), ("s", "^"), strict=True
                )
            ]
            _curves(
                axes,
                [
                    (label, landscape(POSITIONS_NM, tables.curve(ratio, condition, name)), *style)
                    for label, name, *style in curves
                ],
            )
            if row == 0:
                axes.set_title(condition.label, fontsize=8, color=MUTED)
            if column == 0:
                axes.set_ylabel(f"ratio {ratio:g}", fontsize=8, color=INK)
    _finish(
        figure,
        grid[0, 0],
        "Energy landscapes",
        "position of the sphere, nm (the lumen is shaded)",
        "energy from -14 nm, kT",
        path,
    )


def draw_blockades(tables: Tables, ratios: Sequence[float], path: Path) -> None:
    """Draw the blockade against the position, one panel to a ratio, at one condition."""
    condition = Condition(0.05, -4.0)
    figure, grid = plt.subplots(
        1, len(ratios), figsize=(10.0, 2.6), sharex=True, layout="constrained", squeeze=False
    )
    for axes, ratio in zip(grid[0], ratios, strict=True):
        _frame(axes)
        reference = [
            100.0 * float(tables.reference(ratio, condition, z)["blockade"]) for z in POSITIONS_NM
        ]
        routes = [
            [100.0 * float(tables.route(ratio, condition, z)[name]) for z in POSITIONS_NM]
            for name in CURRENT_ROUTES
        ]
        _curves(
            axes,
            [
                ("reference", reference, INK, "o"),
                (CURRENT_ROUTES[0], routes[0], FIRST, "s"),
                (CURRENT_ROUTES[1], routes[1], SECOND, "^"),
            ],
        )
        axes.set_title(f"ratio {ratio:g}", fontsize=8, color=INK)
    _finish(
        figure,
        grid[0, 0],
        f"Current blockade at {condition.label}",
        "position of the sphere, nm (the lumen is shaded)",
        "blockade, %",
        path,
    )


def main() -> None:
    """Draw both figures from the tables."""
    tables = Tables(read_table(RESULTS / "reference.csv"), read_table(RESULTS / "routes.csv"))
    judged = [ratio for ratio in RATIOS if not tables.aborted(ratio, conditions_at(ratio))]
    draw_landscapes(tables, judged, RESULTS / "landscapes.png")
    draw_blockades(tables, judged, RESULTS / "blockades.png")


if __name__ == "__main__":
    main()
