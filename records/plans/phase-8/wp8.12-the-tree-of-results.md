# WP8.12 — The tree of results

**Status: delivered, 16 December 2026.** Drafted at `cc8f74a` and finished on 15 December
2026 by Fable 5.2 at high, the author's choice; lanes where they pay; review fixes by Opus 5.5 at high. Amended in
flight on 16 December 2026 by Opus 5.5 at high, the author's choice: items 13 to 16 added before the records
(RUL-8.12-7 to RUL-8.12-11); and again at its ship, by Opus 5.5 at high, the author's choice: items 20 to 26, four
review items pulled in (RUL-8.12-12 to RUL-8.12-16).
Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md)
(5-1 to 5-5, 5-8, 5-10, 5-12), [WP8.11](wp8.11-the-results-file.md), [WP8.22](wp8.22-undo-and-redo.md) and [the
design document](../../../docs/design/workbench.md).

**Built through item 19.** The tree of results as the workbench plugin `analysis` (FR-32; WB-113 to WB-118; RUL-8.12-1 to
RUL-8.12-11): *Data* grouped by study, definitions, probes and cuts, quantities and plot groups; maps with layers,
lines along cuts, points and globals over a sweep, two runs mirrored, side by side or as a difference, a sweep stepped
on one scale, and a revolution with each material's colour. Four pieces pulled in (REV-8.12-1, REV-8.12-2, a
comparison redrawn at once, a picked point that says its run); VER-112 new, VER-103 (m) added. The review
([the report](../../code_reviews/wp8.12-2.md)) found twelve, ten fixed, one test dropped, REV-8.12-5 and REV-8.12-6
left to the author; REV-8.12-3 and REV-8.12-7 are the author's, REV-8.12-4's second and third points wait for WP8.16.
The digest's verdicts are built (item 19).

**Delivered through item 26.** The four review items pulled in at the ship (RUL-8.12-12 to RUL-8.12-15): an exported or
moved project's sweep reads its own runs (REV-8.12-5); `shown` is reserved as the shown run's id (REV-8.12-6); each
write of the tree names its undo step (REV-8.12-3); every number takes U+2212 and a raised power of ten, and an ion
its raised charge (REV-8.12-4's second point, its *Quantities*' record keys left for WP8.16). §5.3.5, ADR-004's
interface paragraph, WB-21, WB-107 and VER-112 (b), (e), (h) amended; REV-8.12-7 stays a package of its own. The
review of the four ([the report](../../code_reviews/wp8.12-4.md)) found two gaps, both fixed in `0bdbcd8`: a table's
number cell sends a raised power in `e` notation, and the two undo-step tests assert their `Step.label`.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.12 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer, and where this plan disagrees with it, the plan is wrong.

## In brief

**What changes.** Analysis, the last suite to join the new workbench, shows in place of the project tree a tree of
results: Data, Definitions, Probes and cuts, Quantities and Plot groups. Data lists every run, each sweep with its
points, comparisons and 3D revolutions. A plot group is a map with its layers (colours, contours, arrows, outline,
mesh), a line along a cut, or a plot against a swept value. Two runs are shown mirrored, side by side or as a
difference; a sweep is stepped through on one colour scale; the current against the bias joins only one sweep's points.
The step opens with your design round: as you ruled, three whole layouts of Analysis to try on a solved project.
Ctrl+Z takes back every edit of the tree, a probe moved among them.

**Cost.** As you ruled, one step: about five sessions, 36 to 44 agent hours, and about seven times you act: the
review's question, this plan's merge, the round's marks and up to two calls of questions, the digest's marks, and the
merge.

**What could go wrong.** A fault late in so large a pull request delays all of it; you would notice a long wait. Two of
the three layouts are thrown away, and two depart from the frame you ruled, so choosing one reopens that ruling for
Analysis. A long sweep's first map reads every point to fix its scale, which may take seconds; the measures would show
it.

**Your call.** Will you merge this plan's pull request, or name a decision to change?
*Recommendation:* merge: your rulings settle every open choice.

## Execution brief

