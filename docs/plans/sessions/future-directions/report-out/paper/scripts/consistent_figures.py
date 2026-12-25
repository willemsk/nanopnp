# ruff: noqa: RUF001
"""Figures 5a-a, 5a-b, 5b-a, 5b-b and 5c-a: the wall, the rim, friction and the buffer.

The first three read what ``solves/spike5a_rim.py`` and ``solves/spike5b_wall.py`` keep. The other
two are schematics.
"""

from __future__ import annotations

import sys

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle
from shapes import LIQUID, draw_mesh, frame
from style import (
    ANION,
    CACHE,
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
    framed,
    panel,
    save,
    scale_bar,
    write,
)

RADIUS = 2.0
MEMBRANE, ION_FREE = 3.2, 78.15
BAND_NM = 0.15
DEBYE_HALF_MOLAR_NM = 0.43


def blended(r: np.ndarray) -> np.ndarray:
    """Return the solid fraction of Spike 5a's K2 across the wall."""
    x = np.clip((r - RADIUS) / BAND_NM + 0.5, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def figure_5aa() -> None:
    """Draw the solid fraction and the permittivity across the wall, sharp and blended."""
    sharp, smooth = (np.load(CACHE / f"spike5a-{case}.npz") for case in ("k1", "k2"))
    figure = canvas(3.95)
    r = smooth["across"]
    wet = r < RADIUS
    chi = blended(r)
    permittivity = {
        "sharp": np.where(wet, ION_FREE * sharp["fluid"], MEMBRANE),
        # In the membrane the blend's other end is ion-free water, as the program has it.
        "blended": chi * MEMBRANE + (1 - chi) * np.where(wet, ION_FREE * smooth["fluid"], ION_FREE),
    }
    solid = {"sharp": np.where(wet, 0.0, 1.0), "blended": chi}
    looks = {
        "sharp": {"color": INK, "lw": 1.8, "ls": (0, (5, 2.5))},
        "blended": {"color": WATER, "lw": 2.4},
    }
    panels = (
        ("Solid fraction, χ", solid, (-0.04, 1.08), (0, 0.5, 1)),
        ("Relative permittivity", permittivity, (0, 84), (0, 20, 40, 60, 80)),
    )
    for column, (title, curves, limits, ticks) in enumerate(panels):
        left = 0.55 + column * 5.0
        axes = framed(figure, (left, 0.62, 4.3, 2.85))
        axes.axvspan(RADIUS, 2.3, color=SOLID, lw=0, alpha=0.65)
        axes.axvspan(RADIUS - BAND_NM / 2, RADIUS, color=WATER, lw=0, alpha=0.16)
        for name, curve in curves.items():
            axes.plot(r, curve, **looks[name], label=f"{name} wall")
        axes.set_xlim(1.7, 2.3)
        axes.set_ylim(*limits)
        axes.set_yticks(ticks)
        axes.set_xlabel("distance from the axis, nm")
        panel(figure, left - 0.5, 3.70, "ab"[column], title)
        top = limits[1]
        axes.text(
            2.285, 0.93 * top if column else 0.08, "membrane", ha="right", va="center", size=SMALL
        )
        axes.text(1.715, 0.10 * top if column else 0.08, "electrolyte", va="center", size=SMALL)
        if column == 0:
            axes.legend(loc="center left", bbox_to_anchor=(0.02, 0.62))
            axes.annotate(
                "half of the blend\nlies in the electrolyte",
                (1.955, 0.30),
                xytext=(1.80, 0.34),
                ha="center",
                va="center",
                size=SMALL,
                linespacing=1.35,
                arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.8},
            )
        else:
            axes.text(2.285, 8.0, f"{MEMBRANE}", ha="right", va="center", weight="semibold")
    save(figure, "5a-a")


