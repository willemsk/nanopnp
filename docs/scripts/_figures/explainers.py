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
NARROW_IN = common.WIDTH_IN / 2
"""The width of a drawing for a phone, which shows it at about that size."""
_BESIDE_IN = 0.605
"""How far left of a panel its lines' names end, clear of the least value's label."""
_ZERO = (0, (5, 4))
"""Dashes, so that a curve of small currents is told apart from the line of no current."""
ROUND = (1, 2, 2.5, 5)
"""The round steps of an axis, in each power of ten."""
_DIVIDED_PT = 4.5
"""The least room between the ticks of a division of an axis, in points."""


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


def regular(low: float, high: float, most: int) -> list[float]:
    """Return at most ``most`` + 1 round values, evenly apart, from ``low`` to ``high``."""
    values = MaxNLocator(most, steps=[1, 2, 2.5, 5, 10]).tick_values(low, high)
    return [float(each) for each in values if low <= each <= high]


def multiples(low: float, high: float, step: float) -> list[float]:
    """Return the multiples of ``step`` from ``low`` to ``high``."""
    first, last = math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9)
    return [float(f"{at * step:.12g}") + 0.0 for at in range(first, last + 1)]


def is_round(value: float) -> bool:
    """Return whether a value of either sign is zero or a round step times a power of ten."""
    size = float(f"{abs(value):.12g}")
    if size == 0:
        return True
    mantissa = size / 10.0 ** math.floor(math.log10(size))
    return any(math.isclose(mantissa, each, rel_tol=1e-9) for each in ROUND)


def divisions(step: float) -> list[float]:
    """Return the divisions of a step into round parts: quarters before fifths, and halves last."""
    return [step / parts for parts in (4, 5, 2) if is_round(step / parts)]


def _opened(
    low: float, high: float, length_pt: float, most: int
) -> tuple[list[float], list[float], list[float]]:
    """Return the ends of an axis of this code's choosing, its round values and its divisions.

    The ends are those multiples of a division of the step between the round values that leave the
    least room empty about the data, from ``low`` to ``high``. Where every current is
    zero, the axis goes from 0 to 1, as on the pages.
    """
    high = high if high > low else low + 1.0
    values = regular(low, high, most)
    step = values[1] - values[0]
    part = next(
        (each for each in divisions(step) if each * length_pt / (high - low) >= _DIVIDED_PT), step
    )
    start = float(f"{math.floor(low / part + 1e-9) * part:.12g}") + 0.0
    end = float(f"{math.ceil(high / part - 1e-9) * part:.12g}") + 0.0
    return [start, end], multiples(start, end, step), multiples(start, end, part)


def _capped(
    values: list[float], ends: list[float], per_pt: float, size: float, *, across: bool
) -> tuple[list[float], list[str]]:
    """Return the ticks with one at each end, and their labels, empty where an end lacks room."""

    def half(value: float) -> float:
        return 0.3 * size * len(_signed([value])[0]) if across else 0.5 * size

    taken = [(value * per_pt, half(value)) for value in values]
    every = sorted({*values, *ends})
    labels = []
    for value in every:
        fits = value in values or all(
            abs(value * per_pt - at) >= half(value) + other + 2 for at, other in taken
        )
        if fits and value not in values:
            taken.append((value * per_pt, half(value)))
        labels.append(_signed([value])[0] if fits else "")
    return every, labels


def _signed(values: list[float]) -> list[str]:
    return [digits(round(each, 9)).replace("-", "\N{MINUS SIGN}") for each in values]


# The ticks are lines of the axis itself, in its colour and width. A reader takes values off these
# axes, so they have the contrast of 3 that `scaffold` lacks.
def _ticked(ax: Axes, p: Palette) -> None:
    width = ax.spines["bottom"].get_linewidth()
    for spine in ax.spines.values():
        spine.set_color(p.second)
    ax.tick_params(which="both", color=p.second, width=width)
    ax.tick_params(which="major", length=4.5)
    ax.tick_params(which="minor", length=2.5)


def _change(ax: Axes, held: Table, column: int, p: Palette) -> None:
    values = [picoamperes(row[column]) for row in held.cells]
    known = [each for each in values if each is not None]
    low, high = min([0.0, *known]), max([0.0, *known])
    wide_pt = ax.get_position().width * ax.figure.get_figwidth() * 72
    limits, round_values, parts = _opened(low, high, wide_pt, 4)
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
    ticks, labels = _capped(round_values, limits, per_pt, NOTE, across=True)
    range_axes(ax, ticks, [0, len(values) - 1], x_labels=labels, y_labels=["", ""])
    ax.set_xticks([each for each in parts if each not in ticks], minor=True)
    # No current has a line of its own.
    ax.plot([0, 0], [-0.3, len(values) - 0.6], color=p.second, lw=0.6, ls=_ZERO, zorder=0)
    ax.set_xlabel("Current, pA")
    ax.spines["left"].set_visible(False)
    _ticked(ax, p)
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
    limits, amps, parts = _opened(low, high, high_pt, 6)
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
    across, x_labels = _capped(
        regular(places[0], places[-1], 6),
        [places[0], places[-1]],
        wide_pt / (places[-1] - places[0]),
        NOTE,
        across=True,
    )
    up, y_labels = _capped(amps, limits, high_pt / (high - low), NOTE, across=False)
    range_axes(ax, across, up, x_labels=x_labels, y_labels=y_labels)
    # A short tick at each value that was solved, and at each division of the current.
    ax.set_xticks([each for each in places if each not in across], minor=True)
    ax.set_yticks([each for each in parts if each not in up], minor=True)
    _ticked(ax, p)
    ax.set_xlabel(f"{held.corner}, {unit}" if unit else held.corner)
    fig.text(0.01, 0.93, "Current, pA", color=p.muted, fontsize=SMALL)
    return fig
