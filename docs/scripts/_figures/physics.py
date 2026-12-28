"""The physics figures: domain and boundaries, corrections, the two models and the current."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import ConnectionPatch, Polygon, Rectangle

from _figures import common
from _figures.axes import DIVIDED_PT, capped, minor, opened, regular, signed
from nanopnp.materials.models import FittedCorrection, create
from nanopnp.plot import glyphs
from nanopnp.plot.style import (
    NOTE,
    SMALL,
    TEXT,
    Palette,
    dimension,
    label,
    leader,
    panel_label,
    range_axes,
)
from nanopnp.post.qoi import ROUTE_AGREEMENT_TOLERANCE

_GAP_PT = 10.0
"""The least room between two labels along an axis, in points."""


class _Scale(NamedTuple):
    """The ticks of one axis, their labels and its short ticks."""

    ticks: list[float]
    labels: list[str]
    parts: list[float]


def _per_pt(ax: Axes, *, across: bool) -> float:
    """Return the points that a unit of an axis takes, from the panel's limits."""
    low, high = ax.get_xlim() if across else ax.get_ylim()
    box, figure = ax.get_position(), ax.figure
    inches = box.width * figure.get_figwidth() if across else box.height * figure.get_figheight()
    return float(inches * 72 / (high - low))


def _held(low: float, high: float, per_pt: float) -> _Scale:
    """Return an axis along the page whose range the data fix."""

    def fits(found: list[float]) -> bool:
        widest = max(len(each) for each in signed(found)) * 0.6 * SMALL
        return (found[1] - found[0]) * per_pt >= widest + _GAP_PT

    values = regular(low, high, fits)
    return _Scale(*capped(values, [low, high], per_pt, SMALL, across=True), [])


def _chosen(
    low: float,
    high: float,
    per_pt: float,
    apart_pt: float,
    *,
    across: bool = False,
    fitted: bool = False,
) -> _Scale:
    """Return an axis whose range is the figure's, so that it ends at round values.

    ``per_pt`` is a unit's points at the panel's limits. Where the panel is ``fitted``, its limits
    are the data's and become the ends, which leaves a unit fewer.
    """
    length = (high - low) * per_pt
    ends, values, parts = opened(low, high, length, apart=apart_pt, divided=DIVIDED_PT)
    if fitted:
        per_pt = length / (ends[1] - ends[0])
    ticks, labels = capped(values, ends, per_pt, SMALL, across=across)
    return _Scale(ticks, labels, minor(parts, ticks))


def _framed(ax: Axes, x: _Scale, y: _Scale, *, offset_pt: float = 7.0) -> None:
    range_axes(
        ax,
        x.ticks,
        y.ticks,
        x_labels=x.labels,
        y_labels=y.labels,
        x_parts=x.parts,
        y_parts=y.parts,
        offset_pt=offset_pt,
    )


def _spanned(
    ax: Axes,
    x: tuple[float, float],
    y: tuple[float, float],
    *,
    apart_pt: float = 28.0,
    offset_pt: float = 7.0,
) -> None:
    """Frame a panel of curves: ``x`` is what they cover, and ``y`` their least and greatest."""
    ax.set_xlim(*x)
    ax.set_ylim(*y)
    up = _chosen(*y, _per_pt(ax, across=False), apart_pt, fitted=True)
    ax.set_ylim(up.ticks[0], up.ticks[-1])
    _framed(ax, _held(*x, _per_pt(ax, across=True)), up, offset_pt=offset_pt)