def figure_5ab() -> None:
    """Map the force that no pressure balances around a rim, for both walls."""
    figure = canvas(5.05)
    side = 4.05
    titles = {"k1": "Sharp wall", "k2": "Blended wall"}
    shown = None
    for column, (case, title) in enumerate(titles.items()):
        held = np.load(CACHE / f"spike5a-{case}.npz")
        r, z = held["r"], held["z"]
        left = 0.05 + column * (side + 0.35)
        dry = (r[None] > RADIUS) & (z[:, None] < 3.0)
        axes = blank(figure, (left, 0.45, side, side))
        size = np.ma.masked_array(np.maximum(held["force"], 1e-6), dry)
        span = (1.7, 2.3, 2.7, 3.3)
        shown = axes.imshow(
            size[::2, ::2],
            extent=span,
            origin="lower",
            cmap="YlGnBu",
            norm=LogNorm(1e-3, 1e2),
            interpolation="nearest",
        )
        axes.add_patch(Rectangle((RADIUS, 2.7), 0.3, 0.3, fc=SOLID, ec=INK, lw=1.3))
        axes.add_patch(Circle((RADIUS, 3.0), 0.05, fc="none", ec=INK, lw=1.6, zorder=6))
        axes.set_xlim(*span[:2])
        axes.set_ylim(*span[2:])
        frame(axes)
        share = 100 * float(held["share within 0.05 nm of a rim"])
        axes.text(2.15, 2.85, "membrane", ha="center", va="center")
        axes.annotate(
            f"{share:.1f} % of its square lies\nwithin 0.05 nm of a rim"
            if share > 50
            else f"{share:.0f} % of its square lies\nwithin 0.05 nm of a rim",
            (2.02, 3.047),
            xytext=(2.03, 3.19),
            va="bottom",
            size=SMALL,
            linespacing=1.35,
            arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.9, "shrinkB": 0},
            bbox={"fc": "white", "ec": "none", "alpha": 0.85, "pad": 2},
        )
        axes.text(
            1.71,
            2.72,
            "lumen",
            va="bottom",
            size=SMALL,
            bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1.5},
        )
        axes.text(
            1.71,
            3.28,
            "cis",
            va="top",
            size=SMALL,
            bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1.5},
        )
        if column == 0:
            scale_bar(axes, 2.17, 2.72, 0.1, "0.1 nm")
        panel(figure, left, 4.80, "ab"[column], title)
    wide, high = figure.get_size_inches()
    bar = figure.add_axes((8.80 / wide, 0.75 / high, 0.16 / wide, 3.0 / high))
    figure.colorbar(shown, cax=bar)
    bar.tick_params(length=3, labelsize=SMALL)
    bar.minorticks_off()
    write(
        figure,
        8.78,
        4.62,
        "unbalanced\nforce, in the\nsolve's unit",
        size=SMALL,
        linespacing=1.35,
        va="top",
    )
    save(figure, "5a-b")


