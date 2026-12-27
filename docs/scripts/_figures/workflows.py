"""Workflow and architectural SVG figures (pipeline, entry points, sweeps, provenance, UI)."""

from __future__ import annotations

import textwrap

from _figures.common import (
    FigurePalette,
    arrow_marker,
    badge,
    canvas_frame,
    circle_el,
    fmt,
    line_el,
    path_el,
    rect,
    svg_doc,
    text_el,
)
from nanopnp.core.stages import describe, walk_order
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case import CaseDocument
from nanopnp.sweep.document import SCHEMA as SWEEP_SCHEMA
from nanopnp.sweep.document import SweepDocument
from nanopnp.sweep.plan import WARM_START_BARRIERS, Point, outline_plan

# What each stage card says; a stage missing here stops the generator.
_STAGE_NOTES: dict[str, str] = {
    "case": "validated first",
    "structure": "align Cₙ axis",
    "protonation": "PDB2PQR / pH",
    "density": "3D Gaussian",
    "symmetry": "(r, z) average",
    "contour": "pore profile",
    "region": "membrane + res",
    "mesh": "Netgen / Gmsh",
    "charge": "deposition + χ",
    "materials": "correction fits",
    "solve": "continuation",
    "qoi": "I, G, t₊, EOF",
    "report": "XDMF / VTU",
}
# The stages whose module aborts a run with the gate exit code.
_GATED_STAGES = frozenset(
    {"structure", "protonation", "density", "contour", "region", "mesh", "charge", "solve", "qoi"}
)
# Stage 7 is two registered stages: protonation before stage 2, charge after the mesh.
_STAGE_LETTERS = {"protonation": "a", "charge": "b"}


def _stage_cards(
    parts: list[str],
    names: tuple[str, ...],
    *,
    y: float,
    width: float,
    gap: float,
    marker: str,
    colour: dict[str, str],
    pal: FigurePalette,
) -> None:
    for idx, name in enumerate(names):
        x = 36.0 + idx * (width + gap)
        label = f"{describe(name).number}{_STAGE_LETTERS.get(name, '')}. {name}"
        parts.append(
            rect(x, y, width, 44, fill=pal.panel, stroke=colour[name], stroke_width=1.3, rx=6)
        )
        parts.append(text_el(x + 7, y + 16, label, fill=pal.ink, size=10, weight=700, mono=True))
        parts.append(text_el(x + 7, y + 33, _STAGE_NOTES[name], fill=pal.muted, size=9.5))
        if name in _GATED_STAGES:
            parts.append(circle_el(x + width - 10, y, 4.2, fill=pal.err))
        if idx < len(names) - 1:
            parts.append(
                line_el(
                    x + width,
                    y + 22,
                    x + width + gap - 2,
                    y + 22,
                    stroke=pal.muted,
                    width=1.4,
                    marker_end=marker,
                )
            )


