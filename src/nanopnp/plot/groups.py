"""A plot group drawn by Matplotlib from arrays alone, sized for a journal, with its runs named."""

from __future__ import annotations

import textwrap
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.plot.data import MapScale

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np
    from matplotlib.axes import Axes
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    from matplotlib.figure import Figure

__all__ = [
    "FIGURE_FORMATS",
    "LINE_PT",
    "TEXT_PT",
    "MapSide",
    "PlotPanel",
    "PlotSeries",
    "map_figure",
    "plot_figure",
    "save_figure",
]

FIGURE_FORMATS = ("pdf", "svg", "png")
"""The suffixes a figure is saved under."""

TEXT_PT = 8.0
"""A figure's text size, in points."""

LINE_PT = 0.8
"""A figure's line width, in points."""

_MM_PER_INCH = 25.4

_MM_PER_CHARACTER = 1.8
"""A note's character at 7 pt is about this wide; a note is wrapped to the figure's width."""

_METADATA_KEY = {"png": "Description", "svg": "Description", "pdf": "Subject"}
"""Where each format keeps a figure's runs: Dublin Core's description, the PDF's subject."""


@dataclass(frozen=True)
class MapSide:
    """One run's map, or a difference's, on one panel, with its layers.

    Parameters
    ----------
    values
        A value per node of ``nodes_nm``, or an ``[iz, ir]`` grid over ``edges_nm``.
    nodes_nm, triangles
        The split's vertices ``(n, 2)`` and its triangles, drawn by Gouraud shading.
    edges_nm
        The edges of the grid's cells in r and in z, one more than the values along each axis,
        drawn as cells.
    outline_nm
        The fluid's boundary as segments ``(r0, z0, r1, z1)``.
    arrows
        Rows ``(r, z, v_r, v_z)``, scaled together over every side of the figure.
    streamlines
        Each line's ``(n, 2)`` vertices.
    sign
        -1 draws the side at negative r, as a mirrored pair's first run.
    """

    values: np.ndarray
    nodes_nm: np.ndarray | None = None
    triangles: np.ndarray | None = None
    edges_nm: tuple[np.ndarray, np.ndarray] | None = None
    outline_nm: np.ndarray | None = None
    arrows: np.ndarray | None = None
    streamlines: tuple[np.ndarray, ...] = ()
    sign: float = 1.0


@dataclass(frozen=True)
class PlotSeries:
    """One series of a plot panel, in the units its axes name.

    Parameters
    ----------
    errors
        An error bar on each ``y``; None draws none.
    joined
        Whether the samples are joined by a line, else drawn as markers alone.
    """

    label: str
    x: np.ndarray
    y: np.ndarray
    errors: np.ndarray | None = None
    joined: bool = True


@dataclass(frozen=True)
class PlotPanel:
    """One panel of a plot: its axes' labels, its series and the notes under it."""

    x_label: str
    y_label: str
    series: tuple[PlotSeries, ...]
    notes: tuple[str, ...] = field(default=())


@contextmanager
def _style() -> Iterator[None]:
    import matplotlib as mpl

    with mpl.rc_context(
        {
            "font.size": TEXT_PT,
            "axes.titlesize": TEXT_PT,
            "axes.labelsize": TEXT_PT,
            "xtick.labelsize": TEXT_PT,
            "ytick.labelsize": TEXT_PT,
            "legend.fontsize": TEXT_PT,
            "lines.linewidth": LINE_PT,
            "axes.linewidth": LINE_PT,
            "xtick.major.width": LINE_PT,
            "ytick.major.width": LINE_PT,
            "lines.markersize": 3.0,
            "errorbar.capsize": 1.5,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
        }
    ):
        yield


def _new(width_mm: float, height_mm: float) -> Figure:
    from matplotlib.figure import Figure

    return Figure(
        figsize=(width_mm / _MM_PER_INCH, height_mm / _MM_PER_INCH),
        layout="constrained",
        facecolor="white",
    )


def _norm(scale: MapScale) -> Normalize:
    from matplotlib.colors import FuncNorm, LogNorm, Normalize

    low, high = scale.ends
    if scale.kind == "log":
        # Clipped, a value at or below the low end takes its colour, as on the screen's map.
        return LogNorm(low, high, clip=True)
    if scale.kind == "symlog":
        return FuncNorm((scale.coordinate, scale.values_of), low, high)
    return Normalize(low, high)


def _side(ax: Axes, side: MapSide, cmap: str, norm: Normalize, top: float) -> ScalarMappable:
    import numpy as np
    from matplotlib.tri import Triangulation

    image: ScalarMappable
    if side.edges_nm is not None:
        r_nm, z_nm = side.edges_nm
        image = ax.pcolormesh(
            side.sign * r_nm,
            z_nm,
            np.ma.masked_invalid(side.values),
            shading="flat",
            cmap=cmap,
            norm=norm,
            rasterized=True,
        )
    else:
        if side.nodes_nm is None or side.triangles is None:  # pragma: no cover - a caller's slip
            raise InvalidValueError("A map's side names neither its nodes nor its grid.")
        nodes = side.nodes_nm
        finite = np.isfinite(side.values)
        kept = side.triangles[finite[side.triangles].all(axis=1)]
        triangulation = Triangulation(side.sign * nodes[:, 0], nodes[:, 1], kept)
        image = ax.tripcolor(
            triangulation,
            np.where(finite, side.values, 0.0),
            shading="gouraud",
            cmap=cmap,
            norm=norm,
            rasterized=True,
        )
    if side.outline_nm is not None and len(side.outline_nm):
        from matplotlib.collections import LineCollection

        segments = side.outline_nm.reshape(-1, 2, 2) * np.asarray([side.sign, 1.0])
        ax.add_collection(LineCollection(list(segments), colors="0.15", linewidths=LINE_PT))
    for line in side.streamlines:
        ax.plot(side.sign * line[:, 0], line[:, 1], color="0.1", linewidth=0.5 * LINE_PT)
    if side.arrows is not None and len(side.arrows) and top > 0.0:
        r, z, v_r, v_z = side.arrows.T
        # One scale for every side: the figure's largest vector is a twentieth of a panel wide.
        ax.quiver(
            side.sign * r,
            z,
            side.sign * v_r,
            v_z,
            color="0.1",
            width=0.004,
            scale=20.0 * top,
            scale_units="width",
        )
    return image


