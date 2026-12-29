# WP8.24 — The results extended

**Status: delivered, 18 December 2026.** Drafted at `4f70131` and finished on 18 December 2026 by Fable 5.2 at high, the
author's choice; its review's fixes ([wp8.24](../../code_reviews/wp8.24.md)) by Opus 5.5 at high. Lanes: serial (D14). Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md)'s lines 5-3, 5-6, 5-8, 5-9, 5-11, 5-13 and 5-14, [WP8.11](wp8.11-the-results-file.md),
[WP8.12](wp8.12-the-tree-of-results.md), [WP8.21](wp8.21-the-shared-views-second-pass.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

**Delivered.** Analysis gains what the audit found missing (ledger 5-3, 5-6, 5-8, 5-9, 5-11, 5-13, 5-14; FR-28,
FR-32, FR-44; WB-56): streamlines by RK4 in arc length (D1), a cut between two points (D2), a `section` plot group
of averages and integrals with the current through nine sections between the membrane's faces, each species' within 8.7 × 10⁻⁸
of the run's, relative to the largest, on `walked` (D3, D4; NUM-24's NOTE; RUL-8.24-2), sets of runs (D5), the relative
difference and a table of the quantities' differences (D6, D7), measured data with error bars and residuals (D8, D9),
and a figure drawn by Matplotlib or a data file from any plot group, in the form and as `nanopnp project figure` and
`data` (D10, D11; RUL-8.24-3). Each new key of `results.yaml` has its default (D12); VER-114 (a) to (k) is new
(criterion 18). [The measures](../../design/audit/wp8.24.json) meet K1, K2 and the cut mark; round 3's ten cards are
kept ([the record](../../design/reviews/2026-12-18-analysis.md)). The review ([the report](../../code_reviews/wp8.24-2.md)) fixed four findings: a section group's export failing on one run with no current, a relative map's range read differently on screen and in the figure, the gallery's outline import, and quoted CSV headers. Open: REV-8.24-1 (its diagnosis refuted, cause not found), REV-8.24-2
and REV-8.24-3 (the author's, from the digest's notes).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.24 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Analysis gains what the audit found missing. A map can draw the flow's streamlines. A cut can run
between any two points. A new plot shows each quantity's average or total over the pore's cross-section, along the
pore, and the current through sections of the pore, which must equal the run's. Several runs can be laid over one
another on a cut. Two runs compared can be shown as a relative difference, with a table of how their currents and
other numbers differ. A measured current–voltage file can be laid over a sweep, with its error bars and how far the
simulation is from it. Any plot can be saved as a figure sized for a journal, carrying the run's fingerprints, and
its numbers as a data file.

**Cost.** About 3 sessions, 10 to 18 agent hours and about 6 more times you act: this plan's merge, the marks on
the screens' digest and the package's merge among them. Nothing new is installed.

**What could go wrong.** Streamlines may be slow on a fine mesh; they are then computed once and kept. A saved
figure is drawn by the plotting library, so it resembles the screen without matching it exactly. A measured file in
another sign convention for the bias reads mirrored; the form says which convention is expected. The package is large.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; the three open choices are ruled: one package, the current through a section between the membrane's faces
alone, and figures drawn by the plotting library.

## Execution brief

**Scope.** The entry: ledger lines 5-6, 5-8's second half, 5-9, 5-11, 5-13, 5-14 and 5-3's datasets; criterion 18's
three marks for this package; the phase's decision 11 (the relative difference's floor). **Depends on** nothing
unmerged. **Pointers:** FR-23, FR-28, FR-32, FR-44; NUM-23, NUM-24, NUM-26 and its NOTEs; §3.1's NOTEs on a field
read between its nodes and on a definition over a solved run; §5.3.5; QR-12, QR-13; RSK-15; VER-91, VER-92 (g),
VER-112; WB-26, WB-56, WB-59, WB-112, WB-114; BC11; RUL-P8.4-1, RUL-8.11-1, RUL-7.05-5. **Amended with the plan:** VER-114, new, and Appendix A; the phase plan's entry and criterion 18's second mark
(D4); [the ruling record](../../../specification/history/wp8.24-the-results-extended.md) (RUL-8.24-1 to
RUL-8.24-3). **Amended with their items:** §5.3.5's NOTE, NUM-24's NOTE on a section's band, FR-28's and FR-44's
text and rows, WB-56.

### Decisions

