"""The explainers' figures as their pages show them without a script, drawn from the indexes."""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import partial
from string import ascii_lowercase

from explainer_pages import Table, number, picoamperes, table
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from _figures import common
from _figures.axes import DIVIDED_PT, capped, minor, opened, regular
from nanopnp.plot.style import NOTE, SMALL, TEXT, Palette, label, panel_label, range_axes
from nanopnp.validation.explainer_index import load_index

STUDIES = common.HERE.parents[1] / "explainers"
NARROW_IN = common.WIDTH_IN / 2
"""The width of a drawing for a phone, which shows it at about that size."""
_BESIDE_IN = 0.605
"""How far left of a panel its lines' names end, clear of the least value's label."""
_ACROSS_PT, _UP_PT = 34.0, 22.0
"""The least room between two labelled currents along an axis and up one, in points."""
_SWEPT_PT = 29.0
"""The least room between two labels of a swept axis, whose values a reader looks up."""
_ZERO = (0, (5, 4))
"""Dashes, so that a curve of small currents is told apart from the line of no current."""


def figures() -> dict[str, Callable[[Palette], Figure]]:
    """Return the drawings for each study that has an index, so a new one needs no line of code.

    Each study has one for a wide page and one for a phone, at the lettering of the first.
    """
    return {
        f"explainer-{path.stem}{suffix}": partial(_drawn, path.stem, narrow=narrow)
        for path in sorted(STUDIES.glob("*.json"))
        for suffix, narrow in (("", False), ("-narrow", True))
    }


def _drawn(study: str, palette: Palette, *, narrow: bool) -> Figure:
    index = load_index(STUDIES / f"{study}.json")
    draw = _switched if index.switches else _curves
    return draw(table(index), palette, narrow=narrow)


def _change(ax: Axes, held: Table, column: int, p: Palette) -> None:
    values = [picoamperes(row[column]) for row in held.cells]
    known = [each for each in values if each is not None]
    low, high = min([0.0, *known]), max([0.0, *known])
    wide_pt = ax.get_position().width * ax.figure.get_figwidth() * 72
    limits, round_values, parts = opened(low, high, wide_pt, apart=_ACROSS_PT, divided=DIVIDED_PT)
    margin = 0.02 * (limits[1] - limits[0])
    ax.set_xlim(limits[0] - margin, limits[1] + margin)
    ax.set_ylim(len(values) - 0.4, -0.6)
    full = values[0]
    if full is not None:
        ax.plot([full, full], [0.3, len(values) - 0.6], color=p.second, lw=0.8, zorder=1)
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
    per_pt = wide_pt / (limits[1] - limits[0])
    ticks, labels = capped(round_values, limits, per_pt, NOTE, across=True)
    rows = [0, len(values) - 1]
    range_axes(ax, ticks, rows, x_labels=labels, y_labels=["", ""], x_parts=minor(parts, ticks))
    # No current has a line of its own.
    ax.plot([0, 0], [-0.3, len(values) - 0.6], color=p.second, lw=0.6, ls=_ZERO, zorder=0)
    ax.set_xlabel("Current, pA")
    ax.spines["left"].set_visible(False)
    ax.tick_params(left=False)


