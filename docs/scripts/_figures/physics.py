"""Physics and numerical-method SVG figures (domain/BCs, ePNP-NS vs PNP, dual-route I, curves)."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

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
from nanopnp.materials.models import FittedCorrection, create


def render_axisymmetric_domain(pal: FigurePalette) -> str:
    """Render Figure 2: 2D-axisymmetric (r, z) nanopore geometry, 7 domains, and 8 boundaries."""
    w, h = 920, 480
    p = f"np-axisymmetric-domain-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.ink, size=7.5),
            arrow_marker(f"{p}-arr-acc", pal.accent, size=7.5),
            arrow_marker(f"{p}-arr-teal", pal.teal, size=7.5),
            arrow_marker(f"{p}-arr-err", pal.err, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "2D-axisymmetric nanopore geometry: domains and boundaries",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "All meshes lie in the (r, z) half-plane (r ≥ 0) in nanometres, with +z "
                "pointing from trans to cis and the membrane midplane at z = 0."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Geometry coordinate centre for the semicircle diagram: axis at x0 = 130, z = 0 at y0 = 266
    x0 = 130.0
    y0 = 266.0
    r_res = 180.0  # hemispherical reservoir radius in px

    # Upper cis & lower trans quarter-discs (fluid fill)
    mem_top = y0 - 24.0
    mem_bot = y0 + 24.0
    # Upper fluid semicircle (from (x0, y0-r_res) arc to (x0+r_res, mem_top) approx)
    dy_top = mem_top - y0
    dx_arc = math.sqrt(r_res * r_res - dy_top * dy_top)
    arc_x = x0 + dx_arc

    # Fluid background (cis + lumen + trans)
    cis_d = (
        f"M{fmt(x0)},{fmt(y0 - r_res)} "
        f"A{fmt(r_res)},{fmt(r_res)} 0 0,1 {fmt(arc_x)},{fmt(mem_top)} "
        f"L{fmt(x0)},{fmt(mem_top)} Z"
    )
    trans_d = (
        f"M{fmt(x0)},{fmt(mem_bot)} "
        f"L{fmt(arc_x)},{fmt(mem_bot)} "
        f"A{fmt(r_res)},{fmt(r_res)} 0 0,1 {fmt(x0)},{fmt(y0 + r_res)} Z"
    )
    lumen_d = (
        f"M{fmt(x0)},{fmt(mem_top)} L{fmt(x0 + 82)},{fmt(mem_top)} "
        f"L{fmt(x0 + 82)},{fmt(mem_bot)} L{fmt(x0)},{fmt(mem_bot)} Z"
    )

    parts.append(path_el(cis_d, fill=pal.fluid_fill, stroke="none"))
    parts.append(path_el(trans_d, fill=pal.fluid_fill, stroke="none"))
    parts.append(path_el(lumen_d, fill=pal.fluid_fill, stroke="none"))

    # Optional exclusion shell band along inner protein wall
    excl_pts = [
        (x0 + 48, y0 - 82),
        (x0 + 42, y0 - 44),
        (x0 + 30, y0 + 4),
        (x0 + 36, y0 + 52),
        (x0 + 46, y0 + 52),
        (x0 + 40, y0 + 4),
        (x0 + 52, y0 - 44),
        (x0 + 58, y0 - 82),
    ]
    parts.append(
        path_el(
            polyline_d(excl_pts, close=True),
            fill=pal.exclusion_fill,
            stroke=pal.teal,
            width=1.1,
            dash="3 2",
        )
    )

    # Protein wall polygon (ClyA-like tapered cross-section)
    protein_pts = [
        (x0 + 58, y0 - 82),
        (x0 + 52, y0 - 44),
        (x0 + 40, y0 + 4),
        (x0 + 46, y0 + 52),
        (x0 + 68, y0 + 52),
        (x0 + 72, y0 + 24),
        (x0 + 80, y0 - 24),
        (x0 + 96, y0 - 62),
        (x0 + 82, y0 - 84),
    ]
    parts.append(
        path_el(
            polyline_d(protein_pts, close=True), fill=pal.protein_fill, stroke=pal.accent, width=1.8
        )
    )

    # Lipid bilayer membrane (from protein outer edge to reservoir arc)
    parts.append(
        rect(
            x0 + 75,
            mem_top,
            arc_x - (x0 + 75),
            48,
            fill=pal.membrane,
            stroke=pal.border,
            stroke_width=1.4,
            rx=0,
            opacity=0.30,
        )
    )
    parts.append(line_el(x0 + 75, mem_top, arc_x, mem_top, stroke=pal.ink, width=1.6))
    parts.append(line_el(x0 + 75, mem_bot, arc_x, mem_bot, stroke=pal.ink, width=1.6))
    # Membrane midplane z = 0 dashed guide
    parts.append(line_el(x0 - 12, y0, arc_x + 18, y0, stroke=pal.muted, width=1.0, dash="4 3"))
    parts.append(text_el(arc_x + 22, y0 + 4, "z = 0", fill=pal.muted, size=10, mono=True))

    # membrane_outer rim highlight
    parts.append(line_el(arc_x, mem_top, arc_x, mem_bot, stroke=pal.warn, width=2.6))

    # Highlighted 'wall' boundary (protein-electrolyte interface)
    wall_pts = [(x0 + 58, y0 - 82), (x0 + 52, y0 - 44), (x0 + 40, y0 + 4), (x0 + 46, y0 + 52)]
    parts.append(path_el(polyline_d(wall_pts), stroke=pal.err, width=2.6))

    # Internal fluid-fluid 'interface' seam
    parts.append(line_el(x0, mem_top, x0 + 50, mem_top, stroke=pal.teal, width=1.4, dash="4 3"))
    parts.append(line_el(x0, mem_bot, x0 + 44, mem_bot, stroke=pal.teal, width=1.4, dash="4 3"))

    # Optional analyte on axis
    parts.append(
        path_el(
            f"M{fmt(x0)},{fmt(y0 - 42)} A14,14 0 0,1 {fmt(x0)},{fmt(y0 - 14)} Z",
            fill=pal.warn,
            stroke=pal.warn,
            width=1.5,
            fill_opacity=0.25,
        )
    )

    # Outer cis and trans boundary arcs
    cis_arc = (
        f"M{fmt(x0)},{fmt(y0 - r_res)} A{fmt(r_res)},{fmt(r_res)} 0 0,1 {fmt(arc_x)},{fmt(mem_top)}"
    )
    trans_arc = (
        f"M{fmt(arc_x)},{fmt(mem_bot)} A{fmt(r_res)},{fmt(r_res)} 0 0,1 {fmt(x0)},{fmt(y0 + r_res)}"
    )
    parts.append(path_el(cis_arc, stroke=pal.ion_pos, width=2.4))
    parts.append(path_el(trans_arc, stroke=pal.ion_neg, width=2.4))

    # Symmetry axis r = 0
    parts.append(
        line_el(x0, y0 - r_res - 18, x0, y0 + r_res + 16, stroke=pal.ink, width=1.8, dash="7 3 2 3")
    )
    parts.append(
        line_el(
            x0,
            y0 - r_res - 18,
            x0,
            y0 - r_res - 22,
            stroke=pal.ink,
            width=1.8,
            marker_end=f"{p}-arr",
        )
    )
    parts.append(
        text_el(
            x0 - 10,
            y0 - r_res - 12,
            "+z (cis)",
            fill=pal.ink,
            size=10.5,
            weight=700,
            anchor="end",
            mono=True,
        )
    )
    parts.append(
        text_el(
            x0 - 10,
            y0 + r_res + 14,
            "\u2212z (trans)",
            fill=pal.ink,
            size=10.5,
            weight=700,
            anchor="end",
            mono=True,
        )
    )
    parts.append(
        text_el(
            x0 - 10,
            y0 + 4,
            "axis (r = 0)",
            fill=pal.ink,
            size=10,
            weight=600,
            anchor="end",
            mono=True,
        )
    )

    # r-axis arrow at bottom
    parts.append(
        line_el(
            x0 + 18,
            y0 + r_res + 14,
            x0 + 96,
            y0 + r_res + 14,
            stroke=pal.ink,
            width=1.4,
            marker_end=f"{p}-arr",
        )
    )
    parts.append(
        text_el(x0 + 102, y0 + r_res + 18, "+r (nm)", fill=pal.ink, size=10, weight=600, mono=True)
    )

    # In-diagram domain labels
    parts.append(
        text_el(
            x0 + 76,
            y0 - 122,
            "cis",
            fill=pal.ion_pos,
            size=12,
            weight=700,
            anchor="middle",
            mono=True,
        )
    )
    parts.append(
        text_el(x0 + 76, y0 - 107, "(grounded, φ = 0)", fill=pal.muted, size=9.5, anchor="middle")
    )
    parts.append(
        text_el(
            x0 + 72,
            y0 + 114,
            "trans",
            fill=pal.ion_neg,
            size=12,
            weight=700,
            anchor="middle",
            mono=True,
        )
    )
    parts.append(
        text_el(x0 + 72, y0 + 129, "(applied +V_bias)", fill=pal.muted, size=9.5, anchor="middle")
    )
    parts.append(
        text_el(
            x0 + 142,
            y0 - 10,
            "membrane",
            fill=pal.ink,
            size=9.5,
            weight=700,
            anchor="middle",
            mono=True,
        )
    )
    parts.append(
        text_el(
            x0 + 74,
            y0 - 48,
            "protein",
            fill=pal.accent,
            size=7.4,
            weight=700,
            anchor="middle",
            mono=True,
        )
    )

    # Leader lines from diagram features to clear labels
    # analyte
    parts.append(line_el(x0 + 10, y0 - 28, x0 - 16, y0 - 52, stroke=pal.warn, width=1.1))
    parts.append(
        text_el(
            x0 - 20, y0 - 50, "analyte", fill=pal.warn, size=10, weight=700, anchor="end", mono=True
        )
    )
    parts.append(text_el(x0 - 20, y0 - 38, "(optional)", fill=pal.muted, size=8.5, anchor="end"))
    # exclusion
    parts.append(line_el(x0 + 44, y0 - 66, x0 - 16, y0 - 86, stroke=pal.teal, width=1.1))
    parts.append(
        text_el(
            x0 - 20,
            y0 - 84,
            "exclusion",
            fill=pal.teal,
            size=10,
            weight=700,
            anchor="end",
            mono=True,
        )
    )
    parts.append(
        text_el(x0 - 20, y0 - 72, "(optional Stern)", fill=pal.muted, size=8.5, anchor="end")
    )
    # electrolyte lumen
    parts.append(line_el(x0 + 20, y0 + 14, x0 - 16, y0 + 36, stroke=pal.ion_pos, width=1.1))
    parts.append(
        text_el(
            x0 - 20,
            y0 + 40,
            "electrolyte",
            fill=pal.ion_pos,
            size=10,
            weight=700,
            anchor="end",
            mono=True,
        )
    )
    parts.append(text_el(x0 - 20, y0 + 52, "(pore lumen)", fill=pal.muted, size=8.5, anchor="end"))

    # Right column: Structured reference panels (x=378..896)
    # Panel A: 7 Domains
    parts.append(rect(382, 68, 514, 126, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(text_el(396, 88, "Recognised 2D domains (7)", fill=pal.ink, size=12, weight=700))
    dom_rows = [
        ("Fluid (solved for φ, cᵢ, u, p)", "electrolyte, cis, trans", pal.ion_pos),
        ("Solid (solved for φ with ε_r)", "protein, membrane, analyte", pal.accent),
        ("Optional Stern layer (pure water ε)", "exclusion (no ions; deviation)", pal.teal),
    ]
    for idx, (cat, names, col) in enumerate(dom_rows):
        ry = 110 + idx * 28
        parts.append(circle_el(404, ry - 4, 4.5, fill=col))
        parts.append(text_el(416, ry, cat, fill=pal.ink, size=10.5, weight=600))
        parts.append(text_el(636, ry, names, fill=col, size=10, weight=600, mono=True))

    # Panel B: 8 Boundaries
    parts.append(rect(382, 206, 514, 152, fill=pal.bg, stroke=pal.line, stroke_width=1.0, rx=8))
    parts.append(
        text_el(396, 226, "Recognised 1D boundaries (8)", fill=pal.ink, size=12, weight=700)
    )
    bc_rows = [
        ("axis", "r = 0 symmetry: ∂φ/∂r = 0, u_r = 0, zero radial flux", pal.ink),
        ("wall", "No-slip, no-flux; wall_distance measured ONLY from wall", pal.err),
        ("membrane", "Lipid bilayer face: no-slip, no-flux (excluded from wall_distance)", pal.ink),
        (
            "cis / trans",
            "Dirichlet bulk cᵢ, p = 0, Ag/AgCl potential (default ground: cis)",
            pal.ion_pos,
        ),
        ("analyte", "No-slip, no-flux on embedded body; force integration surface", pal.warn),
        (
            "interface / membrane_outer",
            "Internal fluid/solid seam; outer membrane rim (no BC)",
            pal.teal,
        ),
    ]
    for idx, (bname, desc, col) in enumerate(bc_rows):
        by = 246 + idx * 18.5
        parts.append(text_el(396, by, bname, fill=col, size=9.5, weight=700, mono=True))
        parts.append(text_el(566, by, desc, fill=pal.muted, size=9.5))

    # Panel C: Critical wall_distance & Debye layer callout
    parts.append(
        rect(382, 370, 514, 90, fill=pal.panel_alt, stroke=pal.err, stroke_width=1.2, rx=8)
    )
    parts.append(
        badge(
            396,
            382,
            "wall vs membrane",
            fill=pal.panel,
            text_fill=pal.err,
            stroke=pal.err,
            width=122,
            height=20,
            size=9.5,
        )
    )
    parts.append(
        text_el(
            528,
            396,
            "Wall-distance corrections & Debye layer (λ_D)",
            fill=pal.ink,
            size=11,
            weight=700,
        )
    )
    parts.append(
        text_el(
            396,
            418,
            (
                "• Wall-distance corrections are computed exclusively "
                "from the red wall boundary — never"
            ),
            fill=pal.ink,
            size=10,
        )
    )
    parts.append(
        text_el(
            404,
            433,
            (
                "from the lipid bilayer (membrane). Mis-tagging a "
                "membrane face as wall alters the physics."
            ),
            fill=pal.muted,
            size=10,
        )
    )
    parts.append(
        text_el(
            396,
            450,
            (
                "• Under ground: cis, positive V_bias drives positive "
                "current I so conductance G = I / V > 0."
            ),
            fill=pal.muted,
            size=10,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "2D-axisymmetric nanopore geometry in the (r, z) half-plane "
            "showing all seven domains and eight boundaries"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_epnpns_vs_pnp(pal: FigurePalette) -> str:
    """Render Figure 3: conceptual comparison of classical PNP-NS vs extended ePNP-NS."""
    w, h = 920, 420
    p = f"np-epnpns-vs-pnp-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr-blue", pal.ion_pos, size=7.5),
            arrow_marker(f"{p}-arr-teal", pal.teal, size=7.5),
            arrow_marker(f"{p}-arr-acc", pal.accent, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Classical PNP-NS vs extended ePNP-NS inside a charged nanopore",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "In nanopnp, classical PNP-NS is simply ePNP-NS with its electrolyte "
                "corrections switched off — both share the same solver."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    # Two side-by-side cards: Left = Classical PNP-NS, Right = Extended ePNP-NS
    for panel_idx, (px, title, tag, border_col) in enumerate(
        [
            (24, "Classical PNP-NS (corrections: none)", "Dilute point-ion limit", pal.border),
            (
                472,
                "Extended ePNP-NS (validated default)",
                "High-salt & nanoscale confinement",
                pal.accent,
            ),
        ]
    ):
        parts.append(rect(px, 64, 424, 336, fill=pal.bg, stroke=border_col, stroke_width=1.4, rx=8))
        parts.append(text_el(px + 16, 86, title, fill=pal.ink, size=12.5, weight=700))
        parts.append(
            badge(
                px + 16,
                94,
                tag,
                fill=pal.panel,
                text_fill=pal.accent if panel_idx == 1 else pal.muted,
                stroke=border_col,
                height=19,
                size=9.5,
                mono=False,
            )
        )

        # Mini pore cross-section box (y=122..266)
        bx, by, bw, bh = px + 16, 122, 392, 144
        parts.append(
            rect(bx, by, bw, bh, fill=pal.fluid_fill, stroke=pal.line, stroke_width=1.0, rx=6)
        )
        # Charged protein wall along the left side of the mini box
        parts.append(
            rect(bx, by, 44, bh, fill=pal.protein_fill, stroke=pal.accent, stroke_width=1.2, rx=4)
        )
        parts.append(
            text_el(
                bx + 22,
                by + 22,
                "wall",
                fill=pal.accent,
                size=9.5,
                weight=700,
                anchor="middle",
                mono=True,
            )
        )
        for cy in (by + 44, by + 72, by + 100, by + 128):
            parts.append(circle_el(bx + 22, cy, 8, fill=pal.panel, stroke=pal.ion_neg, width=1.2))
            parts.append(
                text_el(
                    bx + 22,
                    cy + 3.5,
                    "\u2212",
                    fill=pal.ion_neg,
                    size=11,
                    weight=700,
                    anchor="middle",
                )
            )

        if panel_idx == 0:
            # Classical: point ions piled unphysically tight at the wall
            for cx, cy in [
                (bx + 50, by + 32),
                (bx + 53, by + 44),
                (bx + 49, by + 56),
                (bx + 54, by + 68),
                (bx + 50, by + 80),
                (bx + 53, by + 92),
                (bx + 49, by + 104),
                (bx + 54, by + 116),
                (bx + 51, by + 128),
                (bx + 61, by + 50),
                (bx + 62, by + 84),
                (bx + 60, by + 112),
            ]:
                parts.append(circle_el(cx, cy, 3.2, fill=pal.ion_pos))
            # Bulk sparse ions
            for cx, cy in [
                (bx + 150, by + 45),
                (bx + 240, by + 90),
                (bx + 320, by + 55),
                (bx + 290, by + 122),
            ]:
                parts.append(circle_el(cx, cy, 3.2, fill=pal.ion_pos))
            for cx, cy in [(bx + 190, by + 112), (bx + 265, by + 42), (bx + 345, by + 96)]:
                parts.append(circle_el(cx, cy, 3.2, fill=pal.ion_neg))
            # Flat constant property bar
            parts.append(
                line_el(
                    bx + 76, by + 24, bx + 364, by + 24, stroke=pal.muted, width=1.4, dash="4 3"
                )
            )
            parts.append(
                text_el(
                    bx + 220,
                    by + 19,
                    "Constant D₀, μ₀, η₀, ε_r0 everywhere",
                    fill=pal.muted,
                    size=9.5,
                    anchor="middle",
                )
            )
            # Callout on crowding
            parts.append(
                text_el(
                    bx + 72, by + 68, "Unphysical point-ion", fill=pal.err, size=9.5, weight=700
                )
            )
            parts.append(
                text_el(bx + 72, by + 81, "crowding at wall", fill=pal.err, size=9.5, weight=700)
            )
            # Bullet summary below box
            bullets = [
                ("Point ions:", "no steric size limit (concentrations can blow up)"),
                ("Constant transport:", "bulk D₀, μ₀, η₀, and ε_r0 even at molar salt"),
                ("No wall drag:", "same diffusivity and viscosity right at the pore wall"),
                ("Use case:", "fast baselines, dilute limits, and ablation studies"),
            ]
        else:
            # ePNP-NS: shaded wall-hydration zone
            parts.append(
                rect(
                    bx + 44,
                    by + 1,
                    56,
                    bh - 2,
                    fill=pal.exclusion_fill,
                    stroke="none",
                    rx=0,
                    opacity=0.65,
                )
            )
            parts.append(
                line_el(
                    bx + 100, by + 2, bx + 100, by + bh - 2, stroke=pal.teal, width=1.0, dash="3 3"
                )
            )
            parts.append(
                text_el(
                    bx + 72,
                    by + 16,
                    "d_wall",
                    fill=pal.teal,
                    size=9,
                    weight=700,
                    anchor="middle",
                    mono=True,
                )
            )
            # Finite-size hydrated cations nicely packed (Borukhov steric limit)
            for cx, cy in [
                (bx + 58, by + 36),
                (bx + 58, by + 58),
                (bx + 58, by + 80),
                (bx + 58, by + 102),
                (bx + 58, by + 124),
                (bx + 80, by + 47),
                (bx + 80, by + 69),
                (bx + 80, by + 91),
                (bx + 80, by + 113),
            ]:
                parts.append(
                    circle_el(
                        cx,
                        cy,
                        8.5,
                        fill=pal.ion_pos,
                        stroke=pal.panel,
                        width=1.2,
                        fill_opacity=0.28,
                    )
                )
                parts.append(circle_el(cx, cy, 3.8, fill=pal.ion_pos))
            # Bulk finite ions (right half of lumen, clear of EOF shear profile)
            for cx, cy in [(bx + 242, by + 44), (bx + 324, by + 54), (bx + 266, by + 116)]:
                parts.append(circle_el(cx, cy, 7.5, fill=pal.ion_pos, fill_opacity=0.22))
                parts.append(circle_el(cx, cy, 3.5, fill=pal.ion_pos))
            for cx, cy in [(bx + 292, by + 38), (bx + 354, by + 106), (bx + 226, by + 102)]:
                parts.append(circle_el(cx, cy, 7.5, fill=pal.ion_neg, fill_opacity=0.22))
                parts.append(circle_el(cx, cy, 3.5, fill=pal.ion_neg))
            # EOF velocity arrows parallel to the pore wall (vertical shear profile)
            eof_base = by + 118
            for ax, alen in ((bx + 122, 30), (bx + 144, 52), (bx + 166, 70), (bx + 188, 76)):
                parts.append(
                    line_el(
                        ax,
                        eof_base,
                        ax,
                        eof_base - alen,
                        stroke=pal.teal,
                        width=1.6,
                        marker_end=f"{p}-arr-teal",
                    )
                )
            parts.append(
                text_el(
                    bx + 155,
                    by + 24,
                    "Electro-osmotic flow u",
                    fill=pal.teal,
                    size=9.5,
                    weight=700,
                    anchor="middle",
                )
            )
            parts.append(
                text_el(
                    bx + 296,
                    by + 82,
                    "D(c, d), η(c, d), ε_r(c)",
                    fill=pal.accent,
                    size=9.5,
                    weight=700,
                    anchor="middle",
                    mono=True,
                )
            )
            bullets = [
                ("Steric exclusion:", "Borukhov finite-size packing cap prevents piling"),
                ("Concentration fits:", "D, μ, η, ε_r, and \u03c1 vary with local c_avg"),
                ("Wall-distance layer:", "higher viscosity & lower mobility near wall"),
                ("Coupled flow:", "variable-density Navier\u2013Stokes with EOF advection"),
            ]

        for idx, (head, desc) in enumerate(bullets):
            ty = 290 + idx * 26
            parts.append(
                circle_el(px + 24, ty - 4, 3.5, fill=pal.accent if panel_idx == 1 else pal.muted)
            )
            parts.append(text_el(px + 34, ty, head, fill=pal.ink, size=10, weight=700))
            parts.append(text_el(px + 148, ty, desc, fill=pal.muted, size=9.8))

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Conceptual comparison between classical PNP-NS and "
            "extended ePNP-NS inside a charged nanopore"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def render_dual_route_current(pal: FigurePalette) -> str:
    """Render Figure 9: 1D cutline flux trap vs dual-route verification and section bands."""
    w, h = 920, 340
    p = f"np-dual-route-current-{pal.name}"
    defs = "\n".join(
        [
            arrow_marker(f"{p}-arr", pal.muted, size=7.5),
            arrow_marker(f"{p}-arr-ok", pal.ok, size=7.5),
        ]
    )
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Dual-route ionic current verification vs the 1D cutline flux trap",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "nanopnp avoids fragile 1D cutline integrals and accepts a run only when two "
                "independent finite-element routes agree species by species."
            ),
            fill=pal.muted,
            size=11.5,
        ),
    ]

    panels = [
        (24, "Avoided: 1D cutline integral", "Slow convergence & cut-sensitive", pal.err),
        (
            320,
            "Route A: Domain-indicator band",
            "Volume integral (also section_currents)",
            pal.accent,
        ),
        (616, "Route B: Variational reaction flux", "Weak-form boundary functional", pal.teal),
    ]
    pw = 280.0
    for idx, (px, title, sub, col) in enumerate(panels):
        parts.append(rect(px, 66, pw, 204, fill=pal.bg, stroke=col, stroke_width=1.3, rx=8))
        parts.append(text_el(px + 14, 86, title, fill=col, size=11.5, weight=700))
        parts.append(text_el(px + 14, 101, sub, fill=pal.muted, size=9.5))

        # Mini pore diagram inside each panel (x=px+18..px+262, y=112..226)
        mx, my, mw, mh = px + 18, 112, 244, 112
        parts.append(
            rect(mx, my, mw, mh, fill=pal.fluid_fill, stroke=pal.line, stroke_width=1.0, rx=5)
        )
        # Top and bottom membrane/protein blocks leaving central horizontal channel
        parts.append(
            rect(
                mx + 62,
                my,
                120,
                28,
                fill=pal.protein_fill,
                stroke=pal.border,
                stroke_width=1.0,
                rx=2,
            )
        )
        parts.append(
            rect(
                mx + 62,
                my + mh - 28,
                120,
                28,
                fill=pal.protein_fill,
                stroke=pal.border,
                stroke_width=1.0,
                rx=2,
            )
        )
        parts.append(text_el(mx + 14, my + mh / 2 + 4, "cis", fill=pal.muted, size=9, mono=True))
        parts.append(
            text_el(
                mx + mw - 14,
                my + mh / 2 + 4,
                "trans",
                fill=pal.muted,
                size=9,
                anchor="end",
                mono=True,
            )
        )

        if idx == 0:
            # 1D cutline across pore
            parts.append(
                line_el(
                    mx + 122, my + 24, mx + 122, my + mh - 24, stroke=pal.err, width=2.4, dash="4 3"
                )
            )
            parts.append(
                text_el(
                    mx + 122, my + 18, "1D cut", fill=pal.err, size=9.5, weight=700, anchor="middle"
                )
            )
            parts.append(
                text_el(
                    px + 14, 244, "Sampling j_i on continuous FEM spaces", fill=pal.ink, size=9.8
                )
            )
            parts.append(
                text_el(
                    px + 14,
                    258,
                    "drifts with cut placement and wall cancellation.",
                    fill=pal.muted,
                    size=9.5,
                )
            )
        elif idx == 1:
            # Shaded volume band across pore + dashed movable section bands
            parts.append(
                rect(
                    mx + 92,
                    my + 28,
                    60,
                    mh - 56,
                    fill=pal.accent,
                    stroke=pal.accent,
                    stroke_width=1.2,
                    rx=2,
                    opacity=0.22,
                )
            )
            parts.append(
                line_el(
                    mx + 76,
                    my + 28,
                    mx + 76,
                    my + mh - 28,
                    stroke=pal.accent,
                    width=1.0,
                    dash="3 2",
                )
            )
            parts.append(
                line_el(
                    mx + 168,
                    my + 28,
                    mx + 168,
                    my + mh - 28,
                    stroke=pal.accent,
                    width=1.0,
                    dash="3 2",
                )
            )
            parts.append(
                text_el(
                    mx + 122,
                    my + mh / 2 + 4,
                    "∇χ band",
                    fill=pal.accent,
                    size=10,
                    weight=700,
                    anchor="middle",
                    mono=True,
                )
            )
            parts.append(
                text_el(
                    px + 14,
                    244,
                    "Smooth test function χ transitions 0 → 1;",
                    fill=pal.ink,
                    size=9.8,
                )
            )
            parts.append(
                text_el(
                    px + 14,
                    258,
                    "movable between membrane faces for sections.",
                    fill=pal.muted,
                    size=9.5,
                )
            )
        else:
            # Highlighted electrode boundary
            parts.append(line_el(mx + 2, my + 4, mx + 2, my + mh - 4, stroke=pal.teal, width=3.5))
            parts.append(
                line_el(mx + mw - 2, my + 4, mx + mw - 2, my + mh - 4, stroke=pal.teal, width=3.5)
            )
            parts.append(
                text_el(
                    mx + 122,
                    my + mh / 2 + 4,
                    "R(u, v_bc)",
                    fill=pal.teal,
                    size=10,
                    weight=700,
                    anchor="middle",
                    mono=True,
                )
            )
            parts.append(
                text_el(
                    px + 14,
                    244,
                    "Evaluates the weak-form residual on boundary",
                    fill=pal.ink,
                    size=9.8,
                )
            )
            parts.append(
                text_el(
                    px + 14, 258, "test functions (Hughes et al. 2000).", fill=pal.muted, size=9.5
                )
            )

    # Bottom agreement gate bar connecting Route A and Route B
    parts.append(line_el(460, 270, 460, 286, stroke=pal.ok, width=1.6, marker_end=f"{p}-arr-ok"))
    parts.append(line_el(756, 270, 756, 286, stroke=pal.ok, width=1.6, marker_end=f"{p}-arr-ok"))
    parts.append(rect(320, 288, 576, 36, fill=pal.panel_alt, stroke=pal.ok, stroke_width=1.3, rx=6))
    parts.append(
        badge(
            334,
            296,
            "route_agreement gate",
            fill=pal.panel,
            text_fill=pal.ok,
            stroke=pal.ok,
            width=148,
            height=20,
            size=9.5,
        )
    )
    parts.append(
        text_el(
            494,
            310,
            "Both routes must agree species by species within tolerance — else abort (exit 4).",
            fill=pal.ink,
            size=10.2,
            weight=600,
        )
    )

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Comparison of 1D cutline flux against nanopnp's two verified "
            "finite-element current routes and section bands"
        ),
        defs=defs,
        body="\n".join(parts),
    )


def _draw_panel_axes(  # noqa: PLR0913
    parts: list[str],
    *,
    x0: float,
    y0: float,
    pw: float,
    ph: float,
    x_ticks: list[float],
    y_ticks: list[float],
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    x_label: str,
    y_label: str,
    title: str,
    pal: FigurePalette,
) -> tuple[Callable[[float], float], Callable[[float], float]]:
    def sx(val: float) -> float:
        return x0 + (val - x_min) / (x_max - x_min) * pw

    def sy(val: float) -> float:
        return y0 + ph - (val - y_min) / (y_max - y_min) * ph

    parts.append(rect(x0, y0, pw, ph, fill=pal.panel, stroke=pal.border, stroke_width=1.0, rx=0))
    parts.append(text_el(x0, y0 - 10, title, fill=pal.ink, size=12, weight=700))

    for yt in y_ticks:
        yy = sy(yt)
        parts.append(
            line_el(
                x0, yy, x0 + pw, yy, stroke=pal.line, width=0.9, dash="3 3" if yt != 1.0 else None
            )
        )
        parts.append(
            text_el(x0 - 8, yy + 3.5, f"{yt:g}", fill=pal.muted, size=9.5, anchor="end", mono=True)
        )

    for xt in x_ticks:
        xx = sx(xt)
        parts.append(line_el(xx, y0, xx, y0 + ph, stroke=pal.line, width=0.9, dash="3 3"))
        parts.append(
            text_el(
                xx, y0 + ph + 15, f"{xt:g}", fill=pal.muted, size=9.5, anchor="middle", mono=True
            )
        )

    parts.append(
        text_el(
            x0 + pw / 2, y0 + ph + 33, x_label, fill=pal.ink, size=10.5, weight=600, anchor="middle"
        )
    )
    parts.append(
        f'  <text x="{fmt(x0 - 36)}" y="{fmt(y0 + ph / 2)}" '
        f'transform="rotate(-90 {fmt(x0 - 36)} {fmt(y0 + ph / 2)})" '
        f'font-family="\'Inter\', sans-serif" font-size="10.5" font-weight="600" '
        f'text-anchor="middle" fill="{pal.ink}">{y_label}</text>'
    )
    return sx, sy


def render_correction_curves(pal: FigurePalette) -> str:
    """Render Figure 11: live-evaluated willems2020_nacl concentration & wall-distance curves."""
    w, h = 940, 380
    parts: list[str] = [
        canvas_frame(w, h, pal),
        text_el(
            24,
            30,
            "Shipped electrolyte correction factors: willems2020_nacl (298.15 K)",
            fill=pal.ink,
            size=15,
            weight=700,
        ),
        text_el(
            24,
            48,
            (
                "Evaluated directly from data/corrections/willems2020_nacl.yaml via "
                "nanopnp.materials.models; values above validity_M clamp at the endpoint."
            ),
            fill=pal.muted,
            size=11.2,
        ),
    ]

    # Left panel: concentration factors f_c(c_avg) over [0, 6.0] M
    c_grid = np.linspace(0.0, 6.0, 121)
    conc_specs: list[tuple[str, str | None, str, str, str | None]] = [
        ("viscosity", None, "η / η₀ (viscosity)", pal.accent, None),
        ("density", None, "\u03c1 / \u03c1₀ (density)", pal.ok, None),
        ("diffusivity", "Na+", "D(Na⁺) / D₀", pal.ion_pos, None),
        ("diffusivity", "Cl-", "D(Cl⁻) / D₀", pal.ion_neg, "5 3"),
        ("permittivity", None, "ε_r / ε_r0 (permittivity)", pal.teal, None),
    ]

    sx_l, sy_l = _draw_panel_axes(
        parts,
        x0=68,
        y0=84,
        pw=384,
        ph=210,
        x_ticks=[0, 1, 2, 3, 4, 5, 6],
        y_ticks=[0.5, 1.0, 1.5, 2.0],
        x_min=0.0,
        x_max=6.0,
        y_min=0.4,
        y_max=2.1,
        x_label="Average ion concentration c_avg (M)",
        y_label="Correction factor f_c",
        title="Concentration dependence f_c(c_avg)",
        pal=pal,
    )

    # Shaded clamping band beyond validity_M upper bound (read live from model)
    sample_model = create("willems2020_nacl", "viscosity", concentration=True, wall=False)
    assert isinstance(sample_model, FittedCorrection)
    valid_hi = sample_model.validity_M[1]
    clamp_x = sx_l(valid_hi)
    parts.append(
        rect(
            clamp_x, 84, sx_l(6.0) - clamp_x, 210, fill=pal.warn, stroke="none", rx=0, opacity=0.14
        )
    )
    parts.append(line_el(clamp_x, 84, clamp_x, 294, stroke=pal.warn, width=1.1, dash="4 3"))
    parts.append(
        text_el(
            clamp_x - 4,
            98,
            f"clamped > {valid_hi:g} M",
            fill=pal.warn,
            size=8.8,
            weight=600,
            anchor="end",
            mono=True,
        )
    )

    # Plot live concentration curves
    for prop, sp, _lbl, col, dash in conc_specs:
        model = create("willems2020_nacl", prop, species=sp, concentration=True, wall=False)
        vals = np.asarray(model.evaluate(c_grid, 100.0), dtype=float)
        pts = [(sx_l(float(cx)), sy_l(float(cy))) for cx, cy in zip(c_grid, vals, strict=True)]
        parts.append(path_el(polyline_d(pts), stroke=col, width=2.0, dash=dash))

    # Left panel legend (below x-axis, y=344..364)
    lx = 32.0
    for idx, (_prop, _sp, lbl, col, dash) in enumerate(conc_specs):
        row = idx // 3
        col_idx = idx % 3
        item_x = lx + col_idx * 148.0
        item_y = 344.0 + row * 18.0
        parts.append(
            line_el(item_x, item_y - 3, item_x + 16, item_y - 3, stroke=col, width=2.2, dash=dash)
        )
        parts.append(text_el(item_x + 21, item_y, lbl, fill=pal.ink, size=9.2, weight=500))

    # Right panel: wall-distance factors f_w(d_wall) over [0, 2.0] nm
    d_grid = np.linspace(0.0, 2.0, 121)
    wall_specs: list[tuple[str, str | None, str, str]] = [
        ("viscosity", None, "η_w / η (wall viscosity)", pal.accent),
        ("diffusivity", "Na+", "D_w / D, μ_w / μ (ion wall function)", pal.teal),
    ]

    sx_r, sy_r = _draw_panel_axes(
        parts,
        x0=524,
        y0=84,
        pw=384,
        ph=210,
        x_ticks=[0.0, 0.5, 1.0, 1.5, 2.0],
        y_ticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5],
        x_min=0.0,
        x_max=2.0,
        y_min=0.0,
        y_max=2.8,
        x_label="Distance to pore wall d_wall (nm)",
        y_label="Correction factor f_w",
        title="Wall-distance dependence f_w(d_wall)",
        pal=pal,
    )

    for prop, sp, _lbl, col in wall_specs:
        model = create("willems2020_nacl", prop, species=sp, concentration=False, wall=True)
        vals = np.asarray(model.evaluate(0.0, d_grid), dtype=float)
        pts = [(sx_r(float(dx)), sy_r(float(dy))) for dx, dy in zip(d_grid, vals, strict=True)]
        parts.append(path_el(polyline_d(pts), stroke=col, width=2.2))

    # Bulk reference label at f_w = 1
    parts.append(
        text_el(
            sx_r(1.96), sy_r(1.0) - 5, "bulk limit (1.0)", fill=pal.muted, size=8.8, anchor="end"
        )
    )

    # Right panel legend
    for idx, (_prop, _sp, lbl, col) in enumerate(wall_specs):
        ry = 344.0 + idx * 18.0
        parts.append(line_el(524, ry - 3, 542, ry - 3, stroke=col, width=2.2))
        parts.append(text_el(548, ry, lbl, fill=pal.ink, size=9.5, weight=500))

    return svg_doc(
        width=w,
        height=h,
        title=(
            "Dimensionless concentration and wall-distance correction "
            "factors for the shipped willems2020_nacl electrolyte"
        ),
        defs="",
        body="\n".join(parts),
    )
