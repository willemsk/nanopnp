"""The explainers' figures as their pages show them without a script, drawn from the indexes."""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import partial
from string import ascii_lowercase

from explainer_pages import Table, digits, number, picoamperes, table
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from _figures import common
from nanopnp.plot.style import NOTE, SMALL, TEXT, Palette, label, panel_label, range_axes
from nanopnp.validation.explainer_index import load_index

STUDIES = common.HERE.parents[1] / "explainers"


def figures() -> dict[str, Callable[[Palette], Figure]]:
    """Return a drawing for each study that has an index, so a new one needs no line of code."""
    return {
        f"explainer-{path.stem}": partial(_drawn, path.stem)
        for path in sorted(STUDIES.glob("*.json"))
    }


def _drawn(study: str, palette: Palette) -> Figure:
    index = load_index(STUDIES / f"{study}.json")
    draw = _switched if index.switches else _curves
    return draw(table(index), palette)


def regular(low: float, high: float, most: int) -> list[float]:
    """Return at most ``most`` + 1 round values, evenly apart, from ``low`` to ``high``."""
    values = MaxNLocator(most, steps=[1, 2, 2.5, 5, 10]).tick_values(low, high)
    return [float(each) for each in values if low <= each <= high]


def _signed(values: list[float], unit: str) -> list[str]:
    """Return a label for each value, the unit on the last."""
    said = [digits(round(each, 9)).replace("-", "\N{MINUS SIGN}") for each in values]
    return [*said[:-1], f"{said[-1]} {unit}".rstrip()]


# The ticks are lines of the axis itself, in its colour and width (the author, 28 December 2026).
def _ticked(ax: Axes, p: Palette) -> None:
    width = ax.spines["bottom"].get_linewidth()
    ax.tick_params(which="both", color=p.scaffold, width=width)
    ax.tick_params(which="major", length=4.5)
    ax.tick_params(which="minor", length=2.5)


def _change(ax: Axes, held: Table, column: int, p: Palette) -> None:
    values = [picoamperes(row[column]) for row in held.cells]
    known = [each for each in values if each is not None]
    low, high = min(0.0, *known), max(0.0, *known)
    ax.set_xlim(low - 0.02 * (high - low), high + 0.02 * (high - low))
    ax.set_ylim(len(values) - 0.4, -0.6)
    full = values[0]
    if full is not None:
        ax.plot([full, full], [0.3, len(values) - 0.6], color=p.scaffold, lw=0.8, zorder=1)
    for row, value in enumerate(values):
        if value is None:
            label(ax, (low, row), "no result", p.flag, size=NOTE)
            continue
        if full is not None and row > 0:
            ax.plot([full, value], [row, row], color=p.muted, lw=1.4, zorder=2)
        ax.plot([value], [row], "o", color=p.ink, ms=5.0 if row == 0 else 4.0, zorder=3)
        right = full is None or value >= full
        label(
            ax,
            (value, row),
            number(value, 1),
            p.ink if row == 0 else p.muted,
            offset_pt=(5, 0) if right else (-5, 0),
            ha="left" if right else "right",
            size=SMALL if row == 0 else NOTE,
        )
    ticks = regular(low, high, 4)
    range_axes(ax, ticks, [0, len(values) - 1], x_labels=_signed(ticks, "pA"), y_labels=["", ""])
    # The axis reaches as far as the points do, and no current has a line of its own.
    ax.spines["bottom"].set_bounds(low, high)
    ax.plot([0, 0], [-0.3, len(values) - 0.6], color=p.scaffold, lw=0.6, zorder=0)
    ax.spines["left"].set_visible(False)
    _ticked(ax, p)
    ax.tick_params(left=False)


