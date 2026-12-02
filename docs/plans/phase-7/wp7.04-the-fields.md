# WP7.04 — The fields

**Status: draft, not started; D4 waits for the author.** Drafted 2 December 2026 on the code at `fc98102` by
Fable 5.2 at high effort, under `/np-carry`. It inherits WP7.02's error base and WP7.03's catalogue of
quantities.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

*Written with the rulings, by the helper that finishes the plan.*

## Execution brief

**Scope.** A run's solved fields carry each field's element order and whether its unknown is `ln c`; a point is
located once in the fields' cells and each quantity read there by its cell's six P2 basis functions, of `ln c` on
the logarithmic branch; the library writes the fields file, under a new schema name. The values a map, a cut, a
probe and a difference read between nodes become the solved field's own (§8.2.50 AZ2). No stage key, stored number
or nodal value changes.

**Dependencies.** WP7.03, merged. None on another stream.

**Pointers.** §8.2.50 AZ2; REV-270; §8.1's Phase 7 row and GUI increment 7; §2.7's v0.8 row; IF-07's NOTE on
field export; NUM-01 to NUM-03; §5.3.1's NOTEs on `outputs:` and `numerics.elements`; §8.2.50 AZ5; §8.2.6 F4;
FR-30; FR-32; VER-33; VER-61; VER-62; VER-91, born here; the architecture survey's R3.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What a run's fields carry | `SolutionFields` moves to `post/fields.py`, with its file's reader and writer, and gains `info`, a `FieldInfo(order, logarithmic)` for each field it holds, checked when it is built. Its `whole` and `fluid` sets, the nodal values in SI and the concentrations as `c` stay. `post.export` still exports the moved names | The phase entry; R3. A field's domain is the set that holds it. Decided by the plan |
| D2. The read between nodes | `field_at`, and all that reads through it, finds a point's parent cell and evaluates the six P2 basis functions there on the nodal values: of `ln c` for a logarithmic field, exponentiated after. A P1 field is read by the same basis, exactly. A value read on the default branch may leave the range of its nodes, a concentration below zero among them: it is the solved quadratic | Settled: AZ2; REV-270. The undershoot is shown, not clipped: decided by the plan |
| D3. Located once | `SolutionFields.locate(r_nm, z_nm)` gives a `Located`, whose `read(quantity)` and `inside(domain)` reuse one search for each node set. `field_at`, `field_grid`, `field_difference` and the figures' streamlines go through it. `locate_points` moves to a new `mesh/locate.py` | The phase entry; R3. Decided by the plan |
| D4. A field solved above order 2 | **The author's.** Proposed: refused. `sampled_fields` refuses a model that solves a field at order 3, naming the field, its order and the case path, so `RunResult.fields`, a figure of the fields, the fields file and the XDMF export refuse it; a case asking `outputs: [fields]` at order 3 is refused when it is resolved. The solve and its quantities are untouched | The phase's open decision 13; AZ2: "refused or read through the backend". The six nodes hold a field of order 3 at the nodes alone, and today it is read between them unmarked |
| D5. The fields file | Schema `nanopnp/solved-fields/v0.8`, at `<run>/fields.npz`: a header, a Pydantic model in the canonical encoding, beside the arrays. `pipeline.run.write_fields(directory)` writes it when asked; the workbench's worker calls it and removes the `viewer/fields.npz` it wrote before. A file of another schema, or of another solve, reads as not written and is written again. The run record is unchanged | The phase entry; AZ5; §5.3.1's NOTE on `outputs:`, which writes no field file nobody asked for. The run's manifest already holds the orders, and the branch as a switch off its default (NUM-03; FR-25). Decided by the plan |
| D6. What is drawn, not read | `plot_field` keeps shading the nodal values on each cell's four triangles, and the XDMF export keeps the nodal values at the P2 nodes. Neither reads a value between nodes | REV-270: "On one run this is drawing"; IF-07's NOTE. Decided by the plan |
| D7. The test, VER-91 | Tier 1, through the backend's sampling: a quadratic in each P2 field and a linear pressure are read back between nodes within 10⁻¹² of the field's largest magnitude, on both branches, at the nodes, through the file and through `locate`. Tier 2: on example 01's run the read between nodes equals the backend's own evaluation within 10⁻¹⁰ | §8.1's gate, registered at the phase's plan; RUL-P7.1-8. Decided by the plan |
| D8. Public names | `RunResult.fields` keeps its shape and gains `info`. `changelog.d/wp7.04.md` lists the values moved between nodes, the new schema and place of the file, the refusal of D4 and the moved names. `Registrar.API_VERSION` stays | F4; no door takes the fields. Decided by the plan |

