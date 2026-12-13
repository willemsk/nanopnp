"""Generate the nanopnp SVG logo marks and README banners into ``docs/assets/``.

Every asset shares one parametric multiscale axisymmetric nanopore model: a
ClyA-inspired cross-section embedded in a lipid bilayer, with a discrete
molecular/particle network inside the left protein wall, a deterministic
Delaunay continuum finite-element mesh inside the right wall, and smooth
central streamlines carrying counter-migrating ions.

Animated variants move cations (``cis -> trans``) and anions (``trans -> cis``)
along the streamlines using pure SVG ``<animateMotion>`` with numerically
integrated ``keyPoints``/``keyTimes`` so ion velocity scales with the local
axial electric field strength (``E(z) ~ 1 / r_in(z)^2``) in a seamless loop.

Colour tokens mirror ``docs/design/tokens.css`` so the README, documentation
site, and browser workbench share one visual language.

Run::

    uv run docs/scripts/brand.py          # regenerate all SVGs into docs/assets/
    uv run docs/scripts/brand.py --check  # exit 1 if committed SVGs differ
"""

from __future__ import annotations

import argparse
import functools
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

TAGLINE = "Multiscale nanopore simulation and design in Python"
LOOP_SECONDS = 4.8

Triangle = tuple[tuple[float, float], tuple[float, float], tuple[float, float]]
Edge = tuple[tuple[float, float], tuple[float, float]]
Node = tuple[float, float, float]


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
    wall_mesh_opacity=0.44,
    wall_fill_opacity=0.12,
    field_ring="#5b3fd6",
    field_ring_opacity=0.14,
    dipole_pos_opacity=0.12,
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
    wall_mesh_opacity=0.42,
    wall_fill_opacity=0.16,
    field_ring="#b4a2ff",
    field_ring_opacity=0.15,
    dipole_pos_opacity=0.16,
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
    wall_mesh_opacity=0.48,
    wall_fill_opacity=0.18,
    field_ring="#ffffff",
    field_ring_opacity=0.18,
    dipole_pos_opacity=0.14,
    dipole_neg_opacity=0.10,
)

# Adaptive CSS-variable palette for logo.svg (browser favicons with prefers-color-scheme).
ADAPTIVE = Palette(
    name="light",
    ink=f"var(--np-ink, {LIGHT.ink})",
    muted=f"var(--np-muted, {LIGHT.muted})",
    accent=f"var(--np-accent, {LIGHT.accent})",
    accent_soft=f"var(--np-accent-soft, {LIGHT.accent_soft})",
    teal=f"var(--np-teal, {LIGHT.teal})",
    ion_pos=f"var(--np-ion-pos, {LIGHT.ion_pos})",
    ion_neg=f"var(--np-ion-neg, {LIGHT.ion_neg})",
    membrane_fill=f"var(--np-mem-fill, {LIGHT.membrane_fill})",
    membrane_stroke=f"var(--np-mem-stroke, {LIGHT.membrane_stroke})",
    wall_fill_top=f"var(--np-wall-top, {LIGHT.wall_fill_top})",
    wall_fill_bottom=f"var(--np-wall-bot, {LIGHT.wall_fill_bottom})",
    wall_mesh=f"var(--np-wall-mesh, {LIGHT.wall_mesh})",
    wall_mesh_opacity=0.44,
    wall_fill_opacity=0.14,
    field_ring=f"var(--np-accent, {LIGHT.accent})",
    field_ring_opacity=0.14,
    dipole_pos_opacity=0.14,
    dipole_neg_opacity=0.11,
)


def _fmt(value: float) -> str:
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


def _fmt4(value: float) -> str:
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


def _linear_gradient(
    grad_id: str,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stops: list[tuple[str, str, float | None]],
) -> str:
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
    tail = f" {extra}" if extra else ""
    return (
        f'      <line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
        f'stroke="{stroke}" stroke-width="{_fmt(stroke_width)}"{tail} />'
    )


def _path_from_points(points: list[tuple[float, float]], *, close: bool = False) -> str:
    parts = [f"M{_fmt(points[0][0])},{_fmt(points[0][1])}"]
    parts.extend(f"L{_fmt(x)},{_fmt(y)}" for x, y in points[1:])
    if close:
        parts.append("Z")
    return "".join(parts)