def _switched(held: Table, p: Palette) -> Figure:
    """Draw a panel for each point, two to a row, each row under the names of its lines."""
    count = len(held.columns)
    across = min(count, 2)
    down = math.ceil(count / across)
    fig = common.canvas((0.95 + 0.27 * len(held.rows)) * down)
    axes = fig.subplots(down, across, squeeze=False)

    def ends(at: int) -> list[float]:
        return [each for row in held.cells if (each := picoamperes(row[at])) is not None]

    # Two labels meet between a positive current and a negative one to its right, and need the room.
    meet = any(
        max(ends(at), default=0.0) > 0 > min(ends(at + 1), default=0.0)
        for at in range(0, count - 1, 2)
    )
    # The margins are shares of one row, so that a row looks the same however many there are.
    fig.subplots_adjust(
        left=0.33,
        right=0.93,
        bottom=0.12 / down,
        top=1 - 0.1 / down,
        wspace=0.6 if meet else 0.32,
        hspace=0.22 / 0.78,
    )
    for at, (ax, name) in enumerate(zip(axes.flat, held.columns, strict=False)):
        _change(ax, held, at, p)
        top = 1 - (at // across + 0.05) / down
        panel_label(fig, ax.get_position().x0, top, ascii_lowercase[at], f"current at {name}")
    for ax in axes.flat[count:]:
        ax.remove()
    # The names end where the least value's label begins, as far from a wide panel as from another.
    beside = -0.3 * 0.6 / (2.32 * axes[0, 0].get_position().width)
    for first in axes[:, 0]:
        for row, name in enumerate(held.rows):
            first.text(
                beside,
                row,
                name.replace(" and ", "\nand "),
                transform=first.get_yaxis_transform(),
                ha="right",
                va="center",
                fontsize=SMALL if " and " in name else TEXT,
                linespacing=1.1,
                fontweight="bold" if row == 0 else "normal",
                color=p.ink,
            )
    return fig


def _curves(held: Table, p: Palette) -> Figure:
    places = held.places
    fig = common.canvas(3.6)
    ax = fig.add_axes((0.2, 0.17, 0.58, 0.76))
    cells = [[picoamperes(each) for each in row] for row in held.cells]
    known = [each for row in cells for each in row if each is not None]
    low, high = min(0.0, *known), max(0.0, *known)
    ax.set_xlim(places[0], places[-1])
    ax.set_ylim(low, high)
    inside = places[0] < 0 < places[-1]
    # A current-voltage curve is read against no current and no voltage.
    ax.axhline(0, color=p.scaffold, lw=0.6, zorder=0)
    if inside:
        ax.axvline(0, color=p.scaffold, lw=0.6, zorder=0)
    ends: list[tuple[float, str]] = []
    for column, name in enumerate(held.columns):
        points = [
            (at, value)
            for at, row in zip(places, cells, strict=True)
            if (value := row[column]) is not None
        ]
        if not points:
            continue
        ax.plot(*zip(*points, strict=True), "-o", color=p.ink, ms=3.0, lw=1.2, clip_on=False)
        ends.append((points[-1][1], name))
    # Two lines that end close together have their names moved apart.
    apart = 13.0 / 72.0 / (fig.get_figheight() * ax.get_position().height) * (high - low)
    below = float("-inf")
    for value, name in sorted(ends):
        below = max(value, below + apart)
        ax.annotate(
            name, (places[-1], below), xytext=(9, 0), textcoords="offset points", va="center",
            fontsize=SMALL, color=p.ink, annotation_clip=False,
        )  # fmt: skip
    unit = held.rows[-1].partition(" ")[2]
    across, up = regular(places[0], places[-1], 6), regular(low, high, 6)
    range_axes(ax, across, up, x_labels=_signed(across, unit), y_labels=_signed(up, "pA"))
    ax.spines["bottom"].set_bounds(places[0], places[-1])
    ax.spines["left"].set_bounds(low, high)
    # A short tick at each value that was solved.
    ax.set_xticks([each for each in places if each not in across], minor=True)
    _ticked(ax, p)
    ax.set_xlabel(held.corner.lower())
    return fig