**Scope.** The Analysis suite as the plugin `analysis`, the tree of results over `results.yaml`, opened by its
design round; REV-267, REV-268, REV-273's point 1, REV-275's point 2, REV-7.18-1 and REV-8.09-1; pulled in after
item 12, REV-8.12-1, REV-8.12-2 and two of K4's findings. **Depends on** nothing unmerged. **Pointers:** FR-32;
§5.3.5; QR-13, QR-16; WB-54 to WB-63, WB-103, WB-107. **Amended with the plan:** VER-112, new, and Appendix A; the
record `specification/history/wp8.12-the-tree-of-results.md`. **Amended by items 13 to 16:** VER-112 (e), (h), (j),
(k), (l); VER-103 (m); ADR-004's interface paragraph; §5.3.3; §5.3.5. **Pulled in at the ship, items 20 to 23:**
REV-8.12-5, REV-8.12-6, REV-8.12-3 and REV-8.12-4's point 2, amending §5.3.5, ADR-004's interface paragraph, WB-21,
WB-107 and VER-112 (b), (e), (h).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | The side reads through `gui/web/analysis.py` and the library, each new number built and tested there first; today's screens are unchanged | RUL-P8.3-1; RUL-8.11-1; BC11; decided by the plan |
| D2. Size | One package, as the phase plan enters it | About 40 agent hours; ruled by the author (RUL-8.12-1) |
| D3. The design round | After a first cut, three whole layouts live on `solved`: Wireframe B, tiles, and *Data* in a bar above the views; *Data* grouped two ways; boards of the rest; the layouts not chosen removed | AJ8; the phase plan's decisions 4 and 10; ruled by the author, against the recommendation (RUL-8.12-2) |
| D4. The tree in the frame | `trees.register` names a suite's served tree, drawn in place of the project's items while that suite is shown; a node names the served tool whose form and views it shows. Plugin interface version 0 | WB-54, WB-75, WB-103; K3; decided by the plan |
| D5. *Data* | Derived at each read: every run, sweep with its points, comparison and revolution. The file holds `shown`, the defaults' and what a user made or named; a derived node becomes an entry in the step that names or plots it. The round groups it | REV-273's point 1; §5.3.5; decided by the plan |
| D6. New keys | Plot groups of four kinds, `map` (with `layers` and `scale`), `line`, `point` and `global`, each new key with a default; a map over a revolution is drawn in 3D. The scrubber's point is held by the server, not saved | RUL-8.11-1; WB-56; WB-107; decided by the plan |
| D7. What each plot draws | One library function gives each scene's numbers. Arrows are located reads on a grid, sent as segments. `views:revolved`, new: a quarter's two cut faces and the fluid's boundary swept through 270°. A difference opens with its outline on | Criterion 9; QR-13; WB-56, WB-63; REV-267; decided by the plan |
| D8. Sweeps | A map over a sweep keeps one scale through the scrubber: the group's range, else the joint range over its points. A `global` group joins one sweep's points alone, a line per value of its other axes, at the cis-referenced bias as the library's figures; a study's own runs are markers, never joined | The ledger's 5-3 and 5-10; decided by the plan |
| D9. Names | A field takes the run's `physics.names` name, else the catalogue's; over two runs, the first run's. A run takes its label, else its study with its sweep's values or bias, and its time where names tie; a comparison its label, else its runs' differing values | REV-7.18-1; RUL-7.18-2; WB-63; decided by the plan |
| D10. Marks and tables | Probes and cuts are the map's marks, kept in the file, each move a step of the history. *Probes*, *Quantities* and *Cut values* are tabs the bottom panel lists while Analysis is shown, each a `views:table`; plugins' tabs stay WP8.23's | WB-59, WB-74; RUL-8.12-3; decided by the plan |
| D11. Shown run, defaults | *Result* on a queue line, *Show result* in Study's *Runs* and a point clicked on a `global` plot set *Shown run*, a step of the history never deleted, and show Analysis; *Follow newest* sets it back. A solved project's tree gets WB-62's defaults once, from what the model declares, keeping each id the file holds | WB-45, WB-61, WB-62; RUL-8.12-3; decided by the plan |
| D12. Review items | A run's deviations are a mark on its node and a note heading its form. A run whose solve left the store offers *Solve again*; with no run, the tree links to Study's *Runs*. Fields come from the project's own store. REV-267's points on today's tiles lapse at WP8.13 | REV-267; REV-275's point 2; REV-8.09-1; the mark's place put to the round; decided by the plan |
| D13. Verification | VER-112, new: the library's parts in the push gate, the screens in a browser on `solved`, marked `ci`. The digest's *before* is today's Analysis | Criterion 9; RUL-P8.3-5; N1; decided by the plan |
| D14. Lanes | Serial | Lanes save under a quarter: 2,165 minutes against 2,390; RUL-p722-1; decided by the plan |
| D15. A row's r and z | `views:table` takes editable number cells: a scene's `edits` names the field each cell edits, and the text typed goes with the row's key to its `edit` write, as a row pick goes to `pick`. *Probes* edits r and z through `analysis/edit`, one step of the history; WB-59 stands as written | REV-8.12-2; the write's shape decided by the plan; ruled by the author (RUL-8.12-7) |
| D16. A moved project's inputs | `read_run` takes each input its case names under the folder its record names, less the run's place there, from the folder the run stands in, where the file is there. The export writes the copy's case, and the case its manifest embeds, naming the copy's inputs; the manifest's hash is unchanged | REV-8.12-1; the embedded case rewritten too, since `read_run` refuses a case that differs from it, decided by the plan; ruled by the author (RUL-8.12-8) |
| D17. A comparison redrawn | Where the plugin's read of the tree finds the selected group's `draws` changed, it runs `app:reopen-views`, new; a node selected opens its tool's views and closes its others | K4's finding; WB-117; the host's command decided by the plan, since a plugin can close no view; ruled by the author (RUL-8.12-9) |
| D18. A picked point said | A plot whose scene picks names Enter in its description; a pick write may answer `{said}`, which the readout shows, Analysis's *picked* "Shown run: <name>." | K4's finding; WB-61; the words decided by the plan; ruled by the author (RUL-8.12-10) |
| D19. A sweep's members in a copy | The export names each member's run folder at its place in the copy, in `members/*.json` and `dataset.json`; `ProjectRuns.member` reads a member's folder as the project's own `runs/<folder>/<run>` where that holds a run record, else as written | REV-8.12-5; the reader's rule decided by the plan, since a moved project's members name the old folder too and a copy made by hand reads the original's; ruled by the author (RUL-8.12-12) |
| D20. `shown` reserved | A comparison file `shown.yaml` is read in as `shown-comparison` (then `-2`, `-3`); a file's entry `shown` that is no run is renamed so at the read, with its map group and each group naming it; each said in the log. `_entry_of` never makes an entry `shown` | REV-8.12-6; the held entry renamed too, since a file read before the fix keeps the fault, decided by the plan; ruled by the author (RUL-8.12-13) |
| D21. Undo steps named | `Context.named(words)` names the step a write makes, which the history takes before the files' name; each write of Analysis's tree names what it did to which node, "Probe p1 placed" | REV-8.12-3; the names decided by the plan; ruled by the author (RUL-8.12-14, superseding RUL-8.12-11) |
| D22. The number style | `numbers.shown` writes U+2212, and a power of ten raised, `1.02 × 10⁻¹⁶`, in both styles; the form's number box shows U+2212, and the host sends a number box's or a table cell's text with U+2212 as U+002D | REV-8.12-4's point 2; WB-21; the host's reading decided by the plan, since every reader parses ASCII; ruled by the author (RUL-8.12-15) |
| D23. Ion labels | The catalogue labels a concentration `Na⁺ concentration`, the charge raised by `core/quantities.py:ion_label`, which `plane.ion_text` becomes; a record's keys (`currents_A.Na+`) stay as recorded | REV-8.12-4's point 2; IF-09's guard keeps `mol_m3` out of `gui/`; decided by the plan; ruled by the author (RUL-8.12-15) |

> **Outcome — the round ruled D3, D5, D11 and D12 ([the record](../../design/reviews/2026-12-15-analysis.md);
> RUL-8.12-4 to RUL-8.12-6; WB-113 to WB-118).** Layout B opens and tiles is kept as the command *Lay out as tiles*,
> not removed; layout bar goes, its choice of run kept as a chooser in each view's strip. *Data* is grouped by study,
> and *Shown run* follows the project's newest run, a run entry naming no study (§5.3.5). The deviations are one line
> with *Show the N*; the scrubber and the two-run choice stand in the strip and the form; the revolution's materials
> take an opacity and a colour where unmapped. Item 8 builds the side, item 9 the revolution.