def _smooth_open_path(points: list[tuple[float, float]]) -> str:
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


@functools.cache
def _lumen_and_outer_splines() -> tuple[CubicSpline, CubicSpline]:
    y_knots = np.array([18.0, 26.0, 38.0, 52.0, 64.0, 76.0, 88.0, 98.0, 108.0])
    r_in_knots = np.array([23.0, 19.8, 18.2, 16.4, 12.6, 9.8, 9.2, 9.8, 12.4])
    r_out_knots = np.array([34.5, 38.2, 38.0, 34.0, 28.4, 24.4, 23.6, 23.8, 22.0])
    return CubicSpline(y_knots, r_in_knots), CubicSpline(y_knots, r_out_knots)


def _effective_lumen_radius(y: float) -> float:
    r_in_fn, _ = _lumen_and_outer_splines()
    if y < 18.0:
        dist = 18.0 - y
        return float(r_in_fn(18.0)) + float(0.55 * (dist**1.30))
    if y > 108.0:
        dist = y - 108.0
        return float(r_in_fn(108.0)) + float(0.62 * (dist**1.30))
    return float(r_in_fn(y))


def _cap_arc(
    r_in: float,
    r_out: float,
    y_base: float,
    ry: float,
    *,
    direction: float,
    n_pts: int,
) -> list[tuple[float, float]]:
    cx = 0.5 * (r_in + r_out)
    rx = 0.5 * (r_out - r_in)
    angles = np.linspace(0.0, math.pi, n_pts + 2)[1:-1]
    if direction < 0:
        return [(cx + rx * math.cos(t), y_base - ry * math.sin(t)) for t in angles]
    return [(cx - rx * math.cos(t), y_base + ry * math.sin(t)) for t in angles]


def _build_right_wall_boundary(n_side: int = 24) -> list[tuple[float, float]]:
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
    return 0.5 * abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))


def _triangulate_wall(
    boundary: list[tuple[float, float]],
    *,
    density: Literal["compact", "hero"],
) -> tuple[list[Edge], list[tuple[Triangle, float]]]:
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
    # Canonicalise vertex indices and sort simplices so output is Qhull-order independent.
    facet_map: dict[tuple[int, int, int], tuple[Triangle, float]] = {}
    for simplex in tri.simplices:
        i0, i1, i2 = sorted((int(simplex[0]), int(simplex[1]), int(simplex[2])))
        a = (float(pts[i0][0]), float(pts[i0][1]))
        b = (float(pts[i1][0]), float(pts[i1][1]))
        c = (float(pts[i2][0]), float(pts[i2][1]))
        if _triangle_area(a, b, c) < 4.0:
            continue
        cx_t = (a[0] + b[0] + c[0]) / 3.0
        cy_t = (a[1] + b[1] + c[1]) / 3.0
        samples = [
            (cx_t, cy_t),
            (0.45 * (a[0] + b[0]) + 0.1 * c[0], 0.45 * (a[1] + b[1]) + 0.1 * c[1]),
            (0.45 * (b[0] + c[0]) + 0.1 * a[0], 0.45 * (b[1] + c[1]) + 0.1 * a[1]),
            (0.45 * (c[0] + a[0]) + 0.1 * b[0], 0.45 * (c[1] + a[1]) + 0.1 * b[1]),
        ]
        if not all(_point_in_polygon(sx, sy, boundary) for sx, sy in samples):
            continue
        for u, v in ((i0, i1), (i1, i2), (i0, i2)):
            edge_indices.add((u, v))
        wave = 0.5 + 0.5 * math.sin(0.11 * cy_t + 0.25 * cx_t)
        facet_map[(i0, i1, i2)] = ((a, b, c), wave)

    edges: list[Edge] = [
        ((float(pts[u][0]), float(pts[u][1])), (float(pts[v][0]), float(pts[v][1])))
        for u, v in sorted(edge_indices)
    ]
    facets = [facet_map[key] for key in sorted(facet_map)]
    return edges, facets


