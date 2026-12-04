---
id: REV-7.04-1
title: An exported third-order field is exact at its nodes alone, and an export states neither order nor branch
area: numerics
severity: low
status: fixed
ruling: 'deferred by WP7.04''s plan (D6) to Phase 7''s exports package, WP7.11 (FR-28), which exports from the solved-fields file; RUL-7.04-1 rules the read inside the program, not the export; fixed by WP7.11''s item 1'
---

# REV-7.04-1: An exported third-order field is exact at its nodes alone, and an export states neither order nor branch

Left by [WP7.04's plan](../../plans/phase-7/wp7.04-the-fields.md), D6. The author ruled that the fields of a run
solved with third-order elements are kept at ten points per cell and read exactly (RUL-7.04-1), and from WP7.04 a
map, a cut, a probe and a difference do so. The XDMF export (IF-07) does not follow:

- `post/export.py:export_fields` writes every field at the P2 node set, as `Triangle_6`. XDMF names no ten-node
  triangle, and `meshio` writes none. A third-order field in the export is therefore exact at the six nodes of a
  cell and a quadratic between them: on a coarse test pore a cubic misses by 1.6 × 10⁻³ of its largest magnitude
  there. IF-07's NOTE states it from WP7.04's plan. No example or shipped case solves at order 3.
- An exported file names neither a field's element order nor whether the run solved `ln c`. A viewer that
  interpolates a logarithmic branch's concentration between nodes interpolates `c`, not the solver's variable.

**Deferred** to WP7.11, the exports, which exports a completed run's fields from the solved-fields file, where
each field's order and branch are held. Its plan decides what an export of a third-order field holds: the
six-node cells with the order stated, each ten-node cell split into nine linear triangles on its own nodes, or a
format with a ten-node triangle.

**Fixed** at WP7.11's item 1, `feat: one writer of a run's export, its densities and a cubic's VTK file` (RUL-7.11-1): a node set on ten-node cells is exported as `<stem>.vtu`, cubic Lagrange triangles in VTK's node order, with its attributes in `<stem>.json`, and every export states each field's order and branch in its attribute `fields`, under `nanopnp/export/v0.8` (VER-96 (b), (d)).