> **Outcome — decided: four pieces pulled in before the records (16 December 2026; RUL-8.12-7 to RUL-8.12-11).**
> After item 12 the author chose an editable number cell for REV-8.12-2, so that WB-59 holds as written ("Editable
> number cell"); REV-8.12-1 fixed in this pull request ("Fix it in this PR"); and K4's "Comparison redraw" and
> "Feedback on a picked point", each as the walk recommends. These are items 13 to 16 (D15 to D18), so that the
> records and the digest describe them. The walk's third finding, every write of the tree one undo step named
> "Change of the results", was not chosen and stands as REV-8.12-3.

> **Outcome — decided: four review items pulled in at the ship (16 December 2026; RUL-8.12-12 to RUL-8.12-16).**
> After the build's review, the author pulled into this pull request REV-8.12-5 ("Pull it into this PR"), REV-8.12-6
> ("Pull it into this PR"), REV-8.12-3 ("Pull it into this PR"), and REV-8.12-4's minus and labels ("Pull REV-8.12-4's
> minus and labels in now"); REV-8.12-7 stays a package of its own. These are items 20 to 23 (D19 to D23); the
> difference above and below the close-up and the pale contours in dark stay REV-8.12-4's, for WP8.16.

### Grounding

Verified at `3d30323`, the draft's base, and the review's facts at `c3864ab`. Measured on
`gui/web/states.py:boot("solved")`, which takes 25 s.

**D1**

- `gui/web/analysis.py` imports no NiceGUI: `AnalysisModel` (`choices`, `record`, `state`, `quantity_rows`,
  `deviations`, and `fields`, which keeps the last four files read), `quantities_of`, `pore_window`, `cut_chart` and
  `iv_chart` serve the new side as they serve `analysis_tools.py`, today's screen, which this package leaves alone.
- `AnalysisModel.fields` returns None where a run's fields file is not written, and writes none; today's render
  writes it through `gui/render.py`'s fields request, `RunData.open(run).write_fields()`, with the record's store.
- `gui/workbench/suites/__init__.py:SIDES` names each own plugin's side; `app.py:register_own` registers each
  folder of the built `plugins/` that holds a `plugin.json`, and `web/build.mjs` builds every folder of
  `web/plugins/`. The package adds `suites/analysis.py:AnalysisSide`, its `SIDES` row and `web/plugins/analysis/`.
- `gui/workbench/scenes.py:field` builds one field's map (nodal surface, contours, outline, mesh) and no suite
  calls it yet; `plot`, `table` and `marks` are the builders the suites call.

**D4**

- `web/src/frame/Rail.tsx:Rail` draws `KINDS`, the project's items, and a row per tool under each item of
  `commands.ts:SUITE_KINDS[suite]`. Analysis has no kind there, so today it shows the items and no tool. Where a tree
  is registered for the shown suite, `Rail` draws it with the same `Tree`, rows, icons and marks.
- `commands.ts:selectItem` writes the frame's `open-item` and finds a tool by `SUITE_KINDS`;
  `Properties.tsx:Properties` takes a selection only where `project.items[kind]` lists it; `commands.ts`'s `listed`
  closes the views of an item a read no longer lists. Each learns a node, `<plugin>/<branch>:<id>`: no `open-item`,
  its tool the node's, its views closed once the tree's read drops it.
- `served.ts:servedForm` sends `{root, item, tool}` with each value to the tool's write and reads the form again on
  the tool's topics: a node's form passes through unchanged, `item` the node's id.
- `ActivityBar.tsx:BRANCHES` holds no row for Analysis, and `App.tsx` draws `<Rail hidden={drawer || folded.rail}>`:
  a folded results tree already hides and its suite's icon unfolds it. WB-103's line needs a test and no code.
- `web/src/workbench-api.d.ts` gains `TreeNode`, `TreeBranch` and `trees.register`;
  `platform/workbench.ts` builds the object a plugin is handed.

**D5, D6**

- `api/project/runs.py:ProjectRuns.newest_first` lists a study's own runs and `sweeps` its sweeps' folders;
  `sweep/collect.py:read_members` gives each point's `index`, `assignments`, `status`, `directory` and `quantities`.
  Measured: the study holds one run, `runs/charged-tube/<key>`; its sweep's two points are runs under
  `runs/charged-tube-<hash>/`, which `newest_first` does not list.
- `io/results.py:ResultsFile.data` holds `RunNode`, `SweepNode`, `ComparisonNode` and `RevolutionNode`;
  `MapGroup.data` names an entry's id, `ProjectResults.runs_of` resolves it and `problems` lists a lost one.
  Measured: the first read leaves the comparison `tube-bias` and its map group, `difference`, in the file.
- `ResultsFile.plot_groups` is `list[MapGroup]`, and `_Strict` forbids an unknown key: the list becomes a union
  discriminated by `kind`, and `ResultsFile._checked` checks each new reference. `RunNode` requires `study`.
- `ProjectResults._move_comparisons` test-builds `ResultsFile(data=..., plot_groups=...)` with no probes or cuts
  before it moves a comparison, and leaves one the build refuses an item.
- `gui/workbench/history.py:History.tracked` lists `results.yaml`, and `app.py:install`'s `write` route records
  every write outside `frame.UNRECORDED`: a write of the side that changes the file is a step with no code of its
  own, and one that changes no tracked file records none.

**D7, D8**

- Measured: the run's fields hold `phi_V` on the whole domain (2,156 nodes, 1,047 cells) and, on the fluid,
  `c_Na+_mol_m3`, `c_Cl-_mol_m3`, `p_Pa` and the vectors `u_m_s` and `j_<ion>_A_m2`; `quantities_of` lists the
  scalars and `u_r`, `u_z`; `RunData.names()` is empty. Writing a run's fields file takes 0.1 s, `scenes.field` 3 ms.
- `post/fields.py:SolutionFields.locate` returns a `Located` that reads any quantity at points, a vector by its
  component (`_held`): the arrows' reads. `scenes.py:LinesLayer` with `segments` draws each pair of points, so
  `views/map/draw.ts` needs no new layer; `GridLayer` draws a grid's quads, and `SurfaceLayer` nodal values.
- `post/fields.py:field_difference` takes `cells`, 10⁶ by default: measured at 1.7 s, so the side asks
  `analysis.py:MAP_CELLS`, 250,000, as today's screen does. `joint_range` takes two runs; a sweep's needs each point's.
- `plot/data.py:axial_cutline` and `radial_cutline` sample a line; `analysis.py:cut_chart` draws the axial one alone.
- `plot/data.py:sweep_curves` gives a sweep's quantities against its first varying axis, with `group` for the other
  axes, and takes no axis. `cis_referenced_bias_V` gives each point's bias as the current is reported against it, the
  assigned value's negative under `ground: trans`; `plot/figures.py` and `panels.py` draw a sweep at it.
  `analysis.py:iv_chart` sorts every run and point of a study into one series, the ledger's 5-3.
- `web/plugins/views/index.ts:chunks` registers five view kinds. `map/draw.ts:Drawing` is the model for the sixth:
  `vtkPolyData`, `vtkMapper`, `vtkActor` and `vtkLookupTable` of `@kitware/vtk.js` 38.2.13, its camera set by
  `setPosition`, `setFocalPoint` and `setViewUp` as `Drawing.look` sets them, and moved by the view's own gestures
  and keys.
- `scenes.field` multiplies the values by `display_of(quantity)`'s factor and takes typed ends, `BarColours.low` and
  `high`, through `colours` in that display unit; `MapGroup.range` is in SI.

**D9 to D12**

- `api/results.py:RunData.names` gives a run's `physics.names`; `post/fields.py:quantity_name` the catalogue's
  label, which `scenes.field` titles by. `RunChoice.label` names a run by its key and bias. No function compares two
  runs' cases: `api/results.py` gains one over each run's resolved case.
- `scenes.marks` takes `probes`, `cuts` and `writes`, whose `Writes.probe` and `.cut` name the side's writes;
  `io/results.py:Probe` and `Cut` are the file's.
- `web/src/frame/BottomPanel.tsx:TABS` lists four tabs and `io/project.py:BottomTab`, saved as
  `FrameSizes.bottom_tab`, is a `Literal` of them: the three tables' names join it.
- `gui/workbench/frame.py:_result_of` gives a queue line its ended run's folder, which `BottomPanel.tsx` prints as text.
  `scenes.py:PlotScene` holds no pick, and `plot/view.ts` handles a hover, a relayout, a restyle and a double click, and
  no click.
- `ProjectResults.read` moves the comparisons inside a read, outside the history; the defaults are written the same
  way. `post/outputs.py:provided` lists the outputs a model's declaration offers, each output's `needs` naming
  `transport` or `flow`; `physics/registry.py:declaration` gives a model's, as `pipeline/checks.py` reads it.
- `RunData.fields(write=True)` calls `pipeline/run.py:write_fields` with no store, so it opens the store the record
  names: REV-8.09-1's fault reaches `ProjectResults.definitions` and `values`. `ProjectFolder.store` is the project's.
- `gui/web/runs.py:queue_rebuild` queues *Solve again*. Measured: the fixture's run lists seven deviations.

**D13**

- `tests/tier1/gui_study.py` re-exports `served` from `gui_physics.py` and holds `select_tool` and `table_rows`;
  `test_project_results.py`'s `solved`, VER-109's project, is module-scoped and shared, and `test_meso_charge.py`
  moves a project it solved itself; `.claude/scripts/gui/study.states.json` is the model for
  the kit's states and `exact.py:check` compares a probe, a cut, a table and the pointer's value with the library's.
- VER-78 (o) reads today's Analysis under `--classic` and stands until WP8.13.

**D15 to D18**, verified at `e3cce92`, item 12's close.

- D15. `web/plugins/views/table/view.ts:drawn` draws each cell as text, a sentence or a name; `mount`'s `pick` sends
  `{...scene.context, key}` to `scene.writes.pick`. Its `keydown` moves between rows by the arrows and picks by Enter
  wherever the focus stands in the body, its `click` picks a row clicked outside a button, and a read replaces the
  body, keeping a focused row by its `data-key`.
- D15. `gui/workbench/scenes.py:TableScene.writes` is `PickWrites`, shared with the molecule, and `table` refuses a
  `values` whose length is not the rows'; `web/src/scenes.d.ts:TableScene` mirrors it. The table's contract lives in
  `scenes.d.ts` and `scenes.py`: `workbench-api.d.ts` and its example's copy (VER-101 (h)) do not change for it.
- D15. `suites/analysis.py:AnalysisSide.probes` builds *Probes* with `values`, r and z among them, and no `keys` or
  write. `_set_mark` sets a probe's `r_nm` or `z_nm` through `_finite`, which reads a text by `float` and refuses
  "A probe's r is a finite number in nm, not abc."; `Look.text` writes `-2`, `0.25` and `6.35`, which `float` reads.
- D15. `.claude/scripts/gui/gallery/gallery.py:Gallery.table` and `pick_row`, registered as `pick-row`, are VER-103
  (m)'s table and write. `test_gui_analysis_side.py:WRITES` lists the writes VER-112 (h) undoes.
- D16. `pipeline/run.py:read_run` refuses a `case.yaml` whose text differs from `Manifest.case_text`, then loads it;
  `open_run`, `gui/render.py:_resolved_run` and `validation/runs.py` resolve that document. `io/manifest.py:
  Manifest.hash` covers `case_hash` and the eight groups, not `case_text`; `Manifest.write` writes `case.yaml` and
  `manifest.json` from one text.
- D16. A study runs as `Case.load(<root>/studies/<name>.yaml)`, its text `dumps()`'s complete case. Measured: a mesh
  copied in is named `<root>/inputs/pore.vol`, absolute, and a linked one by its own path.
  `RunRecord.directory` is the run directory as written.
- D16. `api/project/transfer.py:_export_runs` copies `case.yaml`, `manifest.json` and `run.json` byte for byte and
  writes the record's `directory`, `files` and `store` as the copy's, so the copy's record no longer names the
  original's folder; `_write_export` writes the inputs into the partial copy before the runs.
- D16. `io/case_paths.py:rewrite_inputs` rewrites each input path of a case mapping; `io/models.py:read_case_text`
  is `read_mapping(yaml.safe_load(text), ...)`. `test_project_results.py:test_ver112_e_a_moved_project_reads_its_
  runs_fields_from_its_own_store` solves `cylindrical_pore_case` with `link=True` and moves it by `shutil.move`.
- D17. `web/plugins/analysis/index.ts:remember` keeps each group's `draws` from the plugin's reads on its topics
  (`reread`), and `views` opens `GROUP_VIEWS[draws]`; `openOnceNamed` runs `app:show-tool` once a read names a new
  group. `workbench-api.d.ts:views` offers a plugin no close, and `app:show-tool` shows the tool's suite.
- D17. `web/src/frame/commands.ts:selectItem` opens a node's views through `openViews`, which opens those not open
  and closes none; `web/src/platform/workspace.ts:forget(item)` closes every view tied to an item, in the dock and in
  each suite's kept arrangement. `test_gui_analysis.py:_reopened` resets the layout until the drawing's views open.
- D18. `web/plugins/views/plot/view.ts:mount` titles the chart with its keys and no Enter; `pickAt` sends a point's
  key on `plotly_click` or Enter and drops the write's answer; the readout is a polite `status`. The table's view
  says its keys in a hidden paragraph its `aria-describedby` names. `AnalysisSide.picked` returns `show`'s
  `_selected("data", SHOWN)`, and `label_of(project, run)` names a run as *Data* does (D9).

**D19 to D23**, verified at `accbe84`.

- D19. `api/sweep.py` writes a member's `directory` as `str(result.directory)`, absolute, and its `manifest` and
  `solution` as hashes; `sweep/collect.py:collect` writes the same rows into `dataset.json`, keyed by the plan's hash
  alone. `transfer.py:_write_export` copies `sweeps/` by `shutil.copytree`; `_export_runs` copies every listed run
  under `runs/`, a sweep's points (`runs/<study>-<hash>/<run>`) among them.
- D19. Four readers resolve a member as `directory if absolute else sweep / directory`:
  `ProjectResults._runs_of`, `suites/analysis.py:_points` and its `global_` read's `GlobalSweep` folders, and
  `gui/web/analysis.py`'s `RunChoice` of a sweep's point. `suites/analysis.py:_relative` gives an outside folder
  whole, which `show` then refuses.
- D20. `api/project/results.py:_taken` gives a comparison its stem, else `<stem>-2`; `_move_comparisons` runs inside
  `ProjectResults.read`, outside the history. Since `eca5571`, `defaults()` logs a `ValidationError` from an entry
  `shown` and writes nothing. `suites/analysis.py:_entry_of` names an entry by its folder's name.
- D21. `app.py:install`'s `write` calls `history.recording(context, values)` with no label; `Recording.__exit__`
  passes `self.label` to `History.step_of`, whose `_named` calls a change of `results.yaml` "Change of the results";
  `meso.py:_traced` alone passes a label. `interface.py:Context` is a frozen dataclass whose `topics` list a write
  fills. `frame.py`'s `history` read and `History._said` show `Step.label`.
- D21. Every write of `AnalysisSide` that changes the file goes through `_write`, but `set_definition` in `_add`,
  `_act_definition` and `set`'s definitions branch. `test_gui_analysis_side.py:WRITES` names each write VER-112 (h)
  undoes, and `bench.written` returns its `Step`.
- D22. `gui/web/numbers.py:shown` writes `_figures`' and `_power`'s hyphen-minus and `1.024e-16`;
  `interface.py:Look.text`, `scenes.py`'s ticks and bar ends, the tables and `frame.py`'s changes call it.
  `meso.py:science` writes `1.02 × 10⁻¹⁶` with U+2212. `Form.tsx:shownNumber` writes `String(value)`; `TypedControl`
  commits the text typed, which `typed_number`, `_finite`, `scenes._number` and `map/view.ts:plainNumber` read in
  ASCII. `table/view.ts:edit` sends `box.value`. `map/view.ts:endShown` reads a bar's text by stripping all but
  `[0-9eE+-.]`. `test_gui_views_map.py:LONG_ENDS` is the longest end, `−4.165e9`.
- D23. `core/quantities.py:quantity` labels `c_<s>_mol_m3` `f"{species} concentration"` (measured: `Na+
  concentration`); `post/fields.py:quantity_name`, `field_title`, `_headed` and the maps' titles read it.
  `gui/web/plane.py:ion_text` raises a charge. `test_gui_viewmodels.py:VOCABULARY` holds `mol_m3`.

### Implementation details

**Item 1, the library.**

- `io/results.py`. `MapGroup` gains `layers` (`surface`, `contours` and `outline`, each on; `arrows`, a vector's
  key such as `u_m_s`, or none) and `scale` (`linear`, `log` or `symlog`; `linear`). New: `LineGroup` (`kind: line`;
  `data`; `cut`, a cut's id; `quantities`, `["potential"]`), `PointGroup` (`kind: point`; `data`, a sweep entry;
  `quantity`; `probes`, their ids) and `GlobalGroup` (`kind: global`; `data`, sweep and run entries' ids;
  `quantities`, `["current_A"]`). Each holds `id` and `label`. `plot_groups`
  is their union by `kind`; `_checked` refuses an id the file lacks and a `point` group over no sweep.
  `ResultsFile` gains `defaults_written`, false. `_move_comparisons` validates the whole file with the two
  lists extended.
- `api/project/results.py:ProjectResults`. `fields(run)` returns a run's fields: the file's, else written with
  `write_fields(store=self._folder.store())`, else with the record's store; `definitions`, `values` and
  `AnalysisModel.fields`, where no fields file is written, call it. `scale_of(entry, quantity)` returns, in SI, the
  lowest and highest nodal value over the entry's runs, kept by their solve hashes. `defaults()`, where a run reached
  its quantities and `defaults_written` is false, writes D11's tree, sets the key, skips each id the file holds and
  returns whether it wrote: the run entry `shown`, following the newest run's study; a sweep entry per sweep of that
  study, its id the folder's name; by `provided(declaration(model))`, a `map` of the potential, of each ion's
  concentration where an output needing `transport` is offered, and of `u_z` with `layers.arrows` `u_m_s` where one
  needing `flow` is and the fields hold `u_m_s`, each id the quantity with each character a name cannot hold made
  `-`; the cut `axis` (`r` at 0) and the `line` group `axial`; the `global` group `current-bias` over the sweeps
  varying `boundary_conditions.bias_V`, where one does; and of `current_A`, `conductance_S`, `transport_number`,
  `currents_A` and `bias_V`, the keys the record holds.
- `api/results.py:differences(first, second)` returns `(path, first, second)` for each path at which two runs'
  resolved cases differ, sorted.
- `plot/data.py`. `field_arrows(fields, vector, window_nm, across=24)` returns `Arrows` (`r_nm`, `z_nm`, `v_r`,
  `v_z`, in SI): square cells, `across` along the window's shorter side, read at their centres by
  `fields.locate(...).read(vector, 0)` and `1`, a point where either is NaN dropped.
  `revolved(points_nm, triangles, values, outline_nm, sweep_deg=270.0, steps=48)` returns `Revolved`: `faces`, the
  map's nodes at 0° and at `sweep_deg` as `(r cos θ, r sin θ, z)` with their triangles and values, and `shell`, the
  outline swept in `steps` bands, with no value.

> **Outcome — the explorer's fields write on request.** `AnalysisModel.fields(run, write=True)` calls
> `ProjectResults.fields`; without `write` it returns None as before, so today's screen keeps its own render request
> (D1). REV-8.09-1 is fixed for the new side; a sweep varies the bias where its points' assigned or recorded
> `bias_V` differ.

**Item 2, the seam.** In `workbench-api.d.ts`:

```ts
interface TreeNode { id: string; label: string; icon?: string; tool?: string;
  mark?: "warning" | "blocked"; word?: string; actions?: Action[]; nodes?: TreeNode[] }
interface TreeBranch { id: string; title: string; add?: Action; nodes: TreeNode[] }
trees: { register(tree: { suite: Suite; read: string; write: string; topics: string[] }): void };
```

The read returns `{branches, empty}`, `empty` a `Note` shown where no branch holds a node. A node's `id` is
`<plugin>/<branch>:<id>`. The host sends a row's or a head's action to `write` as `{root, node, action}`; an answer
`{select}` selects that node. `Rail` draws the shown suite's registered tree; `selectItem` and `Properties` take a
node as D4's grounding says. `scenes.plot` takes `picks`, a write and a key per point of each series it names;
`plot/view.ts` sends a clicked point's as `{root, key}`. `docs/guide/plugins.md` lists them.

**Item 3, the first cut.** `suites/analysis.py:AnalysisSide`, after `StudySide`. Reads: `tools`, `tree` (which calls
`defaults()`), `pane`, `map`, `line`, `global` and `marks`. Writes: `set`, a served form's; `act`, the tree's, which
refuses to delete `shown`; `probe` and `cut`, the marks'; `show`, `{study, run}` or `{study, follow: true}`, the study
the queue entry's or the run record's, writing the defaults in its step where they are unwritten. The tools are
`analysis:data`, `analysis:definitions`, `analysis:marks`, `analysis:quantities` and `analysis:group`. A group's views
carry `source: analysis/<read>` and `group`, as `web/plugins/study/index.ts` builds Study's. `scenes.field` and
`cut_chart` take `names`, the first run's `RunData.names()`. Arrows are segments, the longest one cell long, with a
two-stroke head a quarter of it. The side's topic is `analysis:results`. The page's query `layout` picks D3's layout:
`b`, Wireframe B, the default; `tiles`, the tree narrowest, the properties folded, and a map, a cut, the current against
the bias and the quantities in four areas; `bar`, *Data* chosen in `analysis:pick`, a view docked above the others.
`grouping` is `kind` or `study`.

> **Outcome — the side's node keys and the tree's answers.** A node is `analysis/<branch>:<key>`, the branches `data`,
> `definitions`, `marks`, `quantities` and `groups`: a file entry's key is its id; a run or a sweep the file does not
> name is `run/<folder>` or `sweep/<folder>`, and becomes an entry in the step that shows, compares or plots it; a
> mark is `probe/<id>` or `cut/<id>`; a group is `<kind>/<id>`, from which the plugin picks its view. A tree's write
> may answer `{select, tool, suite}`, which shows `suite` first: the empty tree's *Open Study's Runs*. `global_chart`
> and the cut's axis in `cut_chart` are built here, ahead of item 8. The writes `picked` (a point clicked on a
> `global` plot) and `arrange` (the grouping, held, no step) join the plan's list.