def _build_molecular_wall(
    boundary: list[tuple[float, float]],
    *,
    density: Literal["compact", "hero"],
) -> tuple[list[Node], list[Edge]]:
    # Discrete coarse-grained / molecular bead lattice inside the wall silhouette (r > 0 space).
    r_in_fn, r_out_fn = _lumen_and_outer_splines()
    if density == "compact":
        y_rows = np.linspace(19.0, 107.0, 10)
        bead_base = 2.55
        max_bond = 12.2
    else:
        y_rows = np.linspace(18.0, 108.0, 14)
        bead_base = 2.15
        max_bond = 10.6

    nodes: list[Node] = []
    # Top and bottom cap beads so the molecular lattice fills the rounded lips symmetrically.
    r_top_mid = 0.5 * (float(r_in_fn(18.0)) + float(r_out_fn(18.0)))
    r_bot_mid = 0.5 * (float(r_in_fn(108.0)) + float(r_out_fn(108.0)))
    nodes.append((r_top_mid, 15.6, bead_base * 0.94))
    nodes.append((r_bot_mid, 110.0, bead_base * 0.90))
    for row_idx, y in enumerate(y_rows):
        yf = float(y)
        r_in = float(r_in_fn(yf))
        r_out = float(r_out_fn(yf))
        width = r_out - r_in
        # Place 2 or 3 staggered columns across the wall thickness, inset comfortably from boundary.
        if density == "hero" and width > 15.5:
            fracs = [0.24, 0.52, 0.78] if row_idx % 2 == 0 else [0.34, 0.66]
        elif width > 13.5:
            fracs = [0.28, 0.72] if row_idx % 2 == 0 else [0.50]
        else:
            fracs = [0.32, 0.70] if row_idx % 2 == 0 else [0.50]
        for col_idx, frac in enumerate(fracs):
            rx = r_in + frac * width
            if not _point_in_polygon(rx, yf, boundary):
                continue
            scale = 0.88 + 0.26 * (0.5 + 0.5 * math.sin(0.9 * row_idx + 1.7 * col_idx))
            nodes.append((rx, yf, bead_base * scale))

    # Connect nearby beads into a clean molecular / elastic-network graph (max 3-4 nearest bonds).
    bond_indices: set[tuple[int, int]] = set()
    for i, (x1, y1, _) in enumerate(nodes):
        neighbours: list[tuple[float, int]] = []
        for j, (x2, y2, _) in enumerate(nodes):
            if i == j:
                continue
            dist = math.hypot(x2 - x1, y2 - y1)
            if dist <= max_bond:
                neighbours.append((dist, j))
        neighbours.sort()
        for _, j in neighbours[:3]:
            bond_indices.add((min(i, j), max(i, j)))

    bonds: list[Edge] = [
        ((nodes[u][0], nodes[u][1]), (nodes[v][0], nodes[v][1])) for u, v in sorted(bond_indices)
    ]
    return nodes, bonds


def _streamline_points(
    frac: float,
    *,
    y_min: float = 4.0,
    y_max: float = 124.0,
    n_pts: int = 25,
) -> list[tuple[float, float]]:
    ys = np.linspace(y_min, y_max, n_pts)
    return [(frac * _effective_lumen_radius(float(y)), float(y)) for y in ys]


def _field_motion_schedule(
    screen_pts: list[tuple[float, float]],
    *,
    reverse: bool = False,
) -> tuple[str, str, str]:
    # Integrate dt = ds / v(s) where v(y) ~ E(y) ~ (r_min / r_eff(y))^1.8.
    pts = list(reversed(screen_pts)) if reverse else list(screen_pts)
    r_min = min(_effective_lumen_radius(y) for _, y in pts)

    arc = [0.0]
    times = [0.0]
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        ds = math.hypot(x1 - x0, y1 - y0)
        v0 = (r_min / _effective_lumen_radius(y0)) ** 1.8
        v1 = (r_min / _effective_lumen_radius(y1)) ** 1.8
        v_mid = 0.5 * (v0 + v1)
        arc.append(arc[-1] + ds)
        times.append(times[-1] + ds / v_mid)

    total_len = arc[-1]
    total_time = times[-1]
    key_points = ";".join(_fmt4(s / total_len) for s in arc)
    key_times = ";".join(_fmt4(t / total_time) for t in times)
    path_d = _smooth_open_path(pts)
    return path_d, key_points, key_times


