# WP8.10 — Study and the runs

**Status: delivered, 12 December 2026.** Drafted and grounded at `e9470c2`, then finished on the author's three answers,
on 12 December 2026 by Fable 5.2 at high effort. Inherits the Phase 8 plan's entry, [WP8.09](wp8.09-meso.md),
[WP8.06](wp8.06-physics.md), [WP8.04](wp8.04-the-frame.md) and [the design document](../../../docs/design/workbench.md).

**Delivered.** Study in the new workbench, the plugin `study` over `gui/workbench/suites/study.py` and `gui/web/study.py`,
the logic both shells call: Overview, Study setup, Sweep and Runs under a study, Study setup's graph of buttons, *New
study* a plus at the head of *Studies*, and Runs' convergence, rungs and every run once, a running run followed
(RUL-8.10-1 to RUL-8.10-5; ADR-004's *Plugins*; IF-09; FR-33; QR-13, QR-16; WB-98 to WB-102). The host gains `app:show-tool`
and `app:ask`, a write's `tool` and a queue entry's `tool`, version 0. VER-108 passes in `tests/tier1/test_gui_study.py`,
VER-102 (p), VER-44 and VER-60 in their files. REV-261 and REV-262 are fixed, REV-263 and REV-275 in part, REV-8.10-1
fixed; REV-8.10-2 waits for WP8.16, REV-8.10-5 is open; REV-8.10-3 and REV-8.10-4, pulled in by the author after the review, are fixed
(RUL-8.10-6): a run's place one count in its queue line and in *Runs*, an ended run with no record its own row; and
a sweep's point a row of *Runs* of its own, apart and uncounted, which its queue line opens (RUL-8.10-7).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Study is the fifth suite in the new workbench. Select a study and four tools stand under it:
Overview, Study setup, Sweep and Runs. Overview shows the three models, the physics a run uses, each value in its
unit, as 50 mV, and what is set and by whom. Study setup lists every value in one box of rows and, as you ruled,
draws the study as a graph in the workbench's own style, each box a button that opens its part; a new variable
takes its unit in a box beside its value. Runs, as you ruled, shows the convergence plot with the rungs under it
and every run of the study once, in a table at its right; a running run's plot follows each solver step, and a
run's line in the queue opens it there. New study is a plus at the head of Studies in the tree.

**Cost.** One carried session, 12 to 16 agent hours, and about five times you act: the three questions, this plan's
merge, the digest's cards and the package's merge.

**What could go wrong.** A run's link to its result waits for the tree of results; until then its line names the
result's folder. The graph stands in four fixed columns, so many outputs give a tall drawing; a card shows it for
your verdict. A plot that follows every solver step could slow the page in a long run; the measures on a running
run would show it.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change.

## Execution brief

**Scope.** The Phase 8 plan's WP8.10 entry: Study's move, with REV-261, REV-263, REV-262's list in Study setup
and REV-275's points 1, 5 and 6. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; IF-09, FR-30,
FR-31, FR-33 to FR-35, FR-39; QR-13, QR-16; WB-35, WB-45, WB-46, WB-52, WB-75 to WB-86; RUL-P8.3-4; the marks K1 to
K4, K11 and C3. **Amended with the plan:** VER-108, new, and Appendix A; VER-102 (p); ADR-004's *Plugins*; WB-98 to
WB-100; REV-261's, REV-263's and REV-275's placings; the record
`specification/history/wp8.10-study-and-the-runs.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | What `_StudyPane` decides without NiceGUI moves to `gui/web/study.py`; both shells call it | RUL-P8.3-1; decided by the plan |
| D2. The tools | Four served tools of a plugin `study` under a study. Runs' row says the newest run's state: *no run*, *waiting*, *running*, *solved* or *stopped*. The tree selects the study: no picker | WB-29, WB-75; decided by the plan |
| D3. Overview | The three models, each opened from its row; the physics a run uses, each value with its unit's prefix and who sets it. The view *Case* tables the values set; *Show the whole case* adds the defaults | WB-46; REV-261; decided by the plan |
| D4. Study setup's values | Each exposed value and each of the study's own is a row of one box: its label, its name, a field of its schema's kind. *More values*, a choice, adds such a field. A label is its field's, but for the eleven paths whose field's label leans on its form's section, which take one that says what they are (RUL-8.10-4) *Outputs* is a table of toggles | WB-35, WB-76, WB-77, WB-101; REV-262; REV-275's point 1; decided by the plan, its labels amended by RUL-8.10-4 |
| D5. The study as a graph | Study setup's view *Study*: a box for each model, the charge map, the solve and each output, drawn by the plugin as HTML and SVG, each a button. No graph library | Ruled by the author, RUL-8.10-2 |
| D6. A variable's unit | *New variable* holds a name, a value or an expression, and a unit box. Empty is dimensionless; an unknown unit is refused at the box | Ruled by the author, RUL-8.10-3 |
| D7. Sweep | A row an axis, its removal asked first; *Run sweep* held with its reason; the view *Points*, a table. The plan and its forecast are built once a showing, for the files as they stand and the queue's ended runs | WB-46; REV-261; REV-263's finding 13; decided by the plan |
| D8. Runs | Three areas: *Convergence*; *Rungs*, a table under it; *Runs*, a table at their right, each of the study's own runs once, one ended with no record its own row, *failed* with its cause or *stopped*, its bias, current and conductance each a column with its prefix; then the study's sweep points the queue holds, under a header of their own, each by its label and uncounted. A row picked shows its convergence, and a run or a point picked from its queue line stays picked while the queue holds it; a running run's plot follows each Newton step | Ruled by the author, RUL-8.10-1, RUL-8.10-6, RUL-8.10-7 |
| D9. A run's queue line, its result | The line opens Runs on that run. *Result*, live link 4, waits for the tree of results: the line keeps its result's folder | WB-45, WB-61; decided by the plan |
| D10. *New study* | The frame's: a + at the head of *Studies* in the tree, and a command, open its dialog, labels beside boxes. *Create study* is held until a name is typed | WB-46; REV-261; decided by the plan |
| D11. Another item opened | A served write's answer may name a `tool` beside `select`: the host shows that tool's suite and selects its row. Overview's models and the graph's boxes use it. *Charge map* asks first where it changes the continuum model's pairing | FR-33; WB-32; decided by the plan |
| D12. The review items' other points | The convergence plot's ticks step by 1, 2 or 5 times a power of ten, its decades evenly. *Stop exposing* asks first in every suite. A value with no range says *no limit set*. Four glossary terms. REV-263's finding 12 stands as built, 14 lapses with today's Meso pane, 15 is one call. The true minus is WP8.16's | REV-261, REV-263; decided by the plan |
| D13. Verification, the fixture, the digest | VER-108, new, on the state `solved`. `study.states.json` holds a running run, the log filtered by it and *More values*' solver, each in dark too. The deviations' and the on-mesh shots wait for WP8.12, which first draws a result. The digest's *before* is today's Study | RUL-P8.3-5; REV-275's point 6; decided by the plan |
| D14. Lanes | Serial | 880 minutes, against 775 with lanes A (item 3) and B (item 2): under a quarter saved; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `e9470c2`.

**D1.**

- `gui/web/study_tools.py:_StudyPane` imports NiceGUI. These touch no element: the module's `_text`, `_sets`,
  `_default`, `_offered`, `_parsed`, `_sweep_rows`, `_axis_names`, `_written`, `PHYSICS_SHOWN`, `SWEEP_MODES`,
  `STEPS`, `RECORD_KINDS`, `RUNS_LISTED` (12) and `_STAGE_WORDS`; the pane's `models`, `listed`, `axis_paths`, `axes`,
  `plan`, `point_states`, `study_entries`, `picked_run`, `recorded`, `replayed`, the nodes and edges of `graph`, the
  pairing of `open_charge_map`, and the rows of `overview_section`, `value_row`, `sweep_view` and `record_row`.
- `gui/web/study.py` holds `StudyModel(BuiltModel)`: `body`, `resolved`, `records`, `runs`, and `reached`.
  `gui/web/runs.py` holds `queue_run`, `queue_sweep`, `write_sweep`, `sweep_file`, `sweep_label`,
  `recorded_convergence`, `convergence_chart` and `rung_rows`, none over NiceGUI.

**D2.**

- `web/src/frame/commands.ts:SUITE_KINDS` gives `study` the kind `study`. `suites/__init__.py:SIDES` has no `study`;
  `web/plugins/` no `study/`. `screens.SUITES`' Study lists `overview`, `setup` with `models.molecular`,
  `models.continuum`, `models.physics`, `outputs` and `numerics.continuation`, `sweep` and `runs`.
- `workbench-api.d.ts:Tool.served` is `read`, `write`, `states` and `shown`; `forms.ToolState.state` is `none`,
  `empty`, `building`, `built` or `blocked`, with its `word`.
- `Properties.tsx` draws a served tool's form for a selected item alone: a project with no study shows none.

**D3, D4.**

- `Project.studies.values` gives each `StudyValue`: `kind`, `name`, `path`, `unit`, `low`, `high`, `model`, `study`;
  `set_value` writes a study's own value or override and with None removes it; `Case.dumps(set_only=True)` is the
  values set, `dumps()` the whole case; `Case.models_record` holds each model's file and the overrides.
- `interface.Look.text(value, unit)` writes a prefix for the units `volt`, `molar`, `ampere`, `siemens`,
  `nanometer` and `nanosecond`, as the schema names them: 0.05 `volt` reads 50 mV.
- `forms.FormField.kind` is `number`, `text`, `choice`, `toggle` or `file`. `fields.FIELDS` gives `outputs` the kind
  `several`; `pipeline/checks.py:options_at` gives it ten words, `numerics.continuation` two and
  `numerics.linear.solver` two.
- Measured: `_offered` gives a study 95 of the 134 case fields; `fields.FIELDS` holds none of 20 of them, 9 the
  study's own, and `fields.label_of` names each by its leaf, two alike (*Shape*).
- `physics/registry.py:role_conditions` and `physics/terms.py:CONDITIONS` give each role's conditions as LaTeX
  and words; a form's row sets mathematics between `$` signs.
- Measured on `states.boot("solved")`, which takes 25 s: one item of each kind, each `charged-tube`; four exposed
  values, the pH from 0 to 14, the size scale above 0, the concentration and the bias with no range; no variable;
  the output `current`; one record, which reached `qoi`: 50 mV, 1.71 nA, 34.2 nS; a sweep of two points and the
  comparison `tube-bias`.

**D5.**

- `_StudyPane.graph` writes a Mermaid flowchart: a node a model, *Charge map*, *Solve*, a node an output; four edges
  and one an output. `on_node` opens a model's field, `numerics.continuation`, `outputs` or Meso's Charge map.
- `web/package.json` names no graph library. `web/plugins/about/index.ts` registers a view kind of its own and
  builds it from elements.

**D6.**

- `Project.studies.set_variable(name, variable, value=, expression=, unit="dimensionless")`; each call of the
  pane's `set_variable` passes an empty unit. `io/variables.py:_check_unit` refuses a unit the units library does
  not know; a variable at a field is refused where its dimension differs, and converted where it matches: an
  ångström at a nanometre's field holds (`tests/tier1/test_study.py`).

**D7.**

- `sweep/plan.py:build_plan` resolves every point; `sweep/forecast.py:forecast` reads the store. Measured: 2 points
  take 8 ms and 15 ms, 21 points 52 ms and 159 ms. `_StudyPane.show_axes` and `sweep_view` each build both;
  `follow_sweep` draws the view again each second where the queue moved.
- A read of a plugin runs in the thread pool (`app.py:_call`).
- `forms.Action.confirm` asks in the host's dialog, unless the setting `confirm` is off (`store.ts:askFirst`).

**D8.**

- `StudyModel.records` reads each record for `Project.runs.of` and `runs` each again for `reached`.
- `scenes.plot` takes a `chart.Chart` with its bands; `views/plot/view.ts` labels a band by its `short`, the rung's
  number, before its `label`, and draws no band's `note`. `scenes.table` has `keys`, `picked` and `pick`.
- Measured on the record above: 17 rungs, the first two silent, 83 Newton steps; `recorded_convergence` takes 1 ms;
  `convergence_chart` ticks x at 0, 11, 22 to 77 and y at 10⁻¹⁴, 10⁻¹¹, 10⁻⁸, 10⁻⁵, 10⁻², 10, 10⁴ and 10⁵; the
  plot's table has 100 rows.
- `runs.py:_queued`'s poll moves `Queue.moved` at a log line or a change of `RunModel.progress_line`, the stage and
  the rung; `RunModel._apply` logs no `Iteration`. `opened.py:pump` publishes `QUEUE_TOPICS` where `moved` changed,
  and the topics a call of `Opened.later` returns. `_StudyPane.follow_run` polls each 0.5 s.
- `core/quantities.py:unit_of` gives `bias_V`, `current_A` and `conductance_S` the units `volt`, `ampere` and
  `siemens`. `forms.FormTable`'s row is a label, lines, fields and actions: it has no columns of cells.

**D9.**

- `queue.Entry` holds `item`, `study` and `run`; `frame.py:EntryView` sends `item` and `result`, a done run's
  folder. `BottomPanel.tsx:Queue`'s link selects `entry.item`, which shows the item's first tool.
- `served.ts` sends a tool's `shown` write `{root, item, tool}` when its form is shown.
- `gui/workbench/suites/` holds no side for Analysis: no view of the rebuilt workbench shows a result.

**D10.**

- `Rail.tsx` draws a branch's head as its title and its count. `store.ts:Dialog` lists the frame's dialogs,
  `Dialogs.tsx` draws them, and `FrameSide.writes` holds `new-project` and `import-case`.
- `Project.studies.new(name, molecular, continuum, physics)` refuses a taken name, a missing model and three models
  that form no case. Nothing in `gui/workbench/` calls it, nor `Project.models.new`.

**D11.**

- `served.ts:servedForm` selects the item a write's answer names as `select`, by `selectItem`, which keeps the shown
  suite. `forms.Action.field` shows a path of the form's own item alone.
- `Project.models.molecular_for(continuum)` gives the molecular model a continuum model is built over, and
  `set_built_with` writes it into the continuum model's file.

**D12.**

- `numbers.shown` writes a negative number with the hyphen-minus, for every suite.
- `served.range_text` says *any* where no range is exposed. `schema_bounds("electrolyte.concentration_M")` is none:
  `pipeline/checks.py:check_operating_point` refuses a concentration that is not positive.
- `served.Exposing.section`'s *Stop exposing* has no `confirm`.
- `glossary.GLOSSARY` has *Override*, *Rung*, *Exposed value* and *Resolved case file*, and no *Sweep*, *Wave*,
  *Continuation* or *Variable*.
- Finding 12: `pipeline/case.py:resolve` calls `check_exclusion_offset`; a study or a model that fails it is a
  problem at `charge.exclusion_offset_nm`, which the frame lists and links, and no build starts. Refused at the
  load, the offset and `geometry.density.grid_spacing_nm` could be typed in one order alone.
- Finding 14: `meso_tools.py:_MesoPane.signature` calls `MesoModel.charge_record` at each refresh; the rebuilt
  Meso reads it with its form.
- Finding 15: `plot/data.py:ResidueCharges.at` calls `charge/kernel.py:volume_density(r_nm, z_nm, r_i, z_i,
  width_nm)` once an atom; the function's arithmetic is elementwise. `tests/tier1/test_meso.py` and
  `test_meso_charge.py` hold `at`'s values.

**D13.**

- `tests/tier1/gui_views.py:serve(tmp_path_factory, state="solved", with_gallery=…)` starts the workbench in a
  state; `gui_physics.py` holds `served`, `select_tool`, `form`, `field`, `view_id`, `drawn` and `choose`.
- `.claude/scripts/gui/meso.states.json` holds `servers`, `macros`, `states`, `keys` and `measures`;
  `render_workbench.py --kit` runs it.

### Implementation details

**The interface** (item 1), version 0, in `workbench-api.d.ts` and the example's copy:

```ts
// A served write's answer: {select?: string; tool?: string} — with `tool`, the host runs app:show-tool
// Tool.served.shown: takes {root, item, tool, entry?} — the number of the queue's entry whose line opened the tool
// Commands: app:show-tool {item, tool, entry?}; app:ask {question, label?}, true once confirmed, false where cancelled
```

`queue.Entry` gains `tool: str = ""`, `frame.py:EntryView` sends it, and `runs.py:_queued` sets `study:runs`.

**The host** (item 2). `app:show-tool` shows the tool's suite as `showField` does, then calls `selectItem(item,
tool)`; given `entry`, the tool's next `shown` carries it, and no `shown` holds the key otherwise. `served.ts` runs
it on an answer's `tool`, and `BottomPanel.tsx:Queue`'s link where the entry names one. `app:ask` wraps
`store.askFirst`. *New study*: `store.ts:Dialog` gains `new-study`; `Dialogs.tsx` draws a name and a choice of the
project's models of each kind, *Create study* held, with its reason, until a name is typed and each kind has a
model; `Rail.tsx` draws a button +, named *New study*, in the head of *Studies*; `app:new-study` opens the dialog.
`FrameSide.new_study(root, name, molecular, continuum, physics)` calls `Project.studies.new` inside `refused`, names
`frame.py`'s project topics and answers `{select: "study/<name>", tool: "study:overview"}`.

**The logic** (item 3). `gui/web/study.py` gains *Grounding*'s D1 list as functions of a `StudyModel`, and with
them:

- `graph(model)`: the boxes, each with what it opens, and the lines; the charge map's box holds its question
  where `molecular_for` differs from the study's model.
- `listed_runs(model, queue)`: each of the study's own runs once, the newest first, read once: a record, an entry
  of the queue marked `counted` while it has not ended, and one ended with no record the study holds. An ended entry
  whose run wrote a record is its record's row, found by `entry.run.directory`. A run's place counts from the
  oldest, a run of the queue by when it was queued, a record no entry wrote by when it was written; `queue_places`
  gives `FrameSide.queue` the same places for the queue's lines (RUL-8.10-6), kept per study by `QueuePlaces` and
  counted again only where a record folder, a `run.json` time or a counted entry's state moved.
- `listed_points(model, queue)`: the study's sweep points the queue holds, entries marked `point`, the newest first,
  each by its label, with its record once it wrote one; *Runs* lists them after the study's runs under the header
  *The sweep's points*, and `picked` finds a point's `entry:<n>` among them (RUL-8.10-7).
- `planned(model, ended)`: the plan and its forecast, kept by project and study while the texts of the sweep's,
  the study's and its three models' files and `ended`, the count of the queue's ended entries, stand;
  `forget(model)` drops them, and today's pane calls it as it draws Sweep.

`ConvergenceModel.ticks` steps from the lowest decade by the least whole stride that gives at most `limit` ticks,
and adds none. `convergence_chart` steps x by the least of 1, 2 and 5 times a power of ten that gives at most eight
steps: 83 steps tick at 0, 20, 40, 60 and 80. `glossary.GLOSSARY` gains *Sweep*, *Wave*, *Continuation* and
*Variable*. `served.range_text`, `tools.py`'s range words and both shells' *From* and *To* hints say *no limit
set*; `Exposing.section`'s *Stop exposing* gains `confirm`. `kernel.volume_density` takes an array for `r_i`,
`z_i` and `width_nm`, its arithmetic unchanged, and `ResidueCharges.at` calls it once.

**The side** (item 5). `gui/workbench/suites/study.py:StudySide(opened)`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  states(item)  case(study)  graph(study)  points(study)  runs(study)
        convergence(study)  rungs(study)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None)
        shown(root, item, tool, entry=None)  pick(root, study, key=None)  open(root, study, box)
```

It holds, by project and study, what no file holds: the whole case shown, the run picked, by `entry:<number>` or
`record:<folder>`, and the adders' typed boxes. A write of a file calls `file_changed(context, TOPIC)`, `TOPIC`
being `study:study`. Each tool's topics are `TOPIC` and `frame:queue`; *Convergence* and *Rungs* read again on
`study:run` too. `shown`, *Run study* and *Run sweep* give `Opened.later` a call, keyed by project and study, that
compares the followed run's state, bands and steps as `_StudyPane.follow_run` does, returns `study:run` where they
moved, and arms itself again while an entry of the study has not ended. `shown` drops `planned`'s and, given
`entry`, picks that run. `states` maps the first row of `listed_runs` to `empty`, `building`, `built` or `blocked`
under D2's words. `open` writes `set_built_with` for the charge map where the pairing differs, and answers `select`
with `tool`, the suite's first of `screens.SUITES` or `meso:charge`, or `field`.

| Tool | Its form | Its views |
|---|---|---|
| Overview | *Models*, a row a kind: the model's name, *Open*. *Physics*, a row a path of `PHYSICS_SHOWN`: its label, `Look.text` of the resolved value in `unit_of`'s unit, who sets it. *Sweep* and *Runs*, a line each. *Boundary conditions*, each role's of `role_conditions`, between `$` signs. *Show the whole case*, a toggle. *Run study*, primary, held with the refusal's first line | *Case*, `views:table`: the leaves of `Case.dumps(set_only=True)`, or of `dumps()`, each with its value and who sets it |
| Study setup | *Models*, a choice a kind. *Outputs*, a row a word of `options_at("outputs")`, a toggle. *Continuation*. *Values*, a row a `StudyValue`: `fields.label_of(path)`, then its name, the model that exposes it and its range; its default the model's value. *Variables*, a row each: its value or expression, its unit, *Remove*, asked first; *New variable*'s name, value and unit, and *Add variable*, held until the first two are typed. *More values*: a choice of the paths `_offered` passes, a label two paths share said with its section; the path chosen is a field, a choice where `options_at` gives it words, else of its default's type, and once set a row of *Values* | *Study*, `study:graph` |
| Sweep | *Combine rows as*, `SWEEP_MODES`. A row an axis: its values as text, *Remove axis* with `confirm`. *Add axis*, a choice of `axis_paths`. The plan's points and waves and its forecast, a line each. *Run sweep*, held with its reason | *Points*, `views:table`: a column an axis, *Wave*, *State* |
| Runs | *Run study*. The picked run's lines: its state, the stage it reached, its threads, its convergence's headline. *Cancel run* while it runs | *Convergence*, `views:plot` of `convergence_chart`; *Runs*, `views:table`, `beside: right`, picked by `pick`; *Rungs*, `views:table` of `rung_rows`, `beside: down` |

*Runs*' columns are *Run*, *State*, *Bias*, *Current*, *Conductance*, *Threads* and *Recorded*, each quantity
`Look.text(value, unit_of(name).pint)`.

**The plugin** (item 5). `web/plugins/study/index.ts` registers the tools as `meso/index.ts` does and the view kind
`study:graph`: four columns, the models, the charge map, the solve and the outputs, each box a `<button>` with
its label and what it holds, the lines an SVG behind them in `currentColor`, drawn again when the box or the
theme changes. A press runs `app:ask` where the box holds a question, then writes `open` and runs `app:show-tool`
or `app:show-field` on its answer.

**The measures and the digest** (items 7 to 9). `study.states.json`, on `solved`: each tool; the whole case; the
solver chosen in *More values*; a variable with its unit; the graph; a record picked; *New study*'s dialog; a run
running; the log filtered by it; the last two and the solver in dark too; one at 2560; Runs at 600 px. K1 to
K3, K11 and C3 on each, K4 by the walk. At most 4 feel and 12 change cards, the *before* today's Study.

### Work items

- [x] 1. The seam: the interface's additions, `queue.py`'s and `frame.py`'s `tool`, `suites/study.py`'s names,
  `SIDES`, `web/plugins/study/plugin.json` (D2, D9, D11); done when `uv run just web` and
  `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 2. The host, `web/src/frame/` and `gui/workbench/frame.py`: `app:show-tool`, `app:ask`, *New study*;
  `docs/guide/plugins.md`, the example (D9 to D11); done when `tests/tier1/test_gui_frame.py`,
  `tests/tier1/test_gui_plugins.py` and `uv run just docs` pass. **Executor:** main
- [x] 3. The logic in `gui/web/study.py`, `study_tools.py` calling it; `gui/convergence.py`, `runs.py`,
  `glossary.py`; `suites/served.py`, `gui/web/tools.py`; `charge/kernel.py`, `plot/data.py` (D1, D7, D8, D12);
  done when `tests/tier1/test_study_runs.py`, `tests/tier1/test_gui_screens.py`,
  `tests/tier1/test_gui_physics_side.py`, `tests/tier1/test_charge_kernel.py`, `tests/tier1/test_meso.py` and
  `tests/tier1/test_meso_charge.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. Study's side, `gui/workbench/suites/study.py`, and `web/plugins/study/index.ts` (D2 to D11); done when
  `uv run just web`, `tests/tier1/test_gui_study_side.py` and `tests/tier1/test_gui_plugins.py` pass.
  **Executor:** main
- [x] 6. VER-108's test, with `tests/tier1/gui_study.py` (D13); done when `tests/tier1/test_gui_study.py` passes.
  **Executor:** main
- [x] 7. The measures over `.claude/scripts/gui/study.states.json`, each fault fixed, K4's walk, REV-261's and
  REV-275's points checked (D12, D13); done when `docs/design/audit/wp8.10.json` holds each mark. **Executor:**
  main, the walk `np-reviewer`
  > **Outcome — every mark met; twelve faults fixed, one by the author's ruling.** [The
  > marks](../../design/audit/wp8.10.json), over the 13 states on `solved`: K1 0 of 26 runs failing, K2 0 of 52, K3
  > 22 of 22 actions in each theme, the six regions in 23 presses of Tab and 25 of Shift+Tab, K11 met; C3 by VER-108
  > (b), (c) and (h). Four faults of the screens fixed before the marks: a long choice's list spilled past its
  > popover, Runs' cells wrapped, More values named 16 paths by their leaf, a study's value said nothing of who sets
  > it. REV-261's six points and REV-275's points 1, 5 and 6 are met, point 6's shots of a result WP8.12's. [K4's
  > walk](../../design/audit/wp8.10-criteria.md) at `4c8ddea` fixed seven faults (1.3.1, 1.4.4, 1.4.10, 3.3.1, 3.3.3)
  > and left one AA fail, 2.4.6: eleven paths labelled in *More values* and *Values* by another form's section words,
  > "Protein", "Model" ([REV-8.10-1](../../project/review/REV-8.10-1.md)). The author ruled it fixed here
  > (RUL-8.10-4, WB-101; D4 and VER-108 (c) amended); `88adb69` labels the eleven by what they are, "Mesh size at the
  > protein", and the walk again at `8eb80e6` reads it pass: 40 pass, 0 fail, 15 not applicable. A run of the solved
  > study through the queue takes 7 s at 0.1 V. K1 to K3 were not measured again after the walk's fixes;
  > `test_gui_study.py` and `test_gui_study_side.py` pass after the last, 26 in 69 s, the browser required. Seen and
  > left for item 9 or WP8.16: Rungs announces its row count at each rung a followed run adds, 19 times in 7 s; the
  > shared views log "there is no open view" as a console error when a tool's views close during a read; the log's
  > run line names the study's absolute path; an unset value's hint reads "the continuum model gives unset".
