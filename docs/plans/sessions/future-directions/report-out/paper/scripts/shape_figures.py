# ruff: noqa: RUF001
"""Figure 1-a: the eleven parameters of Spike 1's gradient, and the mesh that follows the wall.

The displacements and the charge are those of the spike's ``shape.py`` and ``kit.py``. The meshes
are kept by ``solves/spike1_mesh.py``.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle
from shapes import BOTH_WAYS, LIQUID, draw_mesh, frame, leader, signs
from style import (
    CACHE,
    INK,
    MUTED,
    SMALL,
    SOLID,
    begin,
    blank,
    canvas,
    panel,
    save,
    scale_bar,
    write,
)

RADIUS, HALF = 2.0, 3.0
SHOWN_NM = 0.7
"""The amplitude at which the shapes are drawn; the spike differentiates at zero."""

MOVED = "#007fa3"
SHAPES: tuple[tuple[str, Callable[[np.ndarray], np.ndarray] | None], ...] = (
    ("radius", lambda z: np.ones_like(z)),
    ("taper", lambda z: z / HALF),
    ("constriction at\nthe centre", lambda z: -np.exp(-(z**2))),
    ("bump at the\ncis mouth", lambda z: np.exp(-((z - HALF) ** 2))),
    ("membrane\nthickness", None),
)


def displaced(axes: Axes, wall: Callable[[np.ndarray], np.ndarray] | None) -> None:
    """Draw the pore's half-plane, its displaced boundary and arrows between the two."""
    reach, height = 4.4, 4.5
    axes.add_patch(Rectangle((0, -height), reach, 2 * height, fc=LIQUID, ec="none"))
    half = HALF + (SHOWN_NM if wall is None else 0.0)
    z = np.linspace(-half, half, 121)
    edge = RADIUS + (0.0 if wall is None else SHOWN_NM * wall(z))
    edge = np.broadcast_to(edge, z.shape)
    outline = np.column_stack([np.r_[reach + 0.1, edge, reach + 0.1], np.r_[-half, z, half]])
    axes.add_patch(Polygon(outline, closed=True, fc=SOLID, ec=MOVED, lw=2.0, zorder=3))
    axes.plot(
        [reach, RADIUS, RADIUS, reach],
        [HALF, HALF, -HALF, -HALF],
        color=INK,
        lw=1.1,
        ls=(0, (4, 2.5)),
        zorder=5,
    )
    axes.plot([0, 0], [-height, height], color=INK, lw=1.0, ls=(0, (7, 2, 1.5, 2)), clip_on=False)
    how = {
        "arrowstyle": "-|>",
        "mutation_scale": 8,
        "color": INK,
        "lw": 1.0,
        "shrinkA": 0,
        "shrinkB": 0,
        "zorder": 7,
    }
    if wall is None:
        for r in (2.6, 3.5):
            for way in (1, -1):
                axes.add_patch(FancyArrowPatch((r, way * HALF), (r, way * half), **how))
    else:
        for at in np.linspace(-2.6, 2.6, 7):
            shift = SHOWN_NM * float(wall(np.array(at)))
            if abs(shift) > 0.16:
                axes.add_patch(FancyArrowPatch((RADIUS, at), (RADIUS + shift, at), **how))
    axes.set_xlim(0, reach)
    axes.set_ylim(-height, height)
    frame(axes)


def ring(axes: Axes) -> None:
    """Shade the ring's charge in the half-plane: a Gaussian about its centre."""
    r = np.linspace(RADIUS + 0.005, 4.4, 240)
    z = np.linspace(-0.4, 3.0, 340)
    share = np.exp(-((r[None] - 3.0) ** 2 + (z[:, None] - 1.5) ** 2) / 0.4**2)
    greys = LinearSegmentedColormap.from_list("ring", [SOLID, "#7c8290", INK])
    axes.imshow(
        share,
        extent=(r[0], r[-1], z[0], z[-1]),
        origin="lower",
        cmap=greys,
        zorder=4,
        interpolation="bilinear",
    )