def _build_mark_defs(
    palette: Palette,
    prefix: str,
    cx: float,
    mem_r_inner: float,
    mem_r_outer: float,
    left_boundary: list[tuple[float, float]],
    right_screen: list[tuple[float, float]],
) -> str:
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
                ("18%", palette.teal, 0.90),
                ("56%", palette.accent, 0.92),
                ("84%", palette.accent, 0.86),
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
                ("35%", palette.membrane_fill, 0.15),
                ("100%", palette.membrane_fill, 0.21),
            ],
        ),
        _linear_gradient(
            f"{prefix}-mem-right",
            cx + mem_r_inner,
            0,
            cx + mem_r_outer,
            0,
            [
                ("0%", palette.membrane_fill, 0.21),
                ("65%", palette.membrane_fill, 0.15),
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
    palette: Palette,
    prefix: str,
    cx: float,
    mem_r: tuple[float, float],
    mem_y: tuple[float, float],
    stroke_w: float,
    *,
    density: Literal["compact", "hero"],
) -> str:
    mem_r_inner, mem_r_outer = mem_r
    mem_y1, mem_y2 = mem_y
    mem_ymid = 0.5 * (mem_y1 + mem_y2)
    mem_w = mem_r_outer - mem_r_inner
    mem_h = mem_y2 - mem_y1
    s_left = f"url(#{prefix}-mem-stroke-left)"
    s_right = f"url(#{prefix}-mem-stroke-right)"
    dash = 'stroke-dasharray="2.5 3" stroke-opacity="0.55"'
    cap = 'stroke-linecap="round"'

    # Subtle discrete phospholipid headgroups along the left (molecular) leaflet in hero mode.
    head_svg: list[str] = []
    if density == "hero":
        for idx, x_head in enumerate(
            np.linspace(cx - mem_r_inner - 5.0, cx - mem_r_outer + 11.0, 5)
        ):
            fade = max(0.22, 0.85 - 0.14 * idx)
            for yh in (mem_y1, mem_y2):
                head_svg.append(
                    f'      <circle cx="{_fmt(float(x_head))}" cy="{_fmt(yh)}" r="1.75" '
                    f'fill="{palette.membrane_stroke}" fill-opacity="{fade:.2f}" />'
                )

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
        *head_svg,
        "    </g>",
    ]
    return "\n".join(parts)