- [x] 8. The records, and the digest published; done when the land's push gate passes. **Executor:** main
  > **Outcome — the records and the digest.** The guide's workbench page gains Study and its first page names it;
  > QR-16's Appendix A row records Study's graph and runs pressed and picked by keys, and its walk.
  > `changelog.d/wp8.10.md` lists the interface's additions: nothing of version 0 breaks. A knowledge concept, *The
  > Study suite in the rebuilt workbench*, holds a run followed, each run listed once, the plan kept and what the
  > browser and the forms did. REV-262 is fixed; REV-261, REV-263 and REV-275 are fixed in part (the true minus
  > WP8.16's, finding 14 WP8.13's, point 2 and the result's shots WP8.12's). The digest's shots are the kit's 13
  > states at `bf6aa05`, after every fix of the walk, K1 0 of 26 runs failing and no page error; its *before* is
  > today's Study on the classic shell's `solved` state, 8 shots (`.git/wp8.10/classic/`). The digest
  > ([round 1](../../design/study/round-1/picks.json)) holds 15 cards: four feel, Study setup and Runs at 1440, 2560
  > and 600 px, and eleven details, eight with today's screen beside them. Three put a fault seen to the author:
  > *Case*'s paths cut by an ellipsis while the view has room, *Runs*' Threads and Recorded past the right edge at
  > 1440, and the log naming the study's file by its absolute path; two ask whether the convergence plot needs more
  > room and the variable's unit a symbol. The dark shots are unjudged.
