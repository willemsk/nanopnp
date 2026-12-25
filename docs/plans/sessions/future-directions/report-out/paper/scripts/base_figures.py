# ruff: noqa: RUF001
"""Figures G1, G2 and G3: the base pore's domain, its mesh and its solved fields.

G2 and G3 read what ``solves/base_pore.py`` keeps.
"""

from __future__ import annotations

import sys

import numpy as np
from matplotlib.colors import LinearSegmentedColormap, LogNorm, Normalize, TwoSlopeNorm
from matplotlib.patches import FancyArrowPatch, Rectangle, Wedge
from shapes import BOTH_WAYS, LIQUID, draw_mesh, frame, leader, signs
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

RADIUS, HALF, RESERVOIR = 2.0, 3.0, 20.0
DEBYE = {0.1: 0.96, 1.0: 0.30}


def figure_g1() -> None:
    """Draw the domain with the equations and the boundary conditions."""
    figure = canvas(7.35)
    panel(figure, 0.05, 7.10, "a", "The whole domain, to scale")
    inch = 0.138
    axes = blank(figure, (0.75, 0.35, 4.9, 46.6 * inch))
    axes.set_xlim(0, 4.9 / inch)
    axes.set_ylim(-23.3, 23.3)
    for way in (1, -1):
        turn = (0, 90) if way > 0 else (270, 360)
        axes.add_patch(Wedge((0, way * HALF), RESERVOIR, *turn, fc=LIQUID, ec=INK, lw=1.3))
    axes.add_patch(
        Rectangle((0, -HALF - 0.2), RADIUS, 2 * HALF + 0.4, fc=LIQUID, ec="none", zorder=3)
    )
    axes.add_patch(
        Rectangle((RADIUS, -HALF), RESERVOIR - RADIUS, 2 * HALF, fc=SOLID, ec=INK, lw=1.3, zorder=4)
    )
    axes.plot([0, 0], [-23.2, 23.2], color=INK, lw=1.3, ls=(0, (7, 2, 1.5, 2)), zorder=6)
    for z, name in ((14.4, "cis"), (-8.2, "trans")):
        axes.text(1.6, z, name, style="normal", weight="semibold", zorder=7)
        axes.text(
            1.6,
            z - 1.2,
            "electrolyte: Poisson,\nNernst–Planck and\nNavier–Stokes equations",
            va="top",
            size=SMALL,
            linespacing=1.35,
            zorder=7,
        )
    axes.text(
        11,
        0,
        "membrane: Poisson's equation\nalone, $\\varepsilon_r = 3.2$",
        ha="center",
        va="center",
        size=SMALL,
        linespacing=1.35,
        zorder=7,
    )
    conditions = (
        (16.5, (14.14, 17.14), "$\\phi = 0$\n$c_i = c_{\\mathrm{bulk}}$\nno stress"),
        (0.0, (20.0, 0.0), "no electric displacement\nacross the outer edge"),
        (-16.5, (14.14, -17.14), "$\\phi = V$\n$c_i = c_{\\mathrm{bulk}}$\nno stress"),
    )
    for z, end, words in conditions:
        leader(axes, (22.0, z if z else 0.0), end)
        axes.text(22.6, z, words, va="center", size=SMALL, linespacing=1.4)
    write(
        figure,
        0.05,
        0.35 + 46.6 * inch / 2 + 1.45,
        "axis:\n$u_r = 0$,\nthe rest by\nsymmetry",
        size=SMALL,
        linespacing=1.4,
        va="top",
    )
    axes.add_patch(
        FancyArrowPatch(
            (0, HALF),
            (RESERVOIR * np.cos(np.radians(12)), HALF + RESERVOIR * np.sin(np.radians(12))),
            **BOTH_WAYS,
            zorder=6,
        )
    )
    axes.text(
        12.2, HALF + 3.6, "20 nm", rotation=12, ha="center", va="bottom", size=SMALL, zorder=7
    )
    scale_bar(axes, 16.5, -22.6, 5.0, "5 nm")

    panel(figure, 5.95, 7.10, "b", "The lumen, enlarged")
    close, low, high = 0.62, -4.9, 4.9
    zoom = blank(figure, (6.25, 0.62, 3.75, (high - low) * close))
    zoom.set_xlim(0, 3.75 / close)
    zoom.set_ylim(low, high)
    right = 3.55
    zoom.add_patch(Rectangle((0, low), right, high - low, fc=LIQUID, ec="none"))
    zoom.add_patch(
        Rectangle((RADIUS, -HALF), right - RADIUS, 2 * HALF, fc=SOLID, ec="none", zorder=3)
    )
    zoom.plot(
        [right, RADIUS, RADIUS, right], [HALF, HALF, -HALF, -HALF], color=INK, lw=1.4, zorder=5
    )
    zoom.plot(
        [0, 0], [low, high], color=INK, lw=1.3, ls=(0, (7, 2, 1.5, 2)), zorder=6, clip_on=False
    )
    signs(zoom, RADIUS, -2.75, 2.75, 12)
    zoom.add_patch(FancyArrowPatch((0, 2.45), (RADIUS, 2.45), **BOTH_WAYS))
    zoom.text(1.0, 2.52, "2 nm", ha="center", va="bottom", size=SMALL)
    zoom.add_patch(FancyArrowPatch((3.0, -HALF), (3.0, HALF), **BOTH_WAYS, zorder=6))
    zoom.text(2.93, -1.9, "6 nm", ha="right", va="center", size=SMALL, zorder=6)
    for salt, z, words in ((0.1, 0.55, "0.1 M: 0.96 nm"), (1.0, -0.75, "1 M: 0.30 nm")):
        length = DEBYE[salt]
        zoom.plot(
            [RADIUS - length, RADIUS], [z, z], color=CATION, lw=4, solid_capstyle="butt", zorder=6
        )
        zoom.text(RADIUS - 0.06, z - 0.14, words, ha="right", va="top", size=SMALL, zorder=6)
    zoom.text(
        RADIUS - 0.06, 0.78, "Debye length", ha="right", va="bottom", size=SMALL, weight="semibold"
    )
    labels = (
        (4.0, (2.9, HALF), "membrane face:\nno charge,\nno ion flux,\nno slip"),
        (0.0, (RADIUS + 0.02, 0.0), "lumen wall:\ncharge\n−0.05 C/m²,\nno ion flux,\nno slip"),
        (-4.0, (2.9, -HALF), "membrane face:\nas above"),
    )
    for z, end, words in labels:
        leader(zoom, (3.78, z), end)
        zoom.text(3.88, z, words, va="center", size=SMALL, linespacing=1.4)
    zoom.text(3.3, 1.5, "membrane", rotation=90, ha="center", va="center", size=SMALL, zorder=6)
    scale_bar(zoom, 0.25, -4.55, 1.0, "1 nm")
    write(figure, 6.25, 0.30, "$r = 0$", size=SMALL, ha="center")
    write(figure, 0.75, 0.10, "$r = 0$", size=SMALL, ha="center")
    save(figure, "G1")


