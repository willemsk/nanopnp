# WP8.24 — The results extended

**Status: draft, three decisions asked of the author; not started.** Drafted on 18 December 2026 by Fable 5.2 at
high, the author's choice. Lanes: serial, by the author. Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md)'s lines 5-3, 5-6, 5-8, 5-9, 5-11, 5-13 and 5-14, [WP8.11](wp8.11-the-results-file.md),
[WP8.12](wp8.12-the-tree-of-results.md), [WP8.21](wp8.21-the-shared-views-second-pass.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.24 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Analysis gains what the audit found missing. A map can draw the flow's streamlines. A cut can run
between any two points. A new plot shows each quantity's average or total over the pore's cross-section, along the
pore, and the current through sections of the pore, which must equal the run's. Several runs can be laid over one
another on a cut. Two runs compared can be shown as a relative difference, with a table of how their currents and
other numbers differ. A measured current–voltage file can be laid over a sweep, with its error bars and how far the
simulation is from it. Any plot can be saved as a figure sized for a journal, carrying the run's fingerprints, and
its numbers as a data file. Every number is computed and tested in the library first.

**Cost.** About 3 sessions, 10 to 18 agent hours and about 8 times you act: these answers, this plan's merge, the
marks on the screens' digest and the package's merge among them. Nothing new is installed.

**What could go wrong.** Streamlines may be slow on a fine mesh; they are then computed once and kept. A saved
figure is drawn by the plotting library, so it resembles the screen without matching it exactly. A measured file in
another sign convention for the bias reads mirrored; the form says which convention is expected. The package is
large, about the size of the tree of results.

**Your call.** Three questions, asked with this draft: whether this stays one package or becomes two; where the
current through a section is offered; and what draws a saved figure.

## Execution brief

**Scope.** The entry: ledger lines 5-6, 5-8's second half, 5-9, 5-11, 5-13, 5-14 and 5-3's datasets; criterion 18's
three marks for this package; the phase's decision 11 (the relative difference's floor). **Depends on** nothing
unmerged. **Pointers:** FR-23, FR-28, FR-32, FR-44; NUM-23, NUM-24, NUM-26 and its NOTEs; §3.1's NOTEs on a field
read between its nodes and on a definition over a solved run; §5.3.5; QR-12, QR-13; RSK-15; VER-91, VER-92 (g),
VER-112; WB-26, WB-56, WB-59, WB-112, WB-114; BC11; RUL-P8.4-1, RUL-8.11-1, RUL-7.05-5. **To amend with the
finished plan:** VER-114, new, with Appendix A; §5.3.5's NOTE (the file's new keys); FR-44 and FR-28's rows; WB-56;
criterion 18's second mark (D4).

### Decisions

Fourteen rows: the entry lists nine capabilities, and each needs its own choice. The constants are under
*Implementation details*.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Streamlines | `post/streamlines.py:trace` integrates a vector field's unit direction by RK4 in arc length, each step checked against two half steps, both ways from a grid of seeds; a seed in a cell an earlier line crossed is skipped. A map's layer `streamlines` names the vector, as `arrows` does, and is sent as line segments with an arrowhead at each line's middle | WB-56 as amended; criterion 18's first mark, the step's tolerance three decades under it; decided by the plan |
| D2. A cut between two points | `Cut.axis` takes `points` with `ends_nm`; `at_nm` is required for `r` and `z` alone. It is sampled against the distance from its first end. A map draws it as a line; the ends of the two-point cut last selected or added are the map's two grips, and each end is typed in the cut's form | Ledger 5-8; the map already drags an open line's ends (Grounding); decided by the plan |
| D3. Averages and integrals over a section | `post/sections.py:section_values` integrates a field over the section z = z₀, `2π ∫ f r dr`, by Gauss–Legendre on each cell's stretch of the line, and divides by the area the field covers. A new plot group, `section`, draws each quantity's average or integral against z, a series per run; a cut of axis `z` shows its average in *Cut values*. An integral of a current density or a velocity is labelled a sum of the sampled field, not the run's current or flow | Ledger 5-9; NUM-23; RUL-7.05-5; decided by the plan |
| D4. The current through a section | **The author's (question 2).** Drafted: by the indicator form with its band at the section, only between the membrane's two faces, where a section separates the electrodes; elsewhere the plot says why it has no value. Each section's current is held to the run's at 10⁻⁶ of the largest species current | NUM-24; NUM-26's NOTE on `ψ` at the electrodes; the Grounding's measure; pending |
| D5. Sets of runs overlaid | A data entry of kind `set` holds two or more run folders. A line or a section group over it draws a series per run, a global group a marker per run; a map over it is refused | Ledger 5-11; a line group already draws a series per run; decided by the plan |
| D6. The relative difference | `MapView` takes `relative`: (second − first) / max(\|first\|, floor), in percent, on the difference's grid. The floor is 10⁻³ of the largest \|first\| there unless the group's `relative_floor` sets it; a first run that is zero everywhere draws nothing and says so | The phase's decision 11 leaves the floor to this plan; `plot/data.py:SYMLOG_SHARE` is the same share; decided by the plan |
| D7. The quantities' differences | `api.results.quantity_differences(first, second)` gives, for each scalar both runs record and each species' current, both values, the difference and its share of \|first\|, None where that is zero. A comparison's form tables them, and its maps' notes say the file's shown quantities | Ledger 5-11; QR-13; decided by the plan |
| D8. Measured datasets | A data entry of kind `dataset` names a CSV copied into the project's `inputs/` and maps its columns by header: `x` and `y`, each a column, a record key and a unit, and an optional `error`. The library converts each to SI and refuses a unit of another dimension. A global group draws it as markers with error bars where its keys are the plot's | The entry; §5.3.5's rule for an input; decided by the plan |
| D9. Residuals | `post/datasets.py:residuals`: simulated less measured at each measured x, the sweep's line read by straight lines between its solved points and never beyond them, a point outside counted as left out; RMSE, MAE, the largest, and with error bars χ², said under the plot with what they were read from | Criterion 18's third mark; matched points alone would leave a file measured at other biases with no residual; decided by the plan |
| D10. What draws a saved figure | **The author's (question 3).** Drafted: Matplotlib, on the server, through `Project.results.export_figure`: SVG, PDF or PNG, 85 or 175 mm wide, PNG at 300 or 600 dpi, on white, each drawn run's manifest, case and mesh hashes in the file's metadata. A revolution keeps its view's *Save PNG* alone | FR-44; WB-26; `matplotlib` is in the `gui` and `plot` extras; pending |
| D11. The data, the destination, the command line | `Project.results.export_data` writes a line, point, global or section group as CSV or NPZ, and a map as NPZ or as VTU on its own nodes, in SI under the stored keys with the hashes. The workbench sends each file to the browser, which saves it. `nanopnp project figure` and `nanopnp project data` are the same two calls | The phase's decision 11 leaves command names to plans; WB-112; decided by the plan |
| D12. The file and the interface | Each new key of `results.yaml` has a default, so a file written before reads as it did, and no schema name changes. The plugin interface, version 0, gains a plot series' `errors` and `joined` | RUL-8.11-1; RUL-P8.3-6; decided by the plan |
| D13. Size | **The author's (question 1).** Drafted: one package, as the phase plan enters it; the plan then exceeds its word caps by the count of its decisions | RUL-P8.4-2; pending |
| D14. Lanes | Serial | Ruled by the author |

