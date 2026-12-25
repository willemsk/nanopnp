# ruff: noqa: RUF001
"""Figures 3-a and 3-b: the sphere in Spike 3's pore, and the two ways to the force on it.

Both read what ``solves/spike3_pore.py`` keeps. The dimensions are those of ``blocked_pore.py``.
"""

from __future__ import annotations

import sys

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from shapes import BOTH_WAYS, LIQUID, draw_mesh, frame
from style import (
    CACHE,
    CATION,
    INK,
    MUTED,
    SMALL,
    SOLID,
    SOLID_EDGE,
    begin,
    blank,
    canvas,
    panel,
    save,
    scale_bar,
    write,
)

RADIUS, HALF = 4.5, 6.5
POSITIONS = (-14, -10, -7.5, -6.5, -5.5, -4, -2, 0, 2, 4, 5.5, 6.5, 7.5, 10, 14)
RATIOS = (0.1, 0.2, 0.3, 0.5, 0.7)
DEBYE_NM = 0.54
"""At 0.3 M, as the spike's report gives it."""

BODY_FILL = "#c9cdd8"


def section(axes: Axes, reach: float, height: float) -> None:
    """Draw the pore's whole section, both halves, in a window."""
    axes.add_patch(Rectangle((-reach, -height), 2 * reach, 2 * height, fc=LIQUID, ec="none"))
    for way in (1, -1):
        left = RADIUS if way > 0 else -reach
        low, high = max(-HALF, -height), min(HALF, height)
        axes.add_patch(Rectangle((left, low), reach - RADIUS, high - low, fc=SOLID, ec="none"))
        axes.plot([way * RADIUS] * 2, [low, high], color=INK, lw=1.3)
        if height > HALF:
            for z in (-HALF, HALF):
                axes.plot([way * RADIUS, way * reach], [z, z], color=INK, lw=1.3)
    axes.set_xlim(-reach, reach)
    axes.set_ylim(-height, height)