def figure_g2() -> None:
    """Draw the working mesh: the domain, a mouth and the wall."""
    held = dict(np.load(CACHE / "base-pore-0.1M.npz"))
    side = 3.62
    figure = canvas(side + 0.95)
    top = side + 0.95 - 0.25
    inch = side / 46.4
    whole = blank(figure, (0.15, 0.35, 20.4 * inch, side))
    draw_mesh(whole, held, (-0.2, 20.2, -23.2, 23.2), 0.35)
    panel(figure, 0.05, top, "a", "The whole domain")
    scale_bar(whole, 13.6, -22.0, 5.0, "5 nm")
    windows = {"b": (1.0, 3.0, 2.0, 4.0), "c": (0.95, 2.15, -0.6, 0.6)}
    titles = {"b": "One mouth, with its sharp rim", "c": "The wall of the lumen"}
    left = 10 - 2 * side - 0.27 + 0.0
    for column, (letter, window) in enumerate(windows.items()):
        x = left + column * (side + 0.25)
        axes = blank(figure, (x, 0.35, side, side))
        draw_mesh(axes, held, window, 0.6 if letter == "b" else 0.9)
        frame(axes)
        panel(figure, x, top, letter, titles[letter])
        if letter == "b":
            scale_bar(axes, 1.12, 2.12, 0.5, "0.5 nm")
            axes.text(
                2.5,
                2.5,
                "membrane",
                ha="center",
                va="center",
                zorder=9,
                bbox={"fc": SOLID, "ec": "none", "pad": 2},
            )
            whole.add_patch(Rectangle((1, 2), 2, 2, fc="none", ec=INK, lw=1.4, zorder=20))
        else:
            for salt, z in ((0.1, 0.42), (1.0, -0.42)):
                length = DEBYE[salt]
                axes.plot(
                    [RADIUS - length, RADIUS],
                    [z, z],
                    color=CATION,
                    lw=5,
                    zorder=9,
                    solid_capstyle="butt",
                )
                axes.text(
                    RADIUS - length / 2 if salt == 0.1 else RADIUS - length - 0.03,
                    z + 0.035 if salt == 0.1 else z,
                    f"Debye length at {salt:g} M, {length:.2f} nm",
                    ha="center" if salt == 0.1 else "right",
                    va="bottom" if salt == 0.1 else "center",
                    size=SMALL,
                    zorder=10,
                    bbox={"fc": "white", "ec": "none", "alpha": 0.85, "pad": 1.5},
                )
            scale_bar(axes, 1.02, -0.13, 0.2, "0.2 nm")
    write(
        figure,
        0.15 + 10.1 * inch,
        0.08,
        f"{len(held['triangles']):,} triangles",
        size=SMALL,
        color=MUTED,
        ha="center",
    )
    save(figure, "G2")


