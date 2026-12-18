# WP8.24 hand-off, implement

- **Step:** Implement, at the second compaction checkpoint (item 9, ticked). Items 1 to 8 are built and ticked; the
  next is item 10. The package's PR is not open yet.
- **Done:** `a6a0ed0` feat: the relative difference and the quantities' differences (item 6); `616b515` feat:
  measured datasets and their residuals (item 7); `1f3c687` feat: a plot group saved as a figure or as its numbers
  (item 8); each item's tick in its own `docs:` commit; this note with the checkpoint's tick.
- **Measured:** Agg truncates a PNG's width in pixels: 175 mm at 300 dpi gave 2066 px against the rounded 2067, so
  `save_figure` sets the width to (round(w · dpi) + 0.25) / dpi. `test_project_exports.py`'s 22 tests take 31 s.
- **Decided:**
  - `FieldDifference.relative` answers NaN everywhere where the first run is zero or NaN at every cell, even with a
    floor given; a floor given must be finite and above zero (`rule=("FR-32",)`).
  - `api.results.QuantityDifference` holds `key`, `first`, `second`, `difference`, `share`; a bool (such as
    `routes_checked`) and a non-finite value are left out, and only `currents_A` is expanded.
  - A measured file keeps its points in the file's order; the delimiter is whichever of `,`, `;` and tab the header
    holds most; an error bar of zero or less is refused; refusals carry `rule=("§5.3.5",)`. `add_dataset`'s id
    defaults to the file's stem (else `measured`), made free as `-2`, `-3`; an entry id already held is refused.
    `ProjectResults.residuals(group)` answers `DatasetResiduals` (`dataset`, `sweep`, `line`, `residuals`) only
    where the group's `quantities` hold the dataset's `y` key, and an `x` of `bias_V` matches a sweep over
    `boundary_conditions.bias_V` alone. §5.3.5's NOTE states these and `quantity_differences`.
  - `ProjectResults.root` is new. `export_figure` and `export_data` take a keyword `point` (a sweep map's point,
    0 by default) beyond the plan's signature, so item 12 passes the scrubbed point.
  - A plot's data is long-form: a line group's columns `run`, `quantity`, `along_nm`, `value`; a section group's
    `run`, `quantity`, `z_nm`, `value`, with its section currents as rows of `current_A` and
    `currents_A.<species>`; a point group's `probe`, `line`, `run`, `bias_V` (or the axis's path), `value`; a global
    group's `source`, `line`, `run`, `quantity`, `bias_V`, `value`, `error`. A map's NPZ holds `points_nm`, `cells`
    and `values` for one run, `first_`/`second_` of each for a mirrored or side-by-side pair, and `r_nm`, `z_nm`,
    `first`, `second`, `difference` (and `relative`, `relative_floor`) for a difference. VTU is one run's alone (a
    pair is refused) and writes a `.json` beside it with the runs' line, since VTU's XML keeps no field data.
  - A figure takes the group's colour map where Matplotlib knows it, else `RdBu_r` (signed) or `viridis`; a
    difference samples `difference_grid` at 250 000 cells; a note is wrapped at `width_mm / 1.8` characters; a
    section integral is labelled in SI (`<unit> m²`). A figure with no Matplotlib raises `MissingExtraError`.
  - `gui/web/analysis.py` no longer defines `pore_window` or `difference_grid`; `scenes.py`, the suite and
    `test_gui_analysis_side.py` import them from `plot/data.py`.
- **Open:** None.
- **Next:** Start item 10. Read `.claude/skills/np-implement/screens.md` first, then
  `src/nanopnp/gui/workbench/suites/analysis.py` (`_layered`, `marks`, `difference`, `_cut_label`, `_draws`,
  `_set_mark`), `src/nanopnp/gui/workbench/scenes.py` (`difference`, `LinesLayer`) and
  `web/plugins/views/map/view.ts`; build item 10 per the plan's *Items 10 to 12*. Run `uv run just web`, then
  `uv run pytest tests/tier1/gui/test_gui_analysis_side.py` and
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_analysis.py`.
