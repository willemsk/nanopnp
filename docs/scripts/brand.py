"""Generate the nanopnp SVG logo marks and README banners into ``docs/assets/``.

Every asset shares one parametric axisymmetric nanopore model: a ClyA-inspired
cross-section embedded in a lipid bilayer, triangulated with a deterministic
Delaunay finite-element mesh inside the protein walls and threaded by smooth
electro-osmotic streamlines and counter-ions along the lumen.

Colour tokens come directly from ``docs/design/tokens.css`` so the README,
documentation site, and browser workbench share one visual language.

Run::

    uv run docs/scripts/brand.py          # regenerate all SVGs into docs/assets/
    uv run docs/scripts/brand.py --check  # exit 1 if committed SVGs differ
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "docs" / "assets"

FONT_SANS = (
    "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', "
    "Roboto, 'Helvetica Neue', Arial, sans-serif"
)
FONT_MONO = (
    "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, "
    "Consolas, 'Liberation Mono', monospace"
)

Triangle = tuple[tuple[float, float], tuple[float, float], tuple[float, float]]
Edge = tuple[tuple[float, float], tuple[float, float]]


@dataclass(frozen=True)
class Palette:
    """Theme colour tokens mirrored from ``docs/design/tokens.css``."""

    name: Literal["light", "dark", "header"]
    ink: str
    muted: str
    accent: str
    accent_soft: str
    teal: str
    ion_pos: str
    ion_neg: str
    membrane_fill: str
    membrane_stroke: str
    wall_fill_top: str
    wall_fill_bottom: str
    wall_mesh: str
    wall_mesh_opacity: float
    wall_fill_opacity: float
    field_ring: str
    field_ring_opacity: float
    dipole_pos_opacity: float
    dipole_neg_opacity: float


LIGHT = Palette(
    name="light",
    ink="#16181d",
    muted="#4f5563",
    accent="#5b3fd6",
    accent_soft="#4a31b8",
    teal="#0f6b75",
    ion_pos="#1f5fae",
    ion_neg="#b4231a",
    membrane_fill="#6b7280",
    membrane_stroke="#687080",
    wall_fill_top="#5b3fd6",
    wall_fill_bottom="#3d2ca8",
    wall_mesh="#5b3fd6",
    wall_mesh_opacity=0.42,
    wall_fill_opacity=0.13,
    field_ring="#5b3fd6",
    field_ring_opacity=0.15,
    dipole_pos_opacity=0.13,
    dipole_neg_opacity=0.10,
)

DARK = Palette(
    name="dark",
    ink="#e8eaef",
    muted="#a9afbd",
    accent="#b4a2ff",
    accent_soft="#9780ff",
    teal="#5fd0d9",
    ion_pos="#8cb8ff",
    ion_neg="#ff8b80",
    membrane_fill="#94a3b8",
    membrane_stroke="#7c879b",
    wall_fill_top="#b4a2ff",
    wall_fill_bottom="#7d68e8",
    wall_mesh="#c6b8ff",
    wall_mesh_opacity=0.40,
    wall_fill_opacity=0.16,
    field_ring="#b4a2ff",
    field_ring_opacity=0.16,
    dipole_pos_opacity=0.17,
    dipole_neg_opacity=0.13,
)

# High-contrast white/cyan variant for coloured navigation bars (e.g. MkDocs Material).
HEADER = Palette(
    name="header",
    ink="#ffffff",
    muted="#e2e8f0",
    accent="#ffffff",
    accent_soft="#e0e7ff",
    teal="#7ee8f2",
    ion_pos="#a5d8ff",
    ion_neg="#ffada6",
    membrane_fill="#ffffff",
    membrane_stroke="#ffffff",
    wall_fill_top="#ffffff",
    wall_fill_bottom="#e0e7ff",
    wall_mesh="#ffffff",
    wall_mesh_opacity=0.46,
    wall_fill_opacity=0.18,
    field_ring="#ffffff",
    field_ring_opacity=0.18,
    dipole_pos_opacity=0.14,
    dipole_neg_opacity=0.10,
)


def _fmt(value: float) -> str:
    """Format a coordinate concisely with stable rounding."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


