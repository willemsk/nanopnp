# ruff: noqa: RUF001
"""Figures 2-a and 2-b: the pores of the two screening studies, and the three mouth terms.

The levels are those of ``rom.py`` of Spike 2 and ``designs.py`` of Spike 2b. The resistances of
2-b are what ``terms.py`` of Spike 2b gives at 271764f for the pore of ``CASE``; ``--resistances``
in a worktree there prints them again.
"""

from __future__ import annotations

import sys
from itertools import pairwise

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import FancyArrowPatch, Rectangle
from shapes import LIQUID, frame
from style import (
    ANION,
    CATION,
    EDGE,
    INK,
    LINE,
    MUTED,
    SMALL,
    SOLID,
    WATER,
    begin,
    blank,
    canvas,
    panel,
    save,
    scale_bar,
    write,
)

FIRST = {
    "Pore radius, nm": (0.5, 0.75, 1.0, 2.0, 3.5, 5.0),
    "Membrane thickness, nm": (4.0, 6.0, 12.0),
    "NaCl concentration, M": (0.01, 0.03, 0.1, 0.3, 1.0),
    "Wall charge, C/m²": (-0.1, -0.03, -0.01, 0.0, 0.03),
}
SECOND = {
    "Pore radius, nm": (0.6, 0.85, 1.5, 2.5, 4.0, 5.0),
    "Membrane thickness, nm": (5.0, 8.0, 12.0),
    "NaCl concentration, M": (0.02, 0.06, 0.2, 0.6),
    "Wall charge, C/m²": (-0.1, -0.06, -0.02, 0.0, 0.02),
}
BLOCK = {
    "Pore radius, nm": (1.5, 2.5, 4.0),
    "Membrane thickness, nm": (5.0, 12.0, 20.0),
    "NaCl concentration, M": (0.06, 0.2),
    "Wall charge, C/m²": (-0.15, -0.1, -0.06, -0.02, 0.0, 0.02),
}
AXES = {
    "Pore radius, nm": (0.0, 5.4, (0, 1, 2, 3, 4, 5), False),
    "Membrane thickness, nm": (3.0, 21.0, (4, 8, 12, 16, 20), False),
    "NaCl concentration, M": (0.008, 1.3, (0.01, 0.03, 0.1, 0.3, 1.0), True),
    "Wall charge, C/m²": (-0.16, 0.04, (-0.15, -0.1, -0.05, 0.0), False),
}
SETS = (
    (FIRST, "o", INK, INK, "first study, 450 pores"),
    (SECOND, "s", "white", WATER, "second study, 360 pores"),
    (BLOCK, "D", "#cfe9ef", WATER, "beyond the first study's ranges, 48 pores"),
)
DEBYE_NM = {0.01: 3.04, 1.0: 0.30}


def figure_2a() -> None:
    """Draw each parameter's levels, and three extreme pores to scale."""
    figure = canvas(6.05)
    panel(figure, 0.05, 5.80, "a", "The levels of the four parameters")
    for place, (_, marker, fill, edge, name) in enumerate(SETS):
        y = 5.48 - 0.24 * place
        key = blank(figure, (0.05, y - 0.06, 0.3, 0.24))
        key.plot(0.5, 0.5, marker=marker, ms=7, mfc=fill, mec=edge, mew=1.5)
        key.set_xlim(0, 1)
        key.set_ylim(0, 1)
        write(figure, 0.38, y, name, size=SMALL)
    for row, name in enumerate(FIRST):
        low, high, ticks, logarithmic = AXES[name]
        axes = blank(figure, (0.25, 3.95 - 1.14 * row, 5.0, 0.62))
        axes.set_axis_on()
        axes.spines["left"].set_visible(False)
        axes.set_yticks([])
        if logarithmic:
            axes.set_xscale("log")
        axes.set_xlim(low, high)
        axes.set_ylim(-0.6, 2.6)
        axes.set_xticks(ticks, [f"{t:g}".replace("-", "−") for t in ticks])
        axes.minorticks_off()
        axes.tick_params(length=3)
        for lane, (levels, marker, fill, edge, _) in enumerate(SETS):
            axes.axhline(2 - lane, color=LINE, lw=0.8, zorder=0)
            axes.plot(
                levels[name],
                [2 - lane] * len(levels[name]),
                ls="none",
                marker=marker,
                ms=7,
                mfc=fill,
                mec=edge,
                mew=1.5,
                clip_on=False,
            )
        write(figure, 0.25, 3.95 - 1.14 * row + 0.68, name, weight="semibold", size=SMALL)

    panel(figure, 5.75, 5.80, "b", "Extreme pores, to one scale")
    inch, reach = 0.105, 6.5
    pores = (
        (0.5, 4.0, "radius 0.5 nm,\nthickness 4 nm"),
        (5.0, 12.0, "radius 5 nm,\nthickness 12 nm"),
        (4.0, 20.0, "radius 4 nm,\nthickness 20 nm"),
    )
    tall = 33.0
    for column, (radius, thickness, words) in enumerate(pores):
        left = 5.75 + column * (2 * reach * inch + 0.05)
        axes = blank(figure, (left, 2.02, 2 * reach * inch - 0.05, tall * inch))
        axes.set_xlim(-reach + 0.2, reach - 0.2)
        axes.set_ylim(-tall / 2, tall / 2)
        axes.add_patch(Rectangle((-reach, -tall / 2), 2 * reach, tall, fc=LIQUID, ec="none"))
        for way in (1, -1):
            axes.add_patch(
                Rectangle(
                    (radius if way > 0 else -reach - 1, -thickness / 2),
                    reach + 1 - radius,
                    thickness,
                    fc=SOLID,
                    ec=INK,
                    lw=1.2,
                    zorder=3,
                )
            )
        frame(axes)
        write(figure, left, 1.86, words, size=SMALL, va="top", linespacing=1.35)
        if column == 0:
            scale_bar(axes, -5.6, -15.6, 5.0, "5 nm")
    y = 0.72
    for salt, x in ((0.01, 5.75), (1.0, 7.95)):
        length = DEBYE_NM[salt] * inch
        bar = blank(figure, (x, y - 0.18, 2.1, 0.3))
        bar.set_xlim(0, 2.1)
        bar.set_ylim(0, 0.3)
        bar.plot([0, length], [0.09, 0.09], color=CATION, lw=5, solid_capstyle="butt")
        write(
            figure,
            x + length + 0.08,
            y - 0.13,
            f"{DEBYE_NM[salt]:.1f} nm at {salt:g} M",
            size=SMALL,
        )
    write(figure, 5.75, y + 0.14, "Debye length, to the same scale", size=SMALL, weight="semibold")
    save(figure, "2-a")