def figure_3a() -> None:
    """Draw the positions, the sizes and the mesh around one sphere."""
    held = dict(np.load(CACHE / "spike3-pore.npz"))
    mesh = {k.removesuffix(" blocked"): v for k, v in held.items() if k.endswith(" blocked")}
    figure = canvas(6.15)
    panel(figure, 0.05, 5.90, "a", "The fifteen positions")
    inch, reach, height = 0.160, 8.4, 16.4
    axes = blank(figure, (0.05, 0.35, 2 * reach * inch, 2 * height * inch))
    section(axes, reach, height)
    axes.plot([0, 0], [-height, height], color=INK, lw=0.9, ls=(0, (7, 2, 1.5, 2)))
    body = {"fc": BODY_FILL, "ec": INK, "lw": 1.0}
    axes.add_patch(Circle((0, 0), 0.3 * RADIUS, **body, zorder=4))
    for z in POSITIONS:
        axes.plot(0, z, marker="o", ms=4.6, color=INK, zorder=6)
        text = f"{z:+g}".replace("-", "−") if z else "0"
        axes.text(0.55 if z else 1.55, z, text, va="center", size=SMALL - 0.5, zorder=6)
    axes.text(-0.6, 15.2, "z, nm", ha="right", va="center", size=SMALL)
    axes.text(-7.9, 15.2, "cis", weight="semibold", va="center")
    axes.text(-7.9, -15.2, "trans", weight="semibold", va="center")
    axes.add_patch(FancyArrowPatch((-6.2, -HALF), (-6.2, HALF), **BOTH_WAYS))
    axes.text(-6.45, 0, "membrane, 13 nm", rotation=90, ha="right", va="center", size=SMALL)
    axes.add_patch(FancyArrowPatch((-RADIUS, -3.1), (0, -3.1), **BOTH_WAYS))
    axes.text(-RADIUS / 2 - 0.1, -3.4, "4.5 nm", ha="center", va="top", size=SMALL)
    frame(axes)
    scale_bar(axes, 3.7, -15.4, 4.0, "4 nm")

    left, wide = 3.05, 6.9
    panel(figure, left, 5.90, "b", "The five sizes, as a share of the pore's radius")
    small, tall = 5.35, 3.55
    each = (wide - 4 * 0.14) / 5
    for column, ratio in enumerate(RATIOS):
        place = left + column * (each + 0.14)
        lumen = blank(figure, (place, 4.78, each, each * tall / small))
        section(lumen, small, tall)
        lumen.add_patch(Circle((0, 0), ratio * RADIUS, **body))
        frame(lumen)
        radius = f"{ratio * RADIUS:.2f}"
        write(figure, place + each / 2, 4.57, f"{ratio:g}", ha="center", weight="semibold")
        write(
            figure,
            place + each / 2,
            4.38,
            f"radius {radius} nm",
            ha="center",
            size=SMALL,
            color=MUTED,
        )

    panel(figure, left, 4.02, "c", "The mesh with the sphere of ratio 0.3 at the centre")
    side = (wide - 0.25) / 2
    around = blank(figure, (left, 0.42, side, side))
    draw_mesh(around, mesh, (0.0, 5.4, -2.7, 2.7), 0.45)
    outline(around)
    around.text(
        0.62,
        0,
        "sphere",
        ha="center",
        va="center",
        size=SMALL,
        zorder=9,
        bbox={"fc": BODY_FILL, "ec": "none", "pad": 1.5},
    )
    around.text(
        4.98,
        0,
        "membrane",
        rotation=90,
        ha="center",
        va="center",
        size=SMALL,
        zorder=9,
        bbox={"fc": SOLID, "ec": "none", "pad": 1.5},
    )
    around.add_patch(Rectangle((1.0, -0.5), 1.0, 1.0, fc="none", ec=INK, lw=1.4, zorder=20))
    frame(around)
    scale_bar(around, 3.0, -2.45, 1.0, "1 nm")
    near = blank(figure, (left + side + 0.25, 0.42, side, side))
    draw_mesh(near, mesh, (1.0, 2.0, -0.5, 0.5), 0.8)
    outline(near)
    near.plot([1.35, 1.35 + DEBYE_NM], [0, 0], color=CATION, lw=5, solid_capstyle="butt", zorder=9)
    near.text(
        1.35 + DEBYE_NM / 2,
        0.035,
        f"Debye length, {DEBYE_NM} nm",
        ha="center",
        va="bottom",
        size=SMALL,
        zorder=9,
        bbox={"fc": "white", "ec": "none", "alpha": 0.85, "pad": 1.5},
    )
    frame(near)
    scale_bar(near, 1.74, -0.45, 0.2, "0.2 nm")
    write(
        figure,
        left + side + 0.25,
        0.18,
        "Enlarged from the square on the left",
        size=SMALL,
        color=MUTED,
    )
    write(
        figure,
        left,
        0.18,
        f"{len(mesh['triangles']):,} triangles in the whole domain",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "3-a")


def outline(axes: Axes) -> None:
    """Outline the sphere on a half-plane."""
    turn = np.linspace(-np.pi / 2, np.pi / 2, 181)
    a = 0.3 * RADIUS
    axes.plot(a * np.cos(turn), a * np.sin(turn), color=INK, lw=1.5, zorder=6)


TEALS = LinearSegmentedColormap.from_list(
    "flow", ["#ffffff", "#cfe9ef", "#7fc3d3", "#1f8ea9", "#04475c"]
)