def _linear_gradient(
    grad_id: str,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stops: list[tuple[str, str, float | None]],
) -> str:
    """Render an SVG ``<linearGradient>`` element in user-space coordinates."""
    header = (
        f'    <linearGradient id="{grad_id}" '
        f'x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
        'gradientUnits="userSpaceOnUse">'
    )
    lines = [header]
    for offset, colour, opacity in stops:
        if opacity is None:
            lines.append(f'      <stop offset="{offset}" stop-color="{colour}" />')
        else:
            lines.append(
                f'      <stop offset="{offset}" stop-color="{colour}" '
                f'stop-opacity="{opacity:.3f}" />'
            )
    lines.append("    </linearGradient>")
    return "\n".join(lines)


def _svg_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    stroke: str,
    stroke_width: float,
    extra: str = "",
) -> str:
    """Render an SVG ``<line>`` element."""
    tail = f" {extra}" if extra else ""
    return (
        f'      <line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
        f'stroke="{stroke}" stroke-width="{_fmt(stroke_width)}"{tail} />'
    )


def _path_from_points(points: list[tuple[float, float]], *, close: bool = False) -> str:
    """Build an SVG path ``d`` string from a sequence of ``(x, y)`` points."""
    parts = [f"M{_fmt(points[0][0])},{_fmt(points[0][1])}"]
    parts.extend(f"L{_fmt(x)},{_fmt(y)}" for x, y in points[1:])
    if close:
        parts.append("Z")
    return "".join(parts)


def _smooth_open_path(points: list[tuple[float, float]]) -> str:
    """Build a smooth cubic Catmull-Rom-to-Bezier SVG path through ``points``."""
    if len(points) < 2:
        return ""
    if len(points) == 2:
        return _path_from_points(points)
    pts = [points[0], *points, points[-1]]
    parts = [f"M{_fmt(points[0][0])},{_fmt(points[0][1])}"]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        parts.append(
            f"C{_fmt(c1x)},{_fmt(c1y)} {_fmt(c2x)},{_fmt(c2y)} {_fmt(p2[0])},{_fmt(p2[1])}"
        )
    return "".join(parts)


def _lumen_and_outer_splines() -> tuple[CubicSpline, CubicSpline]:
    """Return smooth ``(r_in(y), r_out(y))`` profiles in normalised 128x128 mark space.

    The profile evokes a ClyA-AS biological nanopore: an open upper *cis*
    vestibule (``y = 18..58``) stepping gracefully into a narrower *trans*
    transmembrane stem (``y = 66..108``) anchored in a horizontal lipid bilayer
    spanning ``y = 76..98``.
    """
    y_knots = np.array([18.0, 26.0, 38.0, 52.0, 64.0, 76.0, 88.0, 98.0, 108.0])
    r_in_knots = np.array([23.0, 19.8, 18.2, 16.4, 12.6, 9.8, 9.2, 9.8, 12.4])
    r_out_knots = np.array([34.5, 38.2, 38.0, 34.0, 28.4, 24.4, 23.6, 23.8, 22.0])
    return CubicSpline(y_knots, r_in_knots), CubicSpline(y_knots, r_out_knots)


def _cap_arc(
    r_in: float,
    r_out: float,
    y_base: float,
    ry: float,
    *,
    direction: float,
    n_pts: int,
) -> list[tuple[float, float]]:
    """Return points along a smooth semi-elliptical cap joining ``r_in`` and ``r_out``."""
    cx = 0.5 * (r_in + r_out)
    rx = 0.5 * (r_out - r_in)
    angles = np.linspace(0.0, math.pi, n_pts + 2)[1:-1]
    if direction < 0:
        return [(cx + rx * math.cos(t), y_base - ry * math.sin(t)) for t in angles]
    return [(cx - rx * math.cos(t), y_base + ry * math.sin(t)) for t in angles]


def _build_right_wall_boundary(n_side: int = 24) -> list[tuple[float, float]]:
    """Return a smooth closed polygon for the right pore wall in ``(r, y)`` coordinates."""
    r_in_fn, r_out_fn = _lumen_and_outer_splines()
    y_top, y_bot = 18.0, 108.0
    ys = np.linspace(y_top, y_bot, n_side)

    inner = [(float(r_in_fn(y)), float(y)) for y in ys]
    outer = [(float(r_out_fn(y)), float(y)) for y in reversed(ys)]
    top_cap = _cap_arc(
        float(r_in_fn(y_top)),
        float(r_out_fn(y_top)),
        y_top,
        5.2,
        direction=-1.0,
        n_pts=9,
    )
    bot_cap = _cap_arc(
        float(r_in_fn(y_bot)),
        float(r_out_fn(y_bot)),
        y_bot,
        4.4,
        direction=1.0,
        n_pts=7,
    )
    return [*inner, *bot_cap, *outer, *top_cap]