def map_figure(
    panels: Sequence[Sequence[MapSide]],
    *,
    width_mm: float,
    label: str,
    cmap: str,
    scale: MapScale,
    titles: Sequence[str] = (),
    window_nm: tuple[float, float, float, float] | None = None,
) -> Figure:
    """Return a map's figure: a panel per entry of ``panels``, each side on it, on one bar.

    Parameters
    ----------
    label
        The colour bar's label, with its unit.
    scale
        The colour bar's scale and ends, in the values' unit.
    window_nm
        The ``(r0, r1, z0, z1)`` drawn on each panel; a side at negative r is framed mirrored.
    """
    import numpy as np

    sizes = [
        np.hypot(side.arrows[:, 2], side.arrows[:, 3])
        for sides in panels
        for side in sides
        if side.arrows is not None and len(side.arrows)
    ]
    top = float(np.nanmax(np.concatenate(sizes))) if sizes else 0.0
    norm = _norm(scale)
    with _style():
        count = max(len(panels), 1)
        figure = _new(width_mm, width_mm * (1.2 if count == 1 else 0.8))
        axes = np.atleast_1d(figure.subplots(1, count, sharey=True))
        image = None
        for index, (ax, sides) in enumerate(zip(axes, panels, strict=False)):
            for side in sides:
                image = _side(ax, side, cmap, norm, top)
            if window_nm is not None:
                r0, r1, z0, z1 = window_nm
                mirrored = any(side.sign < 0 for side in sides)
                ax.set_xlim(-r1 if mirrored else r0, r1)
                ax.set_ylim(z0, z1)
            ax.set_aspect("equal")
            ax.set_xlabel("r (nm)")
            if index == 0:
                ax.set_ylabel("z (nm)")
            if index < len(titles):
                ax.set_title(titles[index])
        if image is not None:
            bar = figure.colorbar(image, ax=list(axes), label=label, shrink=0.8)
            if scale.kind == "symlog":
                # Matplotlib's own ticks for this norm are linear, and crowd at the bar's ends.
                ticks = scale.ticks()
                bar.set_ticks(
                    ticks, labels=[f"{tick:.3g}".replace("-", "\u2212") for tick in ticks]
                )
                bar.minorticks_off()
    return figure


def plot_figure(
    panels: Sequence[PlotPanel], *, width_mm: float, title: str | None = None
) -> Figure:
    """Return a plot's figure: its panels stacked, each with its legend and notes beneath it.

    A panel names its series in a legend where it draws more than one.
    """
    import numpy as np

    with _style():
        count = max(len(panels), 1)
        figure = _new(width_mm, width_mm * (0.62 + 0.5 * (count - 1)))
        axes = np.atleast_1d(figure.subplots(count, 1))
        for ax, panel in zip(axes, panels, strict=False):
            for series in panel.series:
                ax.errorbar(
                    series.x,
                    series.y,
                    yerr=series.errors,
                    label=series.label,
                    linestyle="-" if series.joined else "none",
                    marker="o" if not series.joined or len(series.x) < 30 else None,
                    markersize=2.5,
                )
            ax.set_xlabel(panel.x_label)
            ax.set_ylabel(panel.y_label)
            if len(panel.series) > 1:
                ax.legend(frameon=False)
            if panel.notes:
                ax.text(
                    0.0,
                    -0.3,
                    "\n".join(
                        textwrap.fill(note, width=int(width_mm / _MM_PER_CHARACTER))
                        for note in panel.notes
                    ),
                    transform=ax.transAxes,
                    va="top",
                    fontsize=TEXT_PT - 1,
                )
        if title:
            figure.suptitle(title)
    return figure


def save_figure(figure: Figure, path: Path, *, dpi: int, description: str) -> Path:
    """Save a figure on white under its suffix's format, ``description`` in its metadata.

    PNG and SVG keep it as their description, PDF as its subject. A PNG is the figure's width at
    ``dpi``, rounded to whole pixels.

    Raises
    ------
    InvalidValueError
        The suffix is not one of :data:`FIGURE_FORMATS`.
    """
    kind = path.suffix.lower().lstrip(".")
    if kind not in FIGURE_FORMATS:
        raise InvalidValueError(
            f"A figure is saved as PDF, SVG or PNG, not as {path.suffix or 'no suffix'}. "
            "Name the file .pdf, .svg or .png.",
            rule=("FR-44",),
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    if kind == "png":
        # Agg truncates the width in pixels; a quarter pixel over the rounded count keeps it.
        pixels = round(figure.get_figwidth() * dpi)
        figure.set_figwidth((pixels + 0.25) / dpi)
    with _style():
        figure.savefig(
            path,
            format=kind,
            dpi=dpi,
            facecolor="white",
            metadata={_METADATA_KEY[kind]: description},
        )
    return path
