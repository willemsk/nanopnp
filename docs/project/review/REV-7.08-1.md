---
id: REV-7.08-1
title: A drawing with a curved mouth puts the mouth's samples into the workbench's wall line
area: interface
severity: low
status: fixed
ruling: 'found by the hunt and left to the author by the review of pull request 710, [wp7.08](../../code_reviews/wp7.08.md), finding 8; §5.3.1''s NOTE on `geometry.pore`; pulled into WP7.08''s ship at the author''s word, "Fix REV-7.08-1 now."; fixed in `c87c488`, `fix: draw the workbench''s wall line from the wall edges`'
---

# REV-7.08-1: A drawing with a curved mouth puts the mouth's samples into the workbench's wall line

Found by the hunt and left to the author by the review of WP7.08 ([wp7.08](../../code_reviews/wp7.08.md), finding 8).
A pore drawn whole (`pore_drawing`) whose mouth is curved has the mouth's samples in the workbench's `wall` line
(`src/nanopnp/geometry/pore.py`, `src/nanopnp/gui/web/plane.py:573`), which builds the line from `pore_nm[1:-1]`.
It affects the display alone: the region, the mesh and the solve are right. The fix is more than a small edit.

*Recommendation:* build an idealised record's wall line from the chained edges named `wall`, rather than from
`pore_nm[1:-1]`, alongside Phase 8's shape forms.

**Fixed** at the author's pull-in. `RegionOutlines` carries `wall_nm`, an idealised pore's wall as lines: for a
drawing, its edges named `wall` chained by `geometry.shapes.edge_lines`, each from its lower end; for an outline or
the cylinder, the outline the record keeps. The workbench's picked `wall` draws those lines, one layer each, and a
structure's pore keeps its closed polygon. The region, its key and record, the mesh and the solve do not move;
§5.3.1's NOTE already leaves which edge is `wall` to the package. Test:
`test_fr09_a_drawn_pores_curved_mouth_is_not_drawn_as_its_wall`.
