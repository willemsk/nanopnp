"""Geometry, charge-deposition, and mesh-grading SVG figures (Figures 5, 6, 7)."""

from __future__ import annotations

import math

from _figures.common import (
    FigurePalette,
    arrow_marker,
    badge,
    canvas_frame,
    circle_el,
    fmt,
    line_el,
    path_el,
    polyline_d,
    rect,
    svg_doc,
    text_el,
)
from nanopnp.charge.fields import CONSERVATION_TOL
from nanopnp.io.case import Contour, Density, Smearing
from nanopnp.mesh.sizing import DEBYE_FRACTION, SIZES, WALL_CEILING_NM


def render_structure_to_mesh(pal: FigurePalette) -> str:
    """Render Figure 5: transformation from protein structure to graded FEM mesh."""
    w, h = 960, 280
    p = f"np-structure-to-mesh-{pal.name}"
    defs = arrow_marker(f"{p}-arr", pal.muted, size=7.0)
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "From an aligned protein structure to a graded 2D-axisymmetric mesh",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Stages 1\u20136, with stage 7's protonation (7a) after stage 1, turn a PDB/mmCIF "
                "ensemble into a quality-gated mesh; each stage caches its artefact."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    stages = [
        ("1. structure", "Align Cₙ axis to r = 0", pal.accent),
        ("7a. protonation", "Charges and radii", pal.accent),
        ("2. density", "3D Gaussian vdW map", pal.accent),
        ("3. symmetry", "Azimuthal (r, z) avg", pal.accent),
        ("4. contour", "Isolevel & Taubin", pal.teal),
        ("5. region", "Membrane + reservoirs", pal.teal),
        ("6. mesh", "Graded FEM + gates", pal.ion_pos),
    ]
    cw = 119.0
    gap = 13.0
    x = 24.0
    for idx, (title, sub, col) in enumerate(stages):
        parts.append(rect(x, 66, cw, 192, fill=pal.bg, stroke=col, stroke_width=1.2, rx=7))
        key = title.split(". ")[1]
        parts.append(
            text_el(
                x + cw / 2, 85, title, fill=col, size=10.5, weight=700, anchor="middle", mono=True
            )
        )
        parts.append(text_el(x + cw / 2, 100, sub, fill=pal.muted, size=9.2, anchor="middle"))

        # Visual thumbnail box (y=110..216)
        vx, vy, vw, vh = x + 8, 110, cw - 16, 106
        parts.append(rect(vx, vy, vw, vh, fill=pal.panel, stroke=pal.line, stroke_width=0.9, rx=5))
        cx, cy = vx + vw / 2, vy + vh / 2

        if key == "structure":
            # Ring of C_n subunit beads around z-axis
            parts.append(
                line_el(cx, vy + 8, cx, vy + vh - 18, stroke=pal.muted, width=1.0, dash="3 2")
            )
            for k in range(12):
                ang = 2 * math.pi * k / 12.0
                bx = cx + 30 * math.cos(ang)
                by = cy + 20 * math.sin(ang)
                parts.append(
                    circle_el(
                        bx,
                        by,
                        5.2,
                        fill=pal.accent,
                        fill_opacity=0.25,
                        stroke=pal.accent,
                        width=1.1,
                    )
                )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "PDB / MD",
                    fill=pal.muted,
                    size=8.5,
                    anchor="middle",
                    mono=True,
                )
            )
        elif key == "protonation":
            # Titrated atoms: signed charges on a short chain
            for k, sign in enumerate(("+", "\u2212", "\u2212", "+")):
                px, py = cx - 27 + 18 * k, cy - 8 + (12 if k % 2 else -6)
                col_q = pal.ion_pos if sign == "+" else pal.ion_neg
                parts.append(circle_el(px, py, 8, fill=pal.panel, stroke=col_q, width=1.4))
                parts.append(
                    text_el(px, py + 3.5, sign, fill=col_q, size=10, weight=700, anchor="middle")
                )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "PDB2PQR at pH",
                    fill=pal.muted,
                    size=8.5,
                    anchor="middle",
                    mono=True,
                )
            )
        elif key == "density":
            # 3D Gaussian density clouds
            for dx, dy, rad in [(-18, -14, 16), (18, -14, 16), (-14, 14, 14), (14, 14, 14)]:
                parts.append(circle_el(cx + dx, cy + dy, rad, fill=pal.accent, fill_opacity=0.14))
                parts.append(
                    circle_el(cx + dx, cy + dy, rad * 0.55, fill=pal.accent, fill_opacity=0.28)
                )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "\u03c1(x, y, z) ∈ [0, 1]",
                    fill=pal.muted,
                    size=8.2,
                    anchor="middle",
                    mono=True,
                )
            )
        elif key == "symmetry":
            # 2D (r, z) heatmap cells
            parts.append(
                line_el(
                    vx + 16, vy + 10, vx + 16, vy + vh - 18, stroke=pal.ink, width=1.1, dash="3 2"
                )
            )
            for row in range(5):
                for col_i in range(4):
                    op = (
                        0.08
                        + 0.16 * (1 if 1 <= col_i <= 2 else 0)
                        + 0.08 * (1 if 1 <= row <= 3 else 0)
                    )
                    parts.append(
                        rect(
                            vx + 22 + col_i * 19,
                            vy + 14 + row * 14,
                            17,
                            12,
                            fill=pal.accent,
                            rx=1,
                            opacity=op,
                        )
                    )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "2D \u03c1(r, z)",
                    fill=pal.muted,
                    size=8.5,
                    anchor="middle",
                    mono=True,
                )
            )
        elif key == "contour":
            # Conditioned closed pore polygon
            parts.append(
                line_el(
                    vx + 18, vy + 10, vx + 18, vy + vh - 18, stroke=pal.ink, width=1.1, dash="3 2"
                )
            )
            poly = [
                (vx + 46, vy + 16),
                (vx + 42, vy + 42),
                (vx + 36, vy + 66),
                (vx + 42, vy + 84),
                (vx + 62, vy + 84),
                (vx + 70, vy + 56),
                (vx + 82, vy + 24),
                (vx + 68, vy + 14),
            ]
            parts.append(
                path_el(
                    polyline_d(poly, close=True), fill=pal.protein_fill, stroke=pal.teal, width=1.8
                )
            )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    f"isolevel {Contour().isolevel:g}",
                    fill=pal.muted,
                    size=8.5,
                    anchor="middle",
                    mono=True,
                )
            )
        elif key == "region":
            # Membrane + semicircular reservoir + protein
            ax_x = vx + 18
            mid_y = vy + 54
            parts.append(
                path_el(
                    f"M{fmt(ax_x)},{fmt(mid_y - 38)} A38,38 0 0,1 {fmt(ax_x)},{fmt(mid_y + 38)} Z",
                    fill=pal.fluid_fill,
                    stroke=pal.ion_pos,
                    width=1.2,
                )
            )
            parts.append(rect(ax_x + 22, mid_y - 8, 16, 16, fill=pal.membrane, rx=0, opacity=0.45))
            parts.append(
                rect(
                    ax_x + 12,
                    mid_y - 20,
                    12,
                    34,
                    fill=pal.protein_fill,
                    stroke=pal.teal,
                    stroke_width=1.2,
                    rx=3,
                )
            )
            parts.append(
                line_el(ax_x, vy + 10, ax_x, vy + vh - 16, stroke=pal.ink, width=1.1, dash="3 2")
            )
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "z_mem → 0",
                    fill=pal.muted,
                    size=8.5,
                    anchor="middle",
                    mono=True,
                )
            )
        else:
            # Triangular mesh lines inside region
            ax_x = vx + 18
            mid_y = vy + 48
            parts.append(
                path_el(
                    f"M{fmt(ax_x)},{fmt(mid_y - 33)} A33,33 0 0,1 {fmt(ax_x)},{fmt(mid_y + 33)} Z",
                    fill=pal.fluid_fill,
                    stroke=pal.ion_pos,
                    width=1.2,
                )
            )
            mesh_lines = [
                (ax_x, mid_y - 33, ax_x + 21, mid_y - 21),
                (ax_x, mid_y - 14, ax_x + 21, mid_y - 21),
                (ax_x, mid_y - 14, ax_x + 30, mid_y),
                (ax_x, mid_y + 14, ax_x + 30, mid_y),
                (ax_x, mid_y + 33, ax_x + 21, mid_y + 21),
                (ax_x + 12, mid_y - 18, ax_x + 12, mid_y + 18),
                (ax_x + 12, mid_y, ax_x + 30, mid_y),
            ]
            for x1, y1, x2, y2 in mesh_lines:
                parts.append(line_el(x1, y1, x2, y2, stroke=pal.ion_pos, width=0.8, opacity=0.75))
            parts.append(
                text_el(
                    cx,
                    vy + vh - 6,
                    "SICN / wall_h ✓",
                    fill=pal.ok,
                    size=8.5,
                    weight=600,
                    anchor="middle",
                    mono=True,
                )
            )

        # Bottom micro-label inside each stage card
        foot = {
            "structure": "Cₙ / cavity",
            "protonation": "or inputs.pqr",
            "density": f"grid {Density().grid_spacing_nm:g} nm",
            "symmetry": "variance check",
            "contour": "profile v0.5",
            "region": "junction gate",
            "mesh": "Netgen / Gmsh",
        }[key]
        parts.append(
            text_el(x + cw / 2, 242, foot, fill=pal.muted, size=9.2, anchor="middle", mono=True)
        )

        if idx < len(stages) - 1:
            parts.append(
                line_el(
                    x + cw,
                    162,
                    x + cw + gap - 2,
                    162,
                    stroke=pal.muted,
                    width=1.4,
                    marker_end=f"{p}-arr",
                )
            )
        x += cw + gap

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Transformation from an aligned protein structure to "
            "a graded 2D-axisymmetric finite-element mesh"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_charge_deposition(pal: FigurePalette) -> str:
    """Render Figure 6: atomic charge smearing, FEM projection, and conservation checks."""
    w, h = 940, 380
    p = f"np-charge-deposition-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.muted, size=7.5),
            arrow_marker(f"{p}-arr-acc", pal.accent, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "From protonated atoms to conserved finite-element fixed charge",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Weighted element projection integrates every atom onto the FEM basis "
                "without quadrature aliasing and verifies per-plane conservation."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Top row: 4-step deposition pipeline (y=66..196)
    steps = [
        (
            24,
            198,
            "1. Protonation",
            "PDB2PQR / PROPKA at pH",
            "Atomic charges q_k, radii r_k",
            pal.accent,
        ),
        (
            252,
            206,
            "2. Azimuthal smearing",
            "3D Gaussian (sharpness \u00d7 r_k)",
            "Closed-form (r, z) average",
            pal.accent,
        ),
        (
            488,
            206,
            "3. Export lattice",
            f"Fine (r, z) grid ({Smearing().grid_spacing_nm:g} nm)",
            "Scaled per atom to conserve Q_net",
            pal.teal,
        ),
        (
            724,
            192,
            "4. FEM projection",
            "Weighted element integral",
            "Exact charge per triangle",
            pal.ok,
        ),
    ]
    for idx, (sx, sw, title, sub1, sub2, col) in enumerate(steps):
        parts.append(rect(sx, 66, sw, 118, fill=pal.bg, stroke=col, stroke_width=1.3, rx=7))
        parts.append(text_el(sx + 12, 86, title, fill=col, size=11, weight=700))
        parts.append(text_el(sx + 12, 102, sub1, fill=pal.ink, size=9.8, weight=500))
        parts.append(text_el(sx + 12, 116, sub2, fill=pal.muted, size=9.3))

        # Mini illustration in bottom half of each card (y=126..174)
        mx, my, mw, mh = sx + 12, 126, sw - 24, 48
        parts.append(rect(mx, my, mw, mh, fill=pal.panel, stroke=pal.line, stroke_width=0.9, rx=4))
        if idx == 0:
            for cx, cy, sign, scol in [
                (mx + 34, my + 24, "+", pal.ion_pos),
                (mx + 74, my + 16, "\u2212", pal.ion_neg),
                (mx + 112, my + 30, "\u2212", pal.ion_neg),
                (mx + 144, my + 20, "+", pal.ion_pos),
            ]:
                parts.append(circle_el(cx, cy, 8, fill=pal.panel, stroke=scol, width=1.4))
                parts.append(
                    text_el(cx, cy + 3.5, sign, fill=scol, size=10, weight=700, anchor="middle")
                )
        elif idx == 1:
            for cx, cy, scol in [
                (mx + 46, my + 24, pal.ion_pos),
                (mx + 96, my + 24, pal.ion_neg),
                (mx + 142, my + 24, pal.ion_neg),
            ]:
                parts.append(circle_el(cx, cy, 17, fill=scol, fill_opacity=0.14))
                parts.append(circle_el(cx, cy, 9, fill=scol, fill_opacity=0.28))
                parts.append(circle_el(cx, cy, 3, fill=scol))
        elif idx == 2:
            for gx in range(10):
                parts.append(
                    line_el(
                        mx + 10 + gx * 17,
                        my + 4,
                        mx + 10 + gx * 17,
                        my + mh - 4,
                        stroke=pal.line,
                        width=0.8,
                    )
                )
            for gy in range(4):
                parts.append(
                    line_el(
                        mx + 6,
                        my + 8 + gy * 11,
                        mx + mw - 6,
                        my + 8 + gy * 11,
                        stroke=pal.line,
                        width=0.8,
                    )
                )
            parts.append(circle_el(mx + 61, my + 19, 6, fill=pal.ion_pos, fill_opacity=0.45))
            parts.append(circle_el(mx + 112, my + 30, 7, fill=pal.ion_neg, fill_opacity=0.45))
        else:
            # FEM triangles with integrated charge label clear below
            tri = [(mx + 14, my + 29), (mx + 74, my + 5), (mx + 134, my + 29), (mx + 158, my + 9)]
            parts.append(
                path_el(polyline_d(tri[:3], close=True), fill=pal.sel, stroke=pal.ok, width=1.3)
            )
            parts.append(
                path_el(
                    polyline_d([tri[1], tri[2], tri[3]], close=True),
                    fill=pal.fluid_fill,
                    stroke=pal.ok,
                    width=1.3,
                )
            )
            parts.append(
                text_el(
                    mx + mw / 2,
                    my + 43,
                    "∫ \u03c1 dΩ exact",
                    fill=pal.ok,
                    size=9,
                    weight=700,
                    anchor="middle",
                    mono=True,
                )
            )

        if idx < len(steps) - 1:
            parts.append(
                line_el(
                    sx + sw,
                    125,
                    sx + sw + 28,
                    125,
                    stroke=pal.muted,
                    width=1.5,
                    marker_end=f"{p}-arr",
                )
            )

    # Bottom left: Why projection beats point sampling (x=24..468, y=206..360)
    parts.append(
        rect(24, 206, 444, 154, fill=pal.panel_alt, stroke=pal.line, stroke_width=1.1, rx=8)
    )
    parts.append(
        text_el(
            38,
            226,
            "Why weighted projection instead of point sampling?",
            fill=pal.ink,
            size=11.5,
            weight=700,
        )
    )

    # Oscillating charge curve vs triangle width
    ox, oy = 42.0, 274.0
    parts.append(line_el(ox, oy, ox + 196, oy, stroke=pal.border, width=1.0))
    wave_pts = [
        (ox + k * 4.0, oy - 24.0 * math.sin(k * 0.58) * math.exp(-(((k - 24) / 22.0) ** 2)))
        for k in range(50)
    ]
    parts.append(path_el(polyline_d(wave_pts), stroke=pal.accent, width=1.7))
    # Quadrature point markers missing peaks
    for qx in (ox + 36, ox + 100, ox + 164):
        parts.append(circle_el(qx, oy, 3.8, fill=pal.err))
    parts.append(
        text_el(
            ox + 98,
            316,
            "Charge detail finer than the elements",
            fill=pal.muted,
            size=9.2,
            anchor="middle",
        )
    )
    parts.append(
        text_el(
            ox + 98,
            330,
            "(schematic; dots are sample points)",
            fill=pal.muted,
            size=9.2,
            anchor="middle",
        )
    )

    parts.append(
        badge(
            258,
            240,
            "Point sampling",
            fill=pal.panel,
            text_fill=pal.err,
            stroke=pal.err,
            width=102,
            height=19,
            size=9,
        )
    )
    parts.append(text_el(258, 274, "Aliases across sign changes;", fill=pal.muted, size=9.5))
    parts.append(text_el(258, 288, "Q_net drifts with mesh/quad order.", fill=pal.muted, size=9.5))
    parts.append(
        badge(
            258,
            304,
            "Element projection",
            fill=pal.panel,
            text_fill=pal.ok,
            stroke=pal.ok,
            width=124,
            height=19,
            size=9,
        )
    )
    parts.append(
        text_el(258, 338, "Integrates every lattice node;", fill=pal.ink, size=9.5, weight=600)
    )
    parts.append(text_el(258, 352, "exact conservation at any order.", fill=pal.muted, size=9.5))

    # Bottom right: conservation checks (x=488..916, y=206..360)
    parts.append(
        rect(488, 206, 428, 154, fill=pal.panel_alt, stroke=pal.line, stroke_width=1.1, rx=8)
    )
    parts.append(
        text_el(
            502,
            226,
            "Conservation report",
            fill=pal.ink,
            size=11.5,
            weight=700,
        )
    )

    checks = [
        ("producer & consumer", f"Lattice and mesh integrals within {CONSERVATION_TOL:g} of Q_net"),
        ("quadrature_agreement", "Solve quadrature order vs higher order"),
        ("per_plane", "Cumulative charge below horizontal z-planes"),
        ("boundary_ring", "Export lattice not truncated"),
    ]
    for idx, (ck, desc) in enumerate(checks):
        cy = 254 + idx * 26
        parts.append(circle_el(510, cy - 3.5, 3.2, fill=pal.ok))
        parts.append(text_el(520, cy, ck, fill=pal.ink, size=9.5, weight=700, mono=True))
        parts.append(text_el(660, cy, desc, fill=pal.muted, size=9.3))

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Fixed-charge deposition from protonated atoms to weighted "
            "finite-element projection with conservation checks"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_mesh_grading(pal: FigurePalette) -> str:
    """Render Figure 7: multi-scale mesh sizing zones for protein pores."""
    w, h = 920, 400
    p = f"np-mesh-grading-{pal.name}"
    defs = arrow_marker(f"{p}-arr", pal.accent, size=7.0)
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Multi-scale mesh sizing zones for protein pores",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Default reference target sizes resolve the electrical double layer at "
                "the wall while keeping far-field reservoirs compact."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Left: Zoomed graded cross-section schematic (x=24..516, y=66..378)
    parts.append(rect(24, 66, 492, 312, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    x0 = 86.0
    y0 = 222.0
    radius = 138.0

    # Reservoir arc (electrolyte fills the half-disc; protein and membrane are drawn over it)
    parts.append(
        path_el(
            f"M{fmt(x0)},{fmt(y0 - radius)} "
            f"A{radius:g},{radius:g} 0 0,1 {fmt(x0)},{fmt(y0 + radius)} Z",
            fill=pal.fluid_fill,
            stroke=pal.ion_pos,
            width=2.0,
        )
    )

    # Protein cross-section; the edge (64, +16) -> (66, -16) lies against the membrane
    protein_pts = [
        (x0 + 42, y0 - 58),
        (x0 + 36, y0 - 24),
        (x0 + 26, y0 + 8),
        (x0 + 32, y0 + 44),
        (x0 + 58, y0 + 44),
        (x0 + 64, y0 + 16),
        (x0 + 66, y0 - 16),
        (x0 + 78, y0 - 44),
        (x0 + 64, y0 - 60),
    ]
    parts.append(path_el(polyline_d(protein_pts, close=True), fill=pal.protein_fill, stroke="none"))

    # Membrane, from the protein's outer face to the reservoir arc
    edge_x = x0 + math.sqrt(radius * radius - 16.0**2)
    parts.append(
        path_el(
            f"M{fmt(x0 + 66)},{fmt(y0 - 16)} L{fmt(edge_x)},{fmt(y0 - 16)} "
            f"A{radius:g},{radius:g} 0 0,1 {fmt(edge_x)},{fmt(y0 + 16)} "
            f"L{fmt(x0 + 64)},{fmt(y0 + 16)} Z",
            fill=pal.membrane,
            stroke=pal.border,
            width=1.2,
            fill_opacity=0.35,
        )
    )
    parts.append(line_el(*protein_pts[5], *protein_pts[6], stroke=pal.accent, width=1.6))

    # Fine wall-resolution boundary (wall_h_nm): every protein edge facing the electrolyte
    wall_loop = protein_pts[6:] + protein_pts[:6]
    parts.append(path_el(polyline_d(wall_loop), stroke=pal.err, width=2.8))
    # Tiny ticks indicating fine wall elements
    for wx, wy in [(x0 + 39, y0 - 44), (x0 + 33, y0 - 12), (x0 + 28, y0 + 14), (x0 + 30, y0 + 32)]:
        parts.append(line_el(wx - 7, wy, wx, wy, stroke=pal.err, width=1.1))

    # Fine axis-in-pore segment along r = 0
    parts.append(line_el(x0, y0 - 146, x0, y0 + 146, stroke=pal.ink, width=1.3, dash="6 3"))
    parts.append(line_el(x0, y0 - 58, x0, y0 + 44, stroke=pal.teal, width=3.2))

    # Direct callouts inside left box (right side of semicircle x=240..500). Each leader starts
    # on the thing it names: the arc point at 40 degrees, and the wall segment at z = -11 px.
    arc_point = (x0 + radius * math.cos(math.radians(40)), y0 - radius * math.sin(math.radians(40)))
    wall_point = (x0 + 26 + 6 * 3 / 36, y0 + 11)
    callouts = [
        (*arc_point, 272, 96, f"arc_nm: {SIZES.arc_nm:g} nm", "Outer reservoir arc", pal.ion_pos),
        (
            x0 + 96,
            y0 - 46,
            272,
            146,
            f"electrolyte_nm: {SIZES.electrolyte_nm:g} nm",
            "Whole electrolyte, lumen included",
            pal.ion_pos,
        ),
        (
            x0 + 66,
            y0 - 36,
            272,
            198,
            f"protein_nm: {SIZES.protein_nm:g} nm",
            "Fixed-charge solid domain",
            pal.accent,
        ),
        (
            *wall_point,
            272,
            252,
            "wall_h_nm: auto",
            f"min({WALL_CEILING_NM:g} nm, λ_D/{DEBYE_FRACTION:g}) \u00d7 size_scale",
            pal.err,
        ),
        (
            x0 + 2,
            y0 + 34,
            272,
            306,
            f"axis_in_pore_nm: {SIZES.axis_in_pore_nm:g} nm",
            "Symmetry axis inside pore",
            pal.teal,
        ),
    ]
    for fx, fy, tx, ty, lbl, desc, col in callouts:
        parts.append(line_el(fx, fy, tx - 6, ty - 3, stroke=col, width=1.1, dash="3 2"))
        parts.append(circle_el(fx, fy, 2.8, fill=col))
        parts.append(text_el(tx, ty, lbl, fill=col, size=10, weight=700, mono=True))
        parts.append(text_el(tx, ty + 14, desc, fill=pal.muted, size=9.2))

    parts.append(
        text_el(x0 - 8, y0 - 134, "r = 0", fill=pal.muted, size=9.5, anchor="end", mono=True)
    )

    # Right: Sizing table & convergence controls (x=536..896, y=66..378)
    parts.append(
        rect(536, 66, 360, 312, fill=pal.panel_alt, stroke=pal.line, stroke_width=1.0, rx=8)
    )
    parts.append(
        text_el(
            552,
            88,
            "Sizing controls (numerics.mesh / .sizes)",
            fill=pal.ink,
            size=11.5,
            weight=700,
        )
    )

    rows = [
        ("maxh_nm", f"{SIZES.global_nm:g} nm", "Global ceiling across all regions"),
        ("sizes.arc_nm", f"{SIZES.arc_nm:g} nm", "Cis / trans arcs and the membrane's rim"),
        (
            "sizes.electrolyte_nm",
            f"{SIZES.electrolyte_nm:g} nm",
            "Whole electrolyte domain, lumen included",
        ),
        ("sizes.protein_nm", f"{SIZES.protein_nm:g} nm", "Protein solid (resolves fixed charge)"),
        (
            "sizes.axis_in_pore_nm",
            f"{SIZES.axis_in_pore_nm:g} nm",
            "Axis inside pore (high E-field)",
        ),
        (
            "wall_h_nm",
            "auto",
            f"min({WALL_CEILING_NM:g} nm, λ_D/{DEBYE_FRACTION:g}), times size_scale",
        ),
    ]
    for idx, (key, val, desc) in enumerate(rows):
        ry = 112 + idx * 31
        parts.append(text_el(552, ry, key, fill=pal.ink, size=9.4, weight=700, mono=True))
        parts.append(
            badge(
                712,
                ry - 13,
                val,
                fill=pal.panel,
                text_fill=pal.accent,
                stroke=pal.line,
                width=68,
                height=18,
                size=9,
            )
        )
        parts.append(text_el(552, ry + 13, desc, fill=pal.muted, size=9.0))

    # size_scale callout box
    parts.append(rect(552, 304, 328, 62, fill=pal.panel, stroke=pal.teal, stroke_width=1.2, rx=6))
    parts.append(
        text_el(
            564,
            323,
            "Uniform convergence sweeps: size_scale",
            fill=pal.teal,
            size=10.5,
            weight=700,
            mono=True,
        )
    )
    parts.append(
        text_el(
            564,
            340,
            "Multiplies every target size together while keeping",
            fill=pal.muted,
            size=9.5,
        )
    )
    parts.append(
        text_el(
            564,
            354,
            "relative grading intact (e.g. 2.0 coarse → 0.5 fine).",
            fill=pal.muted,
            size=9.5,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Multi-scale mesh sizing regions across the pore wall, symmetry "
            "axis, protein, electrolyte, and reservoir arc"
        ),
        defs=defs,
        body="\n".join(parts),
    )
