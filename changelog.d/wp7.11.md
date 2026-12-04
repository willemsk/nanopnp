WP7.11: the tolerances argued and the exports (FR-28; IF-07; NUM-08; NUM-16; VER-03; VER-96; VER-97; RUL-7.11-1 to
RUL-7.11-4). The [plan](../docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md) records the work.

- **Added** (commands): `nanopnp export RUN [--out DIR] [--store S]` and `RunData.export()` write a finished run's
  fields, restored from the store, and the run folder's `case.yaml`, byte for byte, by default into `RUN/export`.
  A store that holds no solve is refused, naming the store and the stages the run's record reached.
- **Added** (outputs): each run measures each species' current into the pore's wall, `2π ∫ |j_i · n| r ds`, zero
  in the model, and records it as `wall_current_A` in the fields file and the export. `nanopnp export` and
  `RunData.wall_current_shares()` give it over the species' recorded current: 9.5% for sodium on example 02 at
  the shipped wall size. It gates nothing and moves no reported number. A transport run's fields file written
  before is written again.
- **Added** (exports): `nanopnp stage region CASE --export x.yaml` copies the stored region record, and
  `nanopnp stage charge CASE --export x --field solid_fraction` writes stage 7's solid fraction χ as a field
  document with its `.npz`, or as `.dx`, `.mrc` or `.ccp4`.
- **Changed** (exports): the export schema is `nanopnp/export/v0.8`. An export holds each species' current
  density `j_<species>_A_m2`, and states each field's element order and whether it was solved as `ln c` in its
  attribute `fields`. A run solved with third-order elements writes `<stem>.vtu`, VTK's cubic triangles with ten
  nodes a cell, and its attributes in `<stem>.json`, so its fields are held exactly. A stored report that
  exports is written again.
- **Changed** (specification): NUM-08 names its tolerance, 10⁻¹² relative, and NUM-16's residual floor and
  increment cap are argued with measured numbers. VER-03's tests hold each published value to half a unit of its
  last digit, and its row gains `ε_r(5.3 M) = 42.67`.
- **Changed** (measurement; REV-182): the polar hydrogens, whose kernels are narrower than the density grid's
  spacing, move the protonated 2WCD profile by 0.011 nm more than the hydrogen-free one between grids of 0.05 and
  0.025 nm, within the contour's 0.02 nm simplification tolerance; the protonated default stands.
- **Changed** (documentation): the guides cover the run's export, the current into the wall and how VTK and
  ParaView read an exported field between its nodes. ParaView 5.13.3, headless, read the exports of examples 01
  and 02 as solved, within 1.1e-7 of each field's largest value; the desktop window was not tried (REV-285).