def _point_in_polygon(px: float, py: float, polygon: list[tuple[float, float]]) -> bool:
    """Return True when ``(px, py)`` lies inside ``polygon`` (even-odd ray cast)."""
    inside = False
    n = len(polygon)
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if (yi > py) != (yj > py):
            x_intersect = (xj - xi) * (py - yi) / (yj - yi) + xi
            if px < x_intersect:
                inside = not inside
        j = i
    return inside


def _triangle_area(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
) -> float:
    """Return the positive area of triangle ``(a, b, c)``."""
    return 0.5 * abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))


def _triangulate_wall(
    boundary: list[tuple[float, float]],
    *,
    density: Literal["compact", "hero"],
) -> tuple[list[Edge], list[tuple[Triangle, float]]]:
    """Compute deduplicated FEM edges and lightly shaded facets inside the right pore wall."""
    r_in_fn, r_out_fn = _lumen_and_outer_splines()

    if density == "compact":
        y_rows = np.linspace(18.0, 108.0, 7)
        mid_rows = np.linspace(25.0, 101.0, 6)
    else:
        y_rows = np.linspace(18.0, 108.0, 10)
        mid_rows = np.linspace(23.0, 103.0, 9)

    nodes: list[tuple[float, float]] = []
    nodes.extend(
        _cap_arc(
            float(r_in_fn(18.0)),
            float(r_out_fn(18.0)),
            18.0,
            5.2,
            direction=-1.0,
            n_pts=3,
        )
    )
    nodes.extend(
        _cap_arc(
            float(r_in_fn(108.0)),
            float(r_out_fn(108.0)),
            108.0,
            4.4,
            direction=1.0,
            n_pts=3,
        )
    )

    for y in y_rows:
        nodes.append((float(r_in_fn(y)), float(y)))
        nodes.append((float(r_out_fn(y)), float(y)))

    for y in mid_rows:
        r_in = float(r_in_fn(y))
        r_out = float(r_out_fn(y))
        width = r_out - r_in
        if density == "hero" and width > 17.5:
            nodes.append((r_in + 0.35 * width, float(y)))
            nodes.append((r_in + 0.67 * width, float(y)))
        else:
            nodes.append((0.5 * (r_in + r_out), float(y)))

    pts = np.array(nodes, dtype=float)
    tri = Delaunay(pts)

    edge_indices: set[tuple[int, int]] = set()
    facets: list[tuple[Triangle, float]] = []
    for simplex in tri.simplices:
        i0, i1, i2 = (int(simplex[0]), int(simplex[1]), int(simplex[2]))
        a = (float(pts[i0][0]), float(pts[i0][1]))
        b = (float(pts[i1][0]), float(pts[i1][1]))
        c = (float(pts[i2][0]), float(pts[i2][1]))
        if _triangle_area(a, b, c) < 4.0:
            continue
        cx_t = (a[0] + b[0] + c[0]) / 3.0
        cy_t = (a[1] + b[1] + c[1]) / 3.0
        # Check centroid and three inset edge midpoints so no chord bridges a concave notch.
        samples = [
            (cx_t, cy_t),
            (0.45 * (a[0] + b[0]) + 0.1 * c[0], 0.45 * (a[1] + b[1]) + 0.1 * c[1]),
            (0.45 * (b[0] + c[0]) + 0.1 * a[0], 0.45 * (b[1] + c[1]) + 0.1 * a[1]),
            (0.45 * (c[0] + a[0]) + 0.1 * b[0], 0.45 * (c[1] + a[1]) + 0.1 * b[1]),
        ]
        if not all(_point_in_polygon(sx, sy, boundary) for sx, sy in samples):
            continue
        for u, v in ((i0, i1), (i1, i2), (i2, i0)):
            edge_indices.add((min(u, v), max(u, v)))
        wave = 0.5 + 0.5 * math.sin(0.11 * cy_t + 0.25 * cx_t)
        facets.append(((a, b, c), wave))

    edges: list[Edge] = [
        ((float(pts[u][0]), float(pts[u][1])), (float(pts[v][0]), float(pts[v][1])))
        for u, v in sorted(edge_indices)
    ]
    return edges, facets


