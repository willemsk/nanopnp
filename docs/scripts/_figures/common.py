"""Shared palette tokens, typography, and SVG primitives for documentation figures."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape
from typing import Literal

# Monospace fallback fonts draw small Greek as Latin (eta as n, chi as x).
_GREEK = re.compile("[\u0370-\u03ff]")

FONT_SANS = (
    "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', "
    "Roboto, 'Helvetica Neue', Arial, sans-serif"
)
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


@dataclass(frozen=True)
class FigurePalette:
    """Theme tokens mirrored from ``docs/design/tokens.css`` and ``docs/scripts/brand.py``."""

    name: Literal["light", "dark"]
    bg: str
    panel: str
    panel_alt: str
    sel: str
    line: str
    border: str
    ink: str
    muted: str
    accent: str
    accent_soft: str
    teal: str
    ion_pos: str
    ion_neg: str
    ok: str
    warn: str
    err: str
    membrane: str
    protein_fill: str
    fluid_fill: str
    exclusion_fill: str


LIGHT = FigurePalette(
    name="light",
    bg="#f6f7f9",
    panel="#ffffff",
    panel_alt="#f1f3f7",
    sel="#ece7ff",
    line="#d9dce3",
    border="#b8becb",
    ink="#16181d",
    muted="#4f5563",
    accent="#5b3fd6",
    accent_soft="#4a31b8",
    teal="#0f6b75",
    ion_pos="#1f5fae",
    ion_neg="#b4231a",
    ok="#1b7043",
    warn="#8a5200",
    err="#b4231a",
    membrane="#6b7280",
    protein_fill="#ece7ff",
    fluid_fill="#e8f3fa",
    exclusion_fill="#d8f3f0",
)

DARK = FigurePalette(
    name="dark",
    bg="#14171c",
    panel="#1c2027",
    panel_alt="#232833",
    sel="#2e2752",
    line="#2f3440",
    border="#4b5263",
    ink="#e8eaef",
    muted="#a9afbd",
    accent="#b4a2ff",
    accent_soft="#9780ff",
    teal="#5fd0d9",
    ion_pos="#8cb8ff",
    ion_neg="#ff8b80",
    ok="#79d6a0",
    warn="#f2bd5e",
    err="#ff8b80",
    membrane="#94a3b8",
    protein_fill="#2c254a",
    fluid_fill="#182a3a",
    exclusion_fill="#16353a",
)


def fmt(value: float) -> str:
    """Format a coordinate with two decimal places, stripping trailing zeros."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


def esc(text: str) -> str:
    """Escape XML text content safely."""
    return escape(text, quote=True)


def svg_doc(
    *,
    width: int,
    height: int,
    title: str,
    defs: str,
    body: str,
) -> str:
    """Wrap defs and body in a self-contained accessible SVG document."""
    safe_title = esc(title)
    defs_block = f"  <defs>\n{defs}\n  </defs>\n" if defs.strip() else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        f"{defs_block}"
        f"{body}\n"
        "</svg>\n"
    )


def arrow_marker(marker_id: str, colour: str, *, size: float = 8.0) -> str:
    """Return an SVG ``<marker>`` definition for a crisp triangular arrowhead."""
    half = size / 2.0
    return (
        f'    <marker id="{marker_id}" viewBox="0 0 {fmt(size)} {fmt(size)}" '
        f'refX="{fmt(size - 1.0)}" refY="{fmt(half)}" '
        f'markerWidth="{fmt(size)}" markerHeight="{fmt(size)}" '
        'orient="auto-start-reverse">\n'
        f'      <path d="M0,0 L{fmt(size)},{fmt(half)} L0,{fmt(size)} Z" fill="{colour}" />\n'
        "    </marker>"
    )


def rect(  # noqa: PLR0913
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str,
    stroke: str = "none",
    stroke_width: float = 1.2,
    rx: float = 6.0,
    opacity: float | None = None,
) -> str:
    """Return a rounded SVG rectangle element."""
    attrs = [
        f'x="{fmt(x)}"',
        f'y="{fmt(y)}"',
        f'width="{fmt(w)}"',
        f'height="{fmt(h)}"',
        f'rx="{fmt(rx)}"',
        f'fill="{fill}"',
    ]
    if stroke != "none":
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{fmt(stroke_width)}"')
    if opacity is not None:
        attrs.append(f'fill-opacity="{fmt(opacity)}"')
    return f"  <rect {' '.join(attrs)} />"