def _render_static_ions(
    palette: Palette,
    cx: float,
    *,
    density: Literal["compact", "hero"],
) -> str:
    r_in_fn, _ = _lumen_and_outer_splines()
    ion_specs = [
        (-0.36 if density == "hero" else -0.52, 33.0, True, 3.3 if density == "compact" else 2.9),
        (0.36 if density == "hero" else 0.52, 50.0, False, 3.0 if density == "compact" else 2.6),
        (0.0, 68.0, True, 3.4 if density == "compact" else 2.9),
        (-0.36 if density == "hero" else -0.48, 102.0, False, 3.0 if density == "compact" else 2.6),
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
    return "    <g>\n" + "\n".join(ion_svg) + "\n    </g>"


def _render_animated_ions(
    palette: Palette,
    cx: float,
    *,
    density: Literal["compact", "hero"],
) -> str:
    # Opposite electromigration: cations (+) accelerate cis -> trans, anions (-) trans -> cis.
    # Every particle uses LOOP_SECONDS with staggered negative begin times for a seamless loop.
    dur = f"{_fmt(LOOP_SECONDS)}s"
    r_pos = 3.2 if density == "compact" else 2.9
    r_neg = 2.9 if density == "compact" else 2.6

    if density == "compact":
        tracks = [
            # (stream_frac, is_positive, phase_fractions)
            (0.0, True, (0.12, 0.62)),
            (-0.54, True, (0.38,)),
            (0.54, False, (0.20, 0.70)),
        ]
    else:
        tracks = [
            (0.0, True, (0.08, 0.58)),
            (-0.36, True, (0.33, 0.83)),
            (0.36, False, (0.18, 0.68)),
            (-0.68, False, (0.45,)),
            (0.68, True, (0.74,)),
        ]

    ion_groups: list[str] = []
    for frac, is_pos, phases in tracks:
        raw_pts = _streamline_points(frac, y_min=3.0, y_max=125.0, n_pts=33)
        screen_pts = [(cx + r, y) for r, y in raw_pts]
        path_d, key_points, key_times = _field_motion_schedule(screen_pts, reverse=not is_pos)
        colour = palette.ion_pos if is_pos else palette.ion_neg
        rad = r_pos if is_pos else r_neg

        for phase in phases:
            begin = f"-{_fmt(phase * LOOP_SECONDS)}s"
            ion_groups.append(
                "\n".join(
                    [
                        "      <g>",
                        (
                            f'        <circle cx="0" cy="0" r="{_fmt(rad + 2.2)}" '
                            f'fill="{colour}" fill-opacity="0.20" />'
                        ),
                        f'        <circle cx="0" cy="0" r="{_fmt(rad)}" fill="{colour}" />',
                        (
                            f'        <animateMotion dur="{dur}" begin="{begin}" '
                            'repeatCount="indefinite" calcMode="linear" '
                            f'keyPoints="{key_points}" keyTimes="{key_times}" '
                            f'path="{path_d}" />'
                        ),
                        (
                            '        <animate attributeName="opacity" values="0;1;1;0" '
                            f'keyTimes="0;0.10;0.90;1" dur="{dur}" begin="{begin}" '
                            'repeatCount="indefinite" />'
                        ),
                        "      </g>",
                    ]
                )
            )
    return "    <g>\n" + "\n".join(ion_groups) + "\n    </g>"


def _render_pore_mark_group(
    palette: Palette,
    *,
    prefix: str,
    density: Literal["compact", "hero"],
    include_field_rings: bool,
    animated: bool = False,
    transform: str = "",
) -> tuple[str, str]:
    cx = 64.0
    right_boundary = _build_right_wall_boundary(n_side=24 if density == "hero" else 20)
    left_boundary = [(cx - r, y) for r, y in right_boundary]
    right_screen = [(cx + r, y) for r, y in right_boundary]

    edges, facets = _triangulate_wall(right_boundary, density=density)
    mol_nodes, mol_bonds = _build_molecular_wall(right_boundary, density=density)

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
    mem_stroke_w = 2.05 if density == "compact" else 1.7
    elements.append(
        _render_bilayer(
            palette,
            prefix,
            cx,
            (mem_r_inner, mem_r_outer),
            (mem_y1, mem_y2),
            mem_stroke_w,
            density=density,
        )
    )

    # 4a. Left protein wall: discrete molecular / particle bead-and-bond network.
    wall_stroke_w = 2.75 if density == "compact" else 2.2
    bond_stroke_w = 1.15 if density == "compact" else 0.92
    left_d = _path_from_points(left_boundary, close=True)
    bond_d = "".join(
        f"M{_fmt(cx - x1)},{_fmt(y1)}L{_fmt(cx - x2)},{_fmt(y2)}"
        for (x1, y1), (x2, y2) in mol_bonds
    )
    bead_svg = [
        (
            f'          <circle cx="{_fmt(cx - rx)}" cy="{_fmt(ry)}" '
            f'r="{_fmt(rad)}" fill-opacity="{0.36 + 0.24 * (idx % 3) / 2.0:.2f}" />'
        )
        for idx, (rx, ry, rad) in enumerate(mol_nodes)
    ]
    elements.append(
        "\n".join(
            [
                '    <g data-wall="left-molecular">',
                f'      <path d="{left_d}" fill="url(#{prefix}-wall-grad)" />',
                f'      <g clip-path="url(#{prefix}-wall-left-clip)">',
                (
                    f'        <path d="{bond_d}" fill="none" stroke="{palette.teal}" '
                    f'stroke-width="{_fmt(bond_stroke_w)}" stroke-linecap="round" '
                    'stroke-opacity="0.46" />'
                ),
                f'        <g fill="{palette.teal}">',
                *bead_svg,
                "        </g>",
                "      </g>",
                (
                    f'      <path d="{left_d}" fill="none" stroke="url(#{prefix}-wall-stroke)" '
                    f'stroke-width="{_fmt(wall_stroke_w)}" stroke-linejoin="round" '
                    'stroke-linecap="round" />'
                ),
                "    </g>",
            ]
        )
    )

    # 4b. Right protein wall: canonicalised continuum Delaunay FEM triangulation.
    mesh_stroke_w = 1.15 if density == "compact" else 0.90
    right_d = _path_from_points(right_screen, close=True)
    mesh_d = "".join(
        f"M{_fmt(cx + x1)},{_fmt(y1)}L{_fmt(cx + x2)},{_fmt(y2)}" for (x1, y1), (x2, y2) in edges
    )
    facet_svg: list[str] = []
    for ((ax, ay), (bx, by), (cx_t, cy_t)), shade in facets:
        if shade < 0.56:
            continue
        pts_str = (
            f"{_fmt(cx + ax)},{_fmt(ay)} {_fmt(cx + bx)},{_fmt(by)} {_fmt(cx + cx_t)},{_fmt(cy_t)}"
        )
        facet_opacity = 0.045 + 0.065 * (shade - 0.56) / 0.44
        facet_svg.append(
            f'          <polygon points="{pts_str}" fill-opacity="{facet_opacity:.3f}" />'
        )
    elements.append(
        "\n".join(
            [
                '    <g data-wall="right-continuum">',
                f'      <path d="{right_d}" fill="url(#{prefix}-wall-grad)" />',
                f'      <g clip-path="url(#{prefix}-wall-right-clip)">',
                f'        <g fill="{palette.accent}">',
                *facet_svg,
                "        </g>",
                (
                    f'        <path d="{mesh_d}" fill="none" stroke="{palette.wall_mesh}" '
                    f'stroke-width="{_fmt(mesh_stroke_w)}" stroke-linecap="round" '
                    f'stroke-opacity="{palette.wall_mesh_opacity:.2f}" />'
                ),
                "      </g>",
                (
                    f'      <path d="{right_d}" fill="none" stroke="url(#{prefix}-wall-stroke)" '
                    f'stroke-width="{_fmt(wall_stroke_w)}" stroke-linejoin="round" '
                    'stroke-linecap="round" />'
                ),
                "    </g>",
            ]
        )
    )

    # 5. Smooth streamlines through the central lumen.
    stream_specs = (
        [(-0.54, 1.50, 0.65), (0.0, 2.05, 0.92), (0.54, 1.50, 0.65)]
        if density == "compact"
        else [
            (-0.68, 1.05, 0.42),
            (-0.36, 1.45, 0.76),
            (0.0, 1.88, 0.92),
            (0.36, 1.45, 0.76),
            (0.68, 1.05, 0.42),
        ]
    )
    stream_svg: list[str] = []
    for frac, sw, op in stream_specs:
        d = _smooth_open_path([(cx + r, y) for r, y in _streamline_points(frac)])
        stream_svg.append(
            f'      <path d="{d}" stroke-width="{_fmt(sw)}" stroke-opacity="{op:.2f}" />'
        )
    elements.append(
        "\n".join(
            [
                f'    <g fill="none" stroke="url(#{prefix}-flow-grad)" stroke-linecap="round">',
                *stream_svg,
                "    </g>",
            ]
        )
    )

    # 6. Counter-ions (static or field-velocity animated).
    if animated:
        elements.append(_render_animated_ions(palette, cx, density=density))
    else:
        elements.append(_render_static_ions(palette, cx, density=density))

    transform_attr = f' transform="{transform}"' if transform else ""
    group = f"  <g{transform_attr}>\n" + "\n".join(elements) + "\n  </g>"
    return defs, group


def render_logo(palette: Palette, *, animated: bool = False) -> str:
    """Render a standalone 128x128 square SVG logo mark with a transparent background."""
    suffix = "-anim" if animated else ""
    defs, group = _render_pore_mark_group(
        palette,
        prefix=f"np-logo-{palette.name}{suffix}",
        density="compact",
        include_field_rings=False,
        animated=animated,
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
    """Render a single-geometry 128x128 logo mark using CSS custom properties.

    Switches smoothly between light and dark palettes via ``prefers-color-scheme``
    while keeping a single geometry tree and degrading to light defaults if styles
    are ignored.
    """
    defs, group = _render_pore_mark_group(
        ADAPTIVE,
        prefix="np-fav",
        density="compact",
        include_field_rings=False,
        animated=False,
    )
    style = f"""  <style>
    :root {{
      --np-ink: {LIGHT.ink};
      --np-muted: {LIGHT.muted};
      --np-accent: {LIGHT.accent};
      --np-accent-soft: {LIGHT.accent_soft};
      --np-teal: {LIGHT.teal};
      --np-ion-pos: {LIGHT.ion_pos};
      --np-ion-neg: {LIGHT.ion_neg};
      --np-mem-fill: {LIGHT.membrane_fill};
      --np-mem-stroke: {LIGHT.membrane_stroke};
      --np-wall-top: {LIGHT.wall_fill_top};
      --np-wall-bot: {LIGHT.wall_fill_bottom};
      --np-wall-mesh: {LIGHT.wall_mesh};
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --np-ink: {DARK.ink};
        --np-muted: {DARK.muted};
        --np-accent: {DARK.accent};
        --np-accent-soft: {DARK.accent_soft};
        --np-teal: {DARK.teal};
        --np-ion-pos: {DARK.ion_pos};
        --np-ion-neg: {DARK.ion_neg};
        --np-mem-fill: {DARK.membrane_fill};
        --np-mem-stroke: {DARK.membrane_stroke};
        --np-wall-top: {DARK.wall_fill_top};
        --np-wall-bot: {DARK.wall_fill_bottom};
        --np-wall-mesh: {DARK.wall_mesh};
      }}
    }}
  </style>"""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" '
        'width="128" height="128" role="img" aria-label="nanopnp logo">\n'
        "  <title>nanopnp</title>\n"
        f"{style}\n"
        f"  <defs>{defs}\n  </defs>\n"
        f"{group}\n"
        "</svg>\n"
    )


def render_banner(palette: Palette, *, animated: bool = False) -> str:
    """Render an 840x224 horizontal README banner with a transparent background."""
    suffix = "-anim" if animated else ""
    prefix = f"np-banner-{palette.name}{suffix}"
    # Shift content slightly right for optical centring over badges across system sans fonts.
    defs, mark_group = _render_pore_mark_group(
        palette,
        prefix=prefix,
        density="hero",
        include_field_rings=True,
        animated=animated,
        transform="translate(30 16) scale(1.5)",
    )
    text_x = 258
    rule_def = "\n" + _linear_gradient(
        f"{prefix}-rule",
        text_x + 2,
        0,
        text_x + 320,
        0,
        [
            ("0%", palette.teal, 0.85),
            ("46%", palette.accent, 0.92),
            ("100%", palette.accent, 0.0),
        ],
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 224" '
        'width="840" height="224" role="img" '
        f'aria-label="nanopnp — {TAGLINE}">\n'
        f"  <title>nanopnp — {TAGLINE}</title>\n"
        f"  <defs>{defs}{rule_def}\n  </defs>\n"
        f"{mark_group}\n"
        "  <g>\n"
        f'    <text x="{text_x}" y="108" font-family="{FONT_SANS}" font-size="78" '
        'font-weight="700" letter-spacing="-2.3">'
        f'<tspan fill="{palette.ink}">nano</tspan>'
        f'<tspan fill="{palette.accent}">pnp</tspan>'
        "</text>\n"
        f'    <rect x="{text_x + 2}" y="136" width="318" height="2.6" rx="1.3" '
        f'fill="url(#{prefix}-rule)" />\n'
        f'    <text x="{text_x + 2}" y="169" font-family="{FONT_SANS}" font-size="21.5" '
        f'font-weight="400" letter-spacing="-0.15" fill="{palette.muted}">'
        f"{TAGLINE}"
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
        ASSETS_DIR / "logo-animated-light.svg": render_logo(LIGHT, animated=True),
        ASSETS_DIR / "logo-animated-dark.svg": render_logo(DARK, animated=True),
        ASSETS_DIR / "banner-light.svg": render_banner(LIGHT),
        ASSETS_DIR / "banner-dark.svg": render_banner(DARK),
        ASSETS_DIR / "banner-animated-light.svg": render_banner(LIGHT, animated=True),
        ASSETS_DIR / "banner-animated-dark.svg": render_banner(DARK, animated=True),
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
            print("Run 'uv run docs/scripts/brand.py' to regenerate.", file=sys.stderr)
            return 1
        print(f"brand: {len(assets)} SVG assets up to date.")
        return 0

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in assets.items():
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(ROOT)} ({len(content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