def figure_5ba() -> None:
    """Draw both meshes at the wall and the profile of Cl- that each can carry."""
    held = dict(np.load(CACHE / "spike5b-wall.npz"))
    at = float(held["z_nm"])
    figure = canvas(5.55)
    side = 4.45
    for column, (tag, size) in enumerate((("coarse", "1.0"), ("fine", "0.2"))):
        left = 0.62 + column * (side + 0.42)
        mesh = {k.removesuffix(f" {tag}"): v for k, v in held.items() if k.endswith(f" {tag}")}
        window = (0.6, 2.25, at - 0.38, at + 0.38)
        axes = blank(figure, (left, 0.62, side, side * 0.76 / 1.65))
        draw_mesh(axes, mesh, window, 1.0)
        frame(axes)
        axes.axhline(at, color=ANION, lw=1.4, ls=(0, (5, 2.5)), zorder=7)
        axes.plot(
            [RADIUS - DEBYE_HALF_MOLAR_NM, RADIUS],
            [at - 0.24] * 2,
            color=CATION,
            lw=5,
            solid_capstyle="butt",
            zorder=9,
        )
        axes.text(
            RADIUS - DEBYE_HALF_MOLAR_NM - 0.03,
            at - 0.24,
            "Debye length, 0.43 nm",
            ha="right",
            va="center",
            size=SMALL,
            zorder=9,
            bbox={"fc": "white", "ec": "none", "alpha": 0.85, "pad": 1.5},
        )
        axes.text(
            2.125,
            at + 0.2,
            "membrane",
            rotation=90,
            ha="center",
            va="center",
            size=SMALL,
            zorder=9,
            bbox={"fc": SOLID, "ec": "none", "pad": 1.5},
        )
        if column == 0:
            scale_bar(axes, 0.66, at + 0.24, 0.2, "0.2 nm")
        curve = framed(figure, (left, 3.05, side, 2.05))
        profile = held[f"profile {tag}"] / 5.0
        curve.axhspan(-14, 0, color="#f6d9d6", lw=0)
        curve.axhline(0, color=INK, lw=0.9)
        curve.plot(held["r"], profile, color=ANION, lw=2.4)
        curve.axvspan(RADIUS, 2.25, color=SOLID, lw=0)
        curve.set_xlim(window[0], window[1])
        curve.set_ylim(-14, 105)
        curve.set_yticks((0, 25, 50, 75, 100))
        curve.set_xticks((1.0, 1.5, 2.0))
        curve.tick_params(axis="x", labelsize=SMALL)
        if column == 0:
            curve.set_ylabel("Cl⁻, % of its bulk value")
            curve.text(0.64, -8, "below zero: impossible", va="center", size=SMALL)
        near = curve.inset_axes((0.075, 0.24, 0.36, 0.40))
        near.axhspan(-4, 0, color="#f6d9d6", lw=0)
        near.axhline(0, color=INK, lw=0.9)
        near.plot(held["r"], profile, color=ANION, lw=2.4)
        near.plot(held["r"][-1], profile[-1], marker="o", ms=5, color=ANION, mec=INK, clip_on=False)
        near.set_xlim(1.88, 2.0)
        near.set_ylim(-4, 16)
        near.set_xticks((1.9, 2.0))
        near.set_yticks((0, 10))
        near.tick_params(labelsize=SMALL - 1, length=2.5)
        near.spines[["top", "right"]].set_visible(True)
        end = f"{profile[-1]:.1f} % at the wall".replace("-", "−")
        near.text(0.97, 0.94, end, transform=near.transAxes, ha="right", va="top", size=SMALL)
        if column == 0:
            curve.text(1.97, 100, "the solve stops here", ha="right", va="top", size=SMALL)
        panel(
            figure,
            left - 0.57 if column == 0 else left,
            5.30,
            "ab"[column],
            f"Elements of {size} nm at the wall",
        )
        write(
            figure,
            left,
            0.36,
            "Dashed, the line along which Cl⁻ is drawn above.",
            size=SMALL,
            color=MUTED,
        )
    write(
        figure,
        0.05,
        0.10,
        "Distances from the axis in nm. Coupled-flux model without stabilisation, "
        "at 0.5 M, zero bias and a wall charge of −0.08 C/m².",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "5b-a")


def ball(axes: Axes, x: float, y: float, sign: int, radius: float = 0.34) -> None:
    """Draw an ion as a filled circle with its sign."""
    axes.add_patch(
        Circle((x, y), radius, fc=CATION if sign > 0 else ANION, ec=INK, lw=1.3, zorder=6)
    )
    arm = radius * 0.45
    axes.plot([x - arm, x + arm], [y, y], color="white", lw=2.4, zorder=7)
    if sign > 0:
        axes.plot([x, x], [y - arm, y + arm], color="white", lw=2.4, zorder=7)


def arrow(
    axes: Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    colour: str,
    lw: float = 2.0,
    *,
    dashed: bool = False,
) -> None:
    """Draw a solid or a dashed arrow."""
    axes.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=13,
            color=colour,
            lw=lw,
            ls=(0, (3, 2)) if dashed else "-",
            shrinkA=0,
            shrinkB=0,
            zorder=5,
        )
    )


def spring(
    axes: Axes, start: tuple[float, float], end: tuple[float, float], colour: str, lw: float
) -> None:
    """Draw a zigzag link between two points."""
    a, b = np.array(start), np.array(end)
    along = b - a
    normal = np.array([-along[1], along[0]]) / np.hypot(*along)
    share = np.linspace(0.12, 0.88, 13)
    sway = 0.09 * np.tile([1, -1], 7)[:13]
    points = [
        a,
        a + 0.08 * along,
        *(a + s * along + w * normal for s, w in zip(share, sway, strict=True)),
        a + 0.92 * along,
        b,
    ]
    axes.plot(*np.array(points).T, color=colour, lw=lw, zorder=4, solid_joinstyle="round")