def figure_3b() -> None:
    """Draw the axial velocity with the sphere held in the pore, and in the open pore."""
    held = np.load(CACHE / "spike3-pore.npz")
    r, z, a = held["r"], held["z"], float(held["radius_nm"])
    reach, height = 7.0, 8.4
    inch = 4.05 / (2 * reach)
    side, tall = 2 * reach * inch, 2 * height * inch
    figure = canvas(tall + 2.55)
    bottom, top = 1.85, tall + 2.55 - 0.25
    titles = ("Explicit solve", "Open-pore estimate")
    words = (
        (
            "The sphere, with its charge of −4 e, is part of the solve.",
            "The force is the electrical and viscous stress on its surface.",
            "One solve for each size, position, charge and bias.",
        ),
        (
            "The sphere is absent, and dashes mark where it would be.",
            "The force follows from the velocity and the electric field,",
            "averaged inside the dashes, and from the sphere's drag.",
            "One solve for each bias, and a linear Stokes solve for the",
            "drag at each size and position.",
        ),
    )
    shown = None
    for column, tag in enumerate(("blocked", "open")):
        left = 0.05 + column * (side + 0.35)
        axes = blank(figure, (left, bottom, side, tall))
        velocity = held[f"velocity_m_s {tag}"]
        dry = (r[None] > RADIUS) & (np.abs(z)[:, None] < HALF)
        if tag == "blocked":
            dry |= r[None] ** 2 + z[:, None] ** 2 < a**2
        axial = np.ma.masked_array(1e3 * velocity[..., 1], dry)
        full = np.ma.concatenate([axial[:, ::-1], axial], axis=1)[::2, ::2]
        both = np.concatenate([-r[::-1], r])[::2]
        span = (-r[-1], r[-1], z[0], z[-1])
        shown = axes.imshow(
            full,
            extent=span,
            origin="lower",
            cmap=TEALS,
            norm=Normalize(0, 25),
            interpolation="bilinear",
        )
        axes.contour(
            both, z[::2], full, levels=[5, 10, 15, 20], colors=INK, linewidths=0.45, alpha=0.5
        )
        for way in (1, -1):
            axes.add_patch(
                Rectangle(
                    (RADIUS if way > 0 else -9 - RADIUS, -HALF),
                    9,
                    2 * HALF,
                    fc=SOLID,
                    ec=SOLID_EDGE,
                    lw=0.9,
                    zorder=4,
                )
            )
        arrows(axes, r, z, velocity, None if tag == "open" else a)
        if tag == "blocked":
            axes.add_patch(Circle((0, 0), a, fc=BODY_FILL, ec=INK, lw=1.4, zorder=8))
            axes.text(0, 0, "−4 e", ha="center", va="center", zorder=9, weight="semibold")
        else:
            axes.add_patch(Circle((0, 0), a, fc="none", ec=INK, lw=1.8, ls=(0, (4, 2.5)), zorder=8))
        axes.set_xlim(-reach, reach)
        axes.set_ylim(-height, height)
        frame(axes)
        axes.text(-reach + 0.3, height - 0.35, "cis, 0 mV", va="top", size=SMALL, zorder=9)
        axes.text(-reach + 0.3, -height + 0.35, "trans, +50 mV", size=SMALL, zorder=9)
        axes.text(5.8, 0, "membrane", rotation=90, ha="center", va="center", size=SMALL, zorder=9)
        if column == 0:
            scale_bar(axes, 4.2, -height + 0.45, 2.0, "2 nm")
        panel(figure, left, top, "ab"[column], titles[column])
        for line, text in enumerate(words[column]):
            write(figure, left, bottom - 0.25 - 0.2 * line, text, size=SMALL)
    wide, high = figure.get_size_inches()
    bar = figure.add_axes((8.95 / wide, (bottom + 0.6) / high, 0.16 / wide, (tall - 1.2) / high))
    figure.colorbar(shown, cax=bar, ticks=[0, 5, 10, 15, 20, 25])
    bar.tick_params(length=3, labelsize=SMALL)
    write(figure, 8.8, bottom + tall - 0.42, "axial\nvelocity,\nmm/s", size=SMALL, linespacing=1.35)
    write(
        figure,
        0.05,
        0.42,
        "Arrows show the direction of the flow and, by their length, its speed. "
        "Thin lines are contours. The left half of each",
        size=SMALL,
        color=MUTED,
    )
    write(figure, 0.05, 0.22, "map mirrors the right.", size=SMALL, color=MUTED)
    save(figure, "3-b")


def arrows(
    axes: Axes, r: np.ndarray, z: np.ndarray, velocity: np.ndarray, body: float | None
) -> None:
    """Draw the velocity's arrows on a coarse grid in both halves."""
    spots = [(x, y) for x in (0.0, 1.5, 3.0) for y in np.arange(-7.2, 7.3, 1.8)]
    for x, y in spots:
        if body is not None and x**2 + y**2 < (body + 0.45) ** 2:
            continue
        i, j = int(np.argmin(np.abs(z - y))), int(np.argmin(np.abs(r - x)))
        across, along = 1e3 * velocity[i, j]
        for way in (1, -1) if x else (1,):
            step = np.array([way * across, along]) * 0.055
            if np.hypot(*step) < 0.12:
                continue
            axes.add_patch(
                FancyArrowPatch(
                    (way * x - step[0] / 2, y - step[1] / 2),
                    (way * x + step[0] / 2, y + step[1] / 2),
                    arrowstyle="-|>",
                    mutation_scale=7,
                    color=INK,
                    lw=0.9,
                    shrinkA=0,
                    shrinkB=0,
                    zorder=7,
                )
            )


if __name__ == "__main__":
    begin()
    for wanted in sys.argv[1:] or ("3-a", "3-b"):
        {"3-a": figure_3a, "3-b": figure_3b}[wanted]()
