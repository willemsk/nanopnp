"""The house figure style: palettes, lettering, range-frame axes and labels for Matplotlib."""

from __future__ import annotations

import base64
import io
import re
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure, SubFigure

__all__ = [
    "DARK",
    "LIGHT",
    "PALETTES",
    "Palette",
    "dimension",
    "house_style",
    "label",
    "leader",
    "panel_label",
    "range_axes",
    "register_fonts",
    "save_svg",
]

FAMILY = "Inter"
"""The figures' typeface, the one the workbench and the documentation use."""

# Sizes in points at the figure's natural width, so a figure shown at that width reads them as set.
TEXT = 9.5
SMALL = 8.5
NOTE = 8.0
PANEL = 11.0

RASTER_DPI = 200
"""Resolution of the layers an SVG holds as pictures, such as a mesh of many triangles."""

_PNG = re.compile(r'(data:image/png;base64,\s*)([A-Za-z0-9+/=\s]+?)(?=")')

Align = Literal["left", "center", "right"]
Middle = Literal["top", "center", "bottom", "baseline", "center_baseline"]


@dataclass(frozen=True)
class Palette:
    """One theme's colours, each naming what it stands for rather than how it looks.

    ``cis``, ``trans``, ``wall``, ``cation`` and ``anion`` keep one meaning in every figure.
    Everything that carries no such meaning is drawn in ``ink``, ``muted`` or ``scaffold``.
    ``term_1`` to ``term_6`` tell the terms of an ion's flux apart, in the order in which the
    equation writes them, and each is also labelled where it stands.
    """

    name: str
    ink: str
    muted: str
    scaffold: str
    paper: str
    cis: str
    trans: str
    wall: str
    cation: str
    anion: str
    membrane: str
    protein: str
    protein_edge: str
    fluid: str
    second: str
    flag: str
    density_map: str
    charge_map: str
    term_1: str
    term_2: str
    term_3: str
    term_4: str
    term_5: str
    term_6: str


LIGHT = Palette(
    name="light",
    ink="#1a1917",
    muted="#5c5951",
    scaffold="#c8c3b8",
    paper="#ffffff",
    cis="#2f7ed8",
    trans="#d62728",
    wall="#2e8b45",
    cation="#1f6fb4",
    anion="#c8322b",
    membrane="#cfe8da",
    protein="#cbc7bd",
    protein_edge="#6d685f",
    fluid="#f1f7f7",
    second="#736e65",
    flag="#a85c00",
    density_map="Greys",
    charge_map="RdBu",
    term_1="#0b7f68",
    term_2="#8759c2",
    term_3="#996103",
    term_4="#71385e",
    term_5="#085209",
    term_6="#1b3283",
)
"""The light theme, for a page with a white or a cream ground."""

DARK = Palette(
    name="dark",
    ink="#eceae4",
    muted="#a3a098",
    scaffold="#4c4e56",
    paper="#101114",
    cis="#6db1ff",
    trans="#ff7b72",
    wall="#5cc47a",
    cation="#74b3ee",
    anion="#ff857c",
    membrane="#24402f",
    protein="#464952",
    protein_edge="#a3a098",
    fluid="#232a31",
    second="#6e717a",
    flag="#e0a040",
    density_map="Greys_r",
    charge_map="RdBu",
    term_1="#52c599",
    term_2="#a082f5",
    term_3="#bb7b07",
    term_4="#f3adee",
    term_5="#e3d467",
    term_6="#299aa0",
)
"""The dark theme, for a page with a dark ground."""

PALETTES: tuple[Palette, ...] = (LIGHT, DARK)


def register_fonts(folder: Path) -> None:
    """Make the font files of ``folder`` known to Matplotlib, so ``house_style`` can use them."""
    from matplotlib import font_manager

    for path in sorted(folder.glob("*.otf")):
        font_manager.fontManager.addfont(str(path))


def _rc(palette: Palette) -> dict[Any, Any]:
    return {
        "font.family": [FAMILY, "DejaVu Sans"],
        "font.size": TEXT,
        "mathtext.fontset": "custom",
        "mathtext.rm": FAMILY,
        "mathtext.it": f"{FAMILY}:italic",
        "mathtext.bf": f"{FAMILY}:bold",
        "mathtext.cal": "cmsy10",
        "mathtext.fallback": "stixsans",
        # Text as outlines draws the same on a machine without the typeface; the fixed salt keeps
        # the element ids, and so the file, the same from one run to the next.
        "svg.fonttype": "path",
        "svg.hashsalt": "nanopnp",
        "text.color": palette.ink,
        # A tick is part of its axis: the same colour, which has a contrast of 3, and width.
        "axes.edgecolor": palette.second,
        "axes.labelcolor": palette.muted,
        "axes.facecolor": "none",
        "figure.facecolor": "none",
        "savefig.facecolor": "none",
        "savefig.edgecolor": "none",
        "xtick.color": palette.second,
        "ytick.color": palette.second,
        "xtick.labelcolor": palette.muted,
        "ytick.labelcolor": palette.muted,
        "xtick.labelsize": SMALL,
        "ytick.labelsize": SMALL,
        "axes.labelsize": SMALL,
        "axes.linewidth": 0.8,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.minor.width": 0.8,
        "ytick.minor.width": 0.8,
        "xtick.major.size": 4.5,
        "ytick.major.size": 4.5,
        "xtick.minor.size": 2.5,
        "ytick.minor.size": 2.5,
        "lines.linewidth": 1.6,
        "lines.solid_capstyle": "round",
        "figure.dpi": 100,
    }


