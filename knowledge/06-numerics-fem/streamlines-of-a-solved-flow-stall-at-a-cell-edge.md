---
type: Numerics
title: Streamlines of a solved flow stall where it meets itself at a cell's edge (WP8.24)
description: How a map's streamlines are traced, why a step-doubling check accepts ever shorter steps where the flow turns back at a cell's edge, and the stop that ends such a line.
tags:
- numerics
- post-processing
- visualisation
sources:
- id: wp8.24-plan
  resource: records/plans/phase-8/wp8.24-the-results-extended.md
  title: WP8.24 plan, D1 and item 2
- id: wp8.24-audit
  resource: records/design/audit/wp8.24.json
  title: WP8.24's measures of the new Analysis screens
generated:
  by: claude-code/0.9.0-alpha.16
  at: '2026-12-18T00:00:00Z'
verified:
- by: process:tests/tier1/post/test_streamlines.py::test_ver114_a_streamlines_of_a_stagnation_flow_hold_r_squared_z_and_reach_the_window
  at: '2026-12-18T00:00:00Z'
- by: process:tests/tier1/post/test_streamlines.py::test_ver114_a_a_streamline_ends_where_the_flow_meets_itself_and_does_not_crawl
  at: '2026-12-18T00:00:00Z'
---

## Streamlines of a solved flow stall where it meets itself at a cell's edge (WP8.24)

`post.streamlines.trace` integrates a vector field's unit direction by fourth-order Runge–Kutta in arc length, both
ways from a grid of seeds, each step accepted where the full step and two half steps end within a tolerance of the
window's shorter side, halved otherwise (WB-56; the plan's D1). Over the stagnation flow `(a r, −2 a z)` the traced
vertices hold `r² z` within 10⁻⁶, relative, at a step tolerance of 10⁻¹⁰
[tested: `tests/tier1/post/test_streamlines.py::test_ver114_a_streamlines_of_a_stagnation_flow_hold_r_squared_z_and_reach_the_window`].

### The stall

A solved velocity is continuous but its gradient jumps at each cell's edge. Where flow from both sides meets at an
edge, the direction turns back within a step: the full step and the two half steps then both fold back to almost
the same point, so the check accepts the step however short its chord. Before the stop below, one line of 576 on the
`solved` state's velocity took 2,000 steps of 3.4 × 10⁻⁷ nm, and its located reads took 9.5 s of one map
[verified][^wp824-item10].

A step whose chord is under half its length now ends its line. A field whose axial direction flips sign across
`z = 0.1` ends each line within a cell of that plane in under 100 vertices
[tested: `tests/tier1/post/test_streamlines.py::test_ver114_a_a_streamline_ends_where_the_flow_meets_itself_and_does_not_crawl`].
With the stop, a map's 30 streamlines of `u_m_s` on `solved`'s close-up, 1,191 vertices, take a median of 0.95 s
over five runs [verified][^wp824-audit].

[^wp824-item10]: WP8.24's item 10, commit `6d98fc0` (*fix: end a streamline where its step stalls*): measured on the workbench's `solved` state before the stop, 18 December 2026; 0.79 s after it.
[^wp824-audit]: `records/design/audit/wp8.24.json`, item 14's measures: `field_streamlines` on `solved`'s shown run over the u_z map's window (0, 12.5, −13, 13) nm, 0.68, 0.71, 0.95, 1.00 and 0.98 s, 18 December 2026.
