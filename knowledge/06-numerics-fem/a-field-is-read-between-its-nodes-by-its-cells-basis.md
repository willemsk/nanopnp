---
type: Numerics
title: A solved field is read between its nodes by its cell's basis (WP7.04)
description: How a map, a cut, a probe and a difference read a solved field between its nodes, at orders 2 and 3 and on the logarithmic branch, and how close the read comes to the solver's own field.
tags:
- numerics
- post-processing
- fem
sources:
- id: wp7.04-plan
  resource: records/plans/phase-7/wp7.04-the-fields.md
  title: WP7.04 plan, D2, D4, D7
- id: spec-3.1
  resource: specification/03-requirements.md
  title: SPECIFICATION.md §3.1, NOTE on a field read between its nodes
- id: rev-270
  resource: records/project/review/REV-270.md
  title: REV-270, a map reads its field linearly on each cell split in four
generated:
  by: claude-code/0.8.0-alpha.3
  at: '2026-12-02T00:00:00Z'
verified:
- by: process:tests/tier1/physics/test_field_read.py::test_ver91_a_polynomial_of_the_fields_order_reads_back_between_its_nodes
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier1/physics/test_field_read.py::test_ver91_a_cubic_reads_back_from_ten_node_cells
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier1/physics/test_field_read.py::test_ver91_a_cubic_kept_at_the_p2_nodes_misses_between_them
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier2/examples/test_examples_01_quickstart.py::test_ver91_a_field_read_between_its_nodes_is_the_solvers_own_value
  at: '2026-12-02T00:00:00Z'
---

## A solved field is read between its nodes by its cell's basis (WP7.04)

The solver's field is a polynomial on each cell: quadratic at order 2, cubic at order 3, and on the logarithmic
branch (NUM-02) the polynomial is `ln c`, not `c`. A read that interpolates the stored nodal values linearly, as
the program did on each cell's four split triangles until WP7.04, is exact at the nodes alone. Between them it
misses by `O(h²)` of the field's curvature, largest in a double layer, and on two runs over two meshes those misses
do not cancel (REV-270).

### The read

`post/fields.py` finds a point's parent cell once, on the cells' corners, and evaluates there the cell's own basis
on the nodal values: six quadratic functions of the barycentric coordinates or, where the node set holds ten nodes
per cell, ten cubic ones. A logarithmic field is read as `exp(Σ φₖ ln cₖ)`. A field of lower order than its set's
nodes, the linear pressure among them, is read exactly by the higher basis. The cells are straight-sided, so the
barycentric coordinates on the corners are the reference cell's coordinates. A read on the default branch can
leave the range of its nodes, a concentration below zero among them, because the solver's own polynomial does
(§3.1's NOTE).

A node set is laid out for the highest order among its fields, 2 at least: at order 3, ten nodes per cell, its
corners, the thirds of each edge and its centroid, in Gmsh's and VTK's order. Kept at the six P2 nodes, a cubic
is read through a quadratic stand-in and misses by 1.6 × 10⁻³ of its size [verified][^wp704-plan]; that it misses
by more than 10⁻⁶ is [tested: `tests/tier1/physics/test_field_read.py::test_ver91_a_cubic_kept_at_the_p2_nodes_misses_between_them`].

### How close

| Case | Largest miss, relative to the field's largest magnitude |
|---|---|
| A quadratic in each field, the pressure linear, order 2, 6 × 10⁴ points | 5.0 × 10⁻¹⁵ [tested: `tests/tier1/physics/test_field_read.py::test_ver91_a_polynomial_of_the_fields_order_reads_back_between_its_nodes`] |
| The same, `ln c` quadratic on the logarithmic branch | 5.5 × 10⁻¹⁵ [tested: the same test] |
| A cubic in each field at order 3, on ten-node cells | 9.5 × 10⁻¹⁵, and 1.1 × 10⁻¹⁴ on the logarithmic branch [tested: `tests/tier1/physics/test_field_read.py::test_ver91_a_cubic_reads_back_from_ten_node_cells`] |
| The linear read on the split, the same quadratic | 2.6 × 10⁻³ [verified][^wp704-plan] |
| Example 01's solved fields at 25 cell centroids, against the backend's evaluation | 1.8 × 10⁻¹⁵ (φ 6.9 × 10⁻¹⁶, c 1.8 × 10⁻¹⁵, p 1.7 × 10⁻¹⁶) [tested: `tests/tier2/examples/test_examples_01_quickstart.py::test_ver91_a_field_read_between_its_nodes_is_the_solvers_own_value`] |

The test mesh is `mesh_cylinder_pore` of a 2 nm pore in a 6 nm membrane, `maxh_nm=4.0`, `wall_h_nm=1.0`: 273 nodes
on the whole domain and 208 on the fluid at order 2, 595 and 439 at order 3 [verified][^wp704-review]. Locating
10⁶ points and reading one concentration there took 0.9 s on one thread [verified][^wp704-review].

### What is drawn, not read

`plot_field` shades the nodal values on each cell's four triangles, or nine at ten nodes: a drawing, not a read.
The XDMF export keeps the P2 nodes, since XDMF names no ten-node triangle, so a third-order field is exact there at
its nodes alone (IF-07's NOTE; REV-7.04-1).

[^wp704-plan]: WP7.04's plan, *Grounding* D4 and D7: spikes outside the repository on the test mesh, before the plan was written.
[^wp704-review]: Counted by `p2_nodes` and `p3_nodes`, and the read of 10⁶ random points timed through `field_at`, on the test mesh at WP7.04's review, 2 December 2026.