> **Outcome — the layouts and what trying them found.** A tree's registration takes `layOut()`, which the frame runs
> in place of the tools' default views wherever the suite's arrangement is empty; `app:toggle-rail` and
> `app:toggle-properties` take `{folded, px}`. The page's query `layout` gives the plugin's: `tiles` a 160 px tree, the
> properties folded and four areas two by two (map, line; quantities, global); `bar` the view `analysis:pick` shrunk
> above a map and a line, the tree kept whole. The reads `values` and `picks` serve them. Two views of one run read at
> once crashed the server in NGSolve, so `ProjectResults.fields` writes under one lock (knowledge, 8.1.7). A suite drawn
> as its own tree no longer shows a project item selected elsewhere, and a map's form offers `potential` by its name.

**Item 5, the boards.** `analysis.states.json`, after `study.states.json`: each layout at 1440 × 900 and
2560 × 1440, light and dark, and both groupings. Drawn boards: the revolution; the scrubber; mirrored, side by side
and difference; a run's deviations on its node and in its form; Wireframe B whole, its parts of WP8.24, WP8.25 and
WP8.28 marked *later*. Then `/np-gui render`, `review` and `publish`, with the page to try.

**Item 6, the round.** `/np-gui collect`, then the questions: the layout; *Data* by kind or by
study, and the study *Shown run* follows in a project of several; the deviations' place; the scrubber and the
two-run view's choice in the view's strip or in the properties (WB-67).