def pore_in_membrane(p: Palette) -> Figure:
    """Draw the pore between its two reservoirs, with the voltage's side and the current's sign."""
    fig = common.canvas(4.3, 4.6)
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    r_max, z_low, z_high = 13.5, -8.6, 16.6
    ax.set_xlim(-r_max, r_max)
    ax.set_ylim(z_low, z_high)
    ax.axis("off")
    fluid = (-r_max, z_low), 2 * r_max, z_high - z_low
    ax.add_patch(Rectangle(*fluid, facecolor=p.fluid, edgecolor="none"))
    outline = list(common.reference_outline())
    half = common.HALF_MEMBRANE_NM
    for side in (1, -1):
        inner = [(side * r, z) for r, z in glyphs.seam(outline, half)]
        edge = [*inner, (side * r_max, -half), (side * r_max, half)]
        bilayer = {"facecolor": p.membrane, "edgecolor": p.wall, "linewidth": 0.9, "zorder": 2}
        ax.add_patch(Polygon(edge, closed=True, **bilayer))
        glyphs.pore(ax, [(side * r, z) for r, z in outline], p)
    for sign, points in (
        (1, [(-10.4, 7.2), (9.9, 9.4), (-1.7, 9.6), (5.0, -3.9), (-10.8, -3.6)]),
        (-1, [(-8.0, 10.0), (11.6, 5.6), (1.8, 7.0), (10.6, -5.0), (-5.6, -3.2)]),
    ):
        glyphs.ions(ax, points, sign, p, size=10.0)
    label(ax, (9.9, 9.4), "Na\N{SUPERSCRIPT PLUS SIGN}", p.cation, offset_pt=(8, 0), size=TEXT)
    label(ax, (10.6, -5.0), "Cl\N{SUPERSCRIPT MINUS}", p.anion, offset_pt=(8, 0), size=TEXT)
    for z, name, voltage, color in (
        (15.2, "cis side", "grounded, 0 mV", p.cis),
        (-6.0, "trans side", "voltage applied", p.trans),
    ):
        ax.text(-12.6, z, name, color=color, fontsize=TEXT + 1, fontweight="bold", va="center")
        ax.text(-12.6, z - 1.5, voltage, color=p.ink, fontsize=TEXT, va="center")
    ax.text(9.4, 0.0, "membrane", fontsize=TEXT, ha="center", va="center", zorder=5)
    leader(ax, (4.6, 5.0), (7.0, 3.2), "pore (ClyA)", p.ink, size=TEXT)
    glyphs.arrow(ax, (0.0, -7.6), (0.0, 14.8), p.ink, linewidth=1.8, head=14)
    ax.text(0.9, 14.6, "positive current:\nfrom trans to cis", fontsize=TEXT, va="center")
    common.footnote(ax, 12.9, -7.9, "ions not to scale", p, ha="right", style="italic")
    return fig