### Grounding

Verified at `6d481d7`. Measured on the Tier 1 fixture `cylindrical_pore_case` (pore radius 2 nm, membrane 6 nm).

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
  `closed` is false; Analysis's `marks` read sends no vertices today. `insert` and `remove` stay unset.
- `AnalysisSide.cut` refuses an axis other than `r` or `z`; `cut_chart` and `cut_extremes` in
  `gui/web/analysis.py` take `axis` and `at_nm`, and each gains the two-point case from
  `plot/data.py:segment_cutline`, new, beside `axial_cutline` and `radial_cutline`.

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
  (`modularity-layering.yaml`), so no edge is added.

**Tests.**
- `tests/tier1/post/test_results.py:walked` runs the fixture once per module; `tests/tier1/api/test_project_results.py:solved`
  gives a project with a solved study; `tests/tier1/gui/test_gui_analysis_side.py` boots the `solved` state.
- `tests/tier1/physics/test_analysis.py` builds `SolutionFields` holding a polynomial with no solve.

### Implementation details

Drafted constants; the finished plan adds each item's steps.

- **Streamlines (D1).** Seeds at the centres of 12 square cells across the window's shorter side, `s`. A step is
  accepted where the full step and the two half steps end within 10⁻⁹ `s`, else halved. A line ends at the window,
  where the field reads NaN or zero, at a step under 10⁻⁶ `s`, on its return to its seed, or after 2,000 steps.
- **Cuts and sections (D2, D3).** A two-point cut has `plot/data.py:CUTLINE_POINTS` samples. A section takes four
  Gauss points per stretch. A `section` group has `data`, `quantities`, `measure` (`average` by default, or
  `integral`) and `current` (false by default), and samples 200 sections over the field's axial extent.
- **Section currents (D4).** Nine sections evenly inside the span; the band at z₀ has the half-width min(a tenth of
  the span, the distance to either face). Kept in memory by the solve's hash and the sections.
- **Datasets (D8, D9).** `post/datasets.py` holds the reader and `residuals`. Record keys `bias_V`, `current_A` and `conductance_S`; the bias is the cis-referenced one the
  quantities record (NUM-24's NOTE). The delimiter is a comma, a semicolon or a tab; a line starting `#` is skipped.
- **Figures (D10).** Text 8 pt, lines 0.8 pt; a map's surface rasterised at the dpi inside SVG and PDF. The
  metadata line, `nanopnp <version>; run <folder>; manifest <hash>; case <hash>; mesh <hash>` per run, goes under
  `Description` for PNG and SVG and `Subject` for PDF.
- **Data (D11).** CSV: a `#` line of the hashes, then a header of stored keys, positions in nm. NPZ: the same arrays
  and a `header` array of JSON. A file reaches the page as one `uint8` array, its name in the read's head.

### Open questions

The three author's decisions, D13, D4 and D10, are asked with this draft; the finished plan records their rulings
in `specification/history/wp8.24-the-results-extended.md`.