def figure_1a() -> None:
    """Draw the shapes, the charges and the two meshes."""
    figure = canvas(7.85)
    panel(figure, 0.05, 7.60, "a", "Five displacements of the boundary")
    write(
        figure,
        3.45,
        7.60,
        "The base pore is dashed. The displacements are drawn at 0.7 nm.",
        size=SMALL,
        color=MUTED,
    )
    each, gap = 1.44, 0.68
    tall = each * 9.0 / 4.4
    for column, (name, wall) in enumerate(SHAPES):
        left = 0.05 + column * (each + gap)
        axes = blank(figure, (left, 7.42 - tall, each, tall))
        displaced(axes, wall)
        write(figure, left, 7.33 - tall, name, weight="semibold", va="top", linespacing=1.3)
        if column == 0:
            axes.text(0.18, 4.1, "cis", va="center", size=SMALL)
            axes.text(0.18, -4.1, "trans", va="center", size=SMALL)
            axes.text(
                3.55, 0, "membrane", rotation=90, ha="center", va="center", size=SMALL, zorder=6
            )

    top = 3.52
    panel(figure, 0.05, top, "b", "Six parameters of the charge")
    close, low, high = 0.45, -3.55, 3.55
    axes = blank(figure, (0.05, 0.12, 4.0, (high - low) * close))
    axes.set_xlim(0, 4.0 / close)
    axes.set_ylim(low, high)
    right = 4.4
    axes.add_patch(Rectangle((0, low), right, high - low, fc=LIQUID, ec="none"))
    axes.add_patch(
        Rectangle((RADIUS, -HALF), right - RADIUS, 2 * HALF, fc=SOLID, ec="none", zorder=3)
    )
    ring(axes)
    axes.plot(
        [right, RADIUS, RADIUS, right], [HALF, HALF, -HALF, -HALF], color=INK, lw=1.4, zorder=5
    )
    axes.plot([0, 0], [low, high], color=INK, lw=1.0, ls=(0, (7, 2, 1.5, 2)), clip_on=False)
    signs(axes, RADIUS, -2.75, 2.75, 12)
    axes.add_patch(FancyArrowPatch((0, 1.5), (3.0, 1.5), **{**BOTH_WAYS, "zorder": 8}))
    axes.text(0.95, 1.58, "3.0 nm", ha="center", va="bottom", size=SMALL, zorder=8)
    axes.plot([0.0, 0.35], [0, 0], color=INK, lw=0.9)
    axes.add_patch(FancyArrowPatch((0.25, 0), (0.25, 1.5), **{**BOTH_WAYS, "zorder": 8}))
    axes.text(0.38, 0.72, "+1.5 nm", va="center", size=SMALL)
    leader(axes, (4.75, 1.5), (3.12, 1.5))
    axes.text(
        4.85,
        1.95,
        "The ring of fixed charge:\n1  its charge, −4 e\n2  its height, +1.5 nm\n"
        "3  its radius, 3.0 nm\n4  its width, 0.4 nm",
        va="center",
        size=SMALL,
        linespacing=1.45,
    )
    leader(axes, (4.75, -1.35), (RADIUS + 0.2, -1.35))
    axes.text(
        4.85,
        -1.55,
        "The wall's charge:\n5  its value, −0.05 C/m²\n"
        "6  its slope along the\n    wall, zero in the base",
        va="center",
        size=SMALL,
        linespacing=1.45,
    )

    held = dict(np.load(CACHE / "spike1-mesh.npz"))
    amplitude = -float(held["amplitude_nm"])
    side, high_in = 2.72, 3.19
    window = (0.7, 0.7 + 2.72 / 3.19 * 3.0, -1.5, 1.5)
    for column, (key, title) in enumerate((("points", "before"), ("moved", "after"))):
        left = 4.28 + column * (side + 0.2)
        view = blank(figure, (left, 0.12, side, high_in))
        draw_mesh(view, {**held, "points": held[key]}, window, 0.6)
        frame(view)
        view.text(
            window[1] - 0.09,
            1.36,
            title,
            ha="right",
            va="center",
            weight="semibold",
            zorder=9,
            bbox={"fc": "white", "ec": "none", "pad": 2.5},
        )
        if column == 0:
            scale_bar(view, 0.8, -1.38, 0.5, "0.5 nm")
        else:
            view.plot([RADIUS] * 2, [-1.5, 1.5], color=INK, lw=1.1, ls=(0, (4, 2.5)), zorder=8)
    panel(
        figure,
        4.28,
        top,
        "c",
        f"The mesh follows the wall, here a constriction of {amplitude:g} nm",
    )
    save(figure, "1-a")


if __name__ == "__main__":
    begin()
    figure_1a()