CASE = {"concentration_M": 0.01, "radius_nm": 1.0, "thickness_nm": 6.0, "charge_C_m2": -0.1}
NA = {"V3": (10.736, 0.357), "W1": (4.214, 0.357), "W2": (5.022, 0.473)}
"""Both mouths together and the lumen, in gigaohm, on the path that carries the current."""

CONDUCTANCE_NS = {"V3": 0.090, "W1": 0.219, "W2": 0.186}
REFERENCE_NS = 0.221  # from results/reference.csv of Spike 2


def resistor(
    axes: Axes, x: float, low: float, high: float, colour: str, wide: float = 0.17
) -> None:
    """Draw a vertical zigzag between two heights, with a short lead at each end."""
    lead = 0.16 * (high - low)
    inner = np.linspace(low + lead, high - lead, 9)
    across = x + wide * np.array([0, 1, -1, 1, -1, 1, -1, 1, 0])
    axes.plot(
        np.r_[x, across, x],
        np.r_[low, inner, high],
        color=colour,
        lw=2.0,
        zorder=8,
        solid_joinstyle="round",
        solid_capstyle="round",
    )


def chain(axes: Axes, x: float, colour: str, label: str, *, wide: float = 0.17) -> None:
    """Draw a path through mouth, lumen and mouth."""
    ends = (-5.6, -3.0, 3.0, 5.6)
    for low, high in pairwise(ends):
        resistor(axes, x, low, high, colour, wide)
    for z in ends:
        axes.plot(x, z, marker="o", ms=4.0, color=colour, zorder=9)
    axes.text(x, 5.95, label, ha="center", va="bottom", color=colour, weight="semibold", zorder=9)


