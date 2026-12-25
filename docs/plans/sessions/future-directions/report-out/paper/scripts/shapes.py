"""Pieces that several figures draw: leaders, the wall's charge, a mesh and a frame."""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as Outline
from style import EDGE, INK, SOLID

LIQUID = "#eef7fa"
BOTH_WAYS = {
    "arrowstyle": "<|-|>",
    "mutation_scale": 9,
    "color": INK,
    "lw": 1.0,
    "shrinkA": 0,
    "shrinkB": 0,
}


def leader(axes: Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    """Draw a thin line from a label to what it names, with a dot at its end."""
    axes.plot(*zip(start, end, strict=True), color=INK, lw=0.8, zorder=12, clip_on=False)
    axes.plot(*end, marker="o", ms=3.2, color=INK, zorder=12, clip_on=False)


def signs(axes: Axes, r: float, low: float, high: float, count: int) -> None:
    """Draw the wall's fixed charge: bare minus signs just inside the solid."""
    for z in np.linspace(low, high, count):
        axes.plot([r + 0.10, r + 0.30], [z, z], color=INK, lw=1.8, zorder=11, solid_capstyle="butt")


def draw_mesh(
    axes: Axes, held: Mapping[str, np.ndarray], window: tuple[float, float, float, float], lw: float
) -> None:
    """Draw a window's triangles, the electrolyte's and the solid's in their colours."""
    corners = held["points"][held["triangles"]]
    low, high = corners.min(1), corners.max(1)
    seen = (high[:, 0] >= window[0]) & (low[:, 0] <= window[1])
    seen &= (high[:, 1] >= window[2]) & (low[:, 1] <= window[3])
    solid = held["materials"] == "membrane"
    for these, fill, line in ((solid, SOLID, "#7c8290"), (~solid, LIQUID, "#4f8fa3")):
        cells = held["triangles"][seen & these]
        body = Outline(
            held["points"][cells[:, [0, 1, 2, 0]]].reshape(-1, 2),
            np.tile([1, 2, 2, 79], len(cells)),
        )
        axes.add_patch(PathPatch(body, fc=fill, ec="none", zorder=1))
        # One path of all edges, each drawn once, keeps the file small.
        pairs = np.unique(
            np.sort(np.vstack([cells[:, [0, 1]], cells[:, [1, 2]], cells[:, [2, 0]]]), axis=1),
            axis=0,
        )
        path = Outline(held["points"][pairs].reshape(-1, 2), np.tile([1, 2], len(pairs)))
        axes.add_patch(PathPatch(path, fc="none", ec=line, lw=lw, capstyle="round", zorder=2))
    for name in ("wall", "membrane"):
        for a, b in held["edges"][held["names"] == name]:
            axes.plot(
                *held["points"][[a, b]].T, color=INK, lw=1.4, zorder=5, solid_capstyle="round"
            )
    axes.set_xlim(window[0], window[1])
    axes.set_ylim(window[2], window[3])


def frame(axes: Axes) -> None:
    """Outline axes that have none."""
    axes.add_patch(
        Rectangle(
            (0, 0),
            1,
            1,
            transform=axes.transAxes,
            fc="none",
            ec=EDGE,
            lw=0.9,
            zorder=30,
            clip_on=False,
        )
    )
