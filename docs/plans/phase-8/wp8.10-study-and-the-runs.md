# WP8.10 — Study and the runs

**Status: a draft, its decisions put to the author; not started.** Drafted and grounded at `e9470c2` on 12 December
2026 by Fable 5.2 at high effort. Lanes where they pay, by the author. The In brief, the implementation details, the
work items, the verification rows and what is out of scope follow the author's answers on D5, D6 and D8.

Inherits the Phase 8 plan's entry, [WP8.09's shared views and work off the queue](wp8.09-meso.md), [WP8.06's served
tools and exposed values](wp8.06-physics.md), [WP8.04's frame, queue and log](wp8.04-the-frame.md) and [the design
document](../../design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## Execution brief

**Scope.** The Phase 8 plan's WP8.10 entry: Study's move, Overview, Study setup, Sweep and Runs, with REV-261,
REV-262's list in Study setup, REV-263, and REV-275's point 1's *More values*, the rest of its point 5 and its
point 6. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; IF-09, FR-30, FR-31, FR-33 to FR-35,
FR-39; QR-13, QR-16; WB-16, WB-28, WB-29, WB-32, WB-35, WB-45, WB-46, WB-52, WB-61, WB-75 to WB-86; RUL-P8.3-1,
RUL-P8.3-4, RUL-P8.3-5, RUL-8.06-1 to RUL-8.06-3; criteria 3, 4, 8 and 11 (K1 to K4, K11, C3). **To amend with the
plan:** VER-108, new, and Appendix A; a `WB-` row per ruling and the design document's Study rows; ADR-004's
*Plugins* for the interface's additions; REV-261's, REV-263's and REV-275's placings; the record
`specification/history/wp8.10-study-and-the-runs.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | What `_StudyPane` decides without NiceGUI moves to `gui/web/study.py`, which both shells call | RUL-P8.3-1; WP8.09's D1; decided by the plan |
| D2. The tools | Four served tools of a plugin `study` under a study: Overview, Study setup, Sweep, Runs. Runs' row says the newest run's state, *no run*, *running*, *solved* or *stopped*; the others say none. No picker of the study: the tree selects it | WB-29, WB-75; decided by the plan |
| D3. Overview | The form: the three models, each opened from its row; the physics a run uses, each value in its unit with its prefix and who sets it; the sweep and the runs, a line each; the boundary conditions as mathematics; *Run study*. The view *Case*, a table of each value the models and the study set, with who sets it; *Show the whole case* adds each default | WB-46; REV-261; decided by the plan |
| D4. Study setup's values | *Models*; *Outputs*, a table of toggles; *Continuation*; each model's exposed values and the study's own as one box of rows, the field's label first and the name beside it, each a field of its schema's kind; *More values*, a choice that adds such a field, a registered word a choice | WB-35, WB-76, WB-77; REV-262; REV-275's point 1; decided by the plan |
| D5. The study as a graph | **The author's, asked.** How Study setup's view draws the models, the charge map, the solve and the outputs. Recommended: the workbench's own drawing, each box a button, with no new dependency | RE1; REV-261 |
| D6. A variable's unit | **The author's, asked.** How *New variable* takes its unit. Recommended: a unit box beside the value | REV-263's finding 11 |
| D7. Sweep | The form: *Combine rows as*; a row an axis, its values typed, its removal asked first; *Add axis*; *Run sweep*, held with its reason. The view *Points*, a table. The plan and its forecast are built once for the files as they stand and the study's ended runs, not at each move of the queue | WB-46; REV-261's guard; REV-263's finding 13; decided by the plan |
| D8. Runs | **The author's, asked.** Where the convergence, the rungs and the study's runs stand. Recommended: three areas, the plot with *Rungs* under it and *Runs* at its right. Under every option: one list holds each run once, waiting, running or recorded, its bias, current and conductance each in a column with its prefix; a row picked shows its convergence; a running run's plot follows each Newton step | WB-45; REV-275's point 5 |
| D9. A run's queue line, its result | A run's line in the queue opens Runs on that run. *Result*, live link 4, waits for the tree of results: the line keeps its result's folder | WB-45, WB-61; WP8.12; decided by the plan |
| D10. *New study* | The frame's: a + at the head of *Studies* in the tree, and a command, open the frame's dialog, its labels beside its boxes; *Create study* is held until a name is typed | WB-46; REV-261; decided by the plan |
| D11. Another item opened | A served write's answer may name a `tool` beside `select`: the host shows that tool's suite and selects its row. Overview's models and the graph's boxes use it. *Charge map* asks first where the continuum model is built over another molecular model than the study's | FR-33; WB-32; decided by the plan |
| D12. The review items' other points | The convergence plot's ticks step by 1, 2 or 5 times a power of ten, its decades evenly; *Stop exposing* asks first in every suite; a value with no range says *no limit set*; four glossary terms. REV-263's finding 12 stands as built, 14 lapses with today's Meso pane, 15 is one call over the near atoms. The true minus is WP8.16's | REV-261, REV-263, REV-275; decided by the plan |
| D13. Verification, the fixture, the digest | VER-108, new, on the state `solved`. `study.states.json` holds a running run, the log filtered by it and *More values*' solver, each in the dark theme too. The digest's *before* is today's Study | Criteria 3, 4, 8; RUL-P8.3-5; REV-275's point 6; decided by the plan |
| D14. Lanes | Judged once the items are drafted | RUL-p722-1 |

Fourteen rows: the suite holds four tools, six views, the frame's dialog and three review items.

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

- `Project.studies.set_variable(name, variable, value=, expression=, unit="dimensionless")`; `set_variable` of the
  pane passes no unit. `io/variables.py:_check_unit` refuses a unit the units library does not know; a variable at
  a field is refused where its dimension differs, and converted where it matches: an ångström at a nanometre's field
  holds (`tests/tier1/test_study.py`).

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

### Open questions

Three, asked before the plan is written: D5, the study as a graph; D6, a variable's unit; D8, where a run's
convergence, its rungs and the study's runs stand.
