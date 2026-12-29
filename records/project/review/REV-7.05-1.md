---
id: REV-7.05-1
title: Each ion's current density is in no export and no view's list, and its error at a wall is not estimated for a run
area: numerics
severity: low
status: fixed
ruling: 'deferred by WP7.05''s plan (D9) to Phase 7''s exports package, WP7.11 (FR-28); RUL-7.05-5 delivers the density as solved, with its limits stated, and computes no caution; fixed by WP7.11''s item 3'
---

# REV-7.05-1: Each ion's current density is in no export and no view's list, and its error at a wall is not estimated for a run

Left by [WP7.05's plan](../../plans/phase-7/wp7.05-the-definitions.md), D9. The author ruled each ion's current
density into WP7.05 (RUL-7.05-2) and its delivery as solved, with its limits stated (RUL-7.05-5). From WP7.05 a
run's fields hold `j_<species>_A_m2`, an `(n, 2)` array on the fluid's nodes, and a definition reads it. Three
things do not follow:

- `post/export.py:export_fields`, the XDMF export (IF-07), calls `sampled_fields` and writes no current density.
- A new `(n, 2)` key enters no list of a view: `post/fields.py:_held` gives a vector's component only through
  `FIELD_ALIASES`, `gui/web/analysis.py:quantities_of` lists the keys of one dimension, and `plot/data.py`'s menu
  is written by hand. A map of it is drawn through a definition alone.
- No error is estimated for a run. Measured at WP7.05's plan by a spike outside the repository: on
  `examples/02-charged-pore/epnpns.case.yaml`, sodium's wall-normal part at the wall, zero in the model, is 42% of
  the fluid's largest current density at the shipped wall size of 0.35 nm, 3% at 0.1 nm and 0.5% at 0.05 nm; the
  diffusive part alone is as large as the fluid's largest there, and migration cancels it. On the uncharged test
  pore the wall-normal part over the pore's middle two thirds is 6%, 0.9%, 0.1% and 0.01% of the axial one at
  wall sizes of 1, 0.5, 0.25 and 0.125 nm, and the total 0.1 nm inside the pore's mouth is 19%, 13%, 5% and 2%
  below the recorded current.

**Deferred** to WP7.11, the exports. Its plan decides whether the export holds the density, and whether a run
states the density's error at its walls: the option the author did not take here, a caution where the wall's
mesh is coarser than a fifth of the Debye length, is a rule of thumb that still leaves 3% at 0.1 nm. A generated
mesh's sizing records its wall size and the Debye length (`mesh/sizing.py`); that plan grounds what a supplied
mesh records. A view's list of fields is Phase 8's rebuild.

**Fixed** at WP7.11's items 1 and 3 (RUL-7.11-2): the export holds each `j_<species>_A_m2`, and sampling a run's fields records each species' current into the boundary `wall` as `wall_current_A`, which `nanopnp export` and `RunData.wall_current_shares` give over the recorded current (VER-96 (e); VER-97). A view's list of fields stays Phase 8's rebuild.