def _streamline_points(
    frac: float,
    *,
    y_min: float = 4.0,
    y_max: float = 124.0,
) -> list[tuple[float, float]]:
    """Compute a smooth streamline in ``(r, y)`` space at normalised lumen fraction ``frac``."""
    r_in_fn, _ = _lumen_and_outer_splines()
    ys = np.linspace(y_min, y_max, 25)
    pts: list[tuple[float, float]] = []
    for y in ys:
        yf = float(y)
        if yf < 18.0:
            dist = 18.0 - yf
            r_base = float(r_in_fn(18.0)) + 0.55 * (dist**1.30)
        elif yf > 108.0:
            dist = yf - 108.0
            r_base = float(r_in_fn(108.0)) + 0.62 * (dist**1.30)
        else:
            r_base = float(r_in_fn(yf))
        pts.append((frac * r_base, yf))
    return pts


def _build_mark_defs(
    palette: Palette,
    prefix: str,
    cx: float,
    mem_r_inner: float,
    mem_r_outer: float,
    left_boundary: list[tuple[float, float]],
    right_screen: list[tuple[float, float]],
) -> str:
    """Build the ``<defs>`` fragment (gradients and clip paths) for one pore mark."""
    grads = [
        _linear_gradient(
            f"{prefix}-wall-grad",
            0,
            12,
            0,
            114,
            [
                ("0%", palette.wall_fill_top, palette.wall_fill_opacity * 1.15),
                ("55%", palette.wall_fill_top, palette.wall_fill_opacity),
                ("100%", palette.wall_fill_bottom, palette.wall_fill_opacity * 1.35),
            ],
        ),
        _linear_gradient(
            f"{prefix}-wall-stroke",
            0,
            12,
            0,
            114,
            [("0%", palette.accent, None), ("100%", palette.accent_soft, None)],
        ),
        _linear_gradient(
            f"{prefix}-flow-grad",
            0,
            6,
            0,
            122,
            [
                ("0%", palette.teal, 0.08),
                ("18%", palette.teal, 0.92),
                ("56%", palette.accent, 0.95),
                ("84%", palette.accent, 0.88),
                ("100%", palette.accent, 0.08),
            ],
        ),
        _linear_gradient(
            f"{prefix}-lumen-dipole",
            0,
            12,
            0,
            116,
            [
                ("0%", palette.ion_pos, 0.0),
                ("22%", palette.ion_pos, palette.dipole_pos_opacity),
                ("56%", palette.accent, 0.04),
                ("82%", palette.ion_neg, palette.dipole_neg_opacity),
                ("100%", palette.ion_neg, 0.0),
            ],
        ),
        _linear_gradient(
            f"{prefix}-mem-left",
            cx - mem_r_outer,
            0,
            cx - mem_r_inner,
            0,
            [
                ("0%", palette.membrane_fill, 0.0),
                ("35%", palette.membrane_fill, 0.16),
                ("100%", palette.membrane_fill, 0.22),
            ],
        ),
        _linear_gradient(
            f"{prefix}-mem-right",
            cx + mem_r_inner,
            0,
            cx + mem_r_outer,
            0,
            [
                ("0%", palette.membrane_fill, 0.22),
                ("65%", palette.membrane_fill, 0.16),
                ("100%", palette.membrane_fill, 0.0),
            ],
        ),
        _linear_gradient(
            f"{prefix}-mem-stroke-left",
            cx - mem_r_outer,
            0,
            cx - mem_r_inner,
            0,
            [
                ("0%", palette.membrane_stroke, 0.0),
                ("30%", palette.membrane_stroke, 0.65),
                ("100%", palette.membrane_stroke, 0.88),
            ],
        ),
        _linear_gradient(
            f"{prefix}-mem-stroke-right",
            cx + mem_r_inner,
            0,
            cx + mem_r_outer,
            0,
            [
                ("0%", palette.membrane_stroke, 0.88),
                ("70%", palette.membrane_stroke, 0.65),
                ("100%", palette.membrane_stroke, 0.0),
            ],
        ),
    ]
    clips = [
        f'    <clipPath id="{prefix}-wall-left-clip">',
        f'      <path d="{_path_from_points(left_boundary, close=True)}" />',
        "    </clipPath>",
        f'    <clipPath id="{prefix}-wall-right-clip">',
        f'      <path d="{_path_from_points(right_screen, close=True)}" />',
        "    </clipPath>",
    ]
    return "\n" + "\n".join([*grads, *clips])


