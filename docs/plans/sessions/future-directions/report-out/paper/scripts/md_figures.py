# ruff: noqa: RUF001
"""Figures 4-d and 4-e: the two models of the electrolyte, and a diffusivity from a trajectory.

Model M's terms are read from Spike 4's force-field file and model O's from ``amber14/opc.xml`` of
OpenMM 8.6.1, which the spike used. ``opc()`` holds O's values, read from that file.
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from io import BytesIO
from xml.etree import ElementTree

import numpy as np
from boxes import COMMIT, HYDROGEN, OXYGEN, SPIKE
from matplotlib.axes import Axes
from matplotlib.patches import Arc, Circle, FancyArrowPatch
from shapes import BOTH_WAYS
from style import (
    ANION,
    CATION,
    EDGE,
    INK,
    MUTED,
    SMALL,
    begin,
    blank,
    canvas,
    committed,
    framed,
    panel,
    save,
    scale_bar,
    write,
)


@dataclass(frozen=True)
class Model:
    """One model of the electrolyte: lengths in nm, the angle in radians and charges in e."""

    title: str
    ions: str
    bond: float
    angle: float
    site: float
    hydrogen: float
    oxygen_sigma: float
    charge: float
    own: dict[str, float]
    with_oxygen: dict[str, float]


def madrid() -> Model:
    """Return TIP4P/2005 with Madrid-Transport ions, from the spike's force-field file."""
    root = ElementTree.fromstring(
        committed(COMMIT, f"{SPIKE}/forcefields/madrid-transport-tip4p2005.xml")
    )
    names = {"tip4p2005-O": "O", "madrid-Na": "Na", "madrid-Cl": "Cl"}
    sigma = {
        frozenset({names[row.attrib["type1"]], names[row.attrib["type2"]]}): float(
            row.attrib["sigma"]
        )
        for row in root.iter("NBFixPair")
    }
    charge = {
        atom.attrib["name"]: float(atom.attrib["charge"])
        for atom in root.iter("Atom")
        if "charge" in atom.attrib and "name" in atom.attrib
    }
    bond = next(float(b.attrib["length"]) for b in root.iter("Bond") if "length" in b.attrib)
    angle = float(next(root.iter("Angle")).attrib["angle"])
    weight = float(next(root.iter("VirtualSite")).attrib["weight2"])
    return Model(
        "TIP4P/2005 water with\nMadrid-Transport ions",
        "scaled",
        bond,
        angle,
        2 * weight * bond * math.cos(angle / 2),
        charge["H1"],
        sigma[frozenset({"O"})],
        charge["NA"],
        {ion: sigma[frozenset({ion})] for ion in ("Na", "Cl")},
        {ion: sigma[frozenset({ion, "O"})] for ion in ("Na", "Cl")},
    )


def opc() -> Model:
    """Return OPC with unscaled ions, as ``amber14/opc.xml`` of OpenMM 8.6.1 states them."""
    bond, angle, weight = 0.087243313, 1.8081424254418306, 0.1477206094707121
    oxygen = 0.3166552081964338
    own = {"Na": 0.2613896839023756, "Cl": 0.4205041949622401}
    return Model(
        "OPC water with\nwhole-charge ions",
        "whole",
        bond,
        angle,
        2 * weight * bond * math.cos(angle / 2),
        0.679142,
        oxygen,
        1.0,
        own,
        # The Lorentz-Berthelot rule: the mean of the two diameters.
        {ion: (value + oxygen) / 2 for ion, value in own.items()},
    )


def signed(value: float, digits: int) -> str:
    """Return a number with its sign, in the text's minus sign."""
    return f"{value:+.{digits}f}".replace("-", "−")


def molecule(axes: Axes, model: Model) -> None:
    """Draw one water to scale with its four sites, distances, angle and charges."""
    half = model.angle / 2
    ways = {way: model.bond * np.array([way * math.sin(half), -math.cos(half)]) for way in (-1, 1)}
    for at in ways.values():
        axes.plot(
            *zip((0, 0), at, strict=True), color=OXYGEN, lw=9, solid_capstyle="round", zorder=2
        )
        axes.add_patch(Circle(at, 0.016, fc=HYDROGEN, ec=INK, lw=1.2, zorder=4))
        axes.text(*at, "H", ha="center", va="center", zorder=5)
    axes.add_patch(Circle((0, 0), 0.026, fc=OXYGEN, ec=INK, lw=1.2, zorder=3))
    axes.text(0, 0.010, "O", ha="center", va="center", zorder=5)
    axes.plot(0, -model.site, marker="D", ms=7, mfc=INK, mec="white", mew=0.8, zorder=6)
    turn = math.degrees(half)
    axes.add_patch(
        Arc((0, 0), 0.080, 0.080, theta1=-90 - turn, theta2=-90 + turn, color=INK, lw=1.0, zorder=5)
    )
    axes.text(0, -0.048, f"{math.degrees(model.angle):.1f}°", ha="center", va="top", size=SMALL)
    # The bond's length, on a line beside the bond.
    end = ways[1]
    out = np.array([math.cos(half), math.sin(half)]) * 0.028
    axes.add_patch(FancyArrowPatch(out, end + out, **BOTH_WAYS))
    axes.text(*(end / 2 + out * 1.35), f"{model.bond:.4f} nm", ha="left", va="center", size=SMALL)
    axes.text(-0.031, 0.026, "oxygen, no charge", ha="right", va="center", size=SMALL)
    axes.text(
        ways[-1][0],
        ways[-1][1] - 0.022,
        f"{signed(model.hydrogen, 4)} e",
        ha="center",
        va="top",
        size=SMALL,
    )
    axes.text(
        ways[1][0],
        ways[1][1] - 0.022,
        f"{signed(model.hydrogen, 4)} e",
        ha="center",
        va="top",
        size=SMALL,
    )
    axes.plot([0, -0.050], [-model.site, -model.site], color=INK, lw=0.8, zorder=5)
    axes.text(
        -0.052,
        -model.site,
        f"charge site, {model.site:.4f} nm from O,\n{signed(-2 * model.hydrogen, 4)} e",
        ha="right",
        va="center",
        size=SMALL,
        linespacing=1.35,
    )