- [x] 9. The verdicts collected, a fault fixed, a wish a review item for WP8.16; done when each card has its
  verdict. **Executor:** main
  > **Outcome — 15 cards marked, 14 `keep` and `runs-table` `change`; every note acted on.** [The
  > record](../../design/reviews/2026-12-12-study.md) holds each disposition. Fixed at `8494a33`: Values' words in one
  > line across the row, a variable's unit as its symbol, "12 Å", and a name in a table whole while it takes under half
  > its view. Two notes went to the author, who ruled RUL-8.10-5 (WB-102; VER-108 (b) and (h) amended): a run is named
  > "Run 2, 12 Dec 14:03", by its place in the study and when it ran, its queue line "Run 2 of charged-tube", its
  > identifier in the picked run's lines and the name's tooltip; *Runs* reads Run, State, Bias, Current and
  > Conductance and fits its area at 1440, 381 px in 392, a table's cells closing up in an area under 28 rem; *Case*
  > stands each top-level key's rows under a small header, a `TableScene`'s new `groups`, each row naming the rest of
  > its path, copied and filtered whole. The narrow page's wish is [REV-8.10-2](../../project/review/REV-8.10-2.md),
  > for WP8.16. K1 0 of 14 runs failing over `picked`, `runs`, `runs-2560`, `runs-600`, `overview`, `whole` and
  > `running`; `test_gui_study.py` 17 and `test_gui_study_side.py` 8 pass, the browser required.

  > **Outcome — the review.** [The report](../../code_reviews/wp8.10.md): eleven findings, seven fixed, two refuted
  > (the kept plan while the store changes; `app:ask` under the setting that skips questions) and two left to the
  > author. Fixed: a `molecular_for` failure that *Charge map* swallowed, now refused with its reason; a failing
  > `app:show-tool` after a write, in the queue's line and in *New study*, now falling back to selecting the item;
  > private docstrings; `!r` in ten refusals; `remove-axis` past the last axis; six tests outside the test scope
  > dropped, the plan's row for `test_gui_physics_side.py` with them. Left: [REV-8.10-3](../../project/review/REV-8.10-3.md),
  > a run's place in its queue line and in *Runs* one count, and [REV-8.10-4](../../project/review/REV-8.10-4.md), an
  > ended run with no record listed as its own row; both move RUL-8.10-5 or D8, so they are the author's, to be fixed
  > together. Not measured: no log in the review's worktree.

  > **Outcome — the two left to the author, pulled in and fixed.** The author: "Let's pull in the two open REVs now."
  > RUL-8.10-6 takes the review's recommendation on each, amending RUL-8.10-1's list and RUL-8.10-5's count, with
  > WB-98, WB-102, VER-108 (j) and D8 (`e6393e47`). `listed_runs` counts the study's own runs, an entry marked
  > `counted` by when it was queued and a record no entry wrote by when it was written, a sweep's point and a rebuild
  > not counted; `FrameSide.queue` names each line by the same place (`queue_places`), and `run_place` is gone. An
  > entry ended with no record is its own row, *failed* with its cause or *stopped*, kept picked while the queue holds
  > it. `test_gui_study_side.py` 10 and `test_gui_study.py` 17 pass, the browser required; VER-108 (j) now asserts
  > the line's name, "Run n of <study>", is the marked row's place. REV-8.10-3 and REV-8.10-4 are fixed.

  > **Outcome — the review of that fix.** [The report](../../code_reviews/wp8.10-2.md), at medium effort: six
  > findings, three fixed in it (`066ff875`), three left to the author. Finding 1, a sweep's point's queue line
  > opening the newest run's convergence since *Runs* no longer listed points: the author, "Pick the most long term
  > stale solution", read as the most stable one, RUL-8.10-7, with WB-98, WB-102, VER-108's rulings and D8
  > (`5ff7999e`): `listed_points` lists each point the queue holds as a row of its own, under *The sweep's points*, by
  > its label and uncounted, with its record once it wrote one, and `picked` finds it. Finding 2, a queue read
  > counting every study's places from every `run.json`: "Cache the count, fix now (Recommended)", `QueuePlaces`, with
  > no change of behaviour. Finding 6, a run listed twice for one pump tick: accepted as is. `test_gui_study_side.py`
  > 12 pass, two new; with the browser required, `test_gui_study.py` 17 and the queue's, Study's and VER-102 (p)'s of
  > `test_gui_frame.py` and `test_gui_screens.py` 12.

  > **Outcome — the review of the second fix.** [The report](../../code_reviews/wp8.10-3.md), at medium effort on
  > `fa55226d..5ff7999e`: the fix sound, RUL-8.10-7 and `QueuePlaces` checked against the code, no code changed, one
  > nit left to the author, [REV-8.10-5](../../project/review/REV-8.10-5.md): *Runs* reads each ended sweep point's
  > record at every read, so a sweep of hundreds of points costs that many reads per tick (not measured); accept, and
  > cache the cells by each record's `run.json` time should a long sweep prove slow. `test_gui_study_side.py` and
  > `test_layering.py` 41 pass. Not measured: no log in the worktree.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_study_runs.py` | 1 | VER-44 | On a `ConvergenceModel` fed as the file's replay test feeds its own: 83 steps tick x at 0, 20, 40, 60 and 80; 20 decades tick at every third, none added | Exact |
| `tests/tier1/test_meso.py`, `test_meso_charge.py` | 1 | VER-60 | `ResidueCharges.at`'s kept values stand, and it calls `volume_density`, counted through a wrapper, once | The files' own |
| `tests/tier1/test_gui_study_side.py`, new | 1 | None, as above | On `states.boot("solved")`, no browser: `set` writes the study's file, a reset restores it; `listed_runs` gives an entry not ended and each record a row, an ended entry none beside its record, an ended entry with no record its own row, kept picked and *failed* or *stopped*, and the queue's line the row's place, a sweep's point not counted; a sweep's point its own row under its header, picked from its line waiting, running and ended with its record, and the queue's places counted again only where a study's runs moved; `planned` builds once over two reads, and again after a file's change, an ended entry and `shown`; a step added to a queued entry's convergence makes `Opened.run_due` name `study:run`, each time, and an ended entry nothing; the charge map's box holds a question only where the pairing differs | Exact |
| `tests/tier1/test_gui_frame.py` | 1 | VER-102 (p), new | As it states, on the file's fixture plugin and its state `charged-tube` | Exact |
| `tests/tier1/test_gui_study.py`, new | 1 | VER-108, new | As it states, on `gui_study.py:served`, which serves `solved` as `gui_physics.py:served` serves its state | Exact |

### Out of scope

- *Result*, live link 4, the shot of the deviations and the shots of a field on the mesh (REV-275's points 2 and
  6): WP8.12. The true minus in every suite's numbers (REV-261): WP8.16.
- Today's Study pane and its Mermaid removed: WP8.13.

### Open questions

None: D5, D6 and D8 are ruled (RUL-8.10-1 to RUL-8.10-3, D8 amended by RUL-8.10-6 and RUL-8.10-7).