def render_pipeline_overview(pal: FigurePalette) -> str:
    """Render Figure 1: the pipeline's stages in walk order, entry points, caching, and gates."""
    w, h = 960, 360
    p = f"np-pipeline-overview-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.muted, size=7.5),
            arrow_marker(f"{p}-arr-acc", pal.accent, size=7.5),
            arrow_marker(f"{p}-arr-teal", pal.teal, size=7.5),
            arrow_marker(f"{p}-arr-blue", pal.ion_pos, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "nanopnp pipeline: stages, entry points, caching, and gates",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Every stage emits a content-hashed artefact into the store; hard "
                "gates abort on invalid geometry, charge, or current."
            ),
            fill=pal.muted,
            size=11.5,
            weight=400,
        ),
    ]

    order = walk_order()
    split = order.index("mesh") + 1
    row1, row2 = order[:split], order[split:]
    gap1, gap2 = 12.0, 17.0
    width1 = (888.0 - gap1 * (len(row1) - 1)) / len(row1)
    width2 = (888.0 - gap2 * (len(row2) - 1)) / len(row2)

    def centre(name: str) -> float:
        return 36.0 + row1.index(name) * (width1 + gap1) + width1 / 2.0

    colour = {name: pal.accent for name in row1}
    colour.update({name: pal.teal for name in ("contour", "region", "mesh")})
    colour.update({name: pal.ion_pos for name in ("charge", "materials")})
    colour.update({name: pal.ok for name in ("solve", "qoi", "report")})

    # Panels go down first, so that no connector or arrowhead is painted under one.
    for y in (124, 220):
        parts.append(rect(24, y, 912, 78, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))

    # Entry points banner row (y=64..104) with orthogonal connectors onto the stage they start at.
    entries = [
        (
            "structure: (PDB / mmCIF / MD)",
            "structure",
            centre("structure"),
            220.0,
            pal.accent,
            "acc",
        ),
        (
            "inputs.profile  or  geometry.pore",
            "region",
            640.0,
            232.0,
            pal.teal,
            "teal",
        ),
        ("inputs.mesh", "mesh", 861.0, 150.0, pal.ion_pos, "blue"),
    ]
    for label, stage, mid, width, col, marker in entries:
        parts.append(
            rect(
                mid - width / 2,
                64,
                width,
                40,
                fill=pal.panel_alt,
                stroke=col,
                stroke_width=1.3,
                rx=6,
            )
        )
        parts.append(
            text_el(mid, 81, label, fill=col, size=10.5, weight=600, anchor="middle", mono=True)
        )
        parts.append(
            text_el(
                mid,
                96,
                f"Starts at stage {describe(stage).number} ({stage})",
                fill=pal.muted,
                size=9.5,
                weight=400,
                anchor="middle",
            )
        )
        target = centre(stage)
        parts.append(
            path_el(
                f"M{fmt(mid)},104 L{fmt(mid)},115 L{fmt(target)},115 L{fmt(target)},144",
                stroke=col,
                width=1.5,
                marker_end=f"{p}-arr-{marker}",
            )
        )

    # Row 1: case, structure and geometry. Row 2: physics, solve and post-processing.
    parts.append(
        text_el(
            214,
            139,
            f"CASE, STRUCTURE & GEOMETRY: case (stage {describe('case').number}) runs first "
            "and every stage reads it",
            fill=pal.muted,
            size=9.5,
            weight=700,
        )
    )
    _stage_cards(
        parts,
        row1,
        y=149,
        width=width1,
        gap=gap1,
        marker=f"{p}-arr",
        colour=colour,
        pal=pal,
    )

    # Connector from the mesh down to Row 2
    down = centre("mesh")
    parts.append(
        path_el(
            f"M{fmt(down)},193 L{fmt(down)},211 L{fmt(36 + width2 / 2)},211 "
            f"L{fmt(36 + width2 / 2)},243",
            stroke=pal.muted,
            width=1.4,
            marker_end=f"{p}-arr",
        )
    )
    parts.append(
        text_el(
            136,
            237,
            "PHYSICS, SOLVER & ANALYSIS (stages 7\u20138, 10\u201312)",
            fill=pal.muted,
            size=9.5,
            weight=700,
        )
    )
    _stage_cards(
        parts,
        row2,
        y=245,
        width=width2,
        gap=gap2,
        marker=f"{p}-arr",
        colour=colour,
        pal=pal,
    )

    # Bottom bar: Artefact store + Gate legend
    parts.append(rect(24, 310, 628, 34, fill=pal.sel, stroke=pal.accent, stroke_width=1.1, rx=6))
    parts.append(
        text_el(
            38,
            331,
            (
                "Content-hashed artefact store (SHA-256) — "
                "unchanged upstream stages are reused automatically"
            ),
            fill=pal.ink,
            size=10.2,
            weight=600,
        )
    )
    parts.append(
        rect(666, 310, 270, 34, fill=pal.panel_alt, stroke=pal.line, stroke_width=1.0, rx=6)
    )
    parts.append(circle_el(682, 327, 4.5, fill=pal.err))
    parts.append(
        text_el(
            694,
            331,
            "Hard verification gate (aborts with exit 4)",
            fill=pal.muted,
            size=10.2,
            weight=500,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "End-to-end nanopnp pipeline from structure, profile, or mesh to "
            "solved quantities with caching and verification gates"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_entry_points(pal: FigurePalette) -> str:
    """Render Figure 4: three user entry points sharing one solver engine and store."""
    w, h = 900, 320
    p = f"np-entry-points-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr-acc", pal.accent, size=8),
            arrow_marker(f"{p}-arr-teal", pal.teal, size=8),
            arrow_marker(f"{p}-arr-blue", pal.ion_pos, size=8),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24, 30, "Three entry points, one reproducible engine", fill=pal.ink, size=15, weight=700
        ),
        text_el(
            24,
            48,
            (
                "Switch between interactive exploration, cluster sweeps, and scripted Python: "
                "all share one case schema, store format and manifest."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    cards = [
        (
            24,
            "Browser workbench",
            "nanopnp gui",
            "Experimental nanopore labs",
            "Guided route, 3D pore prep, interactive",
            "outlines, sweeps, and journal plots",
            pal.accent,
            f"{p}-arr-acc",
        ),
        (
            316,
            "Command line & YAML",
            "nanopnp run / sweep",
            "Computational scientists",
            "Declarative case files, reproducible",
            "CLI runs, and SLURM / HPC job arrays",
            pal.teal,
            f"{p}-arr-teal",
        ),
        (
            608,
            "Python API & notebooks",
            "Case / Session / marimo",
            "Method developers",
            "Stage introspection, custom physics",
            "terms, field expressions, and plugins",
            pal.ion_pos,
            f"{p}-arr-blue",
        ),
    ]
    cw = 268.0
    for cx, title, cmd, audience, line1, line2, col, mk in cards:
        parts.append(rect(cx, 66, cw, 118, fill=pal.panel_alt, stroke=col, stroke_width=1.4, rx=8))
        parts.append(text_el(cx + 16, 90, title, fill=pal.ink, size=13.5, weight=700))
        parts.append(
            badge(cx + 16, 100, cmd, fill=pal.panel, text_fill=col, stroke=col, height=20, size=10)
        )
        parts.append(text_el(cx + 16, 138, audience, fill=col, size=10.5, weight=600))
        parts.append(text_el(cx + 16, 156, line1, fill=pal.muted, size=10.5))
        parts.append(text_el(cx + 16, 171, line2, fill=pal.muted, size=10.5))
        parts.append(
            line_el(cx + cw / 2, 184, cx + cw / 2, 214, stroke=col, width=1.8, marker_end=mk)
        )

    # Shared core bar
    parts.append(rect(24, 218, 852, 82, fill=pal.bg, stroke=pal.border, stroke_width=1.3, rx=8))
    parts.append(
        text_el(
            450,
            240,
            "Shared nanopnp Python engine (NGSolve / Netgen · PDB2PQR / PROPKA · ePNP-NS)",
            fill=pal.ink,
            size=12.5,
            weight=700,
            anchor="middle",
        )
    )
    pillars = [
        (42, 192, "Case & project schema", CASE_SCHEMA),
        (250, 192, "Content-hashed store", "Same format everywhere"),
        (458, 192, "Hard verification gates", "Quality · charge · dual-route I"),
        (666, 192, "Provenance manifest", "nanopnp reproduce"),
    ]
    for px, pw, pt, ps in pillars:
        parts.append(rect(px, 252, pw, 38, fill=pal.panel, stroke=pal.line, stroke_width=1.0, rx=5))
        parts.append(
            text_el(px + pw / 2, 268, pt, fill=pal.ink, size=10.5, weight=600, anchor="middle")
        )
        parts.append(
            text_el(px + pw / 2, 283, ps, fill=pal.muted, size=9.5, anchor="middle", mono=True)
        )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Three nanopnp entry points—browser workbench, CLI/YAML, and "
            "Python API—sharing one solver core and store format"
        ),
        defs=defs,
        body="\n".join(parts),
    )


