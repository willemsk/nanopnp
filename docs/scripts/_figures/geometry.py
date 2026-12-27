"""The structure-to-mesh, fixed-charge and mesh-size figures, all from a run on 2WCD."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import PolyCollection
from matplotlib.figure import Figure
from matplotlib.patches import ConnectionPatch, FancyArrowPatch, Rectangle

from _figures import common
from nanopnp.core.stages import describe
from nanopnp.io.case import Charge, Contour
from nanopnp.mesh.sizing import DEBYE_FRACTION, SIZES, WALL_CEILING_NM
from nanopnp.plot import glyphs
from nanopnp.plot.style import NOTE, SMALL, TEXT, Palette, leader, panel_label

ELEMENTARY_CHARGE_C = 1.602176634e-19  # SI defining constant


def _between(fig: Figure, x0: float, x1: float, y: float, p: Palette) -> None:
    fig.add_artist(
        FancyArrowPatch(
            (x0, y),
            (x1, y),
            arrowstyle="-|>",
            mutation_scale=8,
            lw=0.9,
            color=p.scaffold,
            transform=fig.transFigure,
        )
    )


def _atoms(ax: Axes, p: Palette, *, size: float) -> None:
    """Scatter the charged atoms in a shuffled order, so that neither sign hides the other."""
    data = common.clya()
    order = np.random.default_rng(0).permutation(len(data["atom_q_e"]))
    ax.scatter(
        data["atom_r_nm"][order],
        data["atom_z_nm"][order],
        s=size,
        c=np.where(data["atom_q_e"][order] > 0, p.cation, p.anion),
        linewidths=0,
        alpha=0.7,
        rasterized=True,
    )


def _symmetry(ax: Axes, p: Palette, *, fade: float = 1.0) -> None:
    data = common.clya()
    r0, r1, z0, z1 = data["symmetry_extent"]
    rgba = common.ink_rgba(data["symmetry"].astype(float), p.ink)
    rgba[..., 3] *= fade
    ax.imshow(rgba, origin="lower", extent=(r0, r1, z0, z1), interpolation="antialiased")


def structure_to_mesh(p: Palette) -> Figure:
    """Each stage's own result on the way from 2WCD to the mesh."""
    data = common.clya()
    outline = common.outline_2wcd()
    fig = common.canvas(2.8)
    width, gap = 0.112, 0.033
    lefts = [0.009 + i * (width + gap) for i in range(7)]
    axes = [fig.add_axes((x, 0.2, width, 0.64)) for x in lefts]

    structure, protonated, density, symmetry, contour, region, mesh = axes
    ca, chain = data["ca_nm"], data["ca_chain"]
    for number in range(int(chain.max()) + 1):
        points = ca[chain == number]
        shade = p.protein_edge if number % 2 == 0 else p.second
        structure.plot(points[:, 0], points[:, 1], ".", ms=1.0, color=shade, rasterized=True)
    structure.plot(0, 0, "+", color=p.ink, ms=7, mew=0.9)
    common.window(structure, (-7.4, 7.4), (-7.4, 7.4))

    _atoms(protonated, p, size=0.6)
    glyphs.axis_line(protonated, -4, 14, p)
    common.window(protonated)

    x0, x1, z0, z1 = data["density_extent"]
    density.imshow(
        common.ink_rgba(data["density"].astype(float), p.ink),
        origin="lower",
        extent=(x0, x1, z0, z1),
        interpolation="antialiased",
    )
    glyphs.axis_line(density, -4, 14, p)
    common.window(density, (-7.4, 7.4))

    _symmetry(symmetry, p)
    _symmetry(contour, p, fade=0.35)
    for ax in (symmetry, contour):
        glyphs.axis_line(ax, -4, 14, p)
        common.window(ax)
    contour.plot(*zip(*outline, outline[0], strict=True), color=p.wall, lw=1.1)

    common.pore_window(region, p, outline, linewidth=0.9)
    common.window(region)

    common.mesh(mesh, "coarse", p, r=(0.0, 7.4), z=(-4.0, 14.0), linewidth=0.15)
    common.window(mesh)

    stages = ("structure", "protonation", "density", "symmetry", "contour", "region", "mesh")
    notes = (
        "12 chains, aligned\nso the axis is " + r"$r = 0$",
        f"charges and radii\nat pH {Charge().ph:g}",
        "Gaussian atoms,\n" + r"$\rho(x, y, z)$",
        "azimuthal mean,\n" + r"$\rho(r, z)$",
        f"isolevel {Contour().isolevel:g},\nsmoothed",
        "membrane and\nreservoirs added",
        "triangles, fine\nat the wall",
    )
    for i, (x, stage, note) in enumerate(zip(lefts, stages, notes, strict=True)):
        number = f"{describe(stage).number}{'a' if stage == 'protonation' else ''}"
        fig.text(x + width / 2, 0.93, f"{number}  {stage}", ha="center", fontsize=TEXT)
        fig.text(
            x + width / 2,
            0.04,
            note,
            ha="center",
            va="bottom",
            fontsize=NOTE,
            color=p.muted,
            linespacing=1.35,
        )
        if i < 6:
            _between(fig, x + width + 0.005, x + width + gap - 0.005, 0.52, p)
    return fig