**Item 7.** Each ruling is a row from WB-113 and of the record; WB-54, WB-61 and VER-112 are amended where a ruling
moves them; REV-273 is set `fixed`, the phase plan's decisions 4 and 10 settled and the ledger's 5-2 ticked.

**Item 8, the side as ruled.** The other reads: `point`; `pair` (mirrored, the
first run's surface at −r beside the second's; side by side, two `views:map` on one bar, linked); `difference`;
`revolved`; `values`; `probes`, `quantities` and `cuts`, the tables. `scrub` holds a sweep group's point per project
folder and names the topic. A sweep's scale, `scale_of`'s or the group's `range`, is multiplied
by `display_of`'s factor into `BarColours.low` and `high`. In `gui/web/analysis.py`, `cut_chart` takes the cut's
axis, and `global_chart`, new, draws a series per `SweepCurves.group` at `cis_referenced_bias_V`, against the bias,
and the runs as markers at their recorded `bias_V`. `BottomPanel.tsx` lists `probes`, `quantities` and
`cut-values` after `TABS` while Analysis is shown, each a `views:table` of `source: analysis/<read>`; `BottomTab`
admits them, and a saved one not listed shows `queue`. `_result_of`'s folder becomes the queue line's *Result*
button, and Study's *Runs* gains *Show result*; both run the command `analysis:show-run`, which shows Analysis and
reads its tree before it writes `show`. *Solve again* calls `queue_rebuild`.

> **Outcome — the bottom panel's tables.** *Probes* lists each probe's r, z, potential and each ion's
> concentration at it over the shown run (`probe_quantities`); *Cut values* lists, under each cut, each of those
> fields' lowest and highest value along it and where (`gui/web/analysis.py:cut_extremes`); the read `values` is
> renamed `quantities`. The frame mounts each as `views:table` through `workspace.embed`, outside the dock. A row
> edits no r or z: REV-8.12-2.

> **Outcome — two runs, a revolution, a point graph and the strip's choices.** `map` draws a comparison
> as its group's `view` says, through the reads `pair` (mirrored, `scenes.mirrored`; or one `side`, each
> run's own map on one bar through `scenes.field`'s `others`) and `difference` (`scenes.difference`, a
> grid); a side by side group's tree node says `draws: side_by_side`, and the plugin opens two linked
> maps. `revolved` serves `scenes.revolved`, written here for item 9's view. `point` reads a field at the
> probes, else a definition through `ProjectResults.values`, drawn by `gui/web/analysis.py:point_chart`.
> The write `scrub` holds a map's sweep point per project folder and group and names `analysis:scrub`;
> `choose` sets a group's data from its strip, a run the file lacks becoming an entry in that step.
> A scene's `choosers`, drawn by `views/chrome.ts:choosers` in the map's and the plot's strips, list
> the data, the sweep's point and the two runs' view, and a `global` group's sweeps and runs as checks;
> the group's form offers the point and the view. A side by side group read with no `side` draws its first
> run and says how to open the second.