Fourteen rows: the entry lists nine capabilities, and each needs its own choice; the plan is over its word caps
by that count, as ruled (D13). The constants are under *Implementation details*.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Streamlines | `post/streamlines.py:trace` integrates a vector field's unit direction by RK4 in arc length, each step checked against two half steps to a tolerance the caller sets, both ways from a grid of seeds; a seed in a cell an earlier line crossed is skipped. A drawn map takes 10⁻⁴ of the window's shorter side, under a tenth of a pixel; criterion 18's test takes 10⁻¹⁰. A map's layer `streamlines` names the vector, as `arrows` does, and each line carries an arrowhead at its middle | WB-56 as amended; criterion 18's first mark, its test's tolerance four decades under it; a solved velocity's gradient jumps at each cell edge, where a tighter drawn tolerance would halve the step a dozen times; decided by the plan |
| D2. A cut between two points | `Cut.axis` takes `points` with `ends_nm`; `at_nm` is required for `r` and `z` alone. It is sampled against the distance from its first end. A map draws it as a line of the scene, not a mark; the file's last two-point cut has its ends as the map's two grips, and each end is typed in the cut's form | Ledger 5-8; the map already drags an open line's ends, and its cut marks hold `r` and `z` alone (Grounding); decided by the plan |
| D3. Averages and integrals over a section | `post/sections.py:section_values` integrates a field over the section z = z₀, `2π ∫ f r dr`, by Gauss–Legendre on each cell's stretch of the line, and divides by the area the field covers. A new plot group, `section`, draws each quantity's average or integral against z, a series per run; a cut of axis `z` shows its average in *Cut values*. An integral of a current density or a velocity is labelled a sum of the sampled field | Ledger 5-9; NUM-23; RUL-7.05-5; decided by the plan |
| D4. The current through a section | By the indicator form with its band at the section, only between the membrane's two faces, where a section separates the electrodes; a section at or beyond a face is refused, and the plot says why. The test holds each section to the run's current at 10⁻⁶ of the largest species current; the plot states the largest departure and gates nothing | NUM-24; NUM-26's NOTE on `ψ` at the electrodes; the Grounding's measure; ruled by the author (RUL-8.24-2) |
| D5. Sets of runs overlaid | A data entry of kind `set` holds two or more run folders. A line or a section group over it draws a series per run, a global group a marker per run; a map over it is refused | Ledger 5-11; a line group already draws a series per run; decided by the plan |
| D6. The relative difference | `MapView` takes `relative`: (second − first) / max(\|first\|, floor), in percent, on the difference's grid. The floor is 10⁻³ of the largest \|first\| there unless the group's `relative_floor` sets it; a first run that is zero everywhere draws nothing and says so | The phase's decision 11 leaves the floor to this plan; `plot/data.py:SYMLOG_SHARE` is the same share; decided by the plan |
| D7. The quantities' differences | `api.results.quantity_differences(first, second)` gives, for each scalar both runs record and each species' current, both values, the difference and its share of \|first\|, None where that is zero. A comparison's form tables them | Ledger 5-11; QR-13; decided by the plan |
| D8. Measured datasets | A data entry of kind `dataset` names a CSV copied into the project's `inputs/` and maps its columns by header: `x` and `y`, each a column, a record key and a unit, and an optional `error`. The library converts each to SI and refuses a unit of another dimension. A global group draws it as markers with error bars where its keys are the plot's | The entry; §5.3.5's rule for an input; decided by the plan |
| D9. Residuals | `post/datasets.py:residuals`: simulated less measured at each measured x, each of a sweep's lines read by straight lines between its solved points and never beyond them, a point outside counted as left out; RMSE, MAE, the largest, and with error bars χ², said under the plot with what they were read from | Criterion 18's third mark; matched points alone would leave a file measured at other biases with no residual; told to the author in the round's brief, who raised no objection; decided by the plan |
| D10. What draws a saved figure | Matplotlib, on the server, through `Project.results.export_figure`: SVG, PDF or PNG, 85 or 175 mm wide, PNG at 300 or 600 dpi, on white, each drawn run's manifest, case and mesh hashes in the file's metadata. A group's `export` keeps the four choices. The views keep *Save PNG* and *Save SVG*, a revolution's only save | FR-44; WB-26; `matplotlib` is in the `gui` and `plot` extras; ruled by the author (RUL-8.24-3) |
| D11. The data, the destination, the command line | `Project.results.export_data` writes a line, point, global or section group as CSV or NPZ, and a map as NPZ or as VTU on its own nodes, in SI under the stored keys with the hashes. The workbench sends each file to the browser, which saves it. `nanopnp project figure` and `nanopnp project data` are the same two calls | The phase's decision 11 leaves command names to plans; WB-112; decided by the plan |
| D12. The file and the interface | Each new key of `results.yaml` has a default, so a file written before reads as it did, and no schema name changes. The plugin interface, version 0, gains a plot series' `errors` and `joined` | RUL-8.11-1; RUL-P8.3-6; decided by the plan |
| D13. Size | One package, as the phase plan enters it; the plan exceeds its word caps by the count of its decisions | RUL-P8.4-2; ruled by the author (RUL-8.24-1) |
| D14. Lanes | Serial | The author's answer at the plan's start (RUL-p722-1); ruled by the author |