def axisymmetric_domain(p: Palette) -> Figure:
    """Draw the domain with each boundary's name and conditions, and the pore up close."""
    fig = common.canvas(5.0)
    dom = fig.add_axes((0.0, 0.0, 0.56, 1.0))
    zoom = fig.add_axes((0.645, 0.11, 0.33, 0.82))
    outline = list(common.reference_outline())

    dom.set_xlim(-0.36, 1.62)
    dom.set_ylim(-1.22, 1.22)
    dom.set_aspect("equal")
    dom.axis("off")
    scale = 0.036
    half = common.domain_overview(dom, p, pore_scale=scale)
    dom.text(0.04, 1.1, r"$z$", fontsize=10)
    dom.text(0.14, 0.72, "cis reservoir", color=p.muted, fontsize=9)
    dom.text(0.33, -0.55, "trans reservoir", color=p.muted, fontsize=9)
    common.boundary_note(
        dom,
        (float(np.cos(0.73)), float(np.sin(0.73))),
        (0.98, 1.02),
        "cis",
        r"$\varphi = 0$"
        + "\n"
        + r"$c_i = c_{i,\mathrm{cis}}$"
        + "\n"
        + r"$\sigma\cdot\mathbf{n} = 0$",
        p.cis,
    )
    common.boundary_note(
        dom,
        (float(np.cos(-0.73)), float(np.sin(-0.73))),
        (0.98, -0.9),
        "trans",
        r"$\varphi = V_\mathrm{bias}\ +$"
        + "\n"
        + r"$V_T\,\ln(c_\mathrm{Cl,trans}/c_\mathrm{Cl,cis})$"
        + "\n"
        + r"$c_i = c_{i,\mathrm{trans}}$"
        + "\n"
        + r"$\sigma\cdot\mathbf{n} = 0$",
        p.trans,
    )
    leader(
        dom,
        (0.62, half),
        (0.34, 0.31),
        "wall and membrane\n" + r"$\mathbf{n}\cdot\mathbf{J}_i = 0,\ \ \mathbf{u} = 0$",
        p.wall,
    )
    leader(
        dom,
        (1.0, 0.0),
        (1.12, 0.0),
        "membrane_outer\n" + r"$\mathbf{n}\cdot\mathbf{D} = 0$",
        p.muted,
    )
    leader(dom, (0.0, -0.62), (-0.08, -0.62), "axis\n" + r"$u_r = 0$", p.ink, ha="right")
    end = (float(np.cos(np.radians(-66))), float(np.sin(np.radians(-66))))
    dimension(dom, (0.0, 0.0), end, "", p.muted)
    dom.text(0.27, -0.42, r"$R = 250$ nm", fontsize=SMALL, color=p.muted)
    common.footnote(dom, -0.34, -1.19, "not to scale", p, style="italic")

    zoom.set_xlim(0.0, 7.4)
    zoom.set_ylim(-3.6, 14.2)
    zoom.set_aspect("equal", adjustable="box")
    common.pore_window(zoom, p, outline, z=(-3.6, 14.2), linewidth=1.3)
    # The pore meets the bilayer along an interior seam, which is not a wall.
    zoom.plot(
        *zip(*glyphs.seam(outline, common.HALF_MEMBRANE_NM), strict=True),
        color=p.paper,
        lw=1.6,
        ls=(0, (2, 1.5)),
        zorder=3.5,
    )
    radii = [r for r, _ in outline]
    heights = [z for _, z in outline]
    zoom.apply_aspect()
    per_pt = _per_pt(zoom, across=True)
    _framed(
        zoom,
        _chosen(0.0, max(radii), per_pt, 20.0, across=True),
        _chosen(min(heights), max(heights), per_pt, 28.0),
        offset_pt=5,
    )
    zoom.text(-0.16, 1.012, r"$z$, nm", transform=zoom.transAxes, fontsize=SMALL, color=p.muted)
    zoom.set_xlabel(r"$r$, nm")
    zoom.text(
        0.22,
        5.6,
        "electrolyte\n"
        + r"$\mathcal{D}_i,\ \mu_i,\ \eta$"
        + "\n"
        + r"$(\langle c\rangle,\ d)$"
        + "\n"
        + r"$\varepsilon_r,\ \rho$"
        + "\n"
        + r"$(\langle c\rangle)$",
        fontsize=SMALL,
        linespacing=1.6,
        va="center",
    )
    leader(zoom, (4.6, 11.0), (5.0, 13.2), "protein\n" + r"$\varepsilon_r = 20$", p.ink)
    leader(
        zoom,
        (glyphs.outer_radius(outline, 0.6), 0.6),
        (5.5, 2.9),
        "interface",
        p.muted,
    )
    zoom.text(
        4.2,
        -2.6,
        "membrane\n" + r"$\varepsilon_r = 3.2$",
        fontsize=SMALL,
        linespacing=1.45,
        va="center",
    )
    dimension(zoom, (6.6, -1.4), (6.6, 1.4), "2.8", p.ink, offset_pt=(10, -3))
    glyphs.arrow(zoom, (0.45, -3.3), (0.45, -1.8), p.ink, linewidth=0.9, head=7)
    zoom.text(0.7, -2.6, r"$I > 0$", fontsize=SMALL, va="center")

    for y_dom, y_zoom in ((14.2 * scale, 14.2), (-3.6 * scale, -3.6)):
        fig.add_artist(
            ConnectionPatch(
                (7.4 * scale, y_dom),
                (0.0, y_zoom),
                "data",
                "data",
                axesA=dom,
                axesB=zoom,
                color=p.scaffold,
                lw=0.6,
                ls=(0, (1, 2)),
            )
        )
    panel_label(fig, 0.015, 0.955, "a")
    panel_label(fig, 0.59, 0.955, "b")
    return fig


IONS = (("diffusivity", "Na+"), ("diffusivity", "Cl-"), ("mobility", "Na+"), ("mobility", "Cl-"))
SOLVENT = (("viscosity", None), ("density", None), ("permittivity", None))