### Grounding

Each fact is read on `fc98102`.

**D1.**

- `post/export.py:SolutionFields` is a frozen dataclass: `model`, `whole` and `fluid` as
  `(points_m, cells, values)`, `wall_extent_nm`, `bulk_mol_m3`. `cells` is `(n, 6)`, corners in columns 0 to 2
  and the midsides of edges (0, 1), (1, 2), (2, 0) in 3 to 5. It holds no order and no branch.
- It is built in `post/export.py:fields_of` and `read_solution_fields`, and by hand in
  `tests/tier1/test_analysis.py` (twice) and `tests/tier1/test_figures.py:_fields`. The notebooks 03, 05 and 06
  read `run.fields.fluid[0]`, so the tuples keep their shape.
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

**D4.**

- `pipeline/checks.py:_ORDERS` accepts `P1`, `P2` and `P3` for each of `numerics.elements.phi`, `c`, `u` and
  `p`; `element_orders` returns the three orders, `phi` and `c` sharing one.
- `physics/coupled_model.py:CoupledModel` takes `order`, `velocity_order` and `pressure_order`;
  `create("epnp-ns", order=3)` builds every field but the pressure at order 3.
- At order 3 `sampled_fields` samples the P3 field at the P2 nodes: right there, and a quadratic stand-in
  between them.
- `tests/tier2/test_val06_2wcd.py` walks a P3 case `upto="solve"` and reads the restored state through the
  backend; it reads no `SolutionFields`. No example, notebook or shipped case sets an order of 3.
- `pipeline/checks.py:_check_outputs` holds the refusals of an output word at resolution;
  `post/stage.py:_export` reaches `export_fields`, and so `sampled_fields`, only where `outputs` names `fields`.
- A figure is drawn on request (`core/stages.py:figure_target`), never by the walk.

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
- The highest `VER-` identifier is VER-90.

### Implementation details

**Item 1, the type.** In `post/fields.py`:

```python
@dataclass(frozen=True)
class FieldInfo:
    order: int
    logarithmic: bool = False
```

`SolutionFields.info: dict[str, FieldInfo]`, by attribute name, default empty. `__post_init__` raises
`InvalidValueError` where a key of `whole[2]` or `fluid[2]` has no row, a row names no key, or an order is not 1
or 2 (D4, as ruled).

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
table, by node set, of each point's parent cell (-1 outside) and its six basis values, filled on a set's first
use. `read(quantity)` returns an array of `shape`, NaN outside the field's set; `inside(domain)`, `domain`
`"whole"` or `"fluid"`, a boolean array of `shape`.

**Item 3, the file.** `np.savez`, written beside and renamed as today. Entries:

| Entry | Content |
|---|---|
| `header` | A string: `canonical(FieldsHeader.model_dump(by_alias=True))` |
| `whole_points_m`, `fluid_points_m` | `(n, 2)` float64 |
| `whole_cells`, `fluid_cells` | `(m, 6)` integers |
| `whole:<attribute>`, `fluid:<attribute>` | float64, `(n,)` or `(n, 2)` |