def _render_bilayer(
    prefix: str,
    cx: float,
    mem_r_inner: float,
    mem_r_outer: float,
    mem_y1: float,
    mem_y2: float,
    stroke_w: float,
) -> str:
    """Render the lipid bilayer rectangles, headgroup lines, and midplane guide."""
    mem_ymid = 0.5 * (mem_y1 + mem_y2)
    mem_w = mem_r_outer - mem_r_inner
    mem_h = mem_y2 - mem_y1
    s_left = f"url(#{prefix}-mem-stroke-left)"
    s_right = f"url(#{prefix}-mem-stroke-right)"
    dash = 'stroke-dasharray="2.5 3" stroke-opacity="0.55"'
    cap = 'stroke-linecap="round"'
    parts = [
        "    <g>",
        (
            f'      <rect x="{_fmt(cx - mem_r_outer)}" y="{_fmt(mem_y1)}" '
            f'width="{_fmt(mem_w)}" height="{_fmt(mem_h)}" '
            f'fill="url(#{prefix}-mem-left)" />'
        ),
        (
            f'      <rect x="{_fmt(cx + mem_r_inner)}" y="{_fmt(mem_y1)}" '
            f'width="{_fmt(mem_w)}" height="{_fmt(mem_h)}" '
            f'fill="url(#{prefix}-mem-right)" />'
        ),
        _svg_line(
            cx - mem_r_outer,
            mem_y1,
            cx - mem_r_inner,
            mem_y1,
            stroke=s_left,
            stroke_width=stroke_w,
            extra=cap,
        ),
        _svg_line(
            cx - mem_r_outer,
            mem_y2,
            cx - mem_r_inner,
            mem_y2,
            stroke=s_left,
            stroke_width=stroke_w,
            extra=cap,
        ),
        _svg_line(
            cx + mem_r_inner,
            mem_y1,
            cx + mem_r_outer,
            mem_y1,
            stroke=s_right,
            stroke_width=stroke_w,
            extra=cap,
        ),
        _svg_line(
            cx + mem_r_inner,
            mem_y2,
            cx + mem_r_outer,
            mem_y2,
            stroke=s_right,
            stroke_width=stroke_w,
            extra=cap,
        ),
        _svg_line(
            cx - mem_r_outer + 6,
            mem_ymid,
            cx - mem_r_inner,
            mem_ymid,
            stroke=s_left,
            stroke_width=0.9,
            extra=dash,
        ),
        _svg_line(
            cx + mem_r_inner,
            mem_ymid,
            cx + mem_r_outer - 6,
            mem_ymid,
            stroke=s_right,
            stroke_width=0.9,
            extra=dash,
        ),
        "    </g>",
    ]
    return "\n".join(parts)