@contextmanager
def house_style(palette: Palette) -> Iterator[None]:
    """Draw with the house style in ``palette`` inside the block, leaving other figures alone."""
    import matplotlib as mpl

    with mpl.rc_context(_rc(palette)):
        yield


def range_axes(
    ax: Axes,
    x_ticks: Sequence[float],
    y_ticks: Sequence[float],
    *,
    x_labels: Sequence[str] | None = None,
    y_labels: Sequence[str] | None = None,
    x_parts: Sequence[float] = (),
    y_parts: Sequence[float] = (),
    offset_pt: float = 7.0,
) -> None:
    """Draw ``ax`` as a range frame: two detached spines that span the ticked values only.

    Ticks belong at round values, evenly apart, and at both ends of the axis; ``x_parts`` and
    ``y_parts`` get a short tick without a label, as a division of the step or a solved value.
    """
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_position(("outward", offset_pt))
    ax.set_xticks(list(x_ticks), labels=None if x_labels is None else list(x_labels))
    ax.set_yticks(list(y_ticks), labels=None if y_labels is None else list(y_labels))
    ax.set_xticks(list(x_parts), minor=True)
    ax.set_yticks(list(y_parts), minor=True)
    ax.spines["bottom"].set_bounds(min(x_ticks), max(x_ticks))
    ax.spines["left"].set_bounds(min(y_ticks), max(y_ticks))


def label(
    ax: Axes,
    xy: tuple[float, float],
    text: str,
    color: str,
    *,
    offset_pt: tuple[float, float] = (4.0, 0.0),
    ha: Align = "left",
    va: Middle = "center",
    size: float = SMALL,
) -> None:
    """Write ``text`` beside the data point ``xy``: a direct label, in place of a legend."""
    ax.annotate(
        text,
        xy,
        xytext=offset_pt,
        textcoords="offset points",
        color=color,
        fontsize=size,
        ha=ha,
        va=va,
        annotation_clip=False,
        linespacing=1.4,
    )


def leader(
    ax: Axes,
    xy: tuple[float, float],
    xytext: tuple[float, float],
    text: str,
    color: str,
    *,
    ha: Align = "left",
    va: Middle = "center",
    size: float = SMALL,
) -> None:
    """Write ``text`` at ``xytext`` with a hairline to ``xy``, both in data coordinates."""
    ax.annotate(
        text,
        xy,
        xytext=xytext,
        color=color,
        fontsize=size,
        ha=ha,
        va=va,
        annotation_clip=False,
        linespacing=1.4,
        arrowprops={"arrowstyle": "-", "color": color, "lw": 0.7, "shrinkA": 1, "shrinkB": 0},
    )


def dimension(
    ax: Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    text: str,
    color: str,
    *,
    offset_pt: tuple[float, float] = (0.0, 6.0),
    size: float = NOTE,
) -> None:
    """Draw a double-headed dimension line from ``start`` to ``end`` with its value."""
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="<|-|>",
            mutation_scale=6,
            lw=0.7,
            color=color,
            shrinkA=0,
            shrinkB=0,
            zorder=6,
        )
    )
    middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
    label(ax, middle, text, color, offset_pt=offset_pt, ha="center", size=size)


def panel_label(
    figure: Figure | SubFigure, x: float, y: float, letter: str, title: str = ""
) -> None:
    """Write a panel's bold letter at figure coordinates, with an optional quiet title."""
    import matplotlib as mpl
    from matplotlib.transforms import ScaledTranslation

    figure.text(x, y, letter, fontsize=PANEL, fontweight="bold")
    if title:
        beside = ScaledTranslation(14.0 / 72.0, 0.0, figure.figure.dpi_scale_trans)
        figure.text(
            x,
            y,
            title,
            fontsize=TEXT,
            color=mpl.rcParams["axes.labelcolor"],
            transform=figure.transSubfigure + beside,
        )


def save_svg(figure: Figure, path: Path) -> None:
    """Write ``figure`` as an SVG with no date, so the same figure gives the same bytes.

    Rasterised layers are drawn at 200 dpi and stored in 256 colours, which keeps flat drawings
    sharp at about a seventh of the size.
    """
    buffer = io.StringIO()
    figure.savefig(buffer, format="svg", dpi=RASTER_DPI, metadata={"Date": None, "Creator": None})
    path.write_text(_PNG.sub(_in_palette, buffer.getvalue()), encoding="utf-8", newline="\n")


def _in_palette(found: re.Match[str]) -> str:
    from PIL import Image

    image = Image.open(io.BytesIO(base64.b64decode(found.group(2))))
    packed = io.BytesIO()
    image.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(packed, "PNG", optimize=True)
    return found.group(1) + base64.b64encode(packed.getvalue()).decode("ascii")
