# WP7.04 hand-off

## Step

Implement, first helper: items 1 to 3 are built and committed, and item 4, the compaction checkpoint, is ticked in
this note's commit. Items 5 to 7 remain.

## Done

- `3b789f6` `refactor: a run's fields carry each field's order and branch (WP7.04 item 1)`
- `01153aa` `feat: a field is read between its nodes by its cell's basis (WP7.04 item 2)`
- `875bbd0` `feat: a third-order run's fields are kept at ten nodes per cell and read exactly (WP7.04 item 3)`
- `docs: WP7.04 hand-off, implement checkpoint`: the tick of item 4 and this note.

## Measured

- 15 tests, 1.9 s: `tests/tier1/test_field_read.py`, VER-91 (a) to (d) and (f), on one process.
- 53 tests, 4.6 s: that file with `test_analysis.py`, `test_figures.py` and `test_field_export.py`, on 4 workers.

## Decided

- `FieldSplit.cell_nm`, the split triangles' bucket size, is removed: the read locates on the parents, by
  `corner_nm`, and nothing read it. The changelog note of item 7 lists it beside the moved names.
- Item 1 kept the `nanopnp/fields/v0.6` file and wrote each field's info as `info:<attribute>`, `[order,
  logarithmic]`. Item 5 replaces that with the header and the new schema; drop the `info:` entries then.
- `post/fields.py` imports `locate_points` from `mesh/locate.py`; `post → charge` stays, through
  `post/export.py`. `gui/web/analysis.py`, `plot/data.py` and `plot/panels.py` take `SolutionFields` and
  `read_solution_fields` from `post.fields`.
- `p2_nodes` and `p3_nodes` share `_cell_nodes(mesh, materials, order)`. At order 2 a midside is still
  `0.5 * (a + b)`, so a run at order 2 keeps its node coordinates bit for bit.
- `subdivided` keeps its groups in the cells' order, four of a six-node cell, nine of a ten-node one:
  `test_figures.py` reshapes by group.
- `Located` is a frozen dataclass with `eq=False`; its private `_table` holds, by set, each point's parent and
  the basis of the points found only.
- VER-91's (f) adds a tiling check of the nine triangles' areas beside `plot_field`'s draw.

## Open

None.

## Next

Item 5 of `docs/plans/phase-7/wp7.04-the-fields.md`: the fields file under `nanopnp/solved-fields/v0.8` in
`src/nanopnp/post/fields.py` (`FieldsHeader`, `FIELDS_FILENAME` moved from `gui/render.py`), then
`pipeline.run.write_fields`, `gui/render.py:render_fields` and `gui/web/analysis.py:AnalysisModel.fields`. Add
part (e) to `tests/tier1/test_field_read.py`, and check with

```bash
uv run pytest tests/tier1/test_field_read.py tests/tier1/test_analysis.py tests/tier1/test_gui_render.py
```