def _render_pore_mark_group(
    palette: Palette,
    *,
    prefix: str,
    density: Literal["compact", "hero"],
    include_field_rings: bool,
    transform: str = "",
) -> tuple[str, str]:
    """Return ``(defs_svg, group_svg)`` for the axisymmetric nanopore mark in 128x128 space."""
    cx = 64.0
    right_boundary = _build_right_wall_boundary(n_side=24 if density == "hero" else 20)
    left_boundary = [(cx - r, y) for r, y in right_boundary]
    right_screen = [(cx + r, y) for r, y in right_boundary]

    edges, facets = _triangulate_wall(right_boundary, density=density)

    mem_y1, mem_y2 = 76.0, 98.0
    mem_r_inner = 23.4
    mem_r_outer = 62.0 if density == "compact" else 67.0
    defs = _build_mark_defs(
        palette, prefix, cx, mem_r_inner, mem_r_outer, left_boundary, right_screen
    )

    elements: list[str] = []

    # 1. Optional subtle equipotential field arcs in the cis/trans reservoirs (hero banner).
    if include_field_rings:
        ring_lines = [
            (
                f'      <ellipse cx="{_fmt(cx)}" cy="{_fmt(cy_ring)}" '
                f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'stroke-opacity="{palette.field_ring_opacity * opacity_scale:.3f}" />'
            )
            for rx, ry, cy_ring, opacity_scale in [
                (28.0, 12.0, 16.0, 0.90),
                (44.0, 18.0, 15.0, 0.52),
                (22.0, 10.0, 112.0, 0.85),
                (36.0, 15.0, 113.0, 0.45),
            ]
        ]
        elements.append(
            f'    <g fill="none" stroke="{palette.field_ring}" stroke-width="0.9" '
            'stroke-dasharray="2.5 3.5">\n' + "\n".join(ring_lines) + "\n    </g>"
        )

    # 2. Subtle RdBu electrostatic dipole glow inside the central lumen.
    r_in_fn, _ = _lumen_and_outer_splines()
    ys_lumen = np.linspace(14.0, 114.0, 24)
    lumen_right: list[tuple[float, float]] = []
    lumen_left: list[tuple[float, float]] = []
    for y in ys_lumen:
        yf = float(y)
        r = float(r_in_fn(np.clip(yf, 18.0, 108.0)))
        if yf < 18.0:
            r += 0.45 * (18.0 - yf)
        elif yf > 108.0:
            r += 0.50 * (yf - 108.0)
        lumen_right.append((cx + r, yf))
        lumen_left.append((cx - r, yf))
    lumen_poly = [*lumen_right, *reversed(lumen_left)]
    elements.append(
        f'    <path d="{_path_from_points(lumen_poly, close=True)}" '
        f'fill="url(#{prefix}-lumen-dipole)" />'
    )

    # 3. Lipid bilayer membrane flanking the transmembrane barrel.
    mem_stroke_w = 1.9 if density == "compact" else 1.7
    elements.append(
        _render_bilayer(prefix, cx, mem_r_inner, mem_r_outer, mem_y1, mem_y2, mem_stroke_w)
    )

    # 4. Left & right protein walls with deduplicated Delaunay FEM triangulation.
    mesh_stroke_w = 1.05 if density == "compact" else 0.88
    wall_stroke_w = 2.45 if density == "compact" else 2.15

    for side, boundary_pts, clip_id, sign in [
        ("left", left_boundary, f"{prefix}-wall-left-clip", -1.0),
        ("right", right_screen, f"{prefix}-wall-right-clip", 1.0),
    ]:
        mesh_d = "".join(
            f"M{_fmt(cx + sign * x1)},{_fmt(y1)}L{_fmt(cx + sign * x2)},{_fmt(y2)}"
            for (x1, y1), (x2, y2) in edges
        )
        facet_svg: list[str] = []
        for ((ax, ay), (bx, by), (cx_t, cy_t)), shade in facets:
            if shade < 0.56:
                continue
            pts_str = (
                f"{_fmt(cx + sign * ax)},{_fmt(ay)} "
                f"{_fmt(cx + sign * bx)},{_fmt(by)} "
                f"{_fmt(cx + sign * cx_t)},{_fmt(cy_t)}"
            )
            facet_opacity = 0.04 + 0.065 * (shade - 0.56) / 0.44
            facet_svg.append(
                f'          <polygon points="{pts_str}" fill-opacity="{facet_opacity:.3f}" />'
            )
        wall_d = _path_from_points(boundary_pts, close=True)
        mesh_line = (
            f'        <path d="{mesh_d}" fill="none" stroke="{palette.wall_mesh}" '
            f'stroke-width="{_fmt(mesh_stroke_w)}" stroke-linecap="round" '
            f'stroke-opacity="{palette.wall_mesh_opacity:.2f}" />'
        )
        outline = (
            f'      <path d="{wall_d}" fill="none" stroke="url(#{prefix}-wall-stroke)" '
            f'stroke-width="{_fmt(wall_stroke_w)}" stroke-linejoin="round" '
            'stroke-linecap="round" />'
        )
        elements.append(
            "\n".join(
                [
                    f'    <g data-wall="{side}">',
                    f'      <path d="{wall_d}" fill="url(#{prefix}-wall-grad)" />',
                    f'      <g clip-path="url(#{clip_id})">',
                    f'        <g fill="{palette.accent}">',
                    *facet_svg,
                    "        </g>",
                    mesh_line,
                    "      </g>",
                    outline,
                    "    </g>",
                ]
            )
        )

    # 5. Electro-osmotic streamlines through the central lumen.
    stream_specs = (
        [(-0.56, 1.45, 0.68), (0.0, 2.05, 0.96), (0.56, 1.45, 0.68)]
        if density == "compact"
        else [
            (-0.68, 1.05, 0.44),
            (-0.35, 1.45, 0.78),
            (0.0, 1.90, 0.96),
            (0.35, 1.45, 0.78),
            (0.68, 1.05, 0.44),
        ]
    )
    stream_svg: list[str] = []
    for frac, sw, op in stream_specs:
        d = _smooth_open_path([(cx + r, y) for r, y in _streamline_points(frac)])
        stream_svg.append(
            f'      <path d="{d}" stroke-width="{_fmt(sw)}" stroke-opacity="{op:.2f}" />'
        )
    chev_y = 87.0
    chev_w = 3.2 if density == "compact" else 2.9
    chev_h = 3.5 if density == "compact" else 3.2
    chev_path = (
        f'      <path d="M{_fmt(cx - chev_w)},{_fmt(chev_y - chev_h)} '
        f'L{_fmt(cx)},{_fmt(chev_y + 0.6)} L{_fmt(cx + chev_w)},{_fmt(chev_y - chev_h)}" '
        f'stroke="{palette.accent}" stroke-width="1.65" '
        'stroke-linejoin="round" stroke-opacity="0.94" />'
    )
    elements.append(
        "\n".join(
            [
                f'    <g fill="none" stroke="url(#{prefix}-flow-grad)" stroke-linecap="round">',
                *stream_svg,
                chev_path,
                "    </g>",
            ]
        )
    )

    # 6. Counter-ions (Na+ blue, Cl- coral) positioned cleanly along inner streamlines.
    ion_specs = [
        (-0.35 if density == "hero" else -0.52, 33.0, True, 3.2 if density == "compact" else 2.9),
        (0.35 if density == "hero" else 0.52, 50.0, False, 2.9 if density == "compact" else 2.6),
        (0.0, 68.0, True, 3.3 if density == "compact" else 2.9),
        (-0.35 if density == "hero" else -0.48, 102.0, False, 2.9 if density == "compact" else 2.6),
    ]
    ion_svg: list[str] = []
    for frac, iy, is_pos, rad in ion_specs:
        r_local = float(r_in_fn(np.clip(iy, 18.0, 108.0)))
        ix = cx + frac * r_local
        colour = palette.ion_pos if is_pos else palette.ion_neg
        ion_svg.append(
            f'      <circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(rad + 2.2)}" '
            f'fill="{colour}" fill-opacity="0.18" />'
        )
        ion_svg.append(
            f'      <circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(rad)}" fill="{colour}" />'
        )
    elements.append("    <g>\n" + "\n".join(ion_svg) + "\n    </g>")

    transform_attr = f' transform="{transform}"' if transform else ""
    group = f"  <g{transform_attr}>\n" + "\n".join(elements) + "\n  </g>"
    return defs, group


