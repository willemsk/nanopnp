# WP8.12 — The tree of results

**Status: plan draft, not started.** Drafted on 15 December 2026 by Fable 5.2 at high, the author's choice; lanes
where they pay. D2 and D3 wait for the author's rulings; the sections after *Grounding* follow them. Inherits the
Phase 8 plan's entry, [the audit's ledger](audit-ledger.md) (5-1 to 5-5, 5-8, 5-10, 5-12),
[WP8.11](wp8.11-the-results-file.md), [WP8.22](wp8.22-undo-and-redo.md) and [the design
document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.12 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, the design document or the rulings, and where they disagree with this
plan, the plan is wrong.

## Execution brief

Scope: the Analysis suite as the plugin `analysis` of the rebuilt workbench, the tree of results over
`results.yaml` (FR-32; §5.3.5; WB-54 to WB-63, WB-103), opened by its design round. It builds on WP8.05 and WP8.21's
views, WP8.11's file and WP8.22's history, and owns REV-267, REV-268, REV-273's point 1, REV-275's point 2,
REV-7.18-1 and REV-8.09-1. Today's Analysis stays under `--classic` until WP8.13.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | The side reads through `gui/web/analysis.py` and the library; each new number is built and tested in the library first. Today's screens are unchanged | RUL-P8.3-1; RUL-8.11-1; BC11; decided by the plan |
| D2. The package's size | **The author's, question 1.** Drafted: one package, as entered, at about 34 agent hours against WP8.10's 15 | To be ruled |
| D3. The design round | **The author's, question 2.** Drafted: after the seam and a first cut, Wireframe B live on `solved` with *Data* grouped two ways, and drawn boards of the parts not yet built. The author marks a digest, then answers at most two calls of questions; each ruling is a WB row | AJ8; the phase plan's decisions 4 and 10; RUL-8.04-2's precedent; to be ruled |
| D4. The tree in the frame | `trees.register` names a suite's own tree: the host draws its served branches and nodes in the tree pane, in place of the project's items, while that suite is shown. A node names the served tool whose form and views it shows. Folded, it hides. Plugin interface version 0 | WB-54, WB-75, WB-103; the frame keeps the tree's keys and names (K3); decided by the plan |
| D5. *Data* | Derived at each read: the shown run, each study's runs, each sweep with its points, the comparisons and the revolutions. The file holds what a user made or named; a run gets its entry when a group, a comparison or a label first names it. The round sets the grouping, one function of the side | REV-273's point 1; §5.3.5; decided by the plan, the grouping the round's |
| D6. The file's new keys | Plot groups of four kinds: `map` (with `layers` and `scale`), `line`, `point` and `global`; a map group over a revolution is drawn in 3D. Each new key has a default. The sweep's point the scrubber shows is held by the server, not saved | RUL-8.11-1; WB-56; WB-107 (what is shown is no edit); decided by the plan |
| D7. What each plot draws | One library function gives each scene's numbers: `scenes.field` a map's layers; located reads on a grid over the pore's close-up the arrows, sent as line segments; both runs' nodal surfaces on one bar, or `field_difference`'s grid with the outline on, two runs; `axial_cutline` and `radial_cutline` a cut; `Project.results.values` a probe against a swept value. The revolution is the two faces of a quarter cut away and the fluid's boundary swept through 270°, in a new view kind, `views:revolved` | Criterion 9; QR-13; WB-56, WB-63; REV-267; decided by the plan |
| D8. A sweep's map, and the current against the bias | A map over a sweep keeps one scale as the scrubber moves: the group's range, else the joint range over the sweep's points. A `global` group joins only one sweep's points along its first axis, a line per value of its other axes; a study's own runs are markers, never joined | The ledger's 5-3 and 5-10; decided by the plan |
| D9. Names | A field takes the run's `physics.names` name, else the catalogue's; over two runs, the first run's. A run takes its label, else its study and its sweep's values or its bias. A comparison takes its label, else the values that differ between its runs' cases, which its form lists | REV-7.18-1; RUL-7.18-2; WB-63; the ledger's 5-12; decided by the plan |
| D10. Probes, cuts and the tables | Probes and cuts are the map's marks, read from and written to the file, each write a step of the history. *Probes*, *Quantities* and *Cut values* are bottom-panel tabs a plugin registers, each a `views:table` | WB-59, WB-74, WB-107; decided by the plan |
| D11. The shown run and a new tree | *Result* on a queue line, a run picked in Study's *Runs* and a point clicked on a `global` plot set *Shown run* and show Analysis; *Follow newest* sets it back. Where a run is solved and the file holds no shown run, the tree's read adds WB-62's defaults, on the newest run's study | WB-45, WB-61, WB-62; decided by the plan |
| D12. The review items' other points | A run with deviations carries a mark on its node and a note listing them at the head of its form. A run whose solve left the store offers *Solve again*; with no run, the tree links to Study's *Runs*. Fields are read from the project's own store first. REV-267's points on today's tiles, uPlot and `webgui` lapse at WP8.13 | REV-267; REV-275's point 2; REV-8.09-1; decided by the plan, the mark's place the round's |
| D13. Verification, the fixture, the digest | VER-112, new: the library's parts with no browser, in the push gate; the screens in a headless Chromium on `solved`, marked `ci`. `analysis.states.json` holds the kit's states; the digest's *before* is today's explorer and comparison | Criterion 9; RUL-P8.3-5; N1; decided by the plan |
| D14. Lanes | Evaluated once the work items are written | RUL-p722-1 |

### Grounding

Verified at `3d30323`. Measured on `gui/web/states.py:boot("solved")`, which takes 25 s.

**D1**

- `gui/web/analysis.py` imports no NiceGUI: `AnalysisModel` (`choices`, `record`, `state`, `quantity_rows`,
  `deviations`, and `fields`, which keeps the last four files read), `quantities_of`, `pore_window`, `cut_chart` and
  `iv_chart` serve the new side as they serve `analysis_tools.py`, today's screen, which this package leaves alone.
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
- `web/src/workbench-api.d.ts` gains `TreeNode`, `TreeBranch`, `trees.register` and `panels.register`;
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
  discriminated by `kind`, and `ResultsFile._checked` checks each new reference.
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
- `plot/data.py:sweep_curves` gives a sweep's quantities against its first varying axis, with `group` for the
  other axes. `analysis.py:iv_chart` sorts every run and point of a study into one series, the ledger's 5-3.
- `web/plugins/views/index.ts:chunks` registers five view kinds. `map/draw.ts:Drawing` is the model for the sixth:
  `vtkPolyData`, `vtkMapper`, `vtkActor` and `vtkLookupTable` of `@kitware/vtk.js` 38.2.13, its camera set by
  `setPosition`, `setFocalPoint` and `setViewUp` as `Drawing.look` sets them, and moved by the view's own gestures
  and keys.

**D9 to D12**

- `api/results.py:RunData.names` gives a run's `physics.names`; `post/fields.py:quantity_name` the catalogue's
  label, which `scenes.field` titles by. `RunChoice.label` names a run by its key and bias. No function compares two
  runs' cases: `api/results.py` gains one over each run's resolved case.
- `scenes.marks` takes `probes`, `cuts` and `writes`, whose `Writes.probe` and `.cut` name the side's writes;
  `io/results.py:Probe` and `Cut` are the file's.
- `web/src/frame/BottomPanel.tsx:TABS` lists four tabs and `io/project.py:BottomTab` is a `Literal` of them: a
  registered tab's id, `<plugin>:<noun>`, joins the type.
- `gui/workbench/frame.py:_result_of` gives a queue line its ended run's folder, which `BottomPanel.tsx` prints as
  text. `scenes.py:PlotScene` holds no pick, and `plot/view.ts` listens for `plotly_hover` alone.
- `ProjectResults.read` moves the comparisons inside a read, outside the history; the defaults are written the same
  way. `post/outputs.py:provided` lists what a model's declaration offers.
- `RunData.fields(write=True)` calls `pipeline/run.py:write_fields` with no store, so it opens the store the record
  names: REV-8.09-1's fault reaches `ProjectResults.definitions` and `values`. `ProjectFolder.store` is the project's.
- `gui/web/runs.py:queue_rebuild` queues *Solve again*. Measured: the fixture's run lists seven deviations.

**D13**

- `tests/tier1/gui_study.py` holds the `solved` server and page (`served`, `select_tool`, `table_rows`);
  `test_project_results.py` holds VER-109's solved project; `.claude/scripts/gui/study.states.json` is the model for
  the kit's states and `exact.py:check` compares a probe, a cut, a table and the pointer's value with the library's.
- VER-78 (o) reads today's Analysis under `--classic` and stands until WP8.13.
