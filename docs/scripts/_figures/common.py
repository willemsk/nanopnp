"""The figures' data and the drawings that several figures share."""

from __future__ import annotations

from functools import cache
from pathlib import Path

import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.patches import Arc, Polygon, Rectangle, Wedge

from nanopnp.geometry.profile import load_profile
from nanopnp.plot import glyphs
from nanopnp.plot.style import NOTE, Palette, leader, register_fonts

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "data" / "clya-2wcd.npz"
WIDTH_IN = 7.8
HALF_MEMBRANE_NM = 1.4
"""Half the default 2.8 nm bilayer, centred on ``z = 0``."""

register_fonts(HERE / "fonts")


def canvas(height_in: float, width_in: float = WIDTH_IN) -> Figure:
    """Return an empty figure at the documentation's width."""
    return Figure(figsize=(width_in, height_in))


@cache
def clya() -> dict[str, np.ndarray]:
    """Load the arrays ``make_data.py`` derived from a run on PDB 2WCD."""
    with np.load(DATA_FILE, allow_pickle=False) as data:
        return {name: data[name] for name in data.files}


@cache
def reference_outline() -> tuple[tuple[float, float], ...]:
    """Return the ClyA-AS outline of record, in nm."""
    return tuple((float(r), float(z)) for r, z in load_profile("clya_reference_profile").vertices)


def outline_2wcd() -> list[tuple[float, float]]:
    """Return the outline nanopnp traced from 2WCD, in nm."""
    return [(float(r), float(z)) for r, z in clya()["contour_nm"]]


def window(
    ax: Axes, r: tuple[float, float] = (0.0, 7.4), z: tuple[float, float] = (-4.0, 14.0)
) -> None:
    """Show the ``(r, z)`` window with equal scales and no frame."""
    ax.set_xlim(*r)
    ax.set_ylim(*z)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")


def ink_rgba(values: np.ndarray, color: str) -> np.ndarray:
    """Turn values in ``0..255`` into ``color`` whose opacity is the value, for either theme."""
    rgba = np.empty((*values.shape, 4))
    rgba[..., :3] = to_rgb(color)
    rgba[..., 3] = values / 255.0
    return rgba


def charge_colors(values: np.ndarray, scale: float, palette: Palette) -> np.ndarray:
    """Positive charge in the cation colour, negative in the anion colour, opacity with size."""
    values = np.asarray(values, dtype=float)
    rgba = np.empty((*values.shape, 4))
    rgba[..., :3] = np.where(
        (values >= 0)[..., None], to_rgb(palette.cation), to_rgb(palette.anion)
    )
    rgba[..., 3] = np.clip(np.abs(values) / scale, 0.0, 1.0) ** 0.5
    return rgba


def mesh(
    ax: Axes,
    name: str,
    palette: Palette,
    *,
    r: tuple[float, float],
    z: tuple[float, float],
    linewidth: float = 0.2,
    facecolors: np.ndarray | None = None,
) -> None:
    """Draw the ``name`` mesh, cut to the window ``r`` by ``z``."""
    data = clya()
    corners = data[f"{name}_points"][data[f"{name}_triangles"]]
    seen = (
        (corners[..., 0].min(axis=1) < r[1])
        & (corners[..., 0].max(axis=1) > r[0])
        & (corners[..., 1].max(axis=1) > z[0])
        & (corners[..., 1].min(axis=1) < z[1])
    )
    if facecolors is None:
        fills = np.array([palette.fluid, palette.protein, palette.membrane])
        faces = list(fills[data[f"{name}_tags"][seen] - 1])
    else:
        faces = facecolors[seen]
    # One picture for the thousands of triangles: a vector file of them would be megabytes.
    drawn = PolyCollection(
        list(corners[seen]),
        facecolors=faces,
        edgecolors=palette.second,
        linewidths=linewidth,
        rasterized=True,
    )
    ax.add_collection(drawn)
    window_box = Rectangle((r[0], z[0]), r[1] - r[0], z[1] - z[0], transform=ax.transData)
    drawn.set_clip_path(window_box)


def domain_overview(ax: Axes, palette: Palette, *, pore_scale: float = 0.036) -> float:
    """Draw the whole domain, not to scale, as a half disc of radius 1; return the half membrane.

    ``pore_scale`` is the drawn size of one nanometre of the pore and membrane.
    """
    outline = [(r * pore_scale, (z - 3.0) * pore_scale) for r, z in reference_outline()]
    half = HALF_MEMBRANE_NM * pore_scale
    ax.add_patch(Wedge((0, 0), 1.0, -90, 90, facecolor=palette.fluid, edgecolor="none"))
    inner = [
        (glyphs.outer_radius(list(reference_outline()), z / pore_scale + 3.0) * pore_scale, z)
        for z in np.linspace(-half, half, 40)
    ]
    edge = float(np.cos(np.arcsin(half)))
    ax.add_patch(
        Polygon(
            [*inner, (edge, half), (edge, -half)],
            closed=True,
            facecolor=palette.membrane,
            edgecolor=palette.wall,
            linewidth=0.9,
        )
    )
    glyphs.pore(ax, outline, palette, linewidth=0.9)
    angle = float(np.degrees(np.arcsin(half)))
    ax.add_patch(Arc((0, 0), 2, 2, theta1=angle, theta2=90, color=palette.cis, lw=2.0))
    ax.add_patch(Arc((0, 0), 2, 2, theta1=-90, theta2=-angle, color=palette.trans, lw=2.0))
    ax.plot([1, 1], [-half, half], color=palette.second, lw=2.6, solid_capstyle="butt")
    glyphs.axis_line(ax, -1.12, 1.12, palette)
    return half


def pore_window(
    ax: Axes,
    palette: Palette,
    outline: list[tuple[float, float]],
    *,
    r_max: float = 7.4,
    z: tuple[float, float] = (-4.0, 14.0),
    linewidth: float = 1.1,
    fluid: bool = True,
    membrane: bool = True,
) -> None:
    """Draw the fluid, membrane, pore and axis of a close view of the pore."""
    if fluid:
        ax.add_patch(
            Rectangle((0, z[0]), r_max, z[1] - z[0], facecolor=palette.fluid, edgecolor="none")
        )
    if membrane:
        glyphs.membrane(
            ax,
            outline,
            palette,
            half_thickness=HALF_MEMBRANE_NM,
            r_max=r_max,
            linewidth=linewidth * 0.8,
        )
    glyphs.pore(ax, outline, palette, linewidth=linewidth)
    glyphs.axis_line(ax, z[0], z[1], palette)


def boundary_note(
    ax: Axes, xy: tuple[float, float], xytext: tuple[float, float], name: str, rows: str, color: str
) -> None:
    """Label a boundary with its mesh name and its conditions."""
    leader(ax, xy, xytext, f"{name}\n{rows}", color)


def footnote(ax: Axes, x: float, y: float, text: str, palette: Palette, **kwargs: object) -> None:
    """Write a quiet aside, such as that a drawing is not to scale."""
    ax.text(x, y, text, fontsize=NOTE, color=palette.muted, **kwargs)  # type: ignore[arg-type]