def charge_deposition(p: Palette) -> Figure:
    """Draw the fixed charge as atoms, as the azimuthal lattice and on each element."""
    data = common.clya()
    q_net = float(data["q_net_e"])

    lattice = data["charge"].astype(float)
    r0, r1, z0, z1 = data["charge_extent"]
    dr = (r1 - r0) / (lattice.shape[1] - 1)
    dz = (z1 - z0) / (lattice.shape[0] - 1)
    on_lattice = lattice.sum() * dr * dz * 1e-18 / ELEMENTARY_CHARGE_C

    points, triangles = data["coarse_points"].astype(float), data["coarse_triangles"]
    a, b, c = (points[triangles[:, i]] for i in range(3))
    area = 0.5 * np.abs(
        (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    )
    deposit = data["element_charge_C_m2"].astype(float)
    on_mesh = (deposit * area).sum() * 1e-18 / ELEMENTARY_CHARGE_C
    for total in (on_lattice, on_mesh):
        if abs(total - q_net) > 0.5:
            raise ValueError(f"The figure's data holds {total:.2f} e, not {q_net:.2f} e.")

    fig = common.canvas(4.0)
    lefts = (0.02, 0.37, 0.72)
    axes = [fig.add_axes((x, 0.2, 0.26, 0.68)) for x in lefts]
    atoms, smeared, deposited = axes
    view = {"r": (0.0, 7.0), "z": (-3.0, 13.5)}
    scale = float(np.percentile(np.abs(lattice[lattice != 0]), 92))

    _atoms(atoms, p, size=1.6)
    smeared.imshow(
        common.charge_colors(lattice, scale, p),
        origin="lower",
        extent=(r0, r1, z0, z1),
        interpolation="antialiased",
    )
    colors = common.charge_colors(deposit, scale, p)
    corners = points[triangles]
    seen = corners[..., 0].min(axis=1) < view["r"][1]
    deposited.add_collection(
        PolyCollection(
            list(corners[seen]),
            facecolors=colors[seen],
            edgecolors=p.scaffold,
            linewidths=0.2,
            rasterized=True,
        )
    )
    for ax in axes:
        glyphs.axis_line(ax, *view["z"], p)
        common.window(ax, view["r"], view["z"])
    atoms.text(3.9, -1.3, "+ positive", color=p.cation, fontsize=SMALL)
    atoms.text(3.9, -2.3, "\N{MINUS SIGN} negative", color=p.anion, fontsize=SMALL)

    notes = (
        (
            "Atoms at (r, z); those with\n|q| ≥ 0.3 e are drawn",
            rf"$\Sigma_k\, q_k = {q_net:.0f}\,e$",
        ),
        (
            "Each atom a 3D Gaussian, averaged\naround the axis on a fine lattice",
            rf"$\int = {on_lattice:.0f}\,e$",
        ),
        (
            "Each element integrates the\nlattice beneath it",
            rf"$\Sigma_\mathrm{{elements}} = {on_mesh:.0f}\,e$",
        ),
    )
    for x, (note, total) in zip(lefts, notes, strict=True):
        fig.text(x + 0.13, 0.17, note, ha="center", va="top", fontsize=NOTE, color=p.muted)
        fig.text(x + 0.13, 0.015, total, ha="center", va="bottom", fontsize=TEXT)
    for x in (0.305, 0.655):
        _between(fig, x, x + 0.04, 0.54, p)
    for x, letter, title in zip(lefts, "abc", ("Atoms", "Lattice", "Elements"), strict=True):
        panel_label(fig, x, 0.945, letter, title)
    return fig


def mesh_grading(p: Palette) -> Figure:
    """Draw the default mesh of ClyA at three scales, each size written where it applies."""
    fig = common.canvas(4.5)
    whole = fig.add_axes((0.01, 0.08, 0.3, 0.83))
    pore = fig.add_axes((0.37, 0.08, 0.29, 0.83))
    wall = fig.add_axes((0.71, 0.3, 0.28, 0.54))
    outline = common.outline_2wcd()

    common.mesh(whole, "default", p, r=(0.0, 250.0), z=(-250.0, 250.0), linewidth=0.05)
    common.window(whole, (0, 330), (-255, 255))
    arc = (250 * np.cos(0.75), 250 * np.sin(0.75))
    leader(whole, arc, (215, 225), f"arc_nm\n{SIZES.arc_nm:g} nm", p.ink)
    leader(
        whole,
        (110, -110),
        (225, -205),
        f"electrolyte_nm\n{SIZES.electrolyte_nm:g} nm",
        p.ink,
    )

    view_z = (-4.0, 14.0)
    common.mesh(pore, "default", p, r=(0.0, 7.4), z=view_z, linewidth=0.1)
    common.window(pore, (-1.7, 11.0), view_z)
    leader(pore, (4.6, 10.0), (8.0, 11.5), f"protein_nm\n{SIZES.protein_nm:g} nm", p.ink)
    # The axis refinement runs the length of the lumen.
    heights = (min(z for _, z in outline), max(z for _, z in outline))
    pore.plot([0, 0], heights, color=p.ink, lw=2.0, solid_capstyle="butt")
    pore.text(
        -0.35,
        sum(heights) / 2,
        f"axis_in_pore_nm  {SIZES.axis_in_pore_nm:g} nm",
        rotation=90,
        ha="right",
        va="center",
        fontsize=SMALL,
    )

    near_r, near_z = (1.2, 2.4), (-2.3, -1.1)
    common.mesh(wall, "default", p, r=near_r, z=near_z, linewidth=0.35)
    wall.plot(*zip(*outline, outline[0], strict=True), color=p.wall, lw=1.4)
    common.window(wall, near_r, near_z)
    for ax, color, width in ((wall, p.scaffold, 0.8), (pore, p.ink, 0.8)):
        ax.add_patch(
            Rectangle(
                (near_r[0], near_z[0]),
                near_r[1] - near_r[0],
                near_z[1] - near_z[0],
                fill=False,
                edgecolor=color,
                lw=width,
                zorder=5,
            )
        )
    for height in (near_z[1], near_z[0]):
        fig.add_artist(
            ConnectionPatch(
                (near_r[1], height),
                (near_r[0], height),
                "data",
                "data",
                axesA=pore,
                axesB=wall,
                color=p.scaffold,
                lw=0.6,
                ls=(0, (1, 2)),
            )
        )
    fig.text(
        0.85,
        0.23,
        "wall_h_nm: auto\n"
        + rf"first layer min({WALL_CEILING_NM:g} nm, $\lambda_D$/{DEBYE_FRACTION:g})",
        ha="center",
        va="top",
        fontsize=SMALL,
        color=p.wall,
        linespacing=1.5,
    )
    fig.text(
        0.71,
        0.045,
        f"maxh_nm {SIZES.global_nm:g} nm caps every size;\nsize_scale multiplies them all.",
        fontsize=NOTE,
        color=p.muted,
    )
    for x, letter, title in ((0.01, "a", "Whole domain"), (0.37, "b", "Pore"), (0.71, "c", "Wall")):
        panel_label(fig, x, 0.945, letter, title)
    return fig