**Item 9.** `scenes.py:revolved` returns `Arrays`: `faces.points`, `faces.triangles`, `faces.values`,
`shell.points`, `shell.triangles`, and the bar as `field`'s. `web/plugins/views/revolved/view.ts`, after
`map/view.ts`: a drag or the arrows turn it, + and − zoom, 0 fits; `probe()` gives `frames`, P3's count.

> **Outcome — a revolution's materials (WB-118).** `scenes.revolved` takes the run's mesh
> (`ProjectResults.mesh`, `RunData.mesh`) and parts the faces by material, each triangle once by the element that
> holds it (`plot/data.py:cell_materials`); a material the field does not map is drawn from its own elements, grey
> unless coloured. The head is `parts`, the fluid's boundary the last. `MapGroup` gains `materials` and `boundary`
> (§5.3.5), set in the group's *Materials* section; a run's node offers *Turn it in 3D*, which adds the revolution
> and its map in one step. The view lights and smooths each part, each at its opacity, the bar beneath. The gallery
> opens it (`gallery:revolved`), and `analysis.states.json` shoots it (`b-revolved`).

> **Outcome — the browser tests and two faults they found.** `test_gui_analysis.py` holds (i) to (m) over
> `gui_analysis.py:served`; (l)'s *Result* and *Show result* stay in `test_gui_study.py`, beside the run they need.
> *Turn it in 3D* selected its new group before any tree had read it, so no view opened: a write's answer that
> selects a node now names its tool, and the plugin opens a group it has not yet read once its read names it. A
> reset of the layout closed views still opening, whose reads then threw `there is no open view` into the console:
> `views.refused` drops a closed view's refusal.

**Item 12.** `render_workbench.py --kit <out> --states .claude/scripts/gui/analysis.states.json`; `exact.py` over a
probe, a cut and the three tables; the marks K1 to K3, K11, C1 to C3 and P3 to `docs/design/audit/wp8.12.json`, K4's
walk to `wp8.12-criteria.md`.

> **Outcome — every mark met.** K1 to K3, K11, C1 to C3 and P3 were measured at `52616e6`. K4's walk read 38 pass,
> none failing and 17 not applicable, after six small faults it fixed (`de8c3a2` to `93fc812`). K1 and K2 were run
> again after those fixes and stayed at 0 failing. Four findings fail no criterion and go to the author with item 13's
> digest: the two-run choice does not redraw the open view (WB-117), a picked point shows its run in silence, and
> every write of the tree is one undo step named "Change of the results". The fourth was VER-112 (j)'s comparison
> test, which read the views before the plugin's read of the tree had caught up with the written choice. The test
> now resets the layout and selects the group again until the chosen drawing's views open.

**Item 13, the table's number cell.** `scenes.py`: `TableWrites` (`pick`, `edit`) as `TableScene.writes`, and
`edits: list[list[str | None]] | None`; `table(..., edits=None, edit=None)` refuses `edits` whose rows or cells do not
match the table's, or with no `edit`. `scenes.d.ts` mirrors them. `table/view.ts`: a cell `edits` names holds an
`<input inputmode="decimal">` with its text, named "<column> of <row's head>"; Enter, or leaving it with its text
changed, sends `{...context, key, field, value}`, `value` the text typed; Escape gives back the text read. A refusal
marks the box `aria-invalid`, said in its description and the readout until the next read. Arrows, Enter and a
click in a box neither move nor pick; a focused box keeps the focus through a read by its row's key and column; the
filter reads its text. `AnalysisSide.probes` gives each row the key `probe/<id>`, `edits` on r and z, `edit`
`analysis/edit` and `context` `{root}`; the write `edit(context, root, key, field, value)` calls `set` with
`item` `analysis/marks:<key>` and `tool` `analysis:marks`. `Gallery.table`'s *Order* is edited through `edit-cell`,
which holds the text per key and shows it in the row. ADR-004 adds "a table's number cell MAY be edited, the text
typed written through the opening plugin's write (WP8.12)"; the guide's `views:table` row names `edits=` and `edit=`.

