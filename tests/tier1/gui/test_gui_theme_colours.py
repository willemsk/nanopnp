"""VER-159: the shipped colours read, stand apart from each other and agree with their copies."""

from __future__ import annotations

import math
import re

import pytest

from nanopnp.gui.web import theme
from nanopnp.gui.web.settings import Accent
from nanopnp.gui.workbench.suites.molecular.read import BACKGROUNDS

TEXT = 4.5  # WCAG 2.2 AA, 1.4.3
EDGE = 3.0  # WCAG 2.2 AA, 1.4.11
APART = 10.0  # OKLab x 100; about 2 is barely visible (VER-159 (c))

GROUNDS = ("bg", "panel", "sel")
TEXTS = (
    "ink",
    "muted",
    "accent",
    "ok",
    "warn",
    "err",
    "info",
    "changed",
    "code-keyword",
    "code-string",
    "code-number",
    "code-comment",
    "code-builtin",
    "code-name",
)
EDGES = ("control-edge", "focus")
# Each canvas with what stands on it and the contrast it is held to.
CANVASES = (
    ("canvas-3d", "canvas-3d-ink", TEXT),
    ("canvas-plot", "canvas-plot-ink", TEXT),
    ("canvas-plot", "canvas-plot-isolevel", EDGE),
)

# Machado, Oliveira and Fernandes (2009) at severity 1.0, on linear RGB.
VISION = {
    "normal": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    "protan": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deutan": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
}


def linear(colour: str) -> tuple[float, float, float]:
    channels = [int(colour[k : k + 2], 16) / 255 for k in (1, 3, 5)]
    red, green, blue = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    )
    return red, green, blue


def luminance(colour: str) -> float:
    """Return WCAG 2.2's relative luminance."""
    red, green, blue = linear(colour)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, other: str) -> float:
    low, high = sorted((luminance(one), luminance(other)))
    return (high + 0.05) / (low + 0.05)


def oklab(colour: str, vision: str) -> tuple[float, float, float]:
    """Return the colour in OKLab, seen with the given vision."""
    rgb = linear(colour)
    matrix = VISION[vision]
    seen = [
        min(1.0, max(0.0, math.fsum(m * c for m, c in zip(row, rgb, strict=True))))
        for row in matrix
    ]
    r, g, b = seen
    long_, medium, short = (
        math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b),
        math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b),
        math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b),
    )
    return (
        0.2104542553 * long_ + 0.7936177850 * medium - 0.0040720468 * short,
        1.9779984951 * long_ - 2.4285922050 * medium + 0.4505937099 * short,
        0.0259040371 * long_ + 0.7827717662 * medium - 0.8086757660 * short,
    )


ACCENTS: tuple[Accent, ...] = ("violet", "amber")


def colours(name: str, accent: Accent = "violet") -> dict[str, str]:
    return theme.shipped(accent)[name].colours


def declared(opener: str) -> dict[str, str]:
    """Return every declaration of the first block of the tokens that opens with ``opener``."""
    text = theme.TOKENS.read_text(encoding="utf-8")
    start = text.index(opener) + len(opener)
    block = re.sub(r"/\*.*?\*/", "", text[start : text.index("}", start)], flags=re.DOTALL)
    return dict(re.findall(r"([a-z-]+):\s*([^;]+);", block))


@pytest.mark.parametrize("accent", ACCENTS)
@pytest.mark.parametrize("name", ["light", "dark"])
def test_ver159_every_shipped_pair_of_colours_reads_at_wcag_aa(name: str, accent: Accent) -> None:
    got = colours(name, accent)
    pairs = [(text, ground, TEXT) for text in TEXTS for ground in GROUNDS]
    pairs += [(edge, ground, EDGE) for edge in EDGES for ground in GROUNDS]
    pairs.append(("accent-ink", "accent", TEXT))
    pairs += [(ink, canvas, least) for canvas, ink, least in CANVASES]
    short = {
        f"--{ink} on --{ground}": round(contrast(got[ink], got[ground]), 2)
        for ink, ground, least in pairs
        if contrast(got[ink], got[ground]) < least
    }
    assert not short, f"{name}, {accent}: {short}"


def on_glass(name: str, accent: Accent, under: str) -> str:
    """Return the colour of a glass panel over a flat ``under``."""
    glass = declared(":root {")["--glass"]
    found = re.fullmatch(r"color-mix\(in srgb, var\(--panel\) (\d+)%, transparent\)", glass)
    assert found, glass
    share = int(found[1]) / 100
    panel = colours(name, accent)["panel"]
    mixed = (
        round(share * int(panel[k : k + 2], 16) + (1 - share) * int(under[k : k + 2], 16))
        for k in (1, 3, 5)
    )
    return "#{:02x}{:02x}{:02x}".format(*mixed)


@pytest.mark.parametrize("under", ["#000000", "#ffffff"])
@pytest.mark.parametrize("accent", ACCENTS)
@pytest.mark.parametrize("name", ["light", "dark"])
def test_ver159_a_glass_panel_reads_over_black_and_over_white(
    name: str, accent: Accent, under: str
) -> None:
    got = colours(name, accent)
    ground = on_glass(name, accent, under)
    pairs = [(text, TEXT) for text in ("ink", "muted", "accent", "ok", "warn", "err", "info")]
    pairs += [("changed", TEXT), ("control-edge", EDGE)]
    short = {
        f"--{ink}": round(contrast(got[ink], ground), 2)
        for ink, least in pairs
        if contrast(got[ink], ground) < least
    }
    assert not short, f"{name}, {accent}, over {under}: {short}"


@pytest.mark.parametrize("name", ["light", "dark"])
@pytest.mark.parametrize("vision", sorted(VISION))
def test_ver159_the_accent_stands_apart_from_warning_and_error(name: str, vision: str) -> None:
    got = colours(name)
    accent = oklab(got["accent"], vision)
    for status in ("warn", "err"):
        apart = 100 * math.dist(accent, oklab(got[status], vision))
        assert apart >= APART, f"{name}, {vision}: the accent is {apart:.1f} from --{status}"


@pytest.mark.parametrize("accent", ACCENTS)
def test_ver159_the_followed_dark_theme_is_the_chosen_one(accent: Accent) -> None:
    mark = "" if accent == "violet" else f'[data-accent="{accent}"]'
    followed = declared(f':root{mark}:not([data-theme="light"]) {{')
    chosen = declared(f':root[data-theme="dark"]{mark} {{')
    assert followed == chosen


def test_ver159_each_accents_blocks_set_the_same_colours() -> None:
    light = declared(':root[data-accent="amber"] {')
    dark = declared(':root[data-theme="dark"][data-accent="amber"] {')
    assert light.keys() == dark.keys() == {"--accent", "--accent-ink", "--focus", "--sel", "--warn"}


def test_ver159_the_near_black_of_a_3d_view_is_the_tokens() -> None:
    assert BACKGROUNDS["near-black"] == colours("light")["canvas-3d"]
