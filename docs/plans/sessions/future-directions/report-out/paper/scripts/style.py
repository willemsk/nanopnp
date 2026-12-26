"""The look that every figure of the paper shares: type, colours, scale bars and saving.

A figure is drawn at the width it has on the page, 960 CSS pixels, so that a type size of 14 CSS
pixels is 10.5 points here. Text is written as outlines, because an image on a page cannot load a
font.
"""

from __future__ import annotations

import base64
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from matplotlib import font_manager
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from PIL import Image

SCRIPTS = Path(__file__).resolve().parent
PAPER = SCRIPTS.parent
REPORT_OUT = PAPER.parent
FIGURES = PAPER / "figures"
PLANS = REPORT_OUT.parent
CACHE = Path.home() / ".cache" / "nanopnp-paper-figures"
"""Fonts and solved fields, which are made again where they are missing."""

WIDTH_IN = 10.0
"""The page's figure width: 960 CSS pixels at 96 to the inch."""

INK, MUTED, LINE, EDGE = "#16181d", "#4f5563", "#d9dce3", "#7c8290"
PALE, SOLID, SOLID_EDGE = "#f6f7f9", "#d3d6de", "#8d93a1"
CATION, ANION, WATER = "#5b3fd6", "#c2570c", "#007fa3"
"""Na+, Cl- and water have these colours in every figure of the report."""

CATION_PALE, ANION_PALE, WATER_PALE = "#ece7ff", "#fbe6d6", "#dcf0f5"
FIXED = "#16181d"
"""A fixed charge is drawn in ink, so that it is not taken for an ion."""

BODY, SMALL, HEAD = 10.5, 9.5, 11.5


def _fonts() -> None:
    """Register Inter in the three weights the figures use, made from the page's variable font."""
    CACHE.mkdir(parents=True, exist_ok=True)
    source = REPORT_OUT / "paper" / "page" / "vendor" / "inter" / "InterVariable.woff2"
    for weight, name in ((400, "Regular"), (600, "SemiBold"), (700, "Bold")):
        target = CACHE / f"Inter-{name}.ttf"
        if not target.exists():
            font = instantiateVariableFont(TTFont(source), {"wght": weight, "opsz": 14})
            for record in font["name"].names:
                if record.nameID in (1, 16):
                    record.string = "Inter"
                elif record.nameID in (2, 17):
                    record.string = name
            font["OS/2"].usWeightClass = weight
            font.flavor = None
            font.save(target)
        font_manager.fontManager.addfont(target)


