"""Reusable drawn parts of the house figures: pore, membrane, axis, ions and flow-diagram nodes."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.plot.style import NOTE, SMALL, Palette

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from matplotlib.axes import Axes

__all__ = [
    "arrow",
    "axis_line",
    "ions",
    "membrane",
    "node",
    "outer_radius",
    "pore",
]

Point = tuple[float, float]


def outer_radius(outline: Sequence[Point], z: float) -> float:
    """Return the largest radius at which the closed ``outline`` crosses the height ``z``.

    Raises
    ------
    InvalidValueError
        If the outline does not reach the height ``z``.
    """
    crossings = []
    for (r0, z0), (r1, z1) in zip(outline, [*outline[1:], outline[0]], strict=True):
        if min(z0, z1) <= z <= max(z0, z1):
            crossings.append(max(r0, r1) if z0 == z1 else r0 + (r1 - r0) * (z - z0) / (z1 - z0))
    if not crossings:
        raise InvalidValueError(f"The outline does not reach z = {z:g} nm.")
    return float(max(crossings))


def pore(
    ax: Axes,
    outline: Sequence[Point],
    palette: Palette,
    *,
    edge: str | None = None,
    linewidth: float = 1.1,
    zorder: float = 3.0,
) -> None:
    """Fill the pore's ``(r, z)`` outline; its edge is the no-slip wall unless ``edge`` says."""
    from matplotlib.patches import Polygon

    ax.add_patch(
        Polygon(
            list(outline),
            closed=True,
            facecolor=palette.protein,
            edgecolor=palette.wall if edge is None else edge,
            linewidth=linewidth,
            joinstyle="round",
            zorder=zorder,
        )
    )


def membrane(
    ax: Axes,
    outline: Sequence[Point],
    palette: Palette,
    *,
    half_thickness: float,
    r_max: float,
    linewidth: float = 1.0,
) -> None:
    """Draw the bilayer from the pore's outer surface to ``r_max``, centred on ``z = 0``."""
    from matplotlib.patches import Polygon

    heights = [-half_thickness + 2 * half_thickness * i / 56 for i in range(57)]
    inner = [(outer_radius(outline, z), z) for z in heights]
    ax.add_patch(
        Polygon(
            [*inner, (r_max, half_thickness), (r_max, -half_thickness)],
            closed=True,
            facecolor=palette.membrane,
            edgecolor=palette.wall,
            linewidth=linewidth,
            zorder=2,
        )
    )


def axis_line(ax: Axes, z_low: float, z_high: float, palette: Palette, *, r: float = 0.0) -> None:
    """Draw the symmetry axis as a dash-dot line."""
    ax.plot([r, r], [z_low, z_high], color=palette.ink, lw=0.9, ls=(0, (7, 3, 1.5, 3)), zorder=4)


def ions(
    ax: Axes,
    points: Sequence[Point],
    sign: int,
    palette: Palette,
    *,
    size: float = 9.0,
    halo: bool = False,
) -> None:
    """Mark ions at ``points``: cations (``sign`` > 0) and anions, with a halo for finite size."""
    color = palette.cation if sign > 0 else palette.anion
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    if halo:
        ax.plot(x, y, "o", ms=size * 1.9, color=color, alpha=0.2, mew=0, ls="none", zorder=4)
    ax.plot(x, y, "o", ms=size, color=color, mew=0, ls="none", zorder=5)
    for px, py in points:
        ax.text(
            px,
            py,
            "+" if sign > 0 else "\N{MINUS SIGN}",
            ha="center",
            va="center_baseline",
            fontsize=size * 0.85,
            color=palette.paper,
            zorder=6,
        )


def node(
    ax: Axes,
    xy: Point,
    width: float,
    height: float,
    title: str,
    palette: Palette,
    *,
    note: str = "",
    edge: str | None = None,
) -> None:
    """Draw a flow-diagram node centred on ``xy``: a hairline box, its name and a quiet note."""
    from matplotlib.patches import FancyBboxPatch

    x, y = xy
    radius = min(width, height) * 0.12
    ax.add_patch(
        FancyBboxPatch(
            (x - width / 2 + radius, y - height / 2 + radius),
            width - 2 * radius,
            height - 2 * radius,
            boxstyle=f"round,pad={radius}",
            facecolor="none",
            edgecolor=palette.scaffold if edge is None else edge,
            linewidth=0.9,
            zorder=2,
        )
    )
    if note:
        ax.text(x, y, title, ha="center", va="bottom", fontsize=SMALL + 0.5, zorder=3)
        ax.text(
            x,
            y - height * 0.04,
            note,
            ha="center",
            va="top",
            fontsize=NOTE - 0.5,
            color=palette.muted,
            linespacing=1.35,
            zorder=3,
        )
    else:
        ax.text(x, y, title, ha="center", va="center", fontsize=SMALL + 0.5, zorder=3)


def arrow(
    ax: Axes,
    start: Point,
    end: Point,
    color: str,
    *,
    linewidth: float = 1.0,
    dashed: bool = False,
    head: float = 8.0,
) -> None:
    """Draw an arrow from ``start`` to ``end`` in data coordinates."""
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=head,
            linewidth=linewidth,
            linestyle=(0, (4, 2)) if dashed else "solid",
            color=color,
            shrinkA=0,
            shrinkB=0,
            zorder=3,
        )
    )