def contacts(axes: Axes, model: Model) -> None:
    """Draw both ions touching a water: the centres stand at each pair's Lennard-Jones diameter."""
    half = model.oxygen_sigma / 2
    axes.add_patch(Circle((0, 0), half, fc=OXYGEN, ec=INK, lw=1.2, alpha=0.75))
    axes.text(0, 0, "water's\noxygen", ha="center", va="center", size=SMALL)
    for ion, way, colour, sign in (("Na", -1, CATION, 1), ("Cl", 1, ANION, -1)):
        apart = model.with_oxygen[ion]
        radius = apart - half
        axes.add_patch(Circle((way * apart, 0), radius, fc=colour, ec=INK, lw=1.2))
        name = "Na⁺" if ion == "Na" else "Cl⁻"
        charge = f"{sign * model.charge:+g} e".replace("-", "−")
        axes.plot([0, 0], [-0.17, -0.285], color=EDGE, lw=0.8)
        axes.plot([way * apart] * 2, [-radius, -0.285], color=EDGE, lw=0.8)
        axes.add_patch(FancyArrowPatch((0, -0.285), (way * apart, -0.285), **BOTH_WAYS))
        axes.text(way * apart / 2, -0.30, f"{apart:.3f} nm", ha="center", va="top", size=SMALL)
        if ion == "Cl":
            axes.text(
                way * apart,
                0,
                f"{name}\n{charge}",
                ha="center",
                va="center",
                color="white",
                weight="semibold",
            )
        else:
            axes.text(
                way * apart - radius - 0.02,
                0,
                f"{name}\n{charge}",
                ha="right",
                va="center",
                weight="semibold",
            )


def figure_4d() -> None:
    """Draw both models side by side."""
    figure = canvas(5.75)
    for column, model in enumerate((madrid(), opc())):
        left = 0.05 + column * 5.05
        panel(figure, left, 5.50, "ab"[column], model.title.replace("\n", " "))
        water = blank(figure, (left, 2.95, 4.75, 2.35))
        inch = 15.5
        water.set_xlim(-0.178, 4.75 / inch - 0.178)
        water.set_ylim(-0.103, 2.35 / inch - 0.103)
        molecule(water, model)
        if column == 0:
            scale_bar(water, 0.075, 0.030, 0.05, "0.05 nm")
        ions = blank(figure, (left, 0.60, 4.75, 2.2))
        close = 3.55
        ions.set_xlim(-0.56, 4.75 / close - 0.56)
        ions.set_ylim(-0.36, 2.2 / close - 0.36)
        contacts(ions, model)
        if column == 0:
            ions.plot([-0.52, -0.32], [0.215, 0.215], color=INK, lw=2.2, solid_capstyle="butt")
            ions.text(-0.42, 0.225, "0.2 nm", ha="center", va="bottom", size=SMALL)
        own = f"own diameters: Na⁺ {model.own['Na']:.3f} nm, Cl⁻ {model.own['Cl']:.3f} nm"
        rule = "given pair by pair" if column == 0 else "the mean of the two own diameters"
        write(figure, left, 0.36, f"Distances to the oxygen: {rule};", size=SMALL, color=MUTED)
        write(figure, left, 0.15, own + f", O {model.oxygen_sigma:.3f} nm", size=SMALL, color=MUTED)
    save(figure, "4-d")


WINDOW_PS = (20, 200)
VISCOSITY_PA_S = 0.97e-3  # model M at 1 mol/kg, from VISCOSITY in scripts/values.py
YEH_HUMMER = 2.837297