**Item 14, a moved project's inputs.** `io/case_paths.py:moved_inputs(body, old, new, *, where=None) -> bool`
rewrites each absolute input path under `old` to its place under `new`, where a file stands at that place under
`where` (`new` by default). `read_run`, after its check of the text: where `Path(record.directory).resolve()` is not
the directory read, the longest run of trailing parts the two share is stripped from each, giving `old` and `new`;
where `moved_inputs` changes the loaded mapping, the document is read from it as `loads_case` reads a text.
`_export_runs`: the run's `Manifest.from_document`, its `case_text` loaded, `moved_inputs(body, root.resolve(),
target, where=partial)`; where it changed, `dataclasses.replace(manifest, case_text=yaml.safe_dump(body,
sort_keys=False, allow_unicode=True)).write(place)` in place of the two files' copies. §5.3.3's sentence on
`case.yaml` gains "in an export's copy, each input under the project's folder is named at its place in the copy, in
`case.yaml` and in the case the manifest embeds alike (§5.3.5)"; §5.3.5 states the copy's case and the reader's map.

**Item 15, the comparison redrawn.** `commands.ts:selectItem`, for a node, opens its tool's views and then closes
the node's other views in the dock (`workspace.ts:close(item, keep)`, `forget` kept to the dock and sparing `keep`).
`app:reopen-views`, hidden, `{item}`: where `item` is selected and a node of the shown suite's tree, selects it
again; else nothing. `analysis/index.ts:reread` holds the selected group's `draws` before `remember` and, where it
changed, runs `app:reopen-views`. Both `workbench-api.d.ts` and the guide name it beside `app:show-tool`; ADR-004
adds "a plugin MAY ask that a selected node's views be shown again, those its tool no longer names closed (WP8.12)".
VER-112 (j)'s test drops `_reopened`: after each choice it waits for the new drawing's views and the last one's close.

**Item 16, a picked point said.** `plot/view.ts`: where `scene.writes.pick` is set, a hidden paragraph the chart's
`aria-describedby` names, and the title's end, say "Enter picks the point chosen, as a click does."; `pickAt` shows a
string `said` of the write's answer in the readout. `AnalysisSide.picked` answers `show`'s with `said`, "Shown run:
<label_of>.". `scenes.d.ts`'s `PlotScene.writes` and the guide's paragraph on picks name `{said}`; ADR-004 adds "a
plot's pick write MAY answer a sentence its readout says (WP8.12)".

**Item 18.** REV-267, REV-268, REV-275 and REV-7.18-1 set by what was built; the ledger's lines; the changelog and
the guide over items 13 to 16 too; the digest published.

> **Outcome — the records and the digest of Analysis as built.** `changelog.d/wp8.12.md`, the guide's Analysis,
> REV-268, REV-275 and REV-7.18-1 fixed, REV-267 in part, the ledger and Appendix A over items 1 to 16. REV-8.12-4 files
> three findings of item 5's review that no record held (the map's empty margin at r < 0, hyphen-minus and plain ion
> labels, pale dark contours), with *Cut values*' "-1.024e-16" seen at this render. The digest is round 2 of
> `analysis` ([its record](../../design/analysis/round-2/picks.json)): three feel and ten detail cards over the kit's
> twelve states at `7b8460e` (K1 0 of 24 failing, no page error), four beside today's Analysis; it links no page to
> try, since the round-1 page's 13 MB of views could not be published. Published on 16 December 2026 as round 2 at
> round 1's URL, `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r`, with its `verdicts` collection.

> **Outcome — the verdicts.** Ten cards `keep`, three `change` ([the record](../../design/reviews/2026-12-16-analysis.md)).
> The author chose a banded square in one colour for a map plot group in the tree, built as Lucide's `square` with
> three bands of the text's colour (`web/src/frame/icons.tsx`), and the maps' empty band left of the axis fixed here:
> `views:map` frames a window with r ≥ 0 from the plot's left edge, and `scenes.difference` samples on in r to where
> both fluids end, at the close-up's spacing (`gui/web/analysis.py:difference_grid`), REV-8.12-4's first point. VER-103
> (c) and (r) start their keys from the mark's own start. The revolution's note on materials is REV-8.12-7, its own
> package.

**Item 20, a sweep's members.** `api/project/runs.py:ProjectRuns.member(sweep, directory) -> Path`: a relative
`directory` is `sweep / directory`; an absolute one whose parts end `runs/<folder>/<run>` gives
`root / RUNS_FOLDER / <folder> / <run>` where `held_record` reads it, else `Path(directory)`. The four readers of D19
call it. `transfer.py:_moved_sweeps(root, copied, target)`, after the copy of `sweeps/`: in each member record, read
by `member_from_row(decode_floats(...))`, and each row of `dataset.json`, a `directory` under `root.resolve()`
whose place relative to it holds `run.json` in the partial copy becomes `str(target / <that place>)`; a member is
written by
`MemberResult.write`, the dataset by `canonical(...) + b"\n"`. §5.3.5's "each sweep's records" gains "each member's
run folder named at its place in the copy", and the reader's sentence names a sweep's members.

**Item 21, `shown` reserved.** `_taken(data, groups, stem, comparison)`: stem `SHOWN` starts at
`shown-comparison`. `ProjectResults._reserve_shown()`, in `read` after `_move_comparisons`: where the file's entry
`shown` is no `RunNode`, it and the map group of that id that draws it take the first id free as `_taken` finds it,
each group's `data` naming it renamed, written with `write_results`. Each rename logs a warning: "The comparison
shown is read in as <id>: shown is the run Analysis shows.". `_entry_of` counts `SHOWN` as held. §5.3.5's sentence on a
comparison read in gains the reservation.

**Item 22, the steps named.** `Context.steps: list[str]` and `named(words)`; `Recording.__exit__` passes
`self.label or (context.steps[-1] if context and context.steps else None)`. `AnalysisSide._write(..., *, said)`, and
`named` before each write that bypasses it. `<id>` is the file's id; `<quantity>` is `recorded_name`'s, the catalogue's label else the key's words.

| Write | Step |
|---|---|
| a probe or a cut placed, moved (also its r, z, axis or place set), deleted | `Probe <id> placed`, `moved`, `deleted`; `Cut <id> …` |
| a group added (the branch's add, a node's map, line or global), set, data chosen, deleted | `Plot group <id> added`, `changed`, `deleted` |
| a run turned in 3D; a comparison made | `Revolution <id> added`; `Comparison <id> added` |
| an entry's label set; deleted | `<Run, Sweep, Comparison or Revolution> <id> changed`, `deleted` |
| a definition added, set, deleted | `Definition <id> added`, `changed`, `deleted` |
| a quantity checked, removed, moved | `Quantity <quantity> shown`, `hidden`, `moved up`, `moved down` |
| the shown run set, picked; *Follow newest* | `Shown run: <label_of>`; `Shown run follows the newest` |

WB-107 gains "a write may name its step, as Analysis's do"; ADR-004 adds "a write MAY name the undo step it makes
(WP8.12)"; `docs/guide/plugins.md`'s paragraph on the history names `context.named`.

**Item 23, the number style and ion labels.** `numbers.py`: the text of a negative number takes U+2212; `science`
moves there from `gui/web/meso.py`, which imports it, so the conservation legs read as today; `_power` writes
`science`'s form, its mantissa's trailing zeros stripped. `Form.tsx`:
`shownNumber` writes U+2212, and `TypedControl` commits `typed.replace(/\u2212/g, "-")`; `table/view.ts:edit` sends
its value so. `endShown` reads `m × 10ⁿ` with raised digits. `core/quantities.py:ion_label(name)` raises a trailing
charge (`Ca2+` → `Ca²⁺`); `quantity` labels a concentration with it; `plane.py:ion_text` calls it. `LONG_ENDS`
becomes `−4.165 × 10⁹`, both ends kept whole. WB-21's text gains "every minus U+2212, a power of ten raised".

**Item 25.** The changelog and the guide over items 20 to 23; REV-8.12-3, REV-8.12-5 and REV-8.12-6 `fixed`, and
REV-8.12-4's point 2 fixed in part, its *Quantities*' record keys and the rest WP8.16's; Appendix A; no digest,
since no layout changes.

> **Outcome — the pull-ins' records.** `changelog.d/wp8.12.md`, the guide's workspace and Analysis
> (`docs/guide/workbench.md`) and its results file (`docs/guide/python.md`) over items 20 to 23; REV-8.12-4's second
> point fixed in part; Appendix A's FR-32 row over VER-112 (b), (e), (h); the history record's cells and holds for
> RUL-8.12-7 to RUL-8.12-10 and RUL-8.12-12 to RUL-8.12-15 set to the clauses their items amended. The number style
> (WB-21) is checked by `tests/tier1/test_gui_scenes.py` under no `VER-` clause, so Appendix A's IF-09 row is
> unchanged; REV-8.12-3, REV-8.12-5 and REV-8.12-6 were set `fixed` by items 20 to 22.

### Work items

- [x] 1. The library: `io/results.py`, `api/project/results.py`, `api/results.py`, `gui/web/analysis.py`,
  `plot/data.py`, §5.3.5, REV-8.09-1 (D5 to D9, D11, D12); done when `tests/tier1/test_project_results.py` and
  `tests/tier1/test_analysis.py` pass. **Executor:** main
- [x] 2. The seam: `workbench-api.d.ts`, `web/src/frame/`, `web/src/platform/`, `scenes.py`, `plot/view.ts`,
  `docs/guide/plugins.md` (D4, D11); done when `uv run just web`, `tests/tier1/test_gui_frame.py` and
  `tests/tier1/test_gui_scenes.py` pass. **Executor:** main
- [x] 3. The first cut: `suites/analysis.py`, `SIDES`, `web/plugins/analysis/` (D1, D3 to D8); done when
  `tests/tier1/test_gui_analysis_side.py` and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The boards: `.claude/scripts/gui/analysis.states.json`, `.claude/scripts/gui/boards/` (D3); done when the
  digest is published. **Executor:** main
- [x] 6. Compaction checkpoint; the round: the digest's record in `docs/design/reviews/` (D3, D5, D12); done when
  each board has its verdict and each question its answer. **Executor:** main
- [x] 7. The rulings: `docs/design/workbench.md`, the record, VER-112, `audit-ledger.md`, the phase plan (D3, D5,
  D12); done when `uv run just docs` passes. **Executor:** main
- [x] 8. The side as ruled: `suites/analysis.py`, `web/plugins/analysis/`, `gui/web/analysis.py`, `frame.py`,
  `BottomPanel.tsx`, `io/project.py`, `suites/study.py` (D5 to D12); done when
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_study_side.py`, `tests/tier1/test_gui_frame.py`
  and `tests/tier1/test_project.py` pass. **Executor:** main
- [x] 9. `views:revolved`: `scenes.py`, `scenes.d.ts`, `web/plugins/views/` (D7); done when
  `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [x] 10. Compaction checkpoint. **Executor:** main
- [x] 11. VER-112's browser tests, with `tests/tier1/gui_analysis.py` (D13); done when
  `tests/tier1/test_gui_analysis.py` passes. **Executor:** main
- [x] 12. The measures: `docs/design/audit/wp8.12.json`, `wp8.12-criteria.md` (D13); done when the file holds each
  mark. **Executor:** main, K4's walk `np-reviewer`
- [x] 13. The table's number cell: `scenes.py`, `scenes.d.ts`, `web/plugins/views/table/view.ts`,
  `suites/analysis.py`, `.claude/scripts/gui/gallery/gallery.py`, `docs/guide/plugins.md`, ADR-004, VER-112 (h),
  (k) and its rulings' list, VER-103 (m), REV-8.12-2 `fixed` (D15); done when `uv run just web`,
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_views_others.py` and
  `tests/tier1/test_gui_analysis.py` pass. **Executor:** main