### Grounding

Verified at `6d481d7`; the review's fixes at `4387067`. Measured on the Tier 1 fixture `cylindrical_pore_case`
(pore radius 2 nm, membrane 6 nm).

**D1.**
- `plot/data.py:field_arrows` reads a vector at cell centres by `fields.locate(r, z).read(vector, 0 | 1)`, NaN
  outside the field's set; `field_streamlines(fields, vector, window_nm)` joins it there and passes that read to
  `trace`, which takes any callable, so a test passes a closed form with no mesh.
- `plot/panels.py:_streamlines` is Matplotlib's `streamplot` and stays the figure's until D10 replaces it.
- `gui/workbench/suites/analysis.py:_layered` adds the arrows as a `scenes.LinesLayer` with `segments=True`;
  streamlines are a second such layer, so the page does not change. `io/results.py:MapLayers` gains `streamlines`.

**D2.**
- `io/results.py:Cut` holds `axis` (`r` or `z`) and a required `at_nm`; `LineGroup.cut` names a cut by id.
- `web/plugins/views/map/view.ts` drags `marks.vertices` where `writes.vertex` is set and draws them open where
  `closed` is false, hiding `vertices.layer` during a drag; the write sends `index`, `r_nm`, `z_nm` and the marks'
  `context`. Analysis's `marks` read sends no vertices today. `insert` and `remove` stay unset.
- `scenes.CutMark` holds `axis` `r` or `z` and a float `at_nm`, which `web/src/scenes.d.ts`, `map/furniture.ts` and
  `map/view.ts` draw and move; `suites/analysis.py:_cut_label` formats `at_nm`, and the `cut` write and `_set_mark`
  set `axis` and `at_nm` on any cut id, `_validated` checking the file after.
- `AnalysisSide.cut` refuses an axis other than `r` or `z`; `cut_chart` and `cut_extremes` in
  `gui/web/analysis.py` take `axis` and `at_nm` and choose the samples themselves, from `plot/data.py`'s
  `axial_cuts` and `radial_cutline`.