def render_logo(palette: Palette) -> str:
    """Render a standalone 128x128 square SVG logo mark with a transparent background."""
    defs, group = _render_pore_mark_group(
        palette,
        prefix=f"np-logo-{palette.name}",
        density="compact",
        include_field_rings=False,
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" '
        'width="128" height="128" role="img" aria-label="nanopnp logo">\n'
        "  <title>nanopnp</title>\n"
        f"  <defs>{defs}\n  </defs>\n"
        f"{group}\n"
        "</svg>\n"
    )


def render_adaptive_logo() -> str:
    """Render a 128x128 logo mark that switches light/dark via ``prefers-color-scheme``.

    Ideal for browser SVG favicons where the tab chrome follows the OS theme.
    """
    light_defs, light_group = _render_pore_mark_group(
        LIGHT,
        prefix="np-fav-light",
        density="compact",
        include_field_rings=False,
    )
    dark_defs, dark_group = _render_pore_mark_group(
        DARK,
        prefix="np-fav-dark",
        density="compact",
        include_field_rings=False,
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" '
        'width="128" height="128" role="img" aria-label="nanopnp logo">\n'
        "  <title>nanopnp</title>\n"
        "  <style>\n"
        "    .np-dark { display: none; }\n"
        "    @media (prefers-color-scheme: dark) {\n"
        "      .np-light { display: none; }\n"
        "      .np-dark { display: inline; }\n"
        "    }\n"
        "  </style>\n"
        f"  <defs>{light_defs}{dark_defs}\n  </defs>\n"
        f'  <g class="np-light">\n{light_group}\n  </g>\n'
        f'  <g class="np-dark">\n{dark_group}\n  </g>\n'
        "</svg>\n"
    )