def begin() -> None:
    """Set the shared style."""
    _fonts()
    mpl.rcParams.update(
        {
            "font.family": ["Inter", "DejaVu Sans"],
            "font.size": BODY,
            "mathtext.fontset": "stix",
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": EDGE,
            "axes.linewidth": 0.8,
            "axes.titlesize": BODY,
            "axes.titleweight": "semibold",
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelsize": SMALL,
            "ytick.labelsize": SMALL,
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "legend.frameon": False,
            "legend.fontsize": SMALL,
            "svg.fonttype": "path",
            "svg.hashsalt": "nanopnp-paper",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def canvas(height_in: float) -> Figure:
    """Return an empty figure at the page's width."""
    return plt.figure(figsize=(WIDTH_IN, height_in))


def blank(figure: Figure, box: tuple[float, float, float, float]) -> Axes:
    """Return axes without frame or ticks at ``(left, bottom, width, height)`` in inches."""
    wide, tall = figure.get_size_inches()
    x, y, w, h = box
    axes = figure.add_axes((x / wide, y / tall, w / wide, h / tall))
    axes.set_axis_off()
    return axes


def framed(figure: Figure, box: tuple[float, float, float, float]) -> Axes:
    """Return ordinary axes at ``(left, bottom, width, height)`` in inches."""
    axes = blank(figure, box)
    axes.set_axis_on()
    return axes


def write(figure: Figure, x: float, y: float, text: str, **how: object) -> None:
    """Write text at a place in inches from the figure's lower left corner."""
    wide, tall = figure.get_size_inches()
    figure.text(x / wide, y / tall, text, **{"va": "baseline", "ha": "left", **how})


def panel(figure: Figure, x: float, y: float, letter: str, title: str) -> None:
    """Write a panel's letter and its title on one line, at a place in inches."""
    write(figure, x, y, f"({letter})", weight="bold", size=HEAD)
    write(figure, x + 0.3, y, title, weight="semibold", size=HEAD)


def scale_bar(axes: Axes, x: float, y: float, length: float, label: str, colour: str = INK) -> None:
    """Draw a scale bar of a length in the data's units, with its label above it."""
    axes.plot([x, x + length], [y, y], color=colour, lw=2.2, solid_capstyle="butt", zorder=20)
    axes.annotate(
        label,
        (x + length / 2, y),
        xytext=(0, 4),
        textcoords="offset points",
        ha="center",
        va="bottom",
        size=SMALL,
        color=colour,
        zorder=20,
    )


def _few_colours(picture: Image.Image, coarse: int = 3) -> Image.Image:
    """Return the picture in 256 colours, chosen so that a rare colour keeps its place.

    The palette is cut from the picture's distinct colours and not from its pixels: the ions cover
    few of these, and would otherwise lose their colours to the water's.
    """
    pixels = np.asarray(picture).reshape(-1, 3)
    distinct, counts = np.unique(pixels >> coarse, axis=0, return_counts=True)
    distinct = (distinct[counts > (2 if coarse > 1 else 0)] << coarse) + (1 << coarse >> 1)
    sample = Image.fromarray(distinct[None].astype(np.uint8), "RGB")
    if len(distinct) < 256:
        palette = Image.new("P", (1, 1))
        palette.putpalette(distinct.astype(np.uint8).tobytes())
    else:
        palette = sample.quantize(
            255, method=Image.Quantize.MAXCOVERAGE if coarse == 0 else Image.Quantize.MEDIANCUT
        )
    colours = [*(palette.getpalette() or [])[: 3 * 255], 255, 255, 255]
    palette.putpalette(colours)
    return picture.quantize(palette=palette, dither=Image.Dither.NONE)


def _smaller(drawing: str) -> str:
    """Return an SVG with its paths to a hundredth of a unit and its pictures in 256 colours."""

    def picture(found: re.Match[str]) -> str:
        held = Image.open(BytesIO(base64.b64decode(found[1]))).convert("RGBA")
        paper = Image.new("RGBA", held.size, "white")
        held, target = _few_colours(Image.alpha_composite(paper, held).convert("RGB"), 0), BytesIO()
        held.save(target, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(target.getvalue()).decode()

    drawing = re.sub(r"data:image/png;base64,([A-Za-z0-9+/=\s]+)", picture, drawing)
    number = re.compile(r"-?\d+\.\d+")

    def path(found: re.Match[str]) -> str:
        short = number.sub(lambda n: f"{float(n[0]):.2f}".rstrip("0").rstrip("."), found[1])
        return f' d="{" ".join(short.split())}"'

    return re.sub(r'\sd="([^"]*)"', path, drawing)


def save(figure: Figure, name: str, *, vector: bool = True, dots: int = 192) -> None:
    """Write ``figures/<name>``: an SVG, or a PNG of 256 colours where a render fills it."""
    FIGURES.mkdir(exist_ok=True)
    if vector:
        path = FIGURES / f"{name}.svg"
        figure.savefig(path, metadata={"Date": None, "Creator": None}, dpi=dots)
        path.write_text(_smaller(path.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        path = FIGURES / f"{name}.png"
        figure.savefig(path, dpi=dots)
        _few_colours(Image.open(path).convert("RGB")).save(path, optimize=True)
    figure.savefig(CACHE / f"{name}.png", dpi=96)
    plt.close(figure)
    sys.stdout.write(f"{path.name}: {path.stat().st_size / 1024:.0f} kB\n")


def committed(commit: str, path: str) -> bytes:
    """Return a file under the plans' folder as a commit holds it."""
    name = f"{commit}:docs/plans/sessions/future-directions/{path}"
    done = subprocess.run(["git", "show", name], cwd=PAPER, capture_output=True, check=True)
    return done.stdout