def _factor(prop: str, species: str | None, *, wall: bool) -> FittedCorrection:
    model = create("willems2020_nacl", prop, species=species, concentration=not wall, wall=wall)
    assert isinstance(model, FittedCorrection)
    return model


def correction_curves(p: Palette) -> Figure:
    """Draw the shipped NaCl factors against concentration and against wall distance."""
    top = _factor("viscosity", None, wall=False).validity_M[1]
    c = np.linspace(0.0, top, 240)
    d = np.linspace(0.0, 2.0, 240)
    conc = {
        (prop, species): np.asarray(_factor(prop, species, wall=False).evaluate(c, 10.0), float)
        for prop, species in (*IONS, *SOLVENT)
    }
    ion = np.asarray(_factor("diffusivity", "Na+", wall=True).evaluate(0.0, d), float)
    thick = np.asarray(_factor("viscosity", None, wall=True).evaluate(0.0, d), float)

    fig = common.canvas(3.05)
    axes = fig.subplots(1, 3)
    fig.subplots_adjust(left=0.06, right=0.93, bottom=0.21, top=0.83, wspace=0.68)
    a, b, w = axes
    for ax, drawn in ((a, IONS), (b, SOLVENT)):
        values = [conc[key] for key in drawn]
        _spanned(ax, (0.0, top), (float(np.min(values)), float(np.max(values))))
        ax.set_xlabel(r"salt concentration $c$, M")
    _spanned(w, (0.0, 2.0), (float(ion.min()), float(thick.max())))
    w.set_xlabel(r"distance from pore wall $d$, nm")
    for ax in axes:
        ax.axhline(1.0, color=p.scaffold, lw=0.6, ls=(0, (1, 3)), zorder=0)

    dashed = (0, (4, 2))
    ends = {"Na+": (p.cation, r"\mathrm{Na}"), "Cl-": (p.anion, r"\mathrm{Cl}")}
    offsets = {
        ("diffusivity", "Na+"): 4.0,
        ("diffusivity", "Cl-"): -1.0,
        ("mobility", "Cl-"): 1.0,
        ("mobility", "Na+"): -3.0,
    }
    for (prop, species), dy in offsets.items():
        color, name = ends[species]
        a.plot(c, conc[prop, species], color=color, ls="-" if prop == "diffusivity" else dashed)
        symbol = r"\mathcal{D}" if prop == "diffusivity" else r"\mu"
        label(a, (top, conc[prop, species][-1]), f"${symbol}_{{{name}}}$", color, offset_pt=(4, dy))
    label(a, (0.2, 0.36), r"solid $\mathcal{D}$  ·  dashed $\mu$", p.muted, offset_pt=(0, 0))

    for key, color, text in (
        (("viscosity", None), p.ink, r"viscosity $\eta$"),
        (("density", None), p.second, r"density $\rho$"),
        (("permittivity", None), p.second, r"$\varepsilon_r$"),
    ):
        b.plot(c, conc[key], color=color)
        if key[0] != "viscosity":
            label(b, (top, conc[key][-1]), text, color)
    # The steepest curve is labelled on its flank, clear of the next panel.
    viscosity = conc["viscosity", None]
    label(b, (c[200], viscosity[200]), r"viscosity $\eta$", p.ink, offset_pt=(-4, 5), ha="right")

    w.plot(d, thick, color=p.ink)
    w.plot(d, ion, color=p.cation)
    label(w, (0.28, thick[34]), r"viscosity $\eta$", p.ink, offset_pt=(4, 8))
    label(w, (0.3, ion[36]), r"$\mathcal{D}_i,\ \mu_i$", p.cation, offset_pt=(4, -9))

    titles = ("Ions, relative to dilute", "Solvent, relative to water", "Near the wall")
    for ax, title, letter in zip(axes, titles, "abc", strict=True):
        panel_label(fig, ax.get_position().x0 - 0.034, 0.93, letter, title)
    return fig


