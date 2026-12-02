WP7.04: the fields; tag `v0.8.0-alpha.4` once merged (FR-30; FR-32; VER-91; §8.2.50 AZ2, AZ5; RUL-7.04-1;
REV-270). The [plan](../docs/plans/phase-7/wp7.04-the-fields.md) records the work.

- **Changed** (§8.2.50 AZ2): a map, a cut line, a probe, a grid and the difference of two runs read a solved field
  between its nodes by its cell's own basis, six quadratic functions or, at order 3, ten cubic, of `ln c` on the
  logarithmic branch and exponentiated after. They read the solved field itself, where they read linearly on each
  cell's four split triangles; the values between nodes move, by up to a few parts in a thousand of the field's
  size, and no value at a node, no current, conductance or stored number moves. On the default branch a
  concentration read between nodes can fall below zero where the solver's curve dips; it is shown, not clipped,
  and leaves a gap on a logarithmic scale.
- **Changed** (RUL-7.04-1): a run solved at order 3 is kept at ten nodes per cell, its corners, the thirds of each
  edge and its centroid, in Gmsh's and VTK's order, and read exactly; a node set whose fields are all of order 2 or
  less keeps six. `RunResult.fields`' cells then have ten columns. A third-order field exported by `export_fields`
  stays at the P2 nodes, exact there alone (IF-07's NOTE; REV-7.04-1).
- **Changed** (breaking; §8.2.50 AZ5): a run's fields file is `<run>/fields.npz`, under the schema
  `nanopnp/solved-fields/v0.8`, with a header in the canonical encoding naming each field's node set, order and
  branch; the library writes it, `nanopnp.pipeline.run.write_fields(directory)`. The workbench writes it there and
  removes the `viewer/fields.npz` an earlier version wrote; a file of another schema is refused, naming the file,
  and written again. Migration: none; open the run in the workbench, or call `write_fields`.
- **Changed** (code): `SolutionFields`, `read_solution_fields`, `write_solution_fields` and `FIELDS_FILE_SCHEMA` move
  to `nanopnp.post.fields`, and `nanopnp.post.export` still exports them; `SolutionFields` gains `info`, each
  field's `FieldInfo(order, logarithmic)`, checked when it is built, and `locate(r_nm, z_nm)`, which returns a
  `Located` that reads any quantity at the points with one search. `FIELDS_FILENAME` moves from `nanopnp.gui.render`
  to `nanopnp.post.fields`, and `RenderedFields` keeps only `path`. `locate_points` moves from
  `nanopnp.charge.deposit` to `nanopnp.mesh.locate`. `P2Nodes` is renamed `CellNodes`, and `p3_nodes` stands beside
  `p2_nodes`. `FieldSplit` gains `corners` and `corner_nm`, and loses `cell_nm`, which nothing read. A field held by
  both node sets is refused.
- **Added** (VER-91): a Tier 1 test reads back a quadratic in each field and, at order 3, a cubic, on both branches,
  between nodes, at the nodes, through `locate` and through the file, within 10⁻¹² of the field's size; a Tier 2
  test holds example 01's read to the solver's own evaluation within 10⁻¹⁰.