- [x] 14. A moved project's inputs: `io/case_paths.py`, `pipeline/run.py`, `api/project/transfer.py`, §5.3.3,
  §5.3.5, VER-112 (e), REV-8.12-1 `fixed` (D16); done when `tests/tier1/test_project_results.py`,
  `tests/tier1/test_project.py` and the land's push gate pass. **Executor:** main
- [x] 15. The comparison redrawn: `web/src/frame/commands.ts`, `web/src/platform/workspace.ts`, both
  `workbench-api.d.ts`, `web/plugins/analysis/index.ts`, `docs/guide/plugins.md`, ADR-004, VER-112 (j) (D17); done
  when `uv run just web`, `tests/tier1/test_gui_analysis.py`, `tests/tier1/test_gui_frame.py` and
  `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 16. A picked point said: `web/plugins/views/plot/view.ts`, `scenes.d.ts`, `suites/analysis.py`,
  `docs/guide/plugins.md`, ADR-004, VER-112 (l) (D18); done when `uv run just web`,
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_analysis.py` and
  `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [x] 17. Compaction checkpoint. **Executor:** main
- [x] 18. The records: `changelog.d/wp8.12.md`, `docs/guide/workbench.md`, `docs/project/review/`, the ledger,
  Appendix A, the digest (D12, D13, D15 to D18); done when the land's push gate passes. **Executor:** main
- [x] 19. The verdicts: each wish a WP8.16 review item in `docs/project/review/` (D3, D13); done when each card
  has its verdict. **Executor:** main
- [x] 20. A sweep's members: `api/project/runs.py`, `api/project/transfer.py`, `api/project/results.py`,
  `suites/analysis.py`, `gui/web/analysis.py`, §5.3.5, VER-112 (e), REV-8.12-5 `fixed` (D19); done when
  `tests/tier1/test_project_results.py`, `tests/tier1/test_project.py` and the land's push gate pass. **Executor:** main
- [x] 21. `shown` reserved: `api/project/results.py`, `suites/analysis.py`, §5.3.5, VER-112 (b), REV-8.12-6 `fixed`
  (D20); done when `tests/tier1/test_project_results.py` and `tests/tier1/test_gui_analysis_side.py` pass.
  **Executor:** main
- [x] 22. The steps named: `interface.py`, `history.py`, `suites/analysis.py`, `docs/guide/plugins.md`, WB-107,
  ADR-004, VER-112 (h) and its rulings' list, REV-8.12-3 `fixed` (D21); done when
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_history.py` and `tests/tier1/test_gui_frame.py`
  pass. **Executor:** main
- [x] 23. The number style and ion labels: `gui/web/numbers.py`, `gui/web/meso.py`, `web/src/frame/Form.tsx`,
  `web/plugins/views/table/view.ts`, `web/plugins/views/map/view.ts`, `core/quantities.py`, `gui/web/plane.py`,
  WB-21 (D22, D23); done when `uv run just web`, `tests/tier1/test_gui_scenes.py`,
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_meso.py`, `tests/tier1/test_gui_views_map.py`,
  `tests/tier1/test_gui_frame.py` and `tests/tier1/test_gui_analysis.py` pass. **Executor:** main
- [x] 24. Compaction checkpoint. **Executor:** main
- [x] 25. The records: `changelog.d/wp8.12.md`, `docs/guide/workbench.md`, `docs/project/review/`, Appendix A
  (D19 to D23); done when the land's push gate passes. **Executor:** main
- [x] 26. The pull-ins' review: `np-reviewer` at medium over items 20 to 23's diff (§8.2.56 BF8), its report
  `docs/code_reviews/wp8.12-4.md`, each finding fixed or filed (D19 to D23); done when the code and review say so.
  **Executor:** main, the review `np-reviewer`

### Verification

`uv run pytest <file>`, the last with `NANOPNP_REQUIRE_BROWSER=1`.

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_project_results.py` | 1 | VER-112 (a), (e) | (a) the file's `solved`; (e) a project solved in the test, its run's `FIELDS_FILENAME` deleted, moved as `test_meso_charge.py` moves its own; item 14: one solved with its mesh copied in, exported with `store=True`, then moved by `shutil.move`, each run writing its fields, the copy's `case.yaml` naming the copy's mesh and its manifest's hash the record's, each a separate assertion | Exact |
| `tests/tier1/test_analysis.py` | 1 | VER-112 (c), (d) | The file's `runs`, a linear vector added by `_populated`: its closed form | Exact; 10⁻¹², VER-92's |
| `tests/tier1/test_gui_analysis_side.py`, new | 1 | VER-112 (b), (f) to (h), (k), (l) | `states.boot("solved")`, no browser: the library's own call; a write as `test_gui_history.py:_undone_and_redone` checks one, `WRITES` with a probe's r set by `edit`; item 13: *Probes*' keys, `edits` and write; item 16: `picked`'s `said`, `label_of`'s | 10⁻¹², C3's; byte for byte |
| `tests/tier1/test_gui_analysis.py`, new, `ci` | 1 | VER-112 (i) to (m) | `gui_analysis.py:served`, as `gui_physics.py:served` serves `solved`; item 13: a probe's r and z typed in its row, read back from `analysis/marks` and its form; item 15: each choice's views with no reset, the last drawing's closed; item 16: a point entered, the readout's text and the chart's description | Exact; 10⁻¹² |
| `tests/tier1/test_project_results.py` | 1 | VER-112 (b), (e) | Items 20 and 21, each a separate assertion. (e): an export of `solved`, as VER-109 (b) makes one, holding a sweep whose two `MemberResult` records name its two runs absolute and a `SweepNode` over it: exported again, each copied member and dataset row names the second copy's run; moved by `shutil.move`, `runs_of` the sweep gives the moved project's runs, the first copy gone. (b): `new_comparison("shown", …)` on such an export reads in as `shown-comparison`, the log saying so; a file written with a comparison entry `shown` reads with it renamed and its group's `data` following; `defaults()` then writes the shown run | Exact |
| `tests/tier1/test_gui_analysis_side.py` | 1 | VER-112 (h) | Item 22: each kind of `WRITES` with its step's name from D21's table, `bench.written`'s `Step.label`, one assertion per kind | Exact |
| `tests/tier1/test_gui_views_others.py`, `ci` | 1 | VER-103 (m) | The gallery's `Gallery.table`, its *Order* typed and entered, then Escape: `edit-cell`'s held text, and none after Escape | Exact |

### Out of scope

- Streamlines, a cut between two points, section averages, overlaid sets, experimental data, export: WP8.24.
  *Copy Python*: WP8.25. *Diff two runs*: WP8.28. The speed marks: WP8.15. Plugins' bottom-panel tabs: WP8.23.
- Today's Analysis screens, `iv_chart` and VER-78 (o): WP8.13.
- REV-8.12-4's difference above and below the close-up, its pale contours in dark, and a record's keys in
  *Quantities* (`currents_A.Na+`, `plot/data.py:qoi_rows`, which the command line shares): WP8.16. REV-8.12-7, a
  material system: a package of its own (RUL-8.12-16). The other suites' step names stay the history's.

### Open questions

None: D2, D3 and the review's question on undo are ruled (RUL-8.12-1 to RUL-8.12-3), and the pieces pulled in
after item 12 (RUL-8.12-7 to RUL-8.12-11) and at the ship (RUL-8.12-12 to RUL-8.12-16).