`FieldsHeader`, frozen, `extra="forbid"`: `schema` (`nanopnp/solved-fields/v0.8`), `solve`, `model`,
`wall_extent_nm` (two floats or null), `bulk_mol_m3` (by attribute) and `fields`, by attribute:
`{"domain": "whole" | "fluid", "order": 1 | 2, "logarithmic": bool}`. The reader parses the header with
`decode_floats`, refuses a file with no header or another schema with `InvalidValueError` carrying the file and
naming the schema it reads, then validates. `FIELDS_FILENAME = "fields.npz"` moves to `post/fields.py`.

**Item 4, the sampler's refusal (D4, as ruled).** The case path of a field: `numerics.elements.phi` for the
potential, `.u` for the velocity, `.p` for the pressure, `.c` otherwise.

### Work items

*A draft; the helper that finishes the plan sets the items, their executors and the checkpoints.*

1. `post/fields.py`, `post/export.py`: `FieldInfo`, `SolutionFields.info`, the type and its file functions moved,
   `sampled_fields` recording each field's info (D1).
2. `mesh/locate.py`, `charge/deposit.py`, `post/fields.py`: the locator moved; `locate`, `Located` and the P2
   read; `field_at`, `field_grid`, `field_difference` and `plot/panels.py:_streamlines` through them (D2, D3).
3. `post/fields.py`, `pipeline/run.py`, `gui/render.py`, `gui/web/analysis.py`: the file under its new schema
   and place, `write_fields`, the worker and the model (D5).
4. `post/export.py`, `pipeline/checks.py`: D4, as ruled.
5. The tests of *Verification*; `changelog.d/wp7.04.md`; a knowledge note with the measured read.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_field_read.py`, new | 1 | VER-91 | (a) `_populated`'s mesh and model, each of φ, `c_i`, `u_r`, `u_z` its own quadratic and `p` linear, `fields_of`, read at 10⁴ random points inside random cells of the field's set, against the polynomial times `field_scale`; (b) the same with `log_variables=True`, `ln c_i` quadratic, against the exponential, and the same fields with `logarithmic` set false miss by more than 10⁻⁶; (c) at every P2 node, the axis's among them, the nodal value; (d) `locate` once then `read` of each quantity equals `field_at` bit for bit, and `inside("fluid")` is false in the membrane, where the potential reads finite; (e) written and read back, `info` and every array equal and each read bit-equal; a file with no header, and one of another schema, refused with the file; (f) D4, as ruled: `create("epnp-ns", order=3)` refused by `fields_of` naming the field and its order, and a `SolutionFields` built with a key and no row refused | 10⁻¹² of the field's largest magnitude (§8.1's gate) |
| `tests/tier1/test_analysis.py` | 1 | FR-32 | The split's test becomes: `r² + z²` differenced against zero reads `r² + z²` at each cell's centre, the mask as before; the file test writes `fields.npz` under the new schema | 10⁻¹² relative |
| `tests/tier2/test_examples_01_quickstart.py` | 2 | VER-91; FR-30 | At the centroid of 25 cells of each `h1` field's own set, `field_at` equals `state.component(name)(mesh(r, z))`, exponentiated on the logarithmic branch, times `field_scale` | 10⁻¹⁰ of the field's largest nodal magnitude: two evaluations of one polynomial, round-off of order `ε·|x|/h`, 10⁻¹³ for a 0.1 nm cell 50 nm from the origin |

`uv run pytest tests/tier1/test_field_read.py tests/tier1/test_analysis.py tests/tier1/test_figures.py`; the land
runs the rest.

### Out of scope

- The explorer's own rework and the three caches of a run's fields: Phase 8's tree (REV-270's placement).
- An exported field's statement of its order and its branch: WP7.11, which exports from D5's file.
- A facade that reads a run's fields through `api` alone: WP7.05.
- The definitions evaluated on located points: WP7.05, on D3's `Located`.

### Open questions

- D4, put to the author with this draft.
