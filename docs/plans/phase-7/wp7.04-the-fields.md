# WP7.04 — The fields

**Status: delivered, 2 December 2026.**
A run's solved fields carry each field's order and branch, `FieldInfo`, and are read between their nodes by their
cell's own basis, six quadratic functions or, at order 3, ten cubic, of `ln c` on the logarithmic branch (§8.2.50
AZ2; D1, D2; REV-270 fixed). A point is located once, `SolutionFields.locate`, and every quantity read there; the
locator is `mesh/locate.py` (D3). A third-order run is kept at ten nodes per cell and read exactly (RUL-7.04-1; D4).
The library writes `<run>/fields.npz` under `nanopnp/solved-fields/v0.8`, a canonical header beside the arrays,
through `pipeline.run.write_fields`; the workbench calls it (§8.2.50 AZ5; D5). VER-91 reads a quadratic and a
cubic back within 10⁻¹⁴ on both branches (`tests/tier1/test_field_read.py`) and example 01's fields within
1.8 × 10⁻¹⁵ of the backend (`tests/tier2/test_examples_01_quickstart.py`). Live: a view reads a field through
`field_at` or `Located`, never on the split; a set's cells hold six nodes or ten; a change of the file's header
takes a new schema. The [change list](../../../CHANGELOG.md#080-alpha4) names the breaks.

Planned 2 December 2026 on the code at `fc98102`: drafted, then finished after the author's ruling, by Fable 5.2 at
high effort, under `/np-carry`; built by Opus 5.5 at high effort. It inherits WP7.02's error base and WP7.03's
catalogue of quantities.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A map, a cut line, a probe and a difference of two runs show the solved field itself at every
point. Today they read between a cell's stored points along straight lines, exact only at those points: on a test
pore the error was a quarter of a percent of the field's size, and for two runs on different meshes it can exceed
their real difference near the pore wall. The program now reads by the curved shape the solver used, also where
it solved for the logarithm of a concentration. As you ruled, a run solved with third-order
elements is kept at ten points per cell and read exactly too, so every view works at every order. The workbench's file of
fields is written by the library under a new format name; an old one is written again. No
current, conductance or stored number moves.

**Cost.** One carried session, 4 to 7 agent hours; your touches are this decision and two merges. A third-order
run's file of fields is about twice as large. Reading a million points takes a second.

**What could go wrong.** A wrong weight would show a slightly wrong map: a test reads known curves back to twelve
digits at every order, and another compares with the solver's own values. Between stored
points a concentration can read below zero where the solver's curve dips; it is shown, and leaves a gap on a
logarithmic scale. A third-order run exported for other viewers stays exact at six points per
cell only; an open item gives that to the exports package.

**Your call.** None now: merge this plan to approve it.

**Outcome.** Reviewed by `np-reviewer` (report `docs/code_reviews/wp7.04.md`): seven hunt findings and none of its
own; six fixed in `e6751a5` (a map is signed only where the nodal range crosses zero; the read keeps owner and
barycentric coordinates, not the basis; the reader refuses a malformed file; each write has its own partial file;
a test name; the concept's marks), one test outside the test scope dropped in `270f85a`; none left, no review item
but REV-7.04-1. Measured cost: 1 session, 7 sub-agents, 2.0 agent hours and 4 touches to the review's end;
claude-fable-5-2 0.16 M out, claude-opus-5-5 0.21 M out, claude-sonnet-5-5 0.00 M out.

## Execution brief

**Scope.** A run's solved fields carry each field's element order and whether its unknown is `ln c`; a point is
located once and each quantity read there by the basis of its cell's nodes, six quadratic functions or, at order
3, ten cubic, of `ln c` on the logarithmic branch; the library writes the fields file, under a new schema name.
The values read between nodes become the solved field's own (§8.2.50 AZ2). No stage key, stored number or nodal
value of a run at order 2 changes.

**Dependencies.** WP7.03, merged. None on another stream.

**Pointers.** §8.2.50 AZ2; RUL-7.04-1; REV-270; REV-7.04-1; §3.1's NOTE on a field read between its nodes;
§5.3.3's NOTE on the solved-fields file; §8.1's Phase 7 row and GUI increment 7; §2.7's v0.8 row; IF-07's NOTE on
field export; NUM-01 to NUM-03; §5.3.1's NOTE on `numerics.elements`; §8.2.50 AZ5; §8.2.6 F4; FR-30; FR-32;
VER-33; VER-61; VER-62; VER-91, born here; the architecture survey's R3.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What a run's fields carry | `SolutionFields` moves to `post/fields.py`, with its file's reader and writer, and gains `info`, a `FieldInfo(order, logarithmic)` for each field it holds, checked when it is built. Its `whole` and `fluid` sets, the nodal values in SI and the concentrations as `c` stay. `post.export` still exports the moved names | The phase entry; R3. A field's domain is the set that holds it. Decided by the plan |
| D2. The read between nodes | `field_at`, and all that reads through it, finds a point's parent cell and evaluates there the basis of the cell's nodes, six quadratic functions or ten cubic (D4), on the nodal values: of `ln c` for a logarithmic field, exponentiated after. A field of lower order than its nodes is read by them, exactly. A value read on the default branch may leave the range of its nodes, a concentration below zero among them | Settled: AZ2; REV-270. The undershoot is shown, not clipped: decided by the plan |
| D3. Located once | `SolutionFields.locate(r_nm, z_nm)` gives a `Located`, whose `read(quantity)` and `inside(domain)` reuse one search for each node set. `field_at`, `field_grid`, `field_difference` and the figures' streamlines go through it. `locate_points` moves to a new `mesh/locate.py` | The phase entry; R3. Decided by the plan |
| D4. A field solved at order 3 | No view refuses it. Each node set, `whole` and `fluid` apart, is laid out for the highest order among its fields, 2 at least: at order 3 a cell has ten nodes, its corners, the thirds of each edge and its centroid, and every field of the set is sampled there through a carrier of its own order. `fields_of` asks `sampled_fields` for these nodes | Ruled by the author, RUL-7.04-1, on the phase's open decision 13: "Read it exactly, at ten points per cell". The layout: decided by the plan |
| D5. The fields file | Schema `nanopnp/solved-fields/v0.8`, at `<run>/fields.npz`: a header, a Pydantic model in the canonical encoding, beside the arrays. `pipeline.run.write_fields(directory)` writes it when asked; the workbench's worker calls it and removes the `viewer/fields.npz` it wrote before. A file of another schema, or of another solve, reads as not written and is written again. The run record is unchanged | The phase entry; AZ5; §5.3.1's NOTE on `outputs:`. The run's manifest already holds the orders, and the branch as a switch off its default (NUM-03; FR-25). Decided by the plan |
| D6. What is drawn, not read | `plot_field` keeps shading the nodal values, on each cell's four triangles or, at ten nodes, nine. The XDMF export keeps the P2 nodes: XDMF names no ten-node triangle, so a third-order field is exact there at its nodes alone, as IF-07's NOTE now says (REV-7.04-1, WP7.11's) | REV-270: "On one run this is drawing"; IF-07's NOTE. Decided by the plan |
| D7. The test, VER-91 | Tier 1, through the backend's sampling: a quadratic in each P2 field and a linear pressure are read back between nodes within 10⁻¹² of the field's largest magnitude, on both branches, through the file and through `locate`; a cubic at order 3 within the same bound. Tier 2: on example 01's run the read equals the backend's own evaluation within 10⁻¹⁰ | §8.1's gate, registered at the phase's plan; RUL-P7.1-8; RUL-7.04-1. Decided by the plan |
| D8. Public names | `RunResult.fields` keeps its shape and gains `info`; a third-order run's cells have ten columns. `changelog.d/wp7.04.md` lists the values moved between nodes, the ten-node cells, the new schema and place of the file, and the moved and renamed names. `Registrar.API_VERSION` stays | F4; no door takes the fields. Decided by the plan |

### Grounding

Each fact is read on `fc98102`.

**D1.**

- `post/export.py:SolutionFields` is a frozen dataclass: `model`, `whole` and `fluid` as
  `(points_m, cells, values)`, `wall_extent_nm`, `bulk_mol_m3`. `cells` is `(n, 6)`, corners in columns 0 to 2
  and the midsides of edges (0, 1), (1, 2), (2, 0) in 3 to 5. It holds no order and no branch.
- It is built in `post/export.py:fields_of` and `read_solution_fields`, and by hand in
  `tests/tier1/test_analysis.py` (twice) and `tests/tier1/test_figures.py:_fields`, which item 1 gives an `info`.
  The notebooks 03, 05 and 06 read `run.fields.fluid[0]`, so the tuples keep their shape.
- `post/export.py:sampled_fields` walks `model.fields` (`physics/interface.py:Field`: `name`, `element`,
  `order`, `domain`), samples each at the P2 nodes through a carrier of the field's own order, and
  exponentiates a field named by `logarithmic_fields(model)` after sampling. `SampledFields` holds `whole` and
  `restricted` by attribute name (`attribute_name`: `phi_V`, `u_m_s`, `p_Pa`, `c_<s>_mol_m3`). The change
  records `FieldInfo(field.order, field.name in logarithmic)` under the same name.
- `post/fields.py` imports `SolutionFields` under `TYPE_CHECKING` and imports no backend. `post/export.py`
  imports `solve.state` and `physics` at module scope and the backend inside functions. After the move
  `post/export.py` imports the type from `post/fields.py`.
- `SolutionFields` is no name of `nanopnp.PUBLIC`; `RunResult.fields` (`pipeline/run.py`) returns it, through
  `post/export.py:solution_fields`, which keeps the last two restores by the solve's hash.

**D2.**

- `post/fields.py:field_at` reads `field_values`, builds `field_split` (the four linear triangles of each
  cell, kept by the identity of the two arrays), locates in `_weights` on `split.triangles` and reads in
  `_interpolated` with three barycentric weights.
- Its callers: `field_grid`, `plot/data.py:sampled` (the cutlines and `plot/panels.py:_streamlines`),
  `gui/web/analysis.py:cut_chart` and `gui/web/analysis_tools.py:_probe_rows`. `field_difference` calls
  `_weights` and `_interpolated` itself.
- A mesh is straight-sided: `mesh.Curve` is called in `mesh/primitives.py:mesh_cylinder_pore_3d` alone, which
  no case reaches, and `post/export.py:p2_nodes` places each midside at the mean of its edge's ends.
- The default branch solves `c`: `io/case.py`'s `numerics.log_variables` defaults to false.
  `plot/panels.py:_shown` takes `log₁₀(c / c_bulk)` with the warnings off, so a cut `relative` to the bulk
  shows a gap where a read concentration is not positive.
- `tests/tier2/test_examples_01_quickstart.py:test_cutline_matches_the_p2_nodes_on_the_axis` reads the axis's
  nodes through `axial_cutline`; the P2 read returns a node's value at the node.
- `tests/tier1/test_analysis.py:test_fr32_each_point_is_read_on_the_lowest_split_triangle_holding_it` holds
  `r² + z²` to the split's linear read; under D2 the read is `r² + z²` itself.

**D3.**

- `charge/deposit.py:locate_points(vertices_nm, triangles, points_nm, *, cell_nm)` returns the lowest-indexed
  linear triangle holding each point, or -1, within `BARYCENTRIC_TOL`, in chunks of `LOCATE_CHUNK`. Its users
  are `charge/deposit.py:locate` and `post/fields.py:_weights`.
- `docs/project/modularity-layering.yaml` holds `post → mesh`, `charge → mesh` and `post → charge`, the last
  also used by `post/export.py`. The move adds and removes no row.
- `post/fields.py:FieldSplit` holds `vertices_nm`, `triangles`, `cell_nm` and `box_nm`; `plot/panels.py:plot_field`
  draws on its `triangles`. `_weights` leaves out a point off the box by more than `cell_nm` before it locates.
- `field_difference` locates each run twice where the quantity is the potential: on the fluid for the mask and
  on the whole domain for the value.

**D4.** Grounded again after the ruling.

- `pipeline/checks.py:_ORDERS` accepts `P1`, `P2` and `P3` for each of `numerics.elements.phi`, `c`, `u` and
  `p`; `element_orders` returns the three orders, `phi` and `c` sharing one. The package leaves both.
- `physics/coupled_model.py:CoupledModel` takes `order`, `velocity_order` and `pressure_order`, by default 1.
  `create("epnp-ns", order=3)` builds every field but the pressure at order 3;
  `create("epnp-ns", velocity_order=3, pressure_order=2)` builds the velocity alone at 3, so `whole` keeps
  six-node cells beside a `fluid` of ten.
- `sampled_fields` takes its nodes from `p2_nodes(mesh)` and `p2_nodes(mesh, materials=fluid)` and samples through
  `sample_at(..., order=field.order)`: at order 3 right at the P2 nodes, and a quadratic stand-in between them.
  Its callers are `fields_of` and `export_fields`; the second writes `"triangle6"` cells from `sampled.omega` and
  `sampled.omega_w`, and keeps the P2 nodes.
- `p2_nodes` numbers the vertices before the midsides, finds a midside by the `frozenset` of its edge's ends,
  and compresses to the nodes its materials use. `P2Nodes` is named in `post/export.py` alone; `p2_nodes` also
  in `tests/tier1/test_field_export.py`.
- `meshio/xdmf/common.py:meshio_to_xdmf_type` maps `triangle` and `triangle6` and no ten-node triangle.
- Of a set's `cells`, `post/fields.py:subdivided` reads six columns, and through `field_split` feeds the read and
  `plot_field`; `plot/data.py:fluid_outline_nm` reads columns 0 to 2. Every other reader takes points or values.
- `tests/tier2/test_val06_2wcd.py` walks a P3 case, is `nightly` and reads no `SolutionFields`. No example,
  notebook or shipped case sets an order of 3.
- A figure is drawn on request (`core/stages.py:figure_target`), never by the walk.
- Measured by a spike outside the repository on D7's mesh and `create("epnp-ns", order=3)`, with item 3's nodes
  and basis: a cubic in each field, the pressure linear, is read back at 20,000 points within 9 × 10⁻¹⁵ of its
  largest magnitude, and within 4 × 10⁻¹⁴ on the logarithmic branch; the read of a state that is no polynomial
  equals the backend's evaluation within 5 × 10⁻¹⁵; the same cubic kept at the P2 nodes and read by six
  functions misses by 1.6 × 10⁻³. `whole` holds 595 nodes where the P2 set holds 273.

**D5.**

- `post/export.py:write_solution_fields(fields, path, *, solve)` writes one `.npz` beside and renames it:
  `schema` (`FIELDS_FILE_SCHEMA`, `nanopnp/fields/v0.6`), `solve`, `model`, `wall_extent_nm`,
  `<set>_points_m`, `<set>_cells`, `<set>:<attribute>` and `bulk:<attribute>`. `read_solution_fields` refuses
  another schema with `InvalidValueError` carrying the file. `io/artefact.py:FIELDS_SCHEMA`,
  `nanopnp/fields/v0.5`, is stage 7's artefact.
- The one caller of the writer is `gui/render.py:render_fields`, a child process: it calls `_state_path`,
  `open_run(run)` and writes `opened.fields` to `run / VIEWER_DIRNAME / FIELDS_FILENAME`. The one reader's
  caller is `gui/web/analysis.py:AnalysisModel.fields`, which keeps the last files read by path and
  modification time and returns `None` where the file's `solve` is not the record's.
- `pipeline/run.py:open_run(directory, *, store=None)` returns a `RunResult` with its `directory`.
- `core/hashing.py:canonical` and `decode_floats` round-trip a float exactly, as `io/runs.py` uses them.
- A stale `viewer/fields.npz` is read by nothing after the change.

**D7.**

- `tests/tier1/test_analysis.py:_populated` sets each field of `create("epnp-ns")` on
  `mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0)` through `Set`, the fluid's with `definedon`, and
  `fields_of` samples it; `field_scale` gives each field's SI scale.
- `create("epnp-ns", log_variables=True)` builds the logarithmic branch, whose components hold `ln c`.
- Measured on that mesh by a spike outside the repository, with the six basis functions of item 2's details:
  a quadratic is read back within 5 × 10⁻¹⁵ of its largest magnitude on both branches, where today's read
  misses by 2.6 × 10⁻³; the read of a state that is no polynomial equals the backend's evaluation within
  5 × 10⁻¹⁵; 10⁶ points are located and read in 0.9 s among its 85 fluid cells.
- `tests/tier2/test_examples_01_quickstart.py:test_field_on_a_grid_matches_sample_at` gets its fields from
  `solution_fields(inputs, solution)` and its state from `restored(inputs, solution)`, on `cached_run`'s result.
- The highest `VER-` identifier before this plan is VER-90.

### Implementation details

**Item 1, the type.** In `post/fields.py`:

```python
@dataclass(frozen=True)
class FieldInfo:
    order: int
    logarithmic: bool = False
```

`SolutionFields.info: dict[str, FieldInfo]`, by attribute name, default empty. `__post_init__` raises
`InvalidValueError` where a key of `whole[2]` or `fluid[2]` has no row, a row names no key, an order is not 1, 2
or 3, a set's `cells` have neither six nor ten columns, or a field of order 3 lies in a set of six.

**Item 2, the read.** With `λ1`, `λ2` the barycentric coordinates of the point on the parent's corners
(`cells[:, :3]`) and `λ0 = 1 − λ1 − λ2`, the six values, in the columns' order, are

```text
λ0(2λ0 − 1), λ1(2λ1 − 1), λ2(2λ2 − 1), 4λ0λ1, 4λ1λ2, 4λ2λ0
```

`FieldSplit` gains `corners`, the parents' `(n, 3)` triangles, and `corner_nm`, their bucket size, the median
parent edge bounded by `LOCATE_BUCKETS` as `cell_nm` is; the read locates on `corners`, after the box test
`_weights` makes today. A logarithmic field is read as
`exp(basis · log(max(nodal, tiny)))`, `tiny` the smallest normal double.

**Item 2, `Located`.** A frozen dataclass of `fields`, `shape` and the `(n, 2)` points in nm, with a private
table, by node set, of each point's parent cell (-1 outside) and its basis values, filled on a set's first
use. `read(quantity)` returns an array of `shape`, NaN outside the field's set; `inside(domain)`, `domain`
`"whole"` or `"fluid"`, a boolean array of `shape`.

**Item 3, the ten nodes.** In `post/export.py`, `P2Nodes` is renamed `CellNodes`, and
`p3_nodes(mesh, *, materials=None)` stands beside `p2_nodes`. Before it compresses as `p2_nodes` does, vertex `v`
is node `v`; edge `e` holds nodes `nv + 2e` and `nv + 2e + 1`, the first a third of the way from its
lower-numbered vertex; element `k` holds `nv + 2·nedge + k`, its centroid. A cell's row is its three corners;
then, for the edges (0, 1), (1, 2), (2, 0) in turn, the node nearer the edge's first corner and the other; then
the centroid: Gmsh's and VTK's ten-node triangle. `sampled_fields` gains `own_nodes: bool = False`: with it a
set's nodes are `p3_nodes` where a field of the set is of order 3, and `p2_nodes` otherwise. `SampledFields`
gains `info`. The ten basis values, in the columns' order:

```text
½λ0(3λ0 − 1)(3λ0 − 2), ½λ1(3λ1 − 1)(3λ1 − 2), ½λ2(3λ2 − 1)(3λ2 − 2),
(9/2)λ0λ1(3λ0 − 1), (9/2)λ0λ1(3λ1 − 1), (9/2)λ1λ2(3λ1 − 1), (9/2)λ1λ2(3λ2 − 1),
(9/2)λ2λ0(3λ2 − 1), (9/2)λ2λ0(3λ0 − 1), 27λ0λ1λ2
```

`subdivided` splits a ten-column cell into the nine triangles (0, 3, 8), (3, 4, 9), (4, 1, 5), (3, 9, 8),
(4, 5, 9), (8, 9, 7), (9, 5, 6), (9, 6, 7), (7, 6, 2).

**Item 5, the file.** `np.savez`, written beside and renamed as today. Entries:

| Entry | Content |
|---|---|
| `header` | A string: `canonical(FieldsHeader.model_dump(by_alias=True))` |
| `whole_points_m`, `fluid_points_m` | `(n, 2)` float64 |
| `whole_cells`, `fluid_cells` | `(m, 6)` or `(m, 10)` integers |
| `whole:<attribute>`, `fluid:<attribute>` | float64, `(n,)` or `(n, 2)` |

`FieldsHeader`, frozen, `extra="forbid"`: `schema` (`nanopnp/solved-fields/v0.8`), `solve`, `model`,
`wall_extent_nm` (two floats or null), `bulk_mol_m3` (by attribute) and `fields`, by attribute:
`{"domain": "whole" | "fluid", "order": 1 | 2 | 3, "logarithmic": bool}`. The reader parses the header with
`decode_floats`, refuses a file with no header or another schema with `InvalidValueError` carrying the file and
naming the schema it reads, then validates. `FIELDS_FILENAME = "fields.npz"` moves to `post/fields.py`.

`pipeline.run.write_fields(directory: Path, *, store=None) -> Path` opens the run with `open_run`, writes its
`fields` with the solve artefact's hash to `directory / FIELDS_FILENAME`, whatever is there, and returns the
path. `render_fields` calls it after `_state_path`, then unlinks `viewer/fields.npz` where one is left.
`AnalysisModel.fields` reads `run / FIELDS_FILENAME` and returns `None` on the reader's refusal, as it does today.

**The parts of `tests/tier1/test_field_read.py`**, each within 10⁻¹² of the field's largest magnitude:

- (a) On `_populated`'s mesh and model, each of φ, `c_i`, `u_r`, `u_z` its own quadratic and `p` linear, sampled by
  `fields_of`: the read at 10⁴ random points inside random cells of the field's set equals the polynomial times
  `field_scale`.
- (b) The same with `log_variables=True` and `ln c_i` quadratic, against the exponential; the same fields with
  `logarithmic` set false miss by more than 10⁻⁶.
- (c) At every node, the axis's among them, the read is the nodal value.
- (d) `locate` once, then `read` of each quantity, equals `field_at` bit for bit; `inside("fluid")` is false in
  the membrane, where the potential reads finite.
- (e) Written and read back, `info` and every array are equal and each read bit-equal; a file with no header,
  and one of another schema, are refused with the file.
- (f) With `create("epnp-ns", order=3)`, on both branches, a cubic in each field and `p` linear: both sets' cells
  have ten columns, and (a) to (e) hold; `field_difference` of the fields against themselves is zero over the
  fluid, and with Matplotlib `plot_field` draws the potential and `u_z`; a `SolutionFields` built from
  `sampled_fields` at its default nodes, its orders given as 2, misses by more than 10⁻⁶. With `velocity_order=3, pressure_order=2`, `whole` has
  six columns and `fluid` ten, and each field reads back. A `SolutionFields` with a key and no row, and one with
  a field of order 3 on six-column cells, are refused.

### Work items

- [x] 1. `src/nanopnp/post/fields.py`, `post/export.py`: `FieldInfo`, `SolutionFields.info` and its checks, the
  type and its file functions moved, `sampled_fields` recording each field's info (D1); done when
  `tests/tier1/test_analysis.py`, `tests/tier1/test_figures.py` and `tests/tier1/test_field_export.py` pass.
  **Executor:** main
- [x] 2. `src/nanopnp/mesh/locate.py`, `charge/deposit.py`, `post/fields.py`, `plot/panels.py`: the locator moved;
  `locate`, `Located` and the six-node read; `field_at`, `field_grid`, `field_difference` and `_streamlines`
  through them (D2, D3); done when `tests/tier1/test_field_read.py` (a) to (d), `tests/tier1/test_analysis.py`,
  `tests/tier1/test_figures.py` and `tests/tier1/test_charge_deposit.py` pass. **Executor:** main
- [x] 3. `src/nanopnp/post/export.py`, `post/fields.py`: `p3_nodes`, `sampled_fields`' `own_nodes`, which
  `fields_of` sets, the ten-node read and the nine-triangle split (D4, D6); done when
  `tests/tier1/test_field_read.py` (f), `tests/tier1/test_field_export.py` and `tests/tier1/test_figures.py`
  pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `src/nanopnp/post/fields.py`, `pipeline/run.py`, `gui/render.py`, `gui/web/analysis.py`: the file under
  its new schema and place, `write_fields`, the worker and the model (D5); done when
  `tests/tier1/test_field_read.py` (e), `tests/tier1/test_analysis.py` and `tests/tier1/test_gui_render.py` pass.
  **Executor:** main
- [x] 6. `tests/tier2/test_examples_01_quickstart.py`: the read against the backend (D7); done when it passes.
  **Executor:** main
- [x] 7. The records (D8): `changelog.d/wp7.04.md`; a concept under `knowledge/06-numerics-fem/` with the
  measured reads, and its `knowledge/log.d/` note; `docs/project/review/REV-270.md` set `fixed`; the `open:` of
  AZ2 and AZ5 in `specification/history/holds-now.yaml` and of RUL-7.04-1 in its holds file dropped; done when
  `uv run just docs` and the land's push gate pass. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_field_read.py`, new | 1 | VER-91 | Parts (a) to (f) of *Implementation details*: polynomials set through `_populated`'s `Set` on its mesh and sampled by `fields_of`, read between nodes, at the nodes, through `locate` and through the file, at orders 2 and 3 on both branches, each with a control that fails | 10⁻¹² of the field's largest magnitude (§8.1's gate) |
| `tests/tier1/test_analysis.py` | 1 | FR-32 | The split's test becomes: `r² + z²` differenced against zero reads `r² + z²` at each cell's centre, the mask as before; the file test writes `fields.npz` under the new schema | 10⁻¹² relative |
| `tests/tier2/test_examples_01_quickstart.py` | 2 | VER-91; FR-30 | Fields and state as `test_field_on_a_grid_matches_sample_at` gets them. At the centroid of 25 cells of each `h1` field's own set, `field_at` equals `state.component(name)(mesh(r, z))`, exponentiated on the logarithmic branch, times `field_scale` | 10⁻¹⁰ of the field's largest nodal magnitude: two evaluations of one polynomial, round-off of order `ε·|x|/h`, 10⁻¹³ for a 0.1 nm cell 50 nm from the origin |

`uv run pytest tests/tier1/test_field_read.py tests/tier1/test_analysis.py tests/tier1/test_figures.py`; the land
runs the rest. The nine-triangle shading and the worker: the code and review (§8.2.13 N1).

### Out of scope

- The explorer's own rework and the three caches of a run's fields: Phase 8's tree (REV-270's placement).
- An exported field's statement of its order and its branch, and a third-order field exported exactly: WP7.11,
  which exports from D5's file (REV-7.04-1).
- A facade that reads a run's fields through `api` alone: WP7.05.
- The definitions evaluated on located points: WP7.05, on D3's `Located`.

### Open questions

None: the phase's open decision 13 is ruled (RUL-7.04-1).