def text_el(
    x: float,
    y: float,
    content: str,
    *,
    fill: str,
    size: float = 12.0,
    weight: int = 500,
    anchor: Literal["start", "middle", "end"] = "start",
    mono: bool = False,
) -> str:
    """Return a styled SVG text element."""
    font = FONT_MONO if mono and not _GREEK.search(content) else FONT_SANS
    return (
        f'  <text x="{fmt(x)}" y="{fmt(y)}" font-family="{font}" font-size="{fmt(size)}" '
        f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">'
        f"{esc(content)}</text>"
    )


def line_el(  # noqa: PLR0913
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    stroke: str,
    width: float = 1.4,
    dash: str | None = None,
    marker_end: str | None = None,
    opacity: float | None = None,
) -> str:
    """Return a styled SVG line element."""
    attrs = [
        f'x1="{fmt(x1)}"',
        f'y1="{fmt(y1)}"',
        f'x2="{fmt(x2)}"',
        f'y2="{fmt(y2)}"',
        f'stroke="{stroke}"',
        f'stroke-width="{fmt(width)}"',
        'stroke-linecap="round"',
    ]
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if marker_end:
        attrs.append(f'marker-end="url(#{marker_end})"')
    if opacity is not None:
        attrs.append(f'stroke-opacity="{fmt(opacity)}"')
    return f"  <line {' '.join(attrs)} />"


def path_el(
    d: str,
    *,
    fill: str = "none",
    stroke: str = "none",
    width: float = 1.5,
    dash: str | None = None,
    marker_end: str | None = None,
    fill_opacity: float | None = None,
    stroke_opacity: float | None = None,
) -> str:
    """Return a styled SVG path element."""
    attrs = [f'd="{d}"', f'fill="{fill}"']
    if stroke != "none":
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{fmt(width)}"')
        attrs.append('stroke-linecap="round"')
        attrs.append('stroke-linejoin="round"')
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if marker_end:
        attrs.append(f'marker-end="url(#{marker_end})"')
    if fill_opacity is not None:
        attrs.append(f'fill-opacity="{fmt(fill_opacity)}"')
    if stroke_opacity is not None:
        attrs.append(f'stroke-opacity="{fmt(stroke_opacity)}"')
    return f"  <path {' '.join(attrs)} />"


def circle_el(
    cx: float,
    cy: float,
    r: float,
    *,
    fill: str,
    stroke: str = "none",
    width: float = 1.2,
    fill_opacity: float | None = None,
) -> str:
    """Return a styled SVG circle element."""
    attrs = [
        f'cx="{fmt(cx)}"',
        f'cy="{fmt(cy)}"',
        f'r="{fmt(r)}"',
        f'fill="{fill}"',
    ]
    if stroke != "none":
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{fmt(width)}"')
    if fill_opacity is not None:
        attrs.append(f'fill-opacity="{fmt(fill_opacity)}"')
    return f"  <circle {' '.join(attrs)} />"


def badge(  # noqa: PLR0913
    x: float,
    y: float,
    label: str,
    *,
    fill: str,
    text_fill: str,
    stroke: str = "none",
    width: float | None = None,
    height: float = 20.0,
    size: float = 10.0,
    mono: bool = True,
) -> str:
    """Return a compact pill badge centred vertically at ``y``."""
    est_w = width if width is not None else max(34.0, len(label) * (size * 0.64) + 14.0)
    parts = [
        rect(x, y, est_w, height, fill=fill, stroke=stroke, stroke_width=1.0, rx=height / 2.0),
        text_el(
            x + est_w / 2.0,
            y + height * 0.68,
            label,
            fill=text_fill,
            size=size,
            weight=600,
            anchor="middle",
            mono=mono,
        ),
    ]
    return "\n".join(parts)


def polyline_d(points: list[tuple[float, float]], *, close: bool = False) -> str:
    """Build an SVG path ``d`` string from ``(x, y)`` tuples."""
    cmds = [f"M{fmt(points[0][0])},{fmt(points[0][1])}"]
    cmds.extend(f"L{fmt(px)},{fmt(py)}" for px, py in points[1:])
    if close:
        cmds.append("Z")
    return " ".join(cmds)


def canvas_frame(width: int, height: int, pal: FigurePalette) -> str:
    """Return a subtle rounded background card for the full figure canvas."""
    return rect(
        1,
        1,
        width - 2,
        height - 2,
        fill=pal.panel,
        stroke=pal.line,
        stroke_width=1.0,
        rx=10.0,
    )
