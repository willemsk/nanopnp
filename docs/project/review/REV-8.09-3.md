---
id: REV-8.09-3
title: The map's colour bar loses its ends' texts in a narrow area, under the text spacing and on the deployed charge
area: interface
severity: medium
status: fixed
ruling: 'RUL-8.09-4; found by K4''s walk of WP8.09''s Meso (item 10), at e25b91c; fixed in WP8.09 (item 10b): the bar''s ends wrap, and beside views open as tabs in a view area under 640 px (`web/plugins/views/map/map.css`, `web/src/frame/commands.ts`)'
---

# REV-8.09-3: The map's colour bar loses its ends' texts in a narrow area, under the text spacing and on the deployed charge

*Area:* interface. *Severity:* medium. *Found:* WP8.09's walk of WCAG 2.2's A and AA criteria, 1.4.10 Reflow and
1.4.12 Text Spacing ([the walk](../../design/audit/wp8.09-criteria.md)).

The map's colour bar stands in a column 120 px wide at its right, or under a map narrower than 320 px in a row as
wide as the plot (`web/plugins/views/map/furniture.ts:72-111`); its ends' texts do not wrap
(`web/plugins/views/map/map.css:149-154`), and the column clips them. WP8.05 fixed the row under a narrow map for a
view about 308 px wide. Meso opens three areas (WB-93): at 320 × 256, the frame stacked, *Structure* and
*Residues* stand in one column 152 px wide and *Map* in another, so the map's plot is 72 px wide and its bar's row
72 px. Walked on Charge map's lattice: "≥ 175 C m⁻²" (x 212 to 283) and "≤ −175 C m⁻²" (x 251 to 319) overlap
each other and pass the row's edges (x 235 to 289), unreadable; the failed checks' names pass the plot's edge on
each tool's map. At 1440 × 900 under the criterion's text spacing the lower end "−175 C m⁻²" passes the column by
5 px, its "²" cut. On the deployed charge, at 1440 × 900 with no spacing set, "≥ 4.165e9 C m⁻³" and
"≤ −4.165e9 C m⁻³" pass the column by 8 and 15 px, the unit's exponent cut; the number stands whole and the bar's
title gives the unit. Each bar's ends are whole in its figure's name, "Fixed charge density (C m⁻³): from
−4.165e9 C m⁻³ to 4.165e9 C m⁻³".

Two changes, each beyond a small edit: the views' three areas at a narrow width, where Meso's `beside` views could
open as tabs of one area under, say, 640 px of views (a narrow case of WB-93's three areas), or the dock stack its
areas as the frame stacks its columns; and the bar's ends wrapping within the column and the row, each end on its
own line under a narrow map, with the room the column and the row keep grown to hold them.

*Recommendation:* both, by WP8.16, which walks the whole workbench at 320 px; until then a narrow Meso is used with
its views moved into one area (the command *Move the view to the next area*).

*Fixed* by the author's ruling, RUL-8.09-4 (the design document's WB-96): "Fix all three here". The bar's ends are
in the flow of its body, beside the strip, each centred on its end by its first or last line, and wrap within the
column, or within the row under a narrow map, the high end under the low where the two do not fit side by side,
between the number and its unit, the body growing to
hold them and the room under a narrow map grown from 128 to 144 px (`web/plugins/views/map/map.css`,
`furniture.ts`). Where the view area is under 640 CSS px wide, a tool's views named beside open as tabs of the one
area (`web/src/frame/commands.ts:openViews`), so a narrow Meso gives its map the view area's width. Tested by
VER-102 (o) and VER-103 (p); the walk's rows 1.4.10 and 1.4.12 are walked again in item 10b.