**D3.**
- A field is a polynomial of degree at most 3 on each straight-sided cell (§3.1's NOTE), so `f·r` along z = z₀ has
  degree at most 4 between two crossings of cell edges, which four Gauss points integrate exactly; a field of
  NUM-02's logarithmic branch is smooth there and not exact.
- Crossings come from the corners, columns 0 to 2 of `SolutionFields.whole[1]` or `.fluid[1]`; a stretch whose
  midpoint reads NaN lies outside the field's set and is left out.
- `io/results.py:PlotGroup` is a union discriminated by `kind`; `_check_group` and `web/plugins/analysis/index.ts`'s
  `GROUP_VIEWS` each gain `section` (a `views:plot` over the read `section`).

**D4.**
- `post/indicator.py:axial_indicator` builds `ψ` on a band and `check_indicator` refuses one that is not 1 on `cis`
  and 0 on `trans` to 10⁻¹². Both `geometry/pore.py` and `geometry/region.py` name the whole outer boundary of a
  reservoir `cis` or `trans`, so a band beyond a membrane face is refused. Measured: a band at 3.5 to 4.5 nm is
  refused, and unchecked gives a total 9.8% off.
- `post/qoi.py:indicator_currents(solution, measures, indicator)` gives each species' current with its
  stabilisation term. Measured over eight bands inside the span, 0.02 to 0.6 nm wide: the total within 2.9 × 10⁻⁸
  of the recorded `current_A`, each species within 8.7 × 10⁻⁸ of it; the routes' recorded gap is 3.3 × 10⁻¹⁰.
  VER-92 (g)'s cross-section sum of the sampled density misses by 1.6 × 10⁻⁴, so a 10⁻⁶ gate tells the two apart.
- `post/stage.py:membrane_band(data, fraction=1.0)` is the span, and refuses a mesh with no membrane material.
- `pipeline/run.py:RunResult.fields` restores the state with `StageInputs(resolved, upstream=offered("solve", …))`
  and `post/export.py:restored`; the section currents restore it the same way, so a run whose solve the store's
  clean-up took (`Project.runs.state` `removed`) has none until it is solved again.

**D5 to D7.**
- `api/project/results.py:_runs_of` gives a sweep's runs and a comparison's two; `AnalysisSide.line` draws a series
  per run returned. `_check_group` lets a global group draw run and sweep entries alone.
- `post/fields.py:field_difference` returns `first`, `second` and `difference` on one grid, NaN outside the
  overlap; `scenes.difference` draws it. `suites/analysis.py:_draws` names how a group is drawn, and answers
  `difference` for `relative` too, so the page does not change.
- `api/results.py:differences` lists the paths at which two runs' cases differ; the new function stands beside it.

**D8 and D9.**
- `api/project/inputs.py:ProjectInputs.add(path, link=False)` copies a file into `inputs/`, and
  `api/project/transfer.py:_export_plan` copies every file there, named by an item or not.
- `gui/workbench/interface.py:Upload` hands a write the file sent from the browser (WP8.23).
- `gui/web/analysis.py:global_chart` places a sweep's points at the cis-referenced bias
  (`plot/data.py:cis_referenced_bias_V`), in display units; `gui/web/chart.py:Series` has no error bars and always
  joins its samples, and `web/plugins/views/plot/view.ts` draws `lines` or `lines+markers`.

**D10 and D11.**
- `plot/panels.py` holds `plot_field` (a Gouraud `tripcolor` of the split nodes), the cut panels and `plot_iv`;
  `cli/running.py:_plot` saves with `figure.savefig(staged)` and no metadata.
- Matplotlib's `savefig(metadata=…)` takes any key for PNG, Dublin Core's `Description` for SVG and the
  information dictionary's `Subject` for PDF (its documentation, read through Context7).
- `io/manifest.py:Manifest.hash` and `case_hash` are a run's; its mesh hash is that of `mesh` in
  `io/runs.py:RunRecord.artefacts`.
- `SolutionFields.whole` and `.fluid` hold the cells `post/export.py:_write_pair` gives meshio as `triangle6` or
  `VTK_LAGRANGE_TRIANGLE`, so a map's VTU needs no restored state.
- A read may answer `interface.Arrays`, whose dtypes include `uint8`; `Action.command` runs a page command with
  `args`. A file is sent as one `uint8` array with its name in the head, and the plugin's command saves it.
- `cli/workbench.py` holds `nanopnp project`'s actions; `api` already imports `plot` and `post`
  (`modularity-layering.yaml`), so no edge is added while the export imports nothing of `gui`.
- The screens' sampling sits in `gui/web/analysis.py`: `cut_chart`'s choice of samples, `global_chart`'s and
  `point_chart`'s lines per `sweep_curves` group, `ok` points only for `global_chart`, at the cis-referenced bias,
  and `pore_window` and `difference_grid`; the suite's `_at_probes` reads probes by `locate(r, z).read` or
  `ProjectResults.values`, and the global group's rows by `sweep/collect.py:read_members` and
  `io/runs.py:held_record`.

**Tests.**
- `tests/tier1/post/test_results.py:walked` runs the fixture once per module; `tests/tier1/api/test_project_results.py:solved`
  gives a project with a solved study; `tests/tier1/gui/test_gui_analysis_side.py` boots the `solved` state.
- `tests/tier1/physics/test_analysis.py` builds `SolutionFields` holding a polynomial with no solve, through ngsolve
  on `mesh_cylinder_pore`'s six-node cells; `SolutionFields` refuses a field of order 3 on six-node cells, takes any
  `model` string, and `test_field_read.py` builds a cell by hand.

### Implementation details

Every new module has `from __future__ import annotations` and imports numpy inside its functions. A refusal is an
`InvalidValueError` in plain words, its clause in `rule=`.

**Item 1, `io/results.py`.**
- `Cut`: `axis` `r`, `z` or `points`; `at_nm: FiniteFloat | None = None`; `ends_nm`, two `(r_nm, z_nm)` pairs, None
  by default. `points` needs two distinct ends at r ≥ 0 and no `at_nm`; `r` and `z` need `at_nm` and no ends.
- `MapLayers.streamlines: str | None = None`; `MapView` gains `relative`; `MapGroup.relative_floor`, None or > 0.
- `SetNode`: `kind: set`, `runs`, two or more distinct folders. `DatasetNode`: `kind: dataset`, `file`, `x` and `y`
  (`Column`: `column`, `key`, one of `bias_V`, `current_A` and `conductance_S`, and `unit`), `error` (`column`,
  `unit`) or None.
- `SectionGroup`: `kind: section`, `data`, `quantities` (`["potential"]`), `measure` (`average`, or `integral`),
  `current` (false). `GlobalGroup.residuals`, true.
- Every group: `export`, an `ExportLook` of `figure` (`pdf`, `svg`, `png`), `width_mm` (85, 175), `dpi` (300, 600)
  and `data` (None: `csv` for a plot, `npz` for a map; `vtu` for a map alone).
- `_check_group` refuses only what the new keys bring: a set or a dataset under a map, a dataset under a line
  group, a revolution or a dataset under a section group; a global group draws runs, sweeps, sets and datasets. A
  line group over a revolution still draws its run's cut, so an older file meets no new refusal. `_paths` covers a
  set's runs and a dataset's file. In `api/project/results.py`, `_runs_of` gives a set's folders and none for a
  dataset, and `problems` lists a set's run with no record and a dataset with no file.

**Item 2.** `post/streamlines.py`: `trace(direction, window_nm, *, across=12, tolerance=1e-4, max_steps=2000)
-> Streamlines`, whose `lines` are `(n, 2)` arrays in nm along the field. `direction(r_nm, z_nm)` returns the two
components, NaN outside. With `s` the window's shorter side: seeds at the centres of `across` square cells across
`s`, in row order from the lowest z; a first step of a quarter cell; a step accepted where the full step and the two
half steps end within `tolerance · s`, halved otherwise, and doubled, up to a cell, after one within a 32nd of
that. A line ends at the window, where the direction is NaN or zero, at a step under 10⁻⁶ `s`, within a step of its
seed after ten steps, or at `max_steps`. All lines advance in one array. `plot/data.py:field_streamlines(fields,
vector, window_nm)` passes `fields.locate(r, z).read(vector, k)`.

**Item 3.** `plot/data.py:segment_cutline(fields, quantity, ends_nm, points=CUTLINE_POINTS)` returns `(s_nm, r_nm,
z_nm, values)` by `field_at`. `cut_samples(runs, quantity, cut, window_nm=None)` returns `(along_nm, values per
run)` in SI, the samples `cut_chart` chooses moved down, a two-point cut's added; `cut_chart` calls it, and
`cut_extremes` reads a two-point cut by `segment_cutline`. `post/sections.py:section_values(fields, quantity, z_nm)
-> SectionValues` (`z_nm`,
`area_m2`, `integral`, `average`, arrays): for each z, the crossings of the line with the edges between the corners
of the quantity's cells (`post/fields.py:field_values`), sorted and merged; four Gauss points on each stretch, read
by `field_at`; a stretch whose midpoint reads NaN left out; `integral = 2π Σ w f r`, r in metres; the average NaN
where the area is zero.

**Item 4.** `post/sections.py:section_currents(solution, measures, data, z_nm, *, order) -> SectionCurrents`
(`z_nm`, `span_nm`, `currents_A` by species, `total_A`). The span is `membrane_band(data, fraction=1.0)`; the band at
z₀ has the half-width min(a tenth of the span, the distance to either face), and a z₀ not inside the span is
refused, naming the span (`rule=("NUM-24", "NUM-26")`). Each band's `axial_indicator(mesh, lower_nm=, upper_nm=,
order=order)` goes to `indicator_currents`. `SectionCurrents.departure(recorded)` is the largest difference from
the recorded species currents and their total over the largest recorded species current; None at zero bias with
equal reservoirs. `RunResult.section_currents(z_nm=None)` restores as `fields` does, takes nine sections evenly
inside the span where None, and keeps the last eight answers by solve hash and sections;
`RunData.section_currents` and `ProjectResults.section_currents(run, z_nm=None)` call it, the latter on the store
`ProjectResults.fields` chooses.

**Item 6.** `post/fields.py`: `RELATIVE_FLOOR_SHARE = 1e-3`; `FieldDifference.relative(floor=None)` returns the
fraction and the floor used. `api/results.py:quantity_differences` reads `record.quantities` in the first run's
order, `currents_A` as `currents_A.<species>`.

**Item 7.** `post/datasets.py`: `read_dataset(path, x, y, error) -> Dataset` (`x`, `y`, `error` in SI, and the two
keys), the first row the header, the delimiter a comma, a semicolon or a tab, a line starting `#` skipped, each
unit converted by `io/expressions.py:quantity`; a missing column, a cell that is no number and a unit of another
dimension are refused, naming the column. The bias is the cis-referenced one the quantities record (NUM-24's
NOTE). `residuals(dataset, x_sim, y_sim) -> Residuals` (`x`, `residual`, `rmse`, `mae`, `largest`, `chi_square` or
None, `count`, `left_out`), by `numpy.interp` on the line sorted by x. `ProjectResults.add_dataset(path, *, x, y,
error=None, id=None, label=None)` reads the file where it lies, so a refused file leaves nothing in `inputs/`, then
copies it by `ProjectInputs.add` and writes the entry, deleting a copy it made if the entry is refused;
`dataset(entry)`; `residuals(group)`, one per dataset and line of a sweep (`plot/data.py:sweep_curves`, its `group`)
whose axis and quantity are the dataset's keys.