def figure_5bb() -> None:
    """Draw the three frictions under a field and along a gradient of salt."""
    figure = canvas(4.55)
    side, tall = 4.8, 2.55
    for column, title in enumerate(("Under an electric field", "Down a gradient of salt")):
        left = 0.05 + column * (side + 0.3)
        panel(figure, left, 4.30, "ab"[column], title)
        axes = blank(figure, (left, 1.50, side, tall))
        axes.set_xlim(0, 7.2)
        axes.set_ylim(0, 7.2 * tall / side)
        high = 7.2 * tall / side
        axes.add_patch(Rectangle((0, 0), 7.2, high, fc=LIQUID, ec="none", zorder=0))
        frame(axes)
        if column == 0:
            (xa, ya), (xb, yb) = (4.55, 2.45), (2.65, 1.25)
            arrow(axes, (xa + 0.36, ya), (xa + 1.55, ya), INK, 2.6)
            arrow(axes, (xb - 0.36, yb), (xb - 1.55, yb), INK, 2.6)
            arrow(axes, (xa - 0.36, ya), (xa - 1.05, ya), WATER)
            arrow(axes, (xb + 0.36, yb), (xb + 1.05, yb), WATER)
            spring(axes, (xa - 0.22, ya - 0.26), (xb + 0.22, yb + 0.26), INK, 1.8)
            axes.text(
                xa, ya + 0.45, "Na⁺", ha="center", va="bottom", color=CATION, weight="semibold"
            )
            axes.text(xb, yb - 0.45, "Cl⁻", ha="center", va="top", color=ANION, weight="semibold")
            axes.text(xa + 0.95, ya - 0.18, "moves", ha="center", va="top", size=SMALL)
            axes.text(xb - 0.95, yb - 0.18, "moves", ha="center", va="top", size=SMALL)
            axes.text(
                xa - 1.15,
                ya + 0.02,
                "drag of the water",
                ha="right",
                va="center",
                color=WATER,
                size=SMALL,
            )
            axes.text(
                xb + 1.15, yb - 0.02, "drag of the water", va="center", color=WATER, size=SMALL
            )
            axes.text(4.05, 1.78, "drag of the other ion", va="center", size=SMALL)
            arrow(axes, (0.35, high - 0.35), (1.55, high - 0.35), EDGE, 1.6, dashed=True)
            axes.text(1.65, high - 0.35, "field", va="center", size=SMALL, color=MUTED)
        else:
            axes.imshow(
                np.linspace(1, 0, 256)[None],
                extent=(0, 7.2, 0, high),
                cmap=LinearSegmentedColormap.from_list("salt", [LIQUID, "#b7dde7"]),
                aspect="auto",
                zorder=1,
            )
            for (x, y), sign in (((3.2, 2.45), 1), ((3.2, 1.15), -1)):
                ball_y = y
                arrow(axes, (x + 0.36, ball_y), (x + 1.55, ball_y), INK, 2.6)
                arrow(axes, (x - 0.36, ball_y), (x - 1.05, ball_y), WATER)
                name, colour = ("Na⁺", CATION) if sign > 0 else ("Cl⁻", ANION)
                axes.text(
                    x,
                    y + 0.45 * sign,
                    name,
                    ha="center",
                    va="bottom" if sign > 0 else "top",
                    color=colour,
                    weight="semibold",
                    zorder=8,
                )
                axes.text(x + 0.95, y - 0.18, "moves", ha="center", va="top", size=SMALL)
            axes.plot([3.2, 3.2], [1.49, 2.11], color=EDGE, lw=1.4, ls=(0, (2, 2)), zorder=4)
            axes.text(3.35, 1.80, "no relative motion, no drag", va="center", size=SMALL)
            axes.text(0.2, high - 0.32, "more salt", va="center", size=SMALL, color=MUTED, zorder=8)
            axes.text(
                7.0,
                high - 0.32,
                "less salt",
                va="center",
                ha="right",
                size=SMALL,
                color=MUTED,
                zorder=8,
            )
        if column == 0:
            ball(axes, xa, ya, 1)
            ball(axes, xb, yb, -1)
        else:
            ball(axes, 3.2, 2.45, 1)
            ball(axes, 3.2, 1.15, -1)

        bars = blank(figure, (left, 0.42, side, 0.62))
        bars.set_xlim(0, 100)
        bars.set_ylim(0, 1)
        between = 26 if column == 0 else 0
        bars.add_patch(Rectangle((0, 0.2), 100 - between, 0.6, fc=WATER, ec=INK, lw=1.0))
        bars.text(
            (100 - between) / 2,
            0.5,
            "friction with the water",
            ha="center",
            va="center",
            color="white",
            size=SMALL,
            weight="semibold",
        )
        if between:
            bars.add_patch(
                Rectangle(
                    (100 - between, 0.2), between, 0.6, fc="white", ec=INK, lw=1.0, hatch="////"
                )
            )
            bars.text(
                100 - between / 2,
                0.5,
                "26 %",
                ha="center",
                va="center",
                weight="semibold",
                bbox={"fc": "white", "ec": "none", "pad": 1.5},
            )
        words = (
            "Resistance to the current at 1 M"
            if column == 0
            else "Resistance to the diffusion of salt"
        )
        write(figure, left, 1.12, words, size=SMALL, weight="semibold")
    write(
        figure,
        0.05,
        0.14,
        "Schematic. The share of 26 % is the stand-in that Spike 5b took from the fits of ePNP-NS.",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "5b-b")