def figure_4e() -> None:
    """Draw the mean-square displacement of Na+, its fit, and the step to the diffusivity."""
    blocks, lags, edge = [], np.array([]), 0.0
    for replica in range(5):
        for start in ("00", "20"):
            path = f"{SPIKE}/results/series/b1-M-r{replica}-{start}.npz"
            held = np.load(BytesIO(committed(COMMIT, path)))
            blocks.append(held["msd_ions"][:, 0])
            lags, edge = held["lags"].astype(float), float(held["edge"])
    curves = np.concatenate(blocks)
    mean = curves.mean(0)
    inside = (lags >= WINDOW_PS[0]) & (lags <= WINDOW_PS[1])
    slope, start = np.polyfit(lags[inside], mean[inside], 1)
    from_box = slope / 6 * 1e3  # nm2/ps to 1e-9 m2/s
    shift = 1e9 * YEH_HUMMER * 1.380649e-23 * 298.15 / (6 * math.pi * VISCOSITY_PA_S * edge * 1e-9)
    kept = json.loads(committed(COMMIT, f"{SPIKE}/results/analysis/bulk-M.json"))["b1"]
    recorded, error = (1e9 * v for v in kept["estimates"]["D Na+"])
    if abs(from_box + shift - recorded) > 2e-3:
        raise ValueError(f"{from_box} + {shift} is not the recorded {recorded}")

    figure = canvas(4.35)
    panel(figure, 0.05, 4.10, "a", "Mean-square displacement of Na⁺ at 1 mol/kg")
    axes = framed(figure, (0.75, 0.62, 5.35, 3.2))
    axes.axvspan(*WINDOW_PS, color="#ece7ff", lw=0)
    for curve in curves[::10]:
        axes.plot(lags, curve, color="#b9b2d8", lw=0.7, zorder=2)
    line = np.array([0.0, 260.0])
    axes.plot(line, start + slope * line, color=INK, lw=1.3, ls=(0, (5, 3)), zorder=5)
    seen = lags <= 300
    axes.plot(lags[seen], mean[seen], color=CATION, lw=2.4, zorder=4)
    axes.set_xlim(0, 300)
    axes.set_ylim(0, 2.4)
    axes.set_xlabel("lag time, ps")
    axes.set_ylabel("mean-square displacement, nm²")
    axes.text(
        110,
        2.33,
        "window of the fit,\n20 to 200 ps",
        ha="center",
        va="top",
        size=SMALL,
        linespacing=1.35,
    )
    axes.annotate(
        "fitted line",
        (232, start + slope * 232),
        xytext=(214, 1.93),
        size=SMALL,
        ha="right",
        arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.8},
    )
    axes.annotate(
        "average of 100 blocks\nof 2 ns",
        (275, float(np.interp(275, lags, mean))),
        xytext=(262, 1.02),
        size=SMALL,
        ha="center",
        va="top",
        color=CATION,
        linespacing=1.35,
        arrowprops={"arrowstyle": "-", "color": CATION, "lw": 0.8},
    )
    axes.text(120, 0.18, "ten single blocks, in pale lines", size=SMALL, color=MUTED)

    panel(figure, 6.55, 4.10, "b", "From the slope to the diffusivity")
    bars = framed(figure, (6.75, 0.62, 3.1, 1.85))
    bars.barh([0], [from_box], color=CATION, height=0.42)
    bars.barh(
        [0], [shift], left=[from_box], color="#cfc4f7", ec=CATION, height=0.42, hatch="///", lw=0.8
    )
    bars.errorbar([recorded], [0], xerr=[2 * error], color=INK, capsize=4, lw=1.4)
    bars.set_ylim(-0.95, 1.0)
    bars.set_xlim(0, 1.6)
    bars.set_yticks([])
    bars.spines["left"].set_visible(False)
    bars.set_xlabel("10⁻⁹ m²/s")
    bars.text(
        from_box / 2, 0, "a sixth of the slope", color="white", ha="center", va="center", size=SMALL
    )
    bars.text(from_box / 2, 0.33, f"{from_box:.2f}", ha="center", weight="semibold")
    bars.text(from_box + shift / 2, 0.33, f"+{shift:.2f}", ha="center", weight="semibold")
    bars.text(
        1.6,
        -0.42,
        "correction for the\nfinite box",
        ha="right",
        va="top",
        size=SMALL,
        linespacing=1.3,
    )
    lines = (
        "The slope over the window, divided by 6,",
        "is the diffusivity in the periodic box. The",
        "box slows the ion, and a hydrodynamic",
        f"correction gives {recorded:.2f} ± {2 * error:.2f} (two SE).",
    )
    for row, words in enumerate(lines):
        write(figure, 6.55, 3.76 - 0.22 * row, words, size=SMALL)
    save(figure, "4-e")
    sys.stdout.write(f"D {from_box:.4f} + {shift:.4f}, recorded {recorded:.4f} +- {error:.4f}\n")


if __name__ == "__main__":
    begin()
    for wanted in sys.argv[1:] or ("4-d", "4-e"):
        {"4-d": figure_4d, "4-e": figure_4e}[wanted]()