**Item 8.** First, `gui/web/analysis.py`'s sampling moves to `plot/data.py` and is called from there:
`sweep_lines(curves, *, ok_only)`, each group's points in order and their x in SI, the bias cis-referenced, and
`pore_window` and `difference_grid`. `plot/groups.py` draws from arrays alone: a map (`tripcolor` of the split
nodes, rasterised at the dpi, with its contours, outline, arrows and streamlines; mirrored and side by side on one
bar; a difference's grid by `pcolormesh`), and a plot's panels with error bars. `api/project/exports.py` imports
nothing of `gui`: a line group by `cut_samples`, a point group's probes as `_at_probes` reads them, a global group's
rows by `read_members` and `held_record` into `sweep_lines`, a section group by items 3 and 4, a map by
`field_values` or `field_difference` on `difference_grid`'s box, with `field_arrows` and `field_streamlines`. It
holds `export_figure(results, group, path, *, width_mm=None, dpi=None)` and
`export_data(results, group, path)`, the format the path's suffix, a None from the group's `export`;
`ProjectResults` delegates. A figure is `width_mm / 25.4` inches wide, text 8 pt, lines 0.8 pt, saved with
`facecolor="white"` and the line `nanopnp <version>; run <folder>; manifest <hash>; case <hash>; mesh <hash>`, one
per run joined by ` | `, under `Description` (PNG, SVG) or `Subject` (PDF). CSV: a `#` line of that text, a header
of stored keys, positions in nm. NPZ: the same arrays and a `header` array of JSON. VTU: `meshio.Mesh` of the
nodes in nm and `triangle6` or `VTK_LAGRANGE_TRIANGLE` cells, written by `meshio.vtu.write(binary=True,
compression="zlib")`. `nanopnp project figure <project> <group> --out <file> [--width-mm] [--dpi]` and
`nanopnp project data <project> <group> --out <file>` in `cli/workbench.py`.

**Items 10 to 12, `gui/workbench/suites/analysis.py`.** New reads `section` and `export`; new writes `dataset`
(an `Upload` saved under `upload.name` in a temporary folder for `add_dataset`, as Molecular's `_take` does) and
`ends` (the map's `vertex` write, the cut's id in the marks' `context`). `_layered` adds the layer `streamlines`,
each line's head two strokes at its middle vertex, as `arrow_segments` draws one, and each two-point cut as a
`LinesLayer` `cut/<id>`. `marks` sends the `r` and `z` cuts alone as `cuts`, so `scenes.CutMark` and the page's map
are unchanged, and the last two-point cut's ends as `vertices`, `closed` false, `layer` its own. `_cut_label` names
a two-point cut by its ends; the `cut` write and `_set_mark`'s `axis` and `at_nm` refuse one, and its form types
each end's `r` and `z`. `difference` takes the relative view on a diverging bar in percent over the 99th
percentile. A section plot samples 200 sections over the field's axial extent and, with
`current`, adds the nine section currents and a note of their departure. `gui/web/chart.py:Series` gains `errors`
(a value per sample or None) and `joined` (true), typed in `web/src/scenes.d.ts` and drawn in
`web/plugins/views/plot/view.ts` as Plotly's `error_y` and `markers`. A group's form ends with *Export*: the four
choices and *Save the figure* and *Save the data*, each an `Action.command` of `analysis:save` with the group and
kind; the command in `web/plugins/analysis/index.ts` reads `export` by `server.arrays` and saves its `file` array
under the head's `name`.
> **Outcome — the maps (item 10).** A cut along r or z becomes one between two points by its form's *Line*, its ends
> at the shown run's close-up (5 nm out with no run); a two-point cut's form types each end and has no *Line* choice,
> and an end dragged past the axis stops on it. A relative view's form adds *Floor*, typed in the quantity's display
> unit, empty for the default; its map notes the floor used. A comparison's form tables `quantity_differences` as
> *How their numbers differ*. A map keeps the last eight streamline traces by its fields, vector and window.
> **Outcome — the plots (item 11).** A run's node offers *Overlay with the shown run*, which makes a set of the
> two, and *Plot over the sections*; a set's form checks its runs in and out, two at least, as `member:<folder>`
> actions. A measured file is sent from a global group's form, section *Measured data*, whose columns are held by
> the server per group until a file is added (`AnalysisSide.columns`, no step), the bias's key fixed at `bias_V`;
> the `dataset` write adds the entry and checks it into the group in one step. A section integral's axis says
> *integral over the section*, and a current density's or a velocity's *sum of the sampled field over the
> section* (`plot/data.py:section_words`, which the export now shares). *Cut values* gains *Section average*,
> filled for a cut along r at a fixed z.
> **Outcome — the saves (item 12).** Every group but a revolution's ends its form with *Export*: *Figure*,
> *Width* (85 or 175 mm), *Resolution* (held but for a PNG) and *Data*. The read `export` saves into a temporary
> folder under the group's id and answers the bytes as `file`; a map over a sweep saves the point the scrubber
> holds. The page's `analysis:save` downloads it as a link clicked.
> **Outcome — the measures (item 14).** Seven states, from `streamlines` to `export`, in
> `analysis.states.json`: K1, K2 and the cut mark met in every run over its 19 states, with no page error; a map's
> streamlines on `solved` take 0.95 s (the median of five), traced once and kept
> ([wp8.24.json](../../design/audit/wp8.24.json)). A two-point cut's *Line* box reads *Two points*, which fits it.
> The tree gives a set, a measured file and a section group an icon. `exact.py` reads *Cut values*' seven columns.
> Two looks go to the digest: the ten-figure ticks of the section current, and streamlines that end at the
> close-up's edge.

### Work items

- [x] 1. The results file's new keys, `io/results.py` and `api/project/results.py` (D2, D5, D8, D10, D12), §5.3.5's
  NOTE amended; done when `tests/tier1/api/test_project_results.py` passes with VER-114 (h). **Executor:** main
- [x] 2. Streamlines, `post/streamlines.py` and `plot/data.py` (D1); done when
  `tests/tier1/post/test_streamlines.py`, new, passes with VER-114 (a). **Executor:** main
- [x] 3. The two-point cut and the section's values, `plot/data.py`, `post/sections.py` and `gui/web/analysis.py`
  (D2, D3); done when
  `tests/tier1/post/test_sections.py`, new, passes with VER-114 (b) and (c). **Executor:** main
- [x] 4. The section currents, `post/sections.py`, `pipeline/run.py`, `api/results.py` and
  `api/project/results.py` (D4), NUM-24's NOTE on a section's band added; done when
  `tests/tier1/post/test_results.py` passes with VER-114 (d). **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. The relative difference and the quantities' differences, `post/fields.py` and `api/results.py` (D6, D7);
  done when `tests/tier1/physics/test_analysis.py` passes with VER-114 (e) and
  `tests/tier1/api/test_project_results.py` with the differences' test. **Executor:** main
- [x] 7. Datasets and residuals, `post/datasets.py` and `api/project/results.py` (D8, D9); done when
  `tests/tier1/post/test_datasets.py`, new, passes with VER-114 (f) and (g). **Executor:** main
- [x] 8. The export, `plot/data.py`, `gui/web/analysis.py`, `plot/groups.py`, `api/project/exports.py`,
  `api/project/results.py` and `cli/workbench.py`
  (D10, D11), FR-28's and FR-44's text and rows amended; done when `tests/tier1/api/test_project_exports.py`, new,
  passes with VER-114 (i) and (j), and `tests/tier1/cli/test_cli.py` with a smoke test of each command.
  **Executor:** main
- [x] 9. Compaction checkpoint. **Executor:** main
- [x] 10. The maps: streamlines, the relative view, the two-point cut and the differences' table (D1, D2, D6,
  D7); done when `tests/tier1/gui/test_gui_analysis_side.py`, with VER-114 (k), and the browser's
  `tests/gui/suites/test_gui_analysis.py` pass. **Executor:** main
- [x] 11. The plots: the section group, sets, datasets with their upload and error bars, the residuals' note (D3
  to D5, D8, D9, D12), WB-56 amended; done when the same two files and `tests/gui/views/` pass. **Executor:** main
- [x] 12. *Export* in each group's form and the page's save (D10, D11); done when the same two files pass.
  **Executor:** main
- [x] 13. Compaction checkpoint. **Executor:** main
- [x] 14. The measures: the new screens' states in `.claude/scripts/gui/analysis.states.json`, drawn by
  `render_workbench.py --kit`, and the time of a map's streamlines on `solved`; a miss fixed or put to the author
  (RUL-P7.1-8); done when `docs/design/audit/wp8.24.json` holds them and the land's push gate passes.
  **Executor:** main
- [x] 15. Records: the ledger's 5-3, 5-6, 5-8, 5-9, 5-11, 5-13 and 5-14, `changelog.d/wp8.24.md`,
  `docs/guide/workbench.md`, `docs/guide/outputs.md`, a note on the section's band in `knowledge/06-numerics-fem/`,
  `current.md`; done when the code and review say so. **Executor:** main
- [x] 16. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main

### Verification

VER-114's row holds each oracle's derivation.

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/post/test_streamlines.py` | 1 | VER-114 (a) | `trace` over the closed forms `(a r, −2 a z)`, holding `r² z`, and `(0, 1 − (r/R)²)` on a window within r < R/2, holding r, its successive vertices a quarter, a half, then a whole cell apart outward from the seed; no mesh | 10⁻⁶ relative at `tolerance=1e-10` and a `max_steps` the test sets; 10⁻¹² for r and of s for the spacing |
| `tests/tier1/post/test_sections.py` | 1 | VER-114 (b), (c) | `SolutionFields` built by hand with no mesh or ngsolve: rectangles each cut along a diagonal into two ten-node cells in `SolutionFields`'s node order, the whole set a box and the fluid an annulus r₁ ≤ r ≤ r₂ over part of z, each holding a cubic at `FieldInfo(3)`; closed forms by hand | 10⁻¹² of the range |
| `tests/tier1/post/test_results.py` | 1 | VER-114 (d) | The fixture `walked`: nine sections against `record.quantities`; a section at a face and one beyond refused | 10⁻⁶ of the largest species current (§5.3.1's nonlinear tolerance; measured 8.7 × 10⁻⁸) |
| `tests/tier1/physics/test_analysis.py` | 1 | VER-114 (e) | Fields A, a quadratic through zero, and 1.1 A; a given floor; a zero A | 10⁻¹² |
| `tests/tier1/post/test_datasets.py` | 1 | VER-114 (f), (g) | A CSV the test writes in mV and pA; a three-point line; hand values | 10⁻¹² |
| `tests/tier1/api/test_project_results.py` | 1 | VER-114 (h) | The fixture `solved`; `_every_kind`'s file as written before, with a line group over its revolution; a refused CSV, then a corrected one under its name | Exact |
| `tests/tier1/api/test_project_exports.py` | 1 | VER-114 (i), (j) | `solved`, imported from `test_project_results.py`; meshio and the samplers read back | Array-equal; exact |
| `tests/tier1/gui/test_gui_analysis_side.py` | 1 | VER-114 (k) | Its `bench` on the `solved` state, each entry made through the writes | 10⁻¹² |
| `tests/gui/suites/test_gui_analysis.py` | `gui` | none: a thin smoke test | The shared `solved` server, reset at entry: a streamline layer, a section plot, a dragged end and a saved figure each show | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; the measures by kept scripts.

### Out of scope

- *Copy Python* and a figure remade from a notebook: WP8.25. *Diff two runs*: WP8.28.
- A figure of the 3D revolution, a texture for a material, a two-point cut made by two clicks on the map, and a
  measured file in a sign convention of its own: review items for WP8.16 where the digest asks for them.
- The current through a section of a reservoir: the author's, by a later ruling (RUL-8.24-2).
- A dataset against a sweep over the concentration, and a fit of the model to measured data: the project's re-plan
  (RUL-P8.4-13).
- A plot group's data as HDF5 or XDMF: none; `nanopnp export` (FR-28) keeps a run's whole fields so.

### Open questions

None blocks the build.