def figure_5ca() -> None:
    """Draw the four species, the two reactions and the two sums they leave alone."""
    figure = canvas(4.75)
    panel(figure, 0.05, 4.50, "a", "Four species, two reactions")
    left = blank(figure, (0.05, 0.35, 3.75, 3.95))
    left.set_xlim(0, 3.75)
    left.set_ylim(0, 3.95)

    def species(x: float, y: float, name: str, words: str) -> None:
        left.add_patch(
            FancyBboxPatch(
                (x - 0.44, y - 0.24),
                0.88,
                0.48,
                boxstyle="round,pad=0,rounding_size=0.14",
                fc="white",
                ec=INK,
                lw=1.4,
                zorder=5,
            )
        )
        left.text(x, y, name, ha="center", va="center", weight="semibold", size=12, zorder=6)
        left.text(x, y - 0.32, words, ha="center", va="top", size=SMALL, color=MUTED)

    left.text(0.05, 3.72, "The buffer", weight="semibold", color=INK)
    left.text(0.05, 1.62, "The water", weight="semibold", color=WATER)
    species(0.58, 2.95, "HB", "acid")
    species(2.05, 2.95, "B", "base")
    species(3.18, 2.95, "H⁺", "proton")
    left.text(2.615, 2.95, "+", ha="center", va="center", size=13)
    left.add_patch(
        FancyArrowPatch(
            (1.13, 3.02), (1.51, 3.02), arrowstyle="-|>", mutation_scale=11, color=INK, lw=1.8
        )
    )
    left.add_patch(
        FancyArrowPatch(
            (1.51, 2.88), (1.13, 2.88), arrowstyle="-|>", mutation_scale=11, color=INK, lw=1.8
        )
    )
    left.text(0.58, 0.85, "H₂O", ha="center", va="center", size=12, color=MUTED)
    left.text(0.58, 0.53, "not solved for", ha="center", va="top", size=SMALL, color=MUTED)
    species(2.05, 0.85, "OH⁻", "hydroxide")
    species(3.18, 0.85, "H⁺", "the same proton")
    left.text(2.615, 0.85, "+", ha="center", va="center", size=13)
    left.add_patch(
        FancyArrowPatch(
            (1.13, 0.92), (1.51, 0.92), arrowstyle="-|>", mutation_scale=11, color=WATER, lw=1.8
        )
    )
    left.add_patch(
        FancyArrowPatch(
            (1.51, 0.78), (1.13, 0.78), arrowstyle="-|>", mutation_scale=11, color=WATER, lw=1.8
        )
    )

    panel(
        figure,
        4.15,
        4.50,
        "b",
        "What each reaction produces, and the two sums that it leaves alone",
    )
    table = blank(figure, (4.15, 0.35, 5.8, 3.95))
    table.set_xlim(0, 5.8)
    table.set_ylim(0, 3.95)
    columns = {"buffer": 1.45, "water": 2.45, "total": 3.80, "excess": 5.10}
    rows = {"HB": 2.62, "B": 2.10, "H⁺": 1.58, "OH⁻": 1.06}
    heads = (
        ("buffer", "buffer\nreaction", INK),
        ("water", "water's\nreaction", WATER),
        ("total", "total\nbuffer", INK),
        ("excess", "protons\nin excess", INK),
    )
    for key, words, colour in heads:
        table.text(
            columns[key],
            3.10,
            words,
            ha="center",
            va="bottom",
            weight="semibold",
            color=colour,
            size=SMALL + 0.5,
            linespacing=1.3,
        )
    for key in ("total", "excess"):
        table.add_patch(
            FancyBboxPatch(
                (columns[key] - 0.55, 0.0),
                1.10,
                3.72,
                boxstyle="round,pad=0,rounding_size=0.10",
                fc="#eef0f4",
                ec="none",
                zorder=0,
            )
        )
    signs = {
        "buffer": {"HB": -1, "B": 1, "H⁺": 1, "OH⁻": 0},
        "water": {"HB": 0, "B": 0, "H⁺": 1, "OH⁻": 1},
        "total": {"HB": 1, "B": 1, "H⁺": 0, "OH⁻": 0},
        "excess": {"HB": 1, "B": 0, "H⁺": 1, "OH⁻": -1},
    }
    for name, y in rows.items():
        table.plot([0, 5.65], [y + 0.26] * 2, color=LINE, lw=0.9, zorder=1)
        table.text(0.05, y, name, va="center", weight="semibold", size=12)
        for key, x in columns.items():
            value = signs[key][name]
            if key in ("total", "excess"):
                text = {1: "added", -1: "subtracted", 0: "·"}[value]
                table.text(
                    x,
                    y,
                    text,
                    ha="center",
                    va="center",
                    size=SMALL,
                    color=INK if value else MUTED,
                    zorder=3,
                )
            elif value:
                pale, colour = ("white", INK) if key == "buffer" else ("#dcf0f5", WATER)
                table.add_patch(Circle((x, y), 0.19, fc=pale, ec=colour, lw=1.4))
                table.text(
                    x,
                    y,
                    "+1" if value > 0 else "−1",
                    ha="center",
                    va="center",
                    size=SMALL,
                    weight="semibold",
                )
            else:
                table.text(x, y, "·", ha="center", va="center", size=SMALL, color=MUTED)
    table.plot([0, 5.65], [0.80] * 2, color=INK, lw=1.1)
    table.text(0.05, 0.42, "both reactions\nin the sum", va="center", size=SMALL, linespacing=1.3)
    table.text(
        columns["total"],
        0.42,
        "−1 + 1 = 0\n0",
        ha="center",
        va="center",
        size=SMALL,
        linespacing=1.45,
    )
    table.text(
        columns["excess"],
        0.42,
        "−1 + 1 = 0\n1 − 1 = 0",
        ha="center",
        va="center",
        size=SMALL,
        linespacing=1.45,
    )
    table.text(2.45, 0.545, "buffer reaction", ha="center", va="center", size=SMALL, color=INK)
    table.text(2.45, 0.295, "water's reaction", ha="center", va="center", size=SMALL, color=WATER)
    write(
        figure,
        0.05,
        0.10,
        "The reactions cancel in both sums, so these two are the equations that are solved. "
        "The two equilibria give the four concentrations back.",
        size=SMALL,
        color=MUTED,
    )
    save(figure, "5c-a")


if __name__ == "__main__":
    begin()
    known = {
        "5a-a": figure_5aa,
        "5a-b": figure_5ab,
        "5b-a": figure_5ba,
        "5b-b": figure_5bb,
        "5c-a": figure_5ca,
    }
    for wanted in sys.argv[1:] or known:
        known[wanted]()