def _switched(held: Table, p: Palette, *, narrow: bool = False) -> Figure:
    """Draw a panel for each point, two to a row or one, each row under the names of its lines."""
    count = len(held.columns)
    across = 1 if narrow else min(count, 2)
    down = math.ceil(count / across)
    width = NARROW_IN if narrow else common.WIDTH_IN
    fig = common.canvas((1.15 + 0.27 * len(held.rows)) * down, width)
    axes = fig.subplots(down, across, squeeze=False)

    def ends(at: int) -> list[float]:
        return [each for row in held.cells if (each := picoamperes(row[at])) is not None]

    # Two labels meet between a positive current and a negative one to its right, and need the room.
    meet = across > 1 and any(
        max(ends(at), default=0.0) > 0 > min(ends(at + 1), default=0.0)
        for at in range(0, count - 1, 2)
    )
    # The margins are shares of one row, so that a row looks the same however many there are.
    fig.subplots_adjust(
        left=0.54 if narrow else 0.33,
        right=0.89 if narrow else 0.93,
        bottom=0.14 / down,
        top=1 - 0.1 / down,
        wspace=0.6 if meet else 0.32,
        hspace=0.24 / 0.76,
    )
    for at, (ax, name) in enumerate(zip(axes.flat, held.columns, strict=False)):
        _change(ax, held, at, p)
        top = 1 - (at // across + 0.05) / down
        start = 0.02 if narrow else ax.get_position().x0
        panel_label(fig, start, top, ascii_lowercase[at], f"current at {name}")
    for ax in axes.flat[count:]:
        ax.remove()
    # The names end where the least value's label begins, as far from a wide panel as from another.
    beside = -_BESIDE_IN / (width * axes[0, 0].get_position().width)
    for first in axes[:, 0]:
        for row, name in enumerate(held.rows):
            first.text(
                beside,
                row,
                name.replace(" and ", "\nand "),
                transform=first.get_yaxis_transform(),
                ha="right",
                va="center",
                fontsize=SMALL if narrow or " and " in name else TEXT,
                linespacing=1.1,
                fontweight="bold" if row == 0 else "normal",
                color=p.ink,
            )
    return fig


def _curves(held: Table, p: Palette, *, narrow: bool = False) -> Figure:
    places = held.places
    fig = common.canvas(3.4, NARROW_IN) if narrow else common.canvas(3.6)
    ax = fig.add_axes((0.18, 0.17, 0.64, 0.7) if narrow else (0.2, 0.17, 0.58, 0.71))
    cells = [[picoamperes(each) for each in row] for row in held.cells]
    known = [each for row in cells for each in row if each is not None]
    low, high = min([0.0, *known]), max([0.0, *known])
    box = ax.get_position()
    wide_pt, high_pt = box.width * fig.get_figwidth() * 72, box.height * fig.get_figheight() * 72
    limits, amps, parts = opened(low, high, high_pt, apart=_UP_PT, divided=DIVIDED_PT)
    low, high = limits
    ax.set_xlim(places[0], places[-1])
    ax.set_ylim(low, high)
    inside = places[0] < 0 < places[-1]
    # A current-voltage curve is read against no current and no voltage.
    ax.axhline(0, color=p.second, lw=0.6, ls=_ZERO, zorder=0)
    if inside:
        ax.axvline(0, color=p.second, lw=0.6, ls=_ZERO, zorder=0)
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
    if not ends:
        middle = ((places[0] + places[-1]) / 2, (low + high) / 2)
        label(ax, middle, "no result", p.flag, offset_pt=(5, 0), size=NOTE)
    # Two lines that end close together have their names moved apart.
    apart = 13.0 / 72.0 / (fig.get_figheight() * ax.get_position().height) * (high - low)
    below = float("-inf")
    for value, name in sorted(ends):
        below = max(value, below + apart)
        ax.annotate(
            name, (places[-1], below), xytext=(9, 0), textcoords="offset points", va="center",
            fontsize=SMALL, color=p.ink, annotation_clip=False,
        )  # fmt: skip
    unit = held.rows[-1].partition("\N{NO-BREAK SPACE}")[2]
    per_pt = wide_pt / (places[-1] - places[0])
    across, x_labels = capped(
        regular(places[0], places[-1], lambda found: (found[1] - found[0]) * per_pt >= _SWEPT_PT),
        [places[0], places[-1]],
        per_pt,
        NOTE,
        across=True,
    )
    up, y_labels = capped(amps, limits, high_pt / (high - low), NOTE, across=False)
    # A short tick at each value that was solved, and at each division of the current.
    range_axes(
        ax,
        across,
        up,
        x_labels=x_labels,
        y_labels=y_labels,
        x_parts=minor(places, across),
        y_parts=minor(parts, up),
    )
    ax.set_xlabel(f"{held.corner}, {unit}" if unit else held.corner)
    fig.text(0.01, 0.93, "Current, pA", color=p.muted, fontsize=SMALL)
    return fig