def render_banner(palette: Palette) -> str:
    """Render an 860x224 horizontal README banner with a transparent background."""
    prefix = f"np-banner-{palette.name}"
    defs, mark_group = _render_pore_mark_group(
        palette,
        prefix=prefix,
        density="hero",
        include_field_rings=True,
        transform="translate(18 16) scale(1.5)",
    )
    text_x = 244
    rule_def = "\n" + _linear_gradient(
        f"{prefix}-rule",
        text_x + 2,
        0,
        text_x + 310,
        0,
        [
            ("0%", palette.accent, 0.92),
            ("52%", palette.teal, 0.72),
            ("100%", palette.teal, 0.0),
        ],
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 224" '
        'width="860" height="224" role="img" '
        'aria-label="nanopnp — Continuum simulation of biological nanopores in Python">\n'
        "  <title>nanopnp — Continuum simulation of biological nanopores in Python</title>\n"
        f"  <defs>{defs}{rule_def}\n  </defs>\n"
        f"{mark_group}\n"
        "  <g>\n"
        f'    <text x="{text_x}" y="96" font-family="{FONT_SANS}" font-size="76" '
        f'font-weight="700" letter-spacing="-2.2">'
        f'<tspan fill="{palette.ink}">nano</tspan>'
        f'<tspan fill="{palette.accent}">pnp</tspan>'
        "</text>\n"
        f'    <rect x="{text_x + 2}" y="124" width="308" height="2.6" rx="1.3" '
        f'fill="url(#{prefix}-rule)" />\n'
        f'    <text x="{text_x + 2}" y="157" font-family="{FONT_SANS}" font-size="21.5" '
        f'font-weight="400" letter-spacing="-0.15" fill="{palette.muted}">'
        "Continuum simulation of biological nanopores in Python"
        "</text>\n"
        f'    <text x="{text_x + 2}" y="185" font-family="{FONT_MONO}" font-size="13.5" '
        f'font-weight="500" letter-spacing="0.45" fill="{palette.muted}" fill-opacity="0.78">'
        "ePNP-NS  ·  2D-axisymmetric FEM  ·  electro-osmotic flow"
        "</text>\n"
        "  </g>\n"
        "</svg>\n"
    )


def build_assets() -> dict[Path, str]:
    """Return every generated SVG path mapped to its rendered XML text."""
    return {
        ASSETS_DIR / "logo.svg": render_adaptive_logo(),
        ASSETS_DIR / "logo-light.svg": render_logo(LIGHT),
        ASSETS_DIR / "logo-dark.svg": render_logo(DARK),
        ASSETS_DIR / "logo-header.svg": render_logo(HEADER),
        ASSETS_DIR / "banner-light.svg": render_banner(LIGHT),
        ASSETS_DIR / "banner-dark.svg": render_banner(DARK),
    }


def main(argv: list[str] | None = None) -> int:
    """Write or verify the generated brand SVGs in ``docs/assets/``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail with exit status 1 if any generated SVG differs from disk",
    )
    args = parser.parse_args(argv)

    assets = build_assets()
    if args.check:
        stale = [
            path.relative_to(ROOT)
            for path, content in assets.items()
            if not path.is_file() or path.read_text(encoding="utf-8") != content
        ]
        if stale:
            for rel in stale:
                print(f"brand: out of date: {rel}", file=sys.stderr)
            return 1
        print(f"brand: {len(assets)} SVG assets up to date.")
        return 0

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in assets.items():
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
