"""Workflow and architectural SVG figures (pipeline, entry points, sweeps, provenance, UI)."""

from __future__ import annotations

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


def render_pipeline_overview(pal: FigurePalette) -> str:
    """Render Figure 1: end-to-end 12-stage pipeline, entry points, caching, and gates."""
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

    # Entry points banner row (y=64..104) with orthogonal connectors landing dead-centre
    # on stage 1 (x=93), stage 5 (x=738), and stage 6 (x=867).
    entries = [
        (
            24,
            220,
            "structure: (PDB / mmCIF / MD)",
            "Starts at stage 1",
            pal.accent,
            f"{p}-arr-acc",
            93.0,
        ),
        (
            508,
            184,
            "inputs.profile",
            "Starts at stage 5 (region)",
            pal.teal,
            f"{p}-arr-teal",
            738.0,
        ),
        (
            708,
            228,
            "inputs.mesh  or  geometry.pore",
            "Starts at stage 6 (mesh)",
            pal.ion_pos,
            f"{p}-arr-blue",
            867.0,
        ),
    ]
    for ex, ew, label, sub, col, marker, tx in entries:
        parts.append(rect(ex, 64, ew, 40, fill=pal.panel_alt, stroke=col, stroke_width=1.3, rx=6))
        parts.append(
            text_el(
                ex + ew / 2, 81, label, fill=col, size=10.5, weight=600, anchor="middle", mono=True
            )
        )
        parts.append(
            text_el(ex + ew / 2, 96, sub, fill=pal.muted, size=9.5, weight=400, anchor="middle")
        )
        sx = ex + ew / 2
        parts.append(
            path_el(
                f"M{fmt(sx)},104 L{fmt(sx)},115 L{fmt(tx)},115 L{fmt(tx)},146",
                stroke=col,
                width=1.5,
                marker_end=marker,
            )
        )

    # Row 1: Geometry & Meshing (stages 1..6 + protonation) y=124..202
    parts.append(rect(24, 124, 912, 78, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(
        text_el(
            112,
            141,
            "GEOMETRY & STRUCTURE PIPELINE (stages 1\u20136)",
            fill=pal.muted,
            size=9.5,
            weight=700,
        )
    )

    row1 = [
        ("1", "structure", "align Cₙ axis", False),
        ("7a", "protonation", "PDB2PQR / pH", False),
        ("2", "density", "3D Gaussian", False),
        ("3", "symmetry", "(r, z) avg", False),
        ("4", "contour", "pore profile", True),
        ("5", "region", "membrane + res", True),
        ("6", "mesh", "Netgen / Gmsh", True),
    ]
    bx = 36.0
    bw = 114.0
    gap = 15.0
    for idx, (num, name, desc, gated) in enumerate(row1):
        stroke = pal.accent if idx < 4 else pal.teal
        parts.append(rect(bx, 149, bw, 44, fill=pal.panel, stroke=stroke, stroke_width=1.3, rx=6))
        parts.append(
            text_el(bx + 8, 165, f"{num}. {name}", fill=pal.ink, size=10.5, weight=700, mono=True)
        )
        parts.append(text_el(bx + 8, 182, desc, fill=pal.muted, size=9.5))
        if gated:
            parts.append(circle_el(bx + bw - 10, 159, 4.2, fill=pal.err))
        if idx < len(row1) - 1:
            parts.append(
                line_el(
                    bx + bw,
                    171,
                    bx + bw + gap - 2,
                    171,
                    stroke=pal.muted,
                    width=1.4,
                    marker_end=f"{p}-arr",
                )
            )
        bx += bw + gap

    # Connector from stage 6 down to Row 2
    parts.append(
        path_el(
            "M892,193 L892,211 L92,211 L92,226",
            stroke=pal.muted,
            width=1.4,
            marker_end=f"{p}-arr",
        )
    )

    # Row 2: Physics, Solve & Post-processing (stages 7b..12) y=220..298
    parts.append(rect(24, 220, 912, 78, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(
        text_el(
            36,
            237,
            "PHYSICS, SOLVER & ANALYSIS PIPELINE (stages 7\u201312)",
            fill=pal.muted,
            size=9.5,
            weight=700,
        )
    )

    row2 = [
        ("7b", "charge", "deposition + χ", True),
        ("8", "materials", "ePNP-NS fits", False),
        ("9", "case", "resolved YAML", False),
        ("10", "solve", "continuation", True),
        ("11", "qoi", "I, G, t₊, EOF", True),
        ("12", "report", "XDMF / VTU", False),
    ]
    bx2 = 36.0
    bw2 = 134.0
    gap2 = 17.0
    for idx, (num, name, desc, gated) in enumerate(row2):
        stroke = pal.ion_pos if idx < 3 else pal.ok
        parts.append(rect(bx2, 245, bw2, 44, fill=pal.panel, stroke=stroke, stroke_width=1.3, rx=6))
        parts.append(
            text_el(bx2 + 8, 261, f"{num}. {name}", fill=pal.ink, size=10.5, weight=700, mono=True)
        )
        parts.append(text_el(bx2 + 8, 278, desc, fill=pal.muted, size=9.5))
        if gated:
            parts.append(circle_el(bx2 + bw2 - 10, 255, 4.2, fill=pal.err))
        if idx < len(row2) - 1:
            parts.append(
                line_el(
                    bx2 + bw2,
                    267,
                    bx2 + bw2 + gap2 - 2,
                    267,
                    stroke=pal.muted,
                    width=1.4,
                    marker_end=f"{p}-arr",
                )
            )
        bx2 += bw2 + gap2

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
                "Switch freely between interactive exploration, cluster sweeps, and scripted "
                "Python — all read and write the same store and manifests."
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
        (42, 192, "Case & project schema", "nanopnp/case/v0.8"),
        (250, 192, "Content-hashed store", "Automatic stage reuse"),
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
            "Python API—sharing one solver core and artefact store"
        ),
        defs=defs,
        body="\n".join(parts),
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
            86,
            "2D parameter grid: warm-start waves from origin",
            fill=pal.ink,
            size=12.5,
            weight=700,
        )
    )

    # Axes labels
    xs = [125.0, 235.0, 345.0, 455.0]
    ys = [265.0, 195.0, 125.0]
    bias_labels = ["\u2212100 mV", "\u221250 mV", "+50 mV", "+100 mV"]
    salt_labels = ["0.1 M", "0.5 M", "1.0 M"]

    for i, lbl in enumerate(bias_labels):
        parts.append(text_el(xs[i], 312, lbl, fill=pal.muted, size=10, anchor="middle", mono=True))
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

    for j, lbl in enumerate(salt_labels):
        parts.append(text_el(76, ys[j] + 4, lbl, fill=pal.muted, size=10, anchor="end", mono=True))
    parts.append(text_el(40, 108, "salt", fill=pal.ink, size=10, weight=600, mono=True))

    # Origin at (i=2, j=0) => (+50 mV, 0.1 M)
    wave_colours = {
        0: pal.accent,
        1: pal.teal,
        2: pal.ion_pos,
        3: pal.ok,
    }
    # Parent edges (parent -> child)
    edges = [
        ((2, 0), (1, 0), False),
        ((2, 0), (3, 0), False),
        ((2, 0), (2, 1), False),
        ((1, 0), (0, 0), False),
        ((1, 0), (1, 1), False),
        ((3, 0), (3, 1), True),  # demonstrate failed parent -> cold fallback
        ((2, 1), (2, 2), False),
        ((1, 1), (0, 1), False),
        ((1, 1), (1, 2), False),
        ((3, 1), (3, 2), False),
        ((0, 1), (0, 2), False),
    ]
    r_node = 18.0
    for (pi, pj), (ci, cj), is_fallback in edges:
        x1, y1 = xs[pi], ys[pj]
        x2, y2 = xs[ci], ys[cj]
        dx, dy = x2 - x1, y2 - y1
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * (r_node + 2), y1 + uy * (r_node + 2)
        ex, ey = x2 - ux * (r_node + 4), y2 - uy * (r_node + 4)
        if is_fallback:
            parts.append(
                line_el(
                    sx,
                    sy,
                    ex,
                    ey,
                    stroke=pal.warn,
                    width=1.6,
                    dash="4 3",
                    marker_end=f"{p}-arr-warn",
                )
            )
        else:
            parts.append(
                line_el(sx, sy, ex, ey, stroke=pal.accent, width=1.5, marker_end=f"{p}-arr")
            )

    # Draw grid nodes
    for i in range(4):
        for j in range(3):
            wave = abs(i - 2) + abs(j - 0)
            col = wave_colours[min(wave, 3)]
            cx, cy = xs[i], ys[j]
            is_failed = (i, j) == (3, 0)
            stroke = pal.err if is_failed else col
            fill = pal.sel if wave == 0 else pal.panel
            parts.append(
                circle_el(cx, cy, r_node, fill=fill, stroke=stroke, width=2.0 if wave == 0 else 1.5)
            )
            lbl = "W0" if wave == 0 else f"W{wave}"
            parts.append(
                text_el(
                    cx,
                    cy + 4,
                    lbl,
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
    parts.append(text_el(600, 86, "Warm-start barriers", fill=pal.ink, size=12.5, weight=700))
    parts.append(
        text_el(600, 104, "Independent trees start across barrier axes:", fill=pal.muted, size=10.5)
    )

    # Barrier boxes
    parts.append(rect(600, 118, 280, 68, fill=pal.panel, stroke=pal.teal, stroke_width=1.3, rx=6))
    parts.append(
        text_el(
            612,
            136,
            "Tree A  (stabilisation: none)",
            fill=pal.teal,
            size=10.5,
            weight=700,
            mono=True,
        )
    )
    parts.append(circle_el(628, 162, 11, fill=pal.sel, stroke=pal.teal, width=1.5))
    parts.append(
        text_el(628, 166, "W0", fill=pal.teal, size=9, weight=700, anchor="middle", mono=True)
    )
    parts.append(
        line_el(641, 162, 680, 162, stroke=pal.teal, width=1.4, marker_end=f"{p}-arr-teal")
    )
    parts.append(circle_el(694, 162, 11, fill=pal.panel, stroke=pal.teal, width=1.4))
    parts.append(
        text_el(694, 166, "W1", fill=pal.teal, size=9, weight=700, anchor="middle", mono=True)
    )
    parts.append(
        line_el(707, 162, 746, 162, stroke=pal.teal, width=1.4, marker_end=f"{p}-arr-teal")
    )
    parts.append(circle_el(760, 162, 11, fill=pal.panel, stroke=pal.teal, width=1.4))
    parts.append(
        text_el(760, 166, "W2", fill=pal.teal, size=9, weight=700, anchor="middle", mono=True)
    )

    # Dashed barrier line
    parts.append(line_el(600, 202, 880, 202, stroke=pal.err, width=1.6, dash="5 4"))
    parts.append(
        badge(
            672,
            192,
            "NO WARM START ACROSS",
            fill=pal.panel,
            text_fill=pal.err,
            stroke=pal.err,
            width=138,
            height=20,
            size=8.5,
        )
    )

    parts.append(
        rect(600, 218, 280, 68, fill=pal.panel, stroke=pal.ion_pos, stroke_width=1.3, rx=6)
    )
    parts.append(
        text_el(
            612,
            236,
            "Tree B  (stabilisation: supg)",
            fill=pal.ion_pos,
            size=10.5,
            weight=700,
            mono=True,
        )
    )
    parts.append(circle_el(628, 262, 11, fill=pal.sel, stroke=pal.ion_pos, width=1.5))
    parts.append(
        text_el(628, 266, "W0", fill=pal.ion_pos, size=9, weight=700, anchor="middle", mono=True)
    )
    parts.append(
        line_el(641, 262, 680, 262, stroke=pal.ion_pos, width=1.4, marker_end=f"{p}-arr-blue")
    )
    parts.append(circle_el(694, 262, 11, fill=pal.panel, stroke=pal.ion_pos, width=1.4))
    parts.append(
        text_el(694, 266, "W1", fill=pal.ion_pos, size=9, weight=700, anchor="middle", mono=True)
    )
    parts.append(
        line_el(707, 262, 746, 262, stroke=pal.ion_pos, width=1.4, marker_end=f"{p}-arr-blue")
    )
    parts.append(circle_el(760, 262, 11, fill=pal.panel, stroke=pal.ion_pos, width=1.4))
    parts.append(
        text_el(760, 266, "W2", fill=pal.ion_pos, size=9, weight=700, anchor="middle", mono=True)
    )

    # Barrier axis list
    parts.append(
        text_el(600, 308, "Barrier axes: mesh, element order, model,", fill=pal.muted, size=9.5)
    )
    parts.append(
        text_el(600, 322, "stabilisation, flow switch, ground, and", fill=pal.muted, size=9.5)
    )
    parts.append(
        text_el(600, 336, "protonation changes that move the mesh.", fill=pal.muted, size=9.5)
    )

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
                "Every run archives the exact inputs, software environment, and deviations "
                "needed for nanopnp reproduce to verify it from scratch."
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
        ["case.yaml (v0.8)", "PDB / profile / mesh", "corrections/*.yaml", "PQR / field files"]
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
            "3 modified",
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
            "Command palette  Ctrl+K",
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
        ("wall_h_nm", "auto (λ_D)"),
        ("size_scale", "1.0  ◆"),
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
        "Run queue",
        "Live log",
        "Problems",
        "Modified values",
        "Plugin tabs",
        "Python console",
    ]
    tx = 140.0
    for idx, tab in enumerate(btabs):
        tw = 96.0 if idx < 5 else 112.0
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
                "Active runs, validation diagnostics, modified-setting diffs, and live "
                "Python/IPython console attached to the open project."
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