def epnpns_vs_pnp(p: Palette) -> Figure:
    """Draw the classical and the extended model at a charged wall, with their factors."""
    fig = common.canvas(4.4)
    d = np.linspace(0.0, 2.0, 200)
    ion = np.asarray(_factor("diffusivity", "Na+", wall=True).evaluate(0.0, d), float)
    thick = np.asarray(_factor("viscosity", None, wall=True).evaluate(0.0, d), float)
    point_ions = [
        (0.1, 0.35), (0.13, 0.8), (0.08, 1.2), (0.16, 1.55), (0.1, 1.9), (0.14, 2.3), (0.09, 2.7),
        (0.22, 1.0), (0.2, 2.05), (0.26, 2.55), (0.3, 0.55), (0.35, 1.75), (0.62, 2.3), (0.8, 0.9),
    ]  # fmt: skip
    sized_ions = [(0.2, y) for y in (0.35, 0.95, 1.55, 2.15, 2.75)] + [
        (0.56, y) for y in (0.65, 1.55, 2.45)
    ]
    far_cations = [(1.55, 0.6), (1.85, 2.5)]
    anions = [(1.2, 1.9), (1.75, 1.4), (1.0, 2.75)]
    titles = (
        ("a", "PNP-NS  ·  physics.model: pnp-ns"),
        ("b", "ePNP-NS  ·  physics.model: epnp-ns, the default"),
    )
    for column, (letter, title) in enumerate(titles):
        x0 = 0.035 + column * 0.5
        extended = column == 1
        top = fig.add_axes((x0, 0.45, 0.43, 0.44))
        top.set_xlim(-0.3, 2.2)
        top.set_ylim(0.0, 3.1)
        top.axis("off")
        top.add_patch(Rectangle((0.0, 0.1), 2.15, 2.9, facecolor=p.fluid, edgecolor="none"))
        top.add_patch(Rectangle((-0.28, 0.1), 0.28, 2.9, facecolor=p.protein, edgecolor="none"))
        top.plot([0, 0], [0.1, 3.0], color=p.wall, lw=1.6)
        for y in (0.5, 1.1, 1.7, 2.3, 2.8):
            top.text(-0.14, y, "\N{MINUS SIGN}", ha="center", va="center", fontsize=11)
        if extended:
            glyphs.ions(top, sized_ions, 1, p, size=8, halo=True)
            glyphs.ions(top, far_cations, 1, p, size=8, halo=True)
            glyphs.ions(top, anions, -1, p, size=8, halo=True)
        else:
            glyphs.ions(top, point_ions, 1, p, size=4.5)
            glyphs.ions(top, far_cations, 1, p, size=4.5)
            glyphs.ions(top, anions, -1, p, size=4.5)
        for x in (0.95, 1.3, 1.65, 2.0):
            speed = 1.0 - np.exp(-x / 0.8)
            glyphs.arrow(top, (x, 0.25), (x, 0.25 + 1.1 * speed), p.ink, linewidth=0.9, head=7)
        top.text(
            1.3, 0.02, r"electro-osmotic flow $\mathbf{u}$", fontsize=NOTE, va="top", ha="center"
        )
        note = (
            "finite ion size caps the crowding at the wall"
            if extended
            else "point ions crowd at the wall without limit"
        )
        top.text(0.0, 3.1, note, fontsize=SMALL, va="bottom", color=p.ink)

        low = fig.add_axes((x0 + 0.055, 0.12, 0.33, 0.2))
        _spanned(
            low, (0.0, 2.0), (float(ion.min()), float(thick.max())), apart_pt=20.0, offset_pt=5
        )
        low.set_xlabel(r"distance from pore wall $d$, nm")
        if extended:
            low.plot(d, thick, color=p.ink)
            low.plot(d, ion, color=p.cation)
            label(low, (0.3, thick[30]), r"$\eta$", p.ink, offset_pt=(3, 6))
            label(low, (0.3, ion[30]), r"$\mathcal{D}_i,\ \mu_i$", p.cation, offset_pt=(3, -8))
            label(
                low,
                (2.0, 2.3),
                "all properties also\nchange with " + r"$\langle c\rangle$",
                p.muted,
                offset_pt=(0, 0),
                ha="right",
                size=NOTE,
            )
        else:
            low.axhline(1.0, color=p.ink, lw=1.6)
            label(
                low,
                (1.0, 1.0),
                r"$\mathcal{D}_i,\ \mu_i,\ \eta,\ \rho,\ \varepsilon_r$ constant",
                p.ink,
                offset_pt=(0, 10),
                ha="center",
            )
        panel_label(fig, x0, 0.965, letter, title)
    return fig


