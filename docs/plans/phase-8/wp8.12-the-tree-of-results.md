# WP8.12 — The tree of results

**Status: planned, not started.** Drafted at `cc8f74a` and finished on 15 December 2026 by Fable 5.2 at high, the
author's choice; lanes where they pay. Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md)
(5-1 to 5-5, 5-8, 5-10, 5-12), [WP8.11](wp8.11-the-results-file.md), [WP8.22](wp8.22-undo-and-redo.md) and [the
design document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.12 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer, and where this plan disagrees with it, the plan is wrong.

## In brief

**What changes.** Analysis is the last suite to join the new workbench. In place of the project tree it
shows a tree of results: Data, Definitions, Probes and cuts, Quantities and Plot groups. Data lists every run, each
sweep with its points, comparisons and 3D revolutions. A plot group is a map with its layers (colours, contours,
arrows, outline, mesh), a line along a cut, or a plot against a swept value. Two runs are shown mirrored,
side by side or as a difference; a sweep is stepped through on one colour scale; the current against the bias
joins only one sweep's points. The step opens with your design round: as you ruled, three whole layouts of
Analysis to try on a solved project. Ctrl+Z takes back every edit of the tree.

**Cost.** As you ruled, one step: about five sessions, 36 to 44 agent hours, and about seven times you act: this
plan's merge, the round's marks and up to two calls of questions, the digest's marks, and the merge. It is the
phase's largest step.

**What could go wrong.** A fault late in so large a pull request delays all of it; you would notice a long wait. Two of the three layouts are thrown away, and two depart from the frame you ruled, so choosing
one reopens that ruling for Analysis. A long sweep's first map reads every point to fix its scale, which may take
seconds; the measures would show it.

**Your call.** Will you merge this plan's pull request, or name a decision to change?
*Recommendation:* merge: both open choices are now yours, and the rest follows earlier rulings.

## Execution brief

**Scope.** The Analysis suite as the plugin `analysis`, the tree of results over `results.yaml`, opened by its
design round; REV-267, REV-268, REV-273's point 1, REV-275's point 2, REV-7.18-1 and REV-8.09-1. **Depends on**
nothing unmerged. **Pointers:** FR-32; §5.3.5; QR-13, QR-16; WB-54 to WB-63, WB-103, WB-107. **Amended with the
plan:** VER-112, new, and Appendix A; the record `specification/history/wp8.12-the-tree-of-results.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | The side reads through `gui/web/analysis.py` and the library; each new number is built and tested in the library first. Today's screens are unchanged | RUL-P8.3-1; RUL-8.11-1; BC11; decided by the plan |
| D2. The package's size | One package, as the phase plan enters it | About 40 agent hours, against WP8.10's 15; ruled by the author (RUL-8.12-1) |
| D3. The design round | After the seam and a first cut, three whole layouts of Analysis live on `solved`: Wireframe B, a dashboard of tiles, and the data chosen in a bar above the views; *Data* grouped two ways; drawn boards of the parts not yet built. A marked digest, then at most two calls of questions; each ruling a WB row, the layouts not chosen removed | AJ8; the phase plan's decisions 4 and 10; ruled by the author, against the recommendation (RUL-8.12-2) |
| D4. The tree in the frame | `trees.register` names a suite's own tree, served: the host draws it in place of the project's items while that suite is shown; a node names the served tool whose form and views it shows. Plugin interface version 0 | WB-54, WB-75, WB-103; K3; decided by the plan |
| D5. *Data* | Derived at each read: the shown run, each study's runs, each sweep with its points, the comparisons and the revolutions. The file holds what a user made or named. The round sets the grouping | REV-273's point 1; §5.3.5; decided by the plan, the grouping the round's |
| D6. The file's new keys | Plot groups of four kinds: `map` (with `layers` and `scale`), `line`, `point` and `global`; a map group over a revolution is drawn in 3D. Each new key has a default. The sweep's point the scrubber shows is held by the server, not saved | RUL-8.11-1; WB-56; WB-107; decided by the plan |
| D7. What each plot draws | One library function gives each scene's numbers. Arrows are located reads on a grid, sent as line segments. The revolution is a new view kind, `views:revolved`: the two faces of a quarter cut away and the fluid's boundary swept through 270°. A difference opens with its outline on | Criterion 9; QR-13; WB-56, WB-63; REV-267; decided by the plan |
| D8. A sweep's map, and the current against the bias | A map over a sweep keeps one scale as the scrubber moves: the group's range, else the joint range over its points. A `global` group joins one sweep's points alone, a line per value of its other axes; a study's own runs are markers, never joined | The ledger's 5-3 and 5-10; decided by the plan |
| D9. Names | A field takes the run's `physics.names` name, else the catalogue's; over two runs, the first run's. A run takes its label, else its study with its sweep's values or its bias; a comparison its label, else what differs between its runs' cases | REV-7.18-1; RUL-7.18-2; WB-63; decided by the plan |
| D10. Probes, cuts and the tables | Probes and cuts are the map's marks, kept in the file, each write a step of the history. *Probes*, *Quantities* and *Cut values* are bottom-panel tabs a plugin registers, each a `views:table` | WB-59, WB-74, WB-107; decided by the plan |
| D11. The shown run and a new tree | *Result* on a queue line, *Show result* in Study's *Runs* and a point clicked on a `global` plot set *Shown run* and show Analysis; *Follow newest* sets it back. A solved project's tree with no shown run gets WB-62's defaults at its read | WB-45, WB-61, WB-62; decided by the plan |
| D12. The review items' other points | A run's deviations are a mark on its node and a note heading its form. A run whose solve left the store offers *Solve again*; with no run, the tree links to Study's *Runs*. Fields are read from the project's own store first. REV-267's points on today's tiles lapse at WP8.13 | REV-267; REV-275's point 2; REV-8.09-1; decided by the plan, the mark's place the round's |
| D13. Verification, the fixture, the digest | VER-112, new: the library's parts in the push gate, the screens in a browser on `solved`, marked `ci`. The digest's *before* is today's Analysis | Criterion 9; RUL-P8.3-5; N1; decided by the plan |
| D14. Lanes | Serial | 2,390 minutes against 2,165 with the library and the seam as lanes: under a quarter; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified at `3d30323`, the draft's base. Measured on `gui/web/states.py:boot("solved")`, which takes 25 s.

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

### Implementation details

**Item 1, the library.**

- `io/results.py`. `MapGroup` gains `layers` (`surface`, `contours` and `outline`, each on; `arrows`, a vector's
  key such as `u_m_s`, or none) and `scale` (`linear`, `log` or `symlog`; `linear`). New: `LineGroup` (`kind: line`;
  `data`; `cut`, a cut's id; `quantities`, `["potential"]`), `PointGroup` (`kind: point`; `data`, a sweep entry;
  `quantity`; `probes`, their ids) and `GlobalGroup` (`kind: global`; `data`, the ids of sweep and run entries;
  `quantities`, `["current_A"]`; `against`, a swept path, or none for each sweep's first varying axis). Each holds
  `id` and `label`. `plot_groups` is their union by `kind`; `_checked` refuses an id the file lacks and a `point`
  group over an entry that is no sweep.
- `api/project/results.py:ProjectResults`. `fields(run)` returns a run's fields: the file's, else written with
  `write_fields(store=self._folder.store())`, else with the record's store; `definitions` and `values` call it.
  `scale_of(entry, quantity)` returns the lowest and highest nodal value over the entry's runs, kept by their solve
  hashes. `defaults()` writes D11's tree where a run reached its quantities and `data` holds no entry `shown`, and
  returns whether it wrote: the run entry `shown`, following the newest run's study; a sweep entry per sweep of that
  study, its id the folder's name; a `map` group per one-dimensional field of the run's fields, its id the key with
  each character an item's name cannot hold replaced by `-`; the cut `axis` (`r` at 0) and the `line` group `axial`
  over it; the `global` group `current-bias` over the sweeps whose points vary `boundary_conditions.bias_V`, where
  one does; and of `current_A`, `conductance_S`, `transport_number`, `currents_A` and `bias_V`, the keys the record
  holds.
- `api/results.py:differences(first, second)` returns `(path, first, second)` for each path at which two runs'
  resolved cases differ, sorted.
- `plot/data.py`. `field_arrows(fields, vector, window_nm, across=24)` returns `Arrows` (`r_nm`, `z_nm`, `v_r`,
  `v_z`, in SI): square cells, `across` along the window's shorter side, read at their centres by
  `fields.locate(...).read(vector, 0)` and `1`, a point where either is NaN dropped.
  `revolved(points_nm, triangles, values, outline_nm, sweep_deg=270.0, steps=48)` returns `Revolved`: `faces`, the
  map's nodes at 0° and at `sweep_deg` as `(r cos θ, r sin θ, z)` with their triangles and values, and `shell`, the
  outline swept in `steps` bands, with no value.
- §5.3.5 is amended for the keys, the defaults and the store, and REV-8.09-1 is set `fixed`.

**Item 2, the seam.** In `workbench-api.d.ts`:

```ts
interface TreeNode { id: string; label: string; icon?: string; tool?: string;
  mark?: "warning" | "blocked"; word?: string; actions?: Action[]; nodes?: TreeNode[] }
interface TreeBranch { id: string; title: string; add?: Action; nodes: TreeNode[] }
trees: { register(tree: { suite: Suite; read: string; write: string; topics: string[] }): void };
panels: { register(panel: { id: string; title: string; suite: Suite; view: ViewRef }): void };
```

The read returns `{branches, empty}`, `empty` a `Note` shown where no branch holds a node. A node's `id` is
`<plugin>/<branch>:<id>`. The host sends a row's or a head's action to `write` as `{root, node, action}`; an answer
`{select}` selects that node. `Rail` draws the shown suite's registered tree; `selectItem` and `Properties` take a
node as D4's grounding says; `BottomPanel` appends the shown suite's panels to `TABS` and mounts each one's view;
`io/project.py:BottomTab` admits `<plugin>:<noun>`. `scenes.plot` takes `picks`, a write and a key per point of
each series it names; `plot/view.ts` sends a clicked point's as `{root, key}`. `docs/guide/plugins.md` and
`changelog.d/wp8.12.md` list the additions.

**Item 3, the first cut.** `suites/analysis.py:AnalysisSide`, after `StudySide`. Reads: `tools`, `tree` (which
calls `defaults()`), `pane`, `map`, `line`, `global` and `marks`. Writes: `set`, a served form's; `act`, the tree's;
`probe` and `cut`, the marks'; `show`, the shown run, `{run}` or `{follow: true}`. The tools are `analysis:data`,
`analysis:definitions`, `analysis:marks`, `analysis:quantities` and `analysis:group`. A group's views carry
`source: analysis/<read>` and `group`, as `web/plugins/study/index.ts` builds Study's. `scenes.field` and `cut_chart` take `names`, the first run's
`RunData.names()`. The side's topic is `analysis:results`. The page's query `layout` picks D3's layout: `b`, Wireframe B, the default; `tiles`, the tree
at its least width, the properties folded, and a map, a cut, the current against the bias and the quantities'
table in four areas; `bar`, *Data* left out of the tree and chosen in `analysis:pick`, a view of the plugin docked
above the others. `grouping` is `kind` or `study`.

**Item 5, the boards.** `.claude/scripts/gui/analysis.states.json`, after `study.states.json`: each layout at
1440 × 900 and 2560 × 1440, light and dark, and both groupings. Drawn boards in `.claude/scripts/gui/boards/`: the
revolution; the scrubber; mirrored, side by side and difference; a run's deviations on its node and in its form;
Wireframe B whole, its parts of WP8.24, WP8.25 and WP8.28 marked *later*. Then `/np-gui render`, `review` and
`publish`, with the page to try.

**Item 6, the round.** `/np-gui collect`, then the questions, by `author.md`: the layout; *Data* by kind or by
study, and the study *Shown run* follows in a project of several; the deviations' place; the scrubber and the
two-run view's choice in the view's strip or in the properties (WB-67).

**Item 7.** Each ruling is a row from WB-113 and of `specification/history/wp8.12-the-tree-of-results.md`; WB-54,
WB-61 and VER-112 are amended where a ruling moves them; REV-273 is set `fixed`, the phase plan's decisions 4 and
10 settled and the ledger's 5-2 ticked.

**Item 8, the side as ruled.** The layouts not chosen are removed. The other reads: `point`; `pair` (mirrored, the first run's surface at −r beside
the second's; side by side, two `views:map` on one bar, linked); `difference`; `revolved`; `values`; `probes`,
`quantities` and `cuts`, the three panels' tables. `scrub` holds a sweep group's point per project folder and names
the topic; it writes no file. In `gui/web/analysis.py`, `cut_chart` takes the cut's axis, and a new `global_chart`
draws a series per `SweepCurves.group` and the runs as markers. `frame.py:_result_of`'s folder becomes the queue
line's *Result* button, and Study's *Runs* gains *Show result*; both run the command `analysis:show-run`. *Solve
again* calls `gui/web/runs.py:queue_rebuild`.

**Item 9.** `scenes.py:revolved` returns `Arrays`: `faces.points`, `faces.triangles`, `faces.values`,
`shell.points`, `shell.triangles`, and the bar as `field`'s. `web/plugins/views/revolved/view.ts`, after
`map/view.ts`: a drag or the arrows turn it, + and − zoom, 0 fits; `probe()` gives `frames`, P3's count.

**Item 12.** `render_workbench.py --kit <out> --states .claude/scripts/gui/analysis.states.json`; `exact.py` over a
probe, a cut and the three tables; the marks K1 to K3, K11, C1 to C3 and P3 to `docs/design/audit/wp8.12.json`, K4's walk to
`wp8.12-criteria.md`.

**Item 13.** `changelog.d/wp8.12.md`; `docs/guide/workbench.md`; REV-267, REV-268, REV-275 and REV-7.18-1 set by
what was built; the ledger's lines; Appendix A; the digest by `/np-gui publish`.

### Work items

- [ ] 1. The library: `io/results.py`, `api/project/results.py`, `api/results.py`, `plot/data.py`, §5.3.5,
  REV-8.09-1 (D5 to D9, D11, D12); done when `tests/tier1/test_project_results.py` and
  `tests/tier1/test_analysis.py` pass. **Executor:** main
- [ ] 2. The seam: `workbench-api.d.ts`, `web/src/frame/`, `web/src/platform/`, `io/project.py`, `scenes.py`,
  `plot/view.ts`, `docs/guide/plugins.md` (D4, D10, D11); done when `uv run just web`,
  `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_project.py` pass.
  **Executor:** main
- [ ] 3. The first cut: `suites/analysis.py`, `SIDES`, `web/plugins/analysis/` (D1, D3 to D8); done when
  `tests/tier1/test_gui_analysis_side.py` and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [ ] 4. Compaction checkpoint. **Executor:** main
- [ ] 5. The boards (D3); done when the digest is published. **Executor:** main
- [ ] 6. Compaction checkpoint; the round (D3); done when each board has its verdict and each question its
  answer. **Executor:** main
- [ ] 7. The rulings recorded (D3, D5, D12); done when `uv run just docs` passes. **Executor:** main
- [ ] 8. The side as ruled: `suites/analysis.py`, `web/plugins/analysis/`,
  `gui/web/analysis.py`, `frame.py`, `BottomPanel.tsx`, `suites/study.py` (D5 to D12); done when
  `tests/tier1/test_gui_analysis_side.py`, `tests/tier1/test_gui_study_side.py` and
  `tests/tier1/test_gui_frame.py` pass. **Executor:** main
- [ ] 9. `views:revolved`: `scenes.py`, `scenes.d.ts`, `web/plugins/views/` (D7); done when
  `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [ ] 10. Compaction checkpoint. **Executor:** main
- [ ] 11. VER-112's browser tests, with `tests/tier1/gui_analysis.py` (D13); done when
  `tests/tier1/test_gui_analysis.py` passes. **Executor:** main
- [ ] 12. The measures and K4's walk (D13); done when `docs/design/audit/wp8.12.json` holds each mark.
  **Executor:** main, the walk `np-reviewer`
- [ ] 13. The records and the digest; done when the land's push gate passes. **Executor:** main
- [ ] 14. The verdicts, a wish a review item for WP8.16; done when each card has its verdict. **Executor:** main

### Verification

`uv run pytest <file>`, the last with `NANOPNP_REQUIRE_BROWSER=1`.

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_project_results.py` | 1 | VER-112 (a), (e) | The file's `solved` project, VER-109's, moved as `test_meso_charge.py` moves its own | Exact |
| `tests/tier1/test_analysis.py` | 1 | VER-112 (c), (d) | The file's `runs`, a linear vector added by `_populated`: its closed form | Exact; 10⁻¹², VER-92's |
| `tests/tier1/test_gui_analysis_side.py`, new | 1 | VER-112 (b), (f) to (h) | `states.boot("solved")`, no browser: the library's own call; a write as `test_gui_history.py:_undone_and_redone` checks one | 10⁻¹², C3's; byte for byte |
| `tests/tier1/test_gui_analysis.py`, new, `ci` | 1 | VER-112 (i) to (m) | `gui_analysis.py:served`, as `gui_study.py:served` serves `solved` | Exact; 10⁻¹² |

### Out of scope

- Streamlines, a cut between two points, section averages, overlaid sets, experimental data, export: WP8.24.
  *Copy Python*: WP8.25. *Diff two runs*: WP8.28. The speed marks: WP8.15.
- Today's Analysis screens, `iv_chart` and VER-78 (o): WP8.13.

### Open questions

None: D2 and D3 are ruled (RUL-8.12-1, RUL-8.12-2).
