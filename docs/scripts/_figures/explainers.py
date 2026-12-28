"""The explainers' figures as their pages show them without a script, drawn from the indexes."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from string import ascii_lowercase

from explainer_pages import Table, number, picoamperes, table
from matplotlib.axes import Axes
from matplotlib.figure import Figure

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


def _pa(value: float) -> str:
    return number(value, 0)


def _change(ax: Axes, held: Table, column: int, p: Palette) -> None:
    """Draw one voltage: each row's current, joined to the full model's."""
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
    ticks = sorted({low, high})
    range_axes(ax, ticks, [0, len(values) - 1], y_labels=["", ""])
    ax.set_xticks(ticks, labels=[f"{_pa(low)}" + ("" if high > low else " pA"), f"{_pa(high)} pA"])
    ax.spines["left"].set_visible(False)
    ax.tick_params(left=False)


def _switched(held: Table, p: Palette) -> Figure:
    """Draw the current with each part of the model switched off, a panel for each point."""
    fig = common.canvas(0.95 + 0.27 * len(held.rows))
    axes = fig.subplots(1, len(held.columns), squeeze=False)[0]
    fig.subplots_adjust(left=0.33, right=0.93, bottom=0.12, top=0.9, wspace=0.32)
    for at, (ax, name) in enumerate(zip(axes, held.columns, strict=True)):
        _change(ax, held, at, p)
        panel_label(fig, ax.get_position().x0, 0.95, ascii_lowercase[at], f"current at {name}")
    for row, name in enumerate(held.rows):
        axes[0].text(
            -0.3,
            row,
            name.replace(" and ", "\nand "),
            transform=axes[0].get_yaxis_transform(),
            ha="right",
            va="center",
            fontsize=SMALL if " and " in name else TEXT,
            linespacing=1.1,
            fontweight="bold" if row == 0 else "normal",
            color=p.ink,
        )
    return fig


def _curves(held: Table, p: Palette) -> Figure:
    """Draw the current against the axis of the rows, one line for each column."""
    places = [float(each.split()[0].replace("\N{MINUS SIGN}", "-")) for each in held.rows]
    unit = held.rows[-1].partition(" ")[2]
    fig = common.canvas(3.6)
    ax = fig.add_axes((0.2, 0.17, 0.58, 0.76))
    cells = [[picoamperes(each) for each in row] for row in held.cells]
    known = [each for row in cells for each in row if each is not None]
    low, high = min(0.0, *known), max(0.0, *known)
    ax.set_xlim(places[0], places[-1])
    ax.set_ylim(low, high)
    ax.axhline(0, color=p.scaffold, lw=0.6, ls=(0, (1, 3)), zorder=0)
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
    range_axes(
        ax,
        [places[0], 0, places[-1]],
        [low, 0, high],
        x_labels=[held.rows[0].split()[0], "0", f"{places[-1]:g} {unit}".rstrip()],
        y_labels=[_pa(low), "0", f"{_pa(high)} pA"],
    )
    ax.set_xlabel(held.corner.lower())
    return fig