# The grid drawn: bias along x, salt along y, rooted at +50 mV and 0.1 M.
_SWEEP_BIASES_V = (-0.1, -0.05, 0.05, 0.1)
_SWEEP_SALTS_M = (0.1, 0.5, 1.0)
_SWEEP_ORIGIN = (2, 0)


def _sweep_points() -> tuple[Point, ...]:
    # The planner itself orders the grid, so parents and waves are the ones a run would use.
    base = CaseDocument.model_validate(
        {
            "schema": CASE_SCHEMA,
            "name": "figure",
            "geometry": {"pore": {"shape": "cylinder", "radius_nm": 2}},
            "electrolyte": {
                "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
                "concentration_M": _SWEEP_SALTS_M[0],
                "parameters": "willems2020_nacl",
            },
            "boundary_conditions": {"bias_V": _SWEEP_BIASES_V[_SWEEP_ORIGIN[0]]},
            "physics": {"model": "epnp-ns", "solid_permittivities": {"membrane": 3.2}},
            "outputs": ["current"],
        }
    )
    document = SweepDocument.model_validate(
        {
            "schema": SWEEP_SCHEMA,
            "name": "figure",
            "base": "figure.case.yaml",
            "axes": [
                {
                    "name": "bias",
                    "path": "boundary_conditions.bias_V",
                    "values": list(_SWEEP_BIASES_V),
                    "origin": _SWEEP_ORIGIN[0],
                },
                {
                    "name": "salt",
                    "path": "electrolyte.concentration_M",
                    "values": list(_SWEEP_SALTS_M),
                    "origin": _SWEEP_ORIGIN[1],
                },
            ],
        }
    )
    return outline_plan(document, base=base).points