def figure_2b() -> None:
    """Draw the three terms over one pore, and their resistances to scale."""
    figure = canvas(6.35)
    titles = {
        "V3": ("Original mouth term", "One path for each ion. The mouths\nhold bulk electrolyte."),
        "W1": (
            "Single series",
            "One path for the total current. Both\nions conduct in the mouths.",
        ),
        "W2": (
            "Corrected, ion-specific",
            "One path for each ion. The ion cloud\nchanges each mouth, and the flow\n"
            "carries charge on a branch of its own.",
        ),
    }
    side = 3.1
    for column, (name, (title, words)) in enumerate(titles.items()):
        left = 0.05 + column * (side + 0.32)
        panel(figure, left, 6.10, "abc"[column], title)
        write(figure, left, 5.90, words, size=SMALL, va="top", linespacing=1.4)
        axes = blank(figure, (left, 2.28, side, 2.95))
        axes.set_xlim(-3.6, 3.6)
        axes.set_ylim(-6.9, 6.9)
        axes.add_patch(Rectangle((-3.6, -6.9), 7.2, 13.8, fc=LIQUID, ec="none"))
        for way in (1, -1):
            axes.add_patch(
                Rectangle(
                    (1.75 if way > 0 else -4.6, -3), 2.85, 6, fc=SOLID, ec=INK, lw=1.2, zorder=3
                )
            )
            for z in np.linspace(-2.6, 2.6, 7):
                axes.plot([way * 1.95, way * 2.2], [z, z], color=INK, lw=1.7, zorder=4)
        if name == "W2":
            for z in (3.0, -3.0):
                for reach, shade in ((2.7, 0.10), (1.9, 0.16)):
                    turn = np.linspace(0, np.pi, 60)
                    axes.fill(
                        reach * np.cos(turn),
                        z + np.sign(z) * reach * np.sin(turn) * 1.05,
                        color=CATION,
                        alpha=shade,
                        lw=0,
                        zorder=2,
                    )
        if name == "W1":
            chain(axes, 0.0, INK, "Na⁺ and Cl⁻", wide=0.24)
        else:
            chain(axes, -0.85, CATION, "Na⁺")
            chain(axes, 0.85, ANION, "Cl⁻")
        if name == "W2":
            axes.add_patch(
                FancyArrowPatch(
                    (0, -5.6),
                    (0, 5.6),
                    arrowstyle="-|>",
                    mutation_scale=15,
                    color=WATER,
                    lw=2.4,
                    zorder=7,
                )
            )
            axes.text(
                0, 5.95, "flow", ha="center", va="bottom", color=WATER, weight="semibold", zorder=9
            )
        if column == 0:
            axes.text(-3.45, 4.3, "mouth", size=SMALL, va="center")
            axes.text(-3.45, 0.0, "lumen", size=SMALL, va="center", zorder=5)
            axes.text(-3.45, -4.3, "mouth", size=SMALL, va="center")
        frame(axes)

        bar = blank(figure, (left, 0.92, side, 0.62))
        bar.set_xlim(0, 11.6)
        bar.set_ylim(0, 1)
        mouths, lumen = NA[name]
        colour = INK if name == "W1" else CATION
        start = 0.0
        for part, length in (("mouth", mouths / 2), ("lumen", lumen), ("mouth", mouths / 2)):
            bar.add_patch(
                Rectangle(
                    (start, 0.32),
                    length,
                    0.46,
                    fc="white" if part == "lumen" else colour,
                    ec=colour,
                    lw=1.5,
                    alpha=1.0,
                    hatch="////" if part == "lumen" else None,
                )
            )
            if part == "mouth":
                bar.text(
                    start + length / 2,
                    0.55,
                    f"{length:.1f}",
                    ha="center",
                    va="center",
                    color="white",
                    weight="semibold",
                )
            start += length
        bar.annotate(
            f"lumen {lumen:.2f}",
            (mouths / 2 + lumen / 2, 0.32),
            xytext=(mouths / 2 + lumen / 2, -0.12),
            ha="center",
            va="top",
            size=SMALL,
            arrowprops={"arrowstyle": "-", "color": EDGE, "lw": 0.8},
        )
        write(
            figure,
            left,
            1.72,
            "Resistance to both ions, GΩ" if name == "W1" else "Resistance to Na⁺, GΩ",
            size=SMALL,
            weight="semibold",
        )
        write(
            figure,
            left,
            0.42,
            f"conductance of the pore: {CONDUCTANCE_NS[name]:.2f} nS",
            size=SMALL,
        )
    write(
        figure,
        0.05,
        0.12,
        f"Values for a radius of 1 nm, a thickness of 6 nm, −0.1 C/m² and 0.01 M. "
        f"The 2D model gives {REFERENCE_NS:.2f} nS. "
        "Cl⁻ meets thousands of GΩ in the lumen.",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "2-b")


def resistances() -> None:
    """Print the values of 2-b; run it in the folder of Spike 2b at its commit."""
    sys.path.insert(0, ".")
    import rom
    import terms

    design = rom.Design(*CASE.values())
    parts = terms.lumen(design)
    length, radius = design.thickness, design.radius
    kappa = parts.bulk_conductivity
    total = sum(parts.migration) + parts.advection[0] - parts.advection[1]
    factor = terms.mouth_factor(parts.enrichment[0], radius, parts.screening_length)
    rows = {
        "V3": (1 / (2 * radius * kappa[0]), length / (parts.migration[0] + parts.advection[0])),
        "W1": (1 / (2 * radius * sum(kappa)), length / total),
        "W2": (factor / (2 * radius * kappa[0]), length / parts.migration[0]),
    }
    for name, (mouths, lumen) in rows.items():
        siemens = terms.evaluate(name, design).conductance_S
        sys.stdout.write(
            f"{name}: {mouths / 1e9:.3f} {lumen / 1e9:.3f} GOhm, {siemens * 1e9:.3f} nS\n"
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["--resistances"]:
        resistances()
        raise SystemExit
    begin()
    for wanted in sys.argv[1:] or ("2-a", "2-b"):
        {"2-a": figure_2a, "2-b": figure_2b}[wanted]()
