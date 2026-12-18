# WP8.24 hand-off, implement

- **Step:** Implement, at the first compaction checkpoint (item 5, ticked). Items 1 to 4 are built and ticked; the
  next is item 6. The package's PR is not open yet: the branch restarted from `main` after the plan's merge.
- **Done:** `800d9e0` feat: the results file's new keys (item 1); `524255f` feat: streamlines traced by RK4 in arc
  length (item 2); `99cdd17` feat: a cut between two points and a section's values (item 3); `f260c97` feat: the
  current through a section between the membrane's faces (item 4); `14135a9` fix: a plot group's data check raised
  from a helper (VER-88), and the shown-run defaults test removes the shared project's results file first, since
  under `--dist load` it read another test's file; each item's tick in its own `docs:` commit; this note with the
  checkpoint's tick.
- **Measured:** On the walked test pore (`cylindrical_pore_case`), the nine section currents' largest departure from
  the recorded currents is 7.8 × 10⁻⁸ of the largest species current (the plan's Grounding: 8.7 × 10⁻⁸); the span
  is −3 to 3 nm. Streamlines over the closed forms: `r² z` held to 3.3 × 10⁻¹⁰, relative, at `tolerance=1e-10`;
  the trace of 18 lines takes 0.03 s with no mesh. An Euler step and an unnormalised direction each fail
  `test_streamlines.py` (checked by hand).
- **Decided:**
  - A line leaving the window retakes its last step by RK4, shortened to where its chord leaves, so its last vertex
    stays on the line within the chord's sag of the edge (the test allows 10⁻³ of the shorter side there), rather
    than a vertex clipped onto the chord, which lost `r² z` at 3 × 10⁻⁴.
  - Seeds are skipped after the fact: every seed's line advances in one array, then lines are kept in seed order
    unless an earlier kept line crossed the seed's cell.
  - `ExportLook` defaults to `figure: pdf`, 85 mm, 300 dpi; a map's `export.data: csv` and a plot's `vtu` are
    refused. A `set` holds two or more distinct runs. `DATASET_KEYS` names the three record keys a column may take.
  - `cut_chart` now takes `cut: Cut | None` in place of `axis` and `at_nm` (Ruff's argument cap);
    `cut_extremes` takes `ends_nm` as a fifth argument. A two-point cut's chart runs along the distance from the
    first end.
  - `SectionCurrents.equilibrium` is set by `RunResult.section_currents` from the cis-referenced bias and equal
    reservoirs, and `departure` answers None then. A model with no transport is refused.
  - The suite's minimal handling of the new kinds (item 1, so `mypy` passes): an entry label and form for a set
    and a dataset, a section group's label, and `_along`/`_cut_label` for a two-point cut. The rest of the screens
    are items 10 to 12.
- **Open:** None.
- **Next:** Start item 6: read `src/nanopnp/post/fields.py` (`FieldDifference`, `field_difference`) and
  `src/nanopnp/api/results.py` (`differences`), add `RELATIVE_FLOOR_SHARE`, `FieldDifference.relative(floor=None)`
  and `api.results.quantity_differences`, with VER-114 (e) in `tests/tier1/physics/test_analysis.py` and the
  differences' test in `tests/tier1/api/test_project_results.py`; run
  `uv run pytest tests/tier1/physics/test_analysis.py tests/tier1/api/test_project_results.py`.