def _tree(
    parts: list[str],
    y: float,
    title: str,
    *,
    colour: str,
    marker: str,
    pal: FigurePalette,
) -> None:
    parts.append(rect(600, y, 280, 48, fill=pal.panel, stroke=colour, stroke_width=1.3, rx=6))
    parts.append(text_el(612, y + 16, title, fill=colour, size=10, weight=700, mono=True))
    node_y = y + 33
    for k, x in enumerate((628.0, 694.0, 760.0)):
        fill = pal.sel if k == 0 else pal.panel
        parts.append(circle_el(x, node_y, 10, fill=fill, stroke=colour, width=1.4))
        parts.append(
            text_el(
                x,
                node_y + 3,
                f"W{k}",
                fill=colour,
                size=8.5,
                weight=700,
                anchor="middle",
                mono=True,
            )
        )
        if k < 2:
            parts.append(
                line_el(x + 12, node_y, x + 52, node_y, stroke=colour, width=1.4, marker_end=marker)
            )


def render_sweep_waves(pal: FigurePalette) -> str:
    """Render Figure 8: sweep dependency tree, parallel waves, cold fallback, and barriers."""
    w, h = 920, 380
    p = f"np-sweep-waves-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.accent, size=7.5),
            arrow_marker(f"{p}-arr-warn", pal.warn, size=7.5),
            arrow_marker(f"{p}-arr-teal", pal.teal, size=7.5),
            arrow_marker(f"{p}-arr-blue", pal.ion_pos, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Sweep dependency tree, parallel waves, and warm-start barriers",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Each point warm-starts from a closer neighbour; equal-distance waves run "
                "in parallel across local workers or SLURM job arrays."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Left panel: 2D (bias, salt) grid
    parts.append(rect(24, 64, 540, 294, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(
        text_el(
            40,
            84,
            "Grid of bias and salt: warm-start waves from the origin",
            fill=pal.ink,
            size=12.5,
            weight=700,
        )
    )

    # Axes labels
    xs = [125.0, 235.0, 345.0, 455.0]
    ys = [265.0, 195.0, 125.0]

    for i, bias in enumerate(_SWEEP_BIASES_V):
        label = f"{'+' if bias > 0 else chr(0x2212)}{abs(bias) * 1000:g} mV"
        parts.append(
            text_el(xs[i], 312, label, fill=pal.muted, size=10, anchor="middle", mono=True)
        )
    parts.append(
        text_el(
            290,
            328,
            "boundary_conditions.bias_V",
            fill=pal.ink,
            size=10.5,
            weight=600,
            anchor="middle",
            mono=True,
        )
    )

    for j, salt in enumerate(_SWEEP_SALTS_M):
        parts.append(
            text_el(
                76, ys[j] + 4, f"{salt:.1f} M", fill=pal.muted, size=10, anchor="end", mono=True
            )
        )
    parts.append(
        text_el(
            40,
            101,
            "electrolyte.concentration_M",
            fill=pal.ink,
            size=10,
            weight=600,
            mono=True,
        )
    )

    wave_colours = {
        0: pal.accent,
        1: pal.teal,
        2: pal.ion_pos,
        3: pal.ok,
    }
    points = _sweep_points()
    # A failed parent is shown on one edge: its child falls back to a cold start.
    failed, child = (3, 0), (3, 1)
    edges = [
        (points[point.parent].coordinates, point.coordinates)
        for point in points
        if point.parent is not None
    ]
    if (failed, child) not in edges:
        raise ValueError("The edge drawn as failed is not one the planner makes.")
    r_node = 18.0
    for (pi, pj), (ci, cj) in edges:
        x1, y1 = xs[pi], ys[pj]
        x2, y2 = xs[ci], ys[cj]
        dx, dy = x2 - x1, y2 - y1
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * (r_node + 2), y1 + uy * (r_node + 2)
        ex, ey = x2 - ux * (r_node + 4), y2 - uy * (r_node + 4)
        is_fallback = ((pi, pj), (ci, cj)) == (failed, child)
        parts.append(
            line_el(
                sx,
                sy,
                ex,
                ey,
                stroke=pal.warn if is_fallback else pal.accent,
                width=1.6 if is_fallback else 1.5,
                dash="4 3" if is_fallback else None,
                marker_end=f"{p}-arr-warn" if is_fallback else f"{p}-arr",
            )
        )

    # Draw grid nodes
    for point in points:
        i, j = point.coordinates
        col = wave_colours[min(point.wave, 3)]
        cx, cy = xs[i], ys[j]
        is_failed = (i, j) == failed
        stroke = pal.err if is_failed else col
        fill = pal.sel if point.wave == 0 else pal.panel
        parts.append(
            circle_el(
                cx, cy, r_node, fill=fill, stroke=stroke, width=2.0 if point.wave == 0 else 1.5
            )
        )
        parts.append(
            text_el(
                cx,
                cy + 4,
                f"W{point.wave}",
                fill=pal.err if is_failed else col,
                size=10.5,
                weight=700,
                anchor="middle",
                mono=True,
            )
        )

    # Annotations for origin and fallback
    parts.append(
        text_el(xs[2], ys[0] + 30, "origin", fill=pal.accent, size=9.5, weight=700, anchor="middle")
    )
    parts.append(
        text_el(xs[3] + 24, ys[0] - 28, "failed parent:", fill=pal.err, size=9.5, weight=600)
    )
    parts.append(
        text_el(xs[3] + 24, ys[0] - 15, "child falls back", fill=pal.warn, size=9.5, weight=600)
    )
    parts.append(
        text_el(xs[3] + 24, ys[0] - 2, "to cold ladder", fill=pal.warn, size=9.5, weight=600)
    )

    # Legend strip at bottom of left panel
    lx = 40.0
    for w_idx, w_lbl in [
        (0, "Wave 0 (origin)"),
        (1, "Wave 1 (parallel)"),
        (2, "Wave 2 (parallel)"),
        (3, "Wave 3+"),
    ]:
        parts.append(
            circle_el(lx + 6, 344, 5, fill=pal.panel, stroke=wave_colours[w_idx], width=1.8)
        )
        parts.append(text_el(lx + 16, 348, w_lbl, fill=pal.muted, size=9.5))
        lx += 126.0

    # Right panel: Warm-start barrier split
    parts.append(rect(584, 64, 312, 294, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(text_el(600, 84, "Warm-start barriers", fill=pal.ink, size=12.5, weight=700))
    parts.append(
        text_el(
            600, 101, "Each value of a barrier axis roots its own tree:", fill=pal.muted, size=10
        )
    )

    _tree(
        parts,
        110,
        "Tree A  (stabilisation: none)",
        colour=pal.teal,
        marker=f"{p}-arr-teal",
        pal=pal,
    )

    # Dashed barrier line
    parts.append(line_el(600, 170, 880, 170, stroke=pal.err, width=1.6, dash="5 4"))
    parts.append(
        badge(
            672,
            160,
            "NO WARM START ACROSS",
            fill=pal.panel,
            text_fill=pal.err,
            stroke=pal.err,
            width=138,
            height=20,
            size=8.5,
        )
    )

    _tree(
        parts,
        182,
        "Tree B  (stabilisation: supg)",
        colour=pal.ion_pos,
        marker=f"{p}-arr-blue",
        pal=pal,
    )

    # Barrier axis list, from the planner's own table
    parts.append(text_el(600, 246, "Barrier axes:", fill=pal.ink, size=9.8, weight=700))
    keys = textwrap.wrap(
        ", ".join(WARM_START_BARRIERS), width=50, break_long_words=False, break_on_hyphens=False
    )
    for row, line in enumerate(keys):
        parts.append(text_el(600, 260 + 12.5 * row, line, fill=pal.ink, size=8.8, mono=True))
    below = 260 + 12.5 * len(keys) + 2
    for row, line in enumerate(
        (
            "Also: salt or temperature that changes the auto wall size,",
            "pH, titration, force field and residue edits when",
            "protonated atoms shape the mesh, and sample: axes.",
        )
    ):
        parts.append(text_el(600, below + 12.5 * row, line, fill=pal.muted, size=9.3))

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Sweep dependency tree showing origin, parallel warm-start "
            "waves, cold fallback, and warm-start barriers"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_provenance_flow(pal: FigurePalette) -> str:
    """Render Figure 10: provenance lifecycle from case file to manifest and nanopnp reproduce."""
    w, h = 920, 300
    p = f"np-provenance-flow-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.muted, size=7.5),
            arrow_marker(f"{p}-arr-acc", pal.accent, size=7.5),
            arrow_marker(f"{p}-arr-ok", pal.ok, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Provenance, content hashing, and independent reproduction",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Every run records input hashes, the software environment and deviations for "
                "nanopnp reproduce; only the case and custom corrections are copied."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Step 1: Inputs
    parts.append(
        rect(24, 72, 180, 148, fill=pal.panel_alt, stroke=pal.accent, stroke_width=1.3, rx=8)
    )
    parts.append(text_el(38, 94, "1. Inputs", fill=pal.accent, size=12, weight=700))
    for idx, item in enumerate(
        [
            f"case.yaml ({CASE_SCHEMA.rsplit('/', 1)[1]})",
            "PDB / profile / mesh",
            "corrections/*.yaml",
            "PQR / field files",
        ]
    ):
        parts.append(
            rect(
                36, 104 + idx * 27, 156, 22, fill=pal.panel, stroke=pal.line, stroke_width=1.0, rx=4
            )
        )
        parts.append(text_el(44, 119 + idx * 27, item, fill=pal.ink, size=9.5, mono=True))

    parts.append(
        line_el(204, 146, 232, 146, stroke=pal.accent, width=1.6, marker_end=f"{p}-arr-acc")
    )

    # Step 2: Canonical hashing & store
    parts.append(rect(236, 72, 178, 148, fill=pal.bg, stroke=pal.teal, stroke_width=1.3, rx=8))
    parts.append(text_el(250, 94, "2. Hash & cache", fill=pal.teal, size=12, weight=700))
    parts.append(text_el(250, 114, "Canonical serialisation", fill=pal.ink, size=10.5, weight=600))
    parts.append(text_el(250, 129, "(lossless hex floats)", fill=pal.muted, size=9.5))
    parts.append(
        badge(
            250,
            142,
            "SHA-256 key",
            fill=pal.panel,
            text_fill=pal.teal,
            stroke=pal.teal,
            width=116,
            height=20,
            size=9.5,
        )
    )
    parts.append(text_el(250, 182, "Store reuses matching", fill=pal.muted, size=10))
    parts.append(text_el(250, 196, "upstream stage hashes", fill=pal.muted, size=10))

    parts.append(line_el(414, 146, 442, 146, stroke=pal.muted, width=1.6, marker_end=f"{p}-arr"))

    # Step 3: Run directory
    parts.append(
        rect(446, 72, 240, 148, fill=pal.panel_alt, stroke=pal.ion_pos, stroke_width=1.3, rx=8)
    )
    parts.append(text_el(460, 94, "3. Run directory", fill=pal.ion_pos, size=12, weight=700))
    run_files = [
        ("case.yaml", "verbatim copy of case"),
        ("run.json", "stages, hashes, QoIs"),
        ("manifest.json", "8 provenance sections"),
        ("corrections/", "copied custom YAML"),
    ]
    for idx, (fn, desc) in enumerate(run_files):
        parts.append(text_el(460, 116 + idx * 24, fn, fill=pal.ink, size=10, weight=700, mono=True))
        parts.append(text_el(552, 116 + idx * 24, desc, fill=pal.muted, size=9.5))

    parts.append(line_el(686, 146, 714, 146, stroke=pal.ok, width=1.6, marker_end=f"{p}-arr-ok"))

    # Step 4: Reproduce
    parts.append(rect(718, 72, 178, 148, fill=pal.bg, stroke=pal.ok, stroke_width=1.4, rx=8))
    parts.append(text_el(732, 94, "4. Verify", fill=pal.ok, size=12, weight=700))
    parts.append(
        badge(
            732,
            104,
            "nanopnp reproduce",
            fill=pal.panel,
            text_fill=pal.ok,
            stroke=pal.ok,
            width=150,
            height=20,
            size=9.5,
        )
    )
    parts.append(text_el(732, 144, "Re-solves from scratch", fill=pal.ink, size=10.5, weight=600))
    parts.append(text_el(732, 159, "in a clean temp store,", fill=pal.muted, size=10))
    parts.append(text_el(732, 173, "compares every QoI", fill=pal.muted, size=10))
    parts.append(text_el(732, 187, "within --tolerance.", fill=pal.muted, size=10))
    parts.append(text_el(732, 206, "Exit 0 only if all match.", fill=pal.ok, size=10, weight=700))

    # Bottom deviations strip
    parts.append(
        rect(24, 236, 872, 46, fill=pal.panel_alt, stroke=pal.warn, stroke_width=1.2, rx=6)
    )
    parts.append(
        badge(
            38,
            249,
            "deviations",
            fill=pal.panel,
            text_fill=pal.warn,
            stroke=pal.warn,
            width=90,
            height=20,
            size=10,
        )
    )
    parts.append(
        text_el(
            140,
            255,
            (
                "Every switch set away from the validated ePNP-NS baseline (e.g. "
                "classical PNP-NS, stabilisation, exclusion shell) is recorded"
            ),
            fill=pal.ink,
            size=10.5,
            weight=600,
        )
    )
    parts.append(
        text_el(
            140,
            271,
            (
                "in manifest.json alongside its validated default — never an error, "
                "always transparent so altered models are never conflated."
            ),
            fill=pal.muted,
            size=10,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Provenance lifecycle from case file and inputs through "
            "content-hashed artefacts and manifest to nanopnp reproduce"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_workbench_layout(pal: FigurePalette) -> str:
    """Render Figure 12: five-region workbench UI layout schematic with keyboard shortcuts."""
    w, h = 920, 440
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(24, 30, "Browser workbench workspace layout", fill=pal.ink, size=15, weight=700),
        text_el(
            24,
            48,
            (
                "Five coordinated regions over the nanopnp Python engine; every "
                "shortcut can be rebound in Settings (Ctrl+Alt+S)."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Outer browser window frame (x=24..896, y=64..418)
    parts.append(rect(24, 64, 872, 354, fill=pal.bg, stroke=pal.border, stroke_width=1.4, rx=8))

    # Top bar (y=64..98)
    parts.append(
        rect(24, 64, 872, 34, fill=pal.panel_alt, stroke=pal.border, stroke_width=1.2, rx=8)
    )
    parts.append(
        text_el(
            40, 85, "Top bar:  File · Edit · View · Go · Help", fill=pal.ink, size=11, weight=600
        )
    )
    parts.append(
        badge(
            330,
            71,
            "Active project",
            fill=pal.panel,
            text_fill=pal.muted,
            stroke=pal.line,
            width=104,
            height=20,
            size=9.5,
            mono=False,
        )
    )
    parts.append(
        badge(
            446,
            71,
            "\u25c6 3 changed",
            fill=pal.panel,
            text_fill=pal.teal,
            stroke=pal.teal,
            width=82,
            height=20,
            size=9.5,
            mono=False,
        )
    )
    parts.append(
        badge(
            714,
            71,
            "Commands  Ctrl+K",
            fill=pal.sel,
            text_fill=pal.accent,
            stroke=pal.accent,
            width=168,
            height=20,
            size=9.5,
        )
    )

    # Suite bar (far left, x=32..118, y=106..410)
    parts.append(rect(32, 106, 88, 304, fill=pal.panel, stroke=pal.accent, stroke_width=1.3, rx=6))
    parts.append(
        text_el(76, 124, "1. Suite bar", fill=pal.accent, size=10, weight=700, anchor="middle")
    )
    parts.append(
        text_el(76, 137, "Ctrl+Alt+0..6", fill=pal.muted, size=8.5, anchor="middle", mono=True)
    )
    suites = [
        ("0 Library", False),
        ("1 Molecular", False),
        ("2 Meso", False),
        ("3 Continuum", True),
        ("4 Physics", False),
        ("5 Study", False),
        ("6 Analysis", False),
        ("+ Plugins", False),
    ]
    for idx, (sname, active) in enumerate(suites):
        sy = 148 + idx * 31
        parts.append(
            rect(
                40,
                sy,
                72,
                25,
                fill=pal.sel if active else pal.panel_alt,
                stroke=pal.accent if active else pal.line,
                stroke_width=1.2 if active else 0.9,
                rx=4,
            )
        )
        parts.append(
            text_el(
                76,
                sy + 16,
                sname,
                fill=pal.accent if active else pal.ink,
                size=9.5,
                weight=700 if active else 500,
                anchor="middle",
            )
        )

    # Project tree (x=128..296, y=106..312)
    parts.append(rect(128, 106, 168, 206, fill=pal.panel, stroke=pal.teal, stroke_width=1.3, rx=6))
    parts.append(text_el(140, 125, "2. Project tree", fill=pal.teal, size=10.5, weight=700))
    parts.append(
        badge(
            240,
            111,
            "Ctrl+B",
            fill=pal.panel_alt,
            text_fill=pal.muted,
            stroke=pal.line,
            width=48,
            height=18,
            size=8.5,
        )
    )
    tree_rows = [
        (0, "Project map", pal.ink, True),
        (1, "Study: ClyA 1 M", pal.ink, True),
        (2, "Molecular ✓", pal.ok, False),
        (2, "Continuum ✓ ◆", pal.teal, False),
        (2, "Physics ✓", pal.ok, False),
        (2, "Runs (12)", pal.ink, False),
        (2, "Results", pal.ink, False),
        (1, "In no study (2)", pal.muted, False),
    ]
    for idx, (indent, label, col, bold) in enumerate(tree_rows):
        ty = 148 + idx * 20
        parts.append(
            text_el(140 + indent * 11, ty, label, fill=col, size=9.5, weight=700 if bold else 500)
        )

    # Properties pane (x=304..500, y=106..312)
    parts.append(
        rect(304, 106, 196, 206, fill=pal.panel, stroke=pal.ion_pos, stroke_width=1.3, rx=6)
    )
    parts.append(text_el(316, 125, "3. Properties pane", fill=pal.ion_pos, size=10.5, weight=700))
    parts.append(text_el(316, 144, "Tool settings, units & resets", fill=pal.muted, size=9.5))
    props = [
        ("Mesher", "Netgen"),
        ("wall_h_nm", "auto"),
        ("size_scale", "0.5  ◆"),
        ("Quality gate", "Passed ✓"),
    ]
    for idx, (k, v) in enumerate(props):
        py = 158 + idx * 32
        parts.append(
            rect(316, py, 172, 25, fill=pal.panel_alt, stroke=pal.line, stroke_width=0.9, rx=4)
        )
        parts.append(text_el(324, py + 16, k, fill=pal.muted, size=9.5))
        parts.append(
            text_el(
                480,
                py + 16,
                v,
                fill=pal.ok if "Passed" in v else pal.ink,
                size=9.5,
                weight=600,
                anchor="end",
                mono=True,
            )
        )

    # View area (x=508..888, y=106..312)
    parts.append(
        rect(508, 106, 380, 206, fill=pal.panel, stroke=pal.accent, stroke_width=1.3, rx=6)
    )
    parts.append(
        text_el(
            520, 125, "4. View area (tabbed & splittable)", fill=pal.accent, size=10.5, weight=700
        )
    )
    parts.append(
        badge(
            826,
            111,
            "Ctrl+\\",
            fill=pal.panel_alt,
            text_fill=pal.muted,
            stroke=pal.line,
            width=52,
            height=18,
            size=8.5,
        )
    )
    # Two split panes inside view area
    parts.append(rect(520, 138, 174, 162, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=5))
    parts.append(
        text_el(607, 156, "Mesh / (r, z) map", fill=pal.ink, size=10, weight=600, anchor="middle")
    )
    parts.append(
        rect(546, 170, 122, 114, fill=pal.fluid_fill, stroke=pal.teal, stroke_width=1.0, rx=4)
    )
    parts.append(text_el(607, 232, "Interactive canvas", fill=pal.teal, size=9.5, anchor="middle"))

    parts.append(rect(702, 138, 174, 162, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=5))
    parts.append(
        text_el(789, 156, "Plot / Table / 3D", fill=pal.ink, size=10, weight=600, anchor="middle")
    )
    parts.append(rect(720, 170, 138, 114, fill=pal.panel, stroke=pal.line, stroke_width=1.0, rx=4))
    parts.append(
        path_el("M732,268 L758,246 L786,222 L814,196 L844,182", stroke=pal.accent, width=2.0)
    )
    parts.append(text_el(789, 278, "Synced with tree", fill=pal.muted, size=9, anchor="middle"))

    # Bottom panel (x=128..888, y=320..410)
    parts.append(rect(128, 320, 760, 90, fill=pal.panel, stroke=pal.border, stroke_width=1.3, rx=6))
    parts.append(text_el(140, 339, "5. Bottom panel", fill=pal.ink, size=10.5, weight=700))
    parts.append(
        badge(
            244,
            325,
            "Ctrl+J",
            fill=pal.panel_alt,
            text_fill=pal.muted,
            stroke=pal.line,
            width=52,
            height=18,
            size=8.5,
        )
    )
    btabs = [
        "Queue",
        "Log",
        "Problems",
        "Changed values",
        "Console",
    ]
    tx = 140.0
    for idx, tab in enumerate(btabs):
        tw = 112.0 if tab == "Changed values" else 96.0
        parts.append(
            rect(
                tx,
                350,
                tw,
                22,
                fill=pal.sel if idx == 0 else pal.panel_alt,
                stroke=pal.accent if idx == 0 else pal.line,
                stroke_width=1.0,
                rx=4,
            )
        )
        parts.append(
            text_el(
                tx + tw / 2,
                365,
                tab,
                fill=pal.accent if idx == 0 else pal.muted,
                size=9.5,
                weight=600 if idx == 0 else 500,
                anchor="middle",
            )
        )
        tx += tw + 8.0
    parts.append(
        text_el(
            140,
            396,
            (
                "Queued runs, the log, problems, changed values, and a Python console on the "
                "open project; suites and plugins can add tabs."
            ),
            fill=pal.muted,
            size=9.5,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title="Five-region layout of the nanopnp browser workbench with keyboard shortcuts",
        defs="",
        body="\n".join(parts),
    )