def dual_route_current(p: Palette) -> Figure:
    """Draw the cross-section integral nanopnp avoids, and the two evaluations it compares."""
    fig = common.canvas(3.95)
    outline = list(common.reference_outline())
    heights = (-4.0, 14.0)
    axes = [fig.add_axes((x, 0.22, 0.26, 0.65)) for x in (0.02, 0.37, 0.72)]
    for ax in axes:
        common.window(ax, (0.0, 9.5), heights)

    cut, band, flux = axes
    common.pore_window(cut, p, outline, r_max=7.4, linewidth=0.9)
    lumen = max(
        0.0,
        min(r for r, z in outline if 4.0 <= z <= 6.0),
    )
    cut.plot([0, lumen], [5.0, 5.0], color=p.flag, lw=1.6, ls=(0, (4, 2)), zorder=5)
    leader(cut, (lumen * 0.8, 5.0), (6.3, 8.0), "cut", p.flag)
    cut.plot(lumen / 2, 5.0, "x", color=p.flag, ms=11, mew=2, zorder=6)

    # psi: 1 in cis, 0 in trans, turning across the bilayer's thickness.
    z = np.linspace(heights[0], heights[1], 361)
    psi = np.clip((z + common.HALF_MEMBRANE_NM) / (2 * common.HALF_MEMBRANE_NM), 0, 1)
    shade = common.ink_rgba((psi * 70).reshape(-1, 1), p.cis)
    band.imshow(shade, origin="lower", extent=(0, 7.4, *heights), aspect="auto", zorder=0.5)
    common.window(band, (0.0, 9.5), heights)
    common.pore_window(band, p, outline, r_max=7.4, linewidth=0.9, fluid=False, membrane=False)
    for level in (-common.HALF_MEMBRANE_NM, common.HALF_MEMBRANE_NM):
        band.plot([0, 7.4], [level, level], color=p.cis, lw=0.8, ls=(0, (2, 2)), zorder=1)
    band.text(7.7, 8.0, r"$\psi = 1$", color=p.cis, fontsize=SMALL)
    band.text(7.7, -3.4, r"$\psi = 0$", color=p.muted, fontsize=SMALL)
    band.text(7.7, 0.0, r"$\nabla\psi \neq 0$", color=p.cis, fontsize=SMALL, va="center")

    common.pore_window(flux, p, outline, r_max=7.4, linewidth=0.9)
    flux.plot([0, 7.4], [14.0, 14.0], color=p.cis, lw=3.0, zorder=5)
    leader(flux, (6.0, 14.0), (7.7, 11.5), "cis\nboundary", p.cis)

    notes = (
        "A flux integrated across one cut\ndrifts with where the cut is: not used.",
        r"$I = F\,\Sigma_i z_i \int_\Omega \mathbf{J}_i\cdot\nabla\psi\; r\,dr\,dz$",
        "The weak-form residual tested\nwith 1 on the cis boundary.",
    )
    for ax, note in zip(axes, notes, strict=True):
        box = ax.get_position()
        fig.text(box.x0, 0.19, note, fontsize=SMALL, va="top", color=p.muted, linespacing=1.4)
    agree = (
        f"b and c must agree for every species within {ROUTE_AGREEMENT_TOLERANCE:g}, "
        "or the run stops with exit code 4."
    )
    fig.text(0.37, 0.025, agree, fontsize=SMALL)
    for ax, letter, title in zip(
        axes, "abc", ("Cross-section cut", "Domain indicator", "Reaction flux"), strict=True
    ):
        panel_label(fig, ax.get_position().x0, 0.945, letter, title)
    return fig