PURPLES = LinearSegmentedColormap.from_list(
    "na", ["#ffffff", "#d8cefb", "#a28fea", "#6a51cb", "#2f1f7a"]
)
ORANGES = LinearSegmentedColormap.from_list(
    "cl", ["#ffffff", "#fbe0ca", "#f4c39c", "#e59a5f", "#cd6a24"]
)
TEALS = LinearSegmentedColormap.from_list(
    "flow", ["#ffffff", "#cfe9ef", "#7fc3d3", "#1f8ea9", "#04475c"]
)


def mirrored(field: np.ndarray, dry: np.ndarray) -> np.ndarray:
    """Return a field over both halves of the section, blank in the solid."""
    kept = np.ma.masked_array(field, dry)
    return np.ma.concatenate([kept[:, ::-1], kept], axis=1)


def figure_g3() -> None:
    """Draw the four fields at both salts under +50 mV."""
    figure = canvas(6.95)
    side, tall, reach, height = 2.15, 2.58, 4.6, 5.52
    columns = (
        (
            "Electric potential, mV",
            "RdBu_r",
            TwoSlopeNorm(0, -60, 60),
            [-50, -25, 0, 25, 50],
            [-40, -20, 20, 40],
        ),
        ("Na⁺ over its bulk value", PURPLES, LogNorm(1, 10), [1, 2, 5, 10], [1.2, 1.5, 2, 3, 5]),
        ("Cl⁻ over its bulk value", ORANGES, Normalize(0, 1), [0, 0.5, 1], [0.2, 0.4, 0.6, 0.8]),
        (
            "Axial velocity, m/s",
            TEALS,
            Normalize(0, 0.08),
            [0, 0.02, 0.04, 0.06, 0.08],
            [0.02, 0.04, 0.06],
        ),
    )
    for row, salt in enumerate((0.1, 1.0)):
        held = np.load(CACHE / f"base-pore-{salt:g}M.npz")
        r, z = held["r"], held["z"]
        # Every second sample is enough, and only the window is kept.
        across, along = (
            np.flatnonzero(r < reach + 0.1)[::2],
            np.flatnonzero(np.abs(z) < height + 0.1)[::2],
        )
        cut = np.ix_(along, across)
        dry = (r[None] > RADIUS) & (np.abs(z)[:, None] < HALF)
        fields = (
            held["potential_mV 50mV"][cut],
            held["Na+ over bulk 50mV"][cut],
            held["Cl- over bulk 50mV"][cut],
            held["velocity 50mV"][..., 1][cut] * held["velocity_scale_m_s 50mV"],
        )
        dry, r, z = dry[cut], r[across], z[along]
        bottom = 0.95 + (1 - row) * (tall + 0.2)
        write(
            figure,
            0.0,
            bottom + tall / 2,
            f"{salt:g} M",
            weight="semibold",
            rotation=90,
            va="center",
            size=11.5,
        )
        for column, (title, colours, norm, ticks, levels) in enumerate(columns):
            axes = blank(figure, (0.28 + column * (side + 0.33), bottom, side, tall))
            full = mirrored(fields[column], dry & (column > 0))
            span = (-r[-1] - r[0], r[-1] + r[0], z[0], z[-1])
            shown = axes.imshow(
                full, extent=span, origin="lower", cmap=colours, norm=norm, interpolation="bilinear"
            )
            both = np.concatenate([-r[::-1], r])
            axes.contour(both, z, full, levels=levels, colors=INK, linewidths=0.45, alpha=0.55)
            for way in (1, -1):
                axes.add_patch(
                    Rectangle(
                        (RADIUS if way > 0 else -9, -HALF),
                        7,
                        2 * HALF,
                        fc=SOLID if column else "none",
                        ec=SOLID_EDGE if column else INK,
                        lw=0.9,
                        zorder=4,
                    )
                )
            axes.set_xlim(-reach, reach)
            axes.set_ylim(-height, height)
            frame(axes)
            if row == 0:
                place = 0.28 + column * (side + 0.33)
                write(figure, place, 6.68, title, weight="semibold")
            else:
                wide, high = figure.get_size_inches()
                place = 0.28 + column * (side + 0.33)
                bar = figure.add_axes(
                    ((place + 0.1) / wide, 0.62 / high, (side - 0.2) / wide, 0.13 / high)
                )
                figure.colorbar(shown, cax=bar, orientation="horizontal", ticks=ticks)
                bar.minorticks_off()
                bar.set_xticklabels([f"{t:g}".replace("-", "−") for t in ticks])
                bar.tick_params(length=3, labelsize=SMALL)
                bar.set_xlim(max(bar.get_xlim()[0], -60), bar.get_xlim()[1])
            if column == 1:
                length = DEBYE[salt]
                for colour, thick in (("white", 5.0), (INK, 2.8)):
                    axes.plot(
                        [RADIUS - length, RADIUS],
                        [0, 0],
                        color=colour,
                        lw=thick,
                        zorder=8,
                        solid_capstyle="butt",
                    )
                axes.text(
                    RADIUS + 0.2,
                    0.0,
                    f"Debye\nlength\n{length:.2f} nm",
                    va="center",
                    size=SMALL - 0.5,
                    zorder=8,
                    linespacing=1.25,
                )
            if column == 0:
                scale_bar(axes, -4.1, -5.0, 2.0, "2 nm")
                axes.text(
                    3.3, 0, "membrane", rotation=90, ha="center", va="center", size=SMALL, zorder=8
                )
                axes.text(-4.2, 4.75, "cis, 0 mV", size=SMALL, zorder=8)
                axes.text(4.2, -5.2, "trans, +50 mV", size=SMALL, ha="right", zorder=8)
    write(
        figure,
        0.28,
        0.12,
        "The left half of each map mirrors the right. Thin lines are contours.",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "G3")


if __name__ == "__main__":
    begin()
    for wanted in sys.argv[1:] or ("G1", "G2", "G3"):
        {"G1": figure_g1, "G2": figure_g2, "G3": figure_g3}[wanted]()
