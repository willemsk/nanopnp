# WP8.20 — The frame tightened and made robust

**Status: planned, not started.** Drafted and grounded at `bb6a2f2`, then finished on the author's three answers,
on 13 December 2026 by Opus 5.5 at `xhigh` effort, the author's choice (Fable's quota spent).
Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md), [WP8.04](wp8.04-the-frame.md),
[WP8.10](wp8.10-study-and-the-runs.md) and [the design document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.20 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The workbench gives its views the room. The suite bar becomes a slim column of icons that carries
the project tree's counts when you fold the tree; the properties pane folds too, and Focus mode (Ctrl+Shift+F) hides
the tree, the properties and the bottom panel at once. At 1280 pixels wide the views get at least 760 pixels, not
676. Each tool's main button and its checks' result stay in view at the foot of its settings. Between
768 and 960 pixels the tree and settings slide over the views. The tree makes new continuum and physics models and
clones, renames and deletes any model; a model in use is never deleted, and a deletion always asks first. A
number may be typed as 1e-6 or as 100 mM. Behind the screen, a lost connection is said and recovered,
each project keeps its own queue, and the bottom panel gains progress bars, Retry and a searchable log.

**Cost.** About three carried sessions, 18 to 28 agent hours, and about six times you act: the three questions,
this plan's merge, the digest's cards and the package's merge.

**What could go wrong.** The package is large and may take a fourth session. A change of the frame can break a
screen that earlier steps measured, so every screen's accessibility marks are measured again. A change in how the
page and the server talk could leave a form showing old values; the tests count the reads.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; your three answers are built as ruled.

## Execution brief

**Scope.** The entry's Wireframe A, the frame's faults and its robustness: ledger lines 2-1 to 2-3, 2-5, 2-6, 2-8,
2-9, 3-1 to 3-7, 3-9 to 3-17, 3-19, 3-21 to 3-27, 4.3-7 and 4.1-10's footer; REV-8.07-2 and REV-8.10-2. **Depends
on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt; FR-31, FR-34, FR-35; QR-13, QR-16;
WB-13, WB-18, WB-22, WB-23, WB-31, WB-65, WB-68, WB-73, WB-103, WB-104; RUL-P8.2-9, RUL-P8.4-4 to RUL-P8.4-6,
RUL-P8.4-11, RUL-P8.4-12, RUL-P8.4-15; criteria 4 and 15; the marks K1 to K4 and K11. **Amended with the plan:**
ADR-004's *Plugins*; WB-103; WB-110, new; VER-102 (q), (r); VER-110, new, and Appendix A; REV-240's and
REV-242's placings; the record
`specification/history/wp8.20-the-frame-tightened-and-made-robust.md` (RUL-8.20-1 to RUL-8.20-3).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Wireframe A | A 52 px suite bar of icons, each named with its chord; folded, the models tree's count and state on four suites' icons, no strip. The properties pane folds (`app:toggle-properties`, Ctrl+Alt+B); *Focus* (`app:focus`, Ctrl+Shift+F) folds both panes and the bottom panel, and restores them. Panes drawn narrower so the views keep 420 px; defaults 188 and 230 px. `frame.css`'s sizes on the tokens, no lint warning | WB-22, WB-103; ruled by the author (RUL-P8.4-4, RUL-P8.4-6) |
| D2. The pane's head and footer | One head, the kind's icon and `item › tool`. A footer, the tool section's last child, stuck to the pane's foot, holds the form's first `primary` action and the verdict | WB-103; decided by the plan |
| D3. The verdict | A note a suite marks `verdict` (Mesh's `gate`, a build's `refusal`, Outline's `verdict` and `measure`) moves into the footer, passed in the tone `ok`, two lines shown, the rest under *Details*; else the row's state | Ruled by the author (RUL-8.20-3) |
| D4. A narrow window | From 768 to 960 px a button at the suite bar's head opens the tree and the properties in a React Aria `Modal`; below 768 px WB-73's stack | Ruled by the author (RUL-P8.4-5) |
| D5. The frame's faults | `Command.hidden` keeps three internal commands out of the palette; its areas by a table; its list scrolls; settings found by keywords. A tab's label drops its item's name while the views name one item. §3.3's eight faults | RUL-P8.4-12; decided by the plan |
| D6. A number typed | Sent as typed; the library reads a number with an optional unit in the field's unit, an empty box as null | RUL-P8.4-12; QR-13; decided by the plan |
| D7. Models in the tree | A + on *Continuum models* and *Physics models*; *Clone*, *Rename*, *Delete* in a model's menu, each over the library. A rename follows each name; a deletion is refused while one names the model, else always asked. Both refused while its build waits or runs | Ruled by the author (RUL-8.20-1, RUL-8.20-2) |
| D8. The dock | `workspace:close-view` (Ctrl+Alt+W), `workspace:next-group` (Ctrl+Alt+G), a tab bar's menu (split right or down, maximise, close others). The pressed tab's repair by `super`'s accessors and its own flag: no patch, nothing upstream | RUL-P8.2-9, RUL-P8.4-12; decided by the plan |
| D9. The stream lost | A notice until it reopens; then each topic read again | Decided by the plan |
| D10. One read | Store reads kept by generation; a write's answer names its topics, and a form is read again after its write only where none is the tool's; the tree's states one read a suite; problems and changes worked out once a change | Decided by the plan |
| D11. The queue | One lock over the queue, `BuiltModel.poll` and `refusals`; a queue per project, each ticked, *Solves at once* over all; the panel the open project's | REV-8.07-2; decided by the plan |
| D12. The bottom panel | A run's bar counts rungs, a build's is indeterminate, no time; each running job listed; *Clear finished* hides ended entries from the panel; *Cancel all*; *Retry* queues the work again from the files as they stand; the log virtualised, searched, copied | WB-23; decided by the plan |
| D13. Verification | VER-102 (q), (r); VER-110, new; criterion 15 by a width measure; K1 to K4 and K11 on every states file; the digest | Criteria 4, 15; decided by the plan |
| D14. Lanes | Serial | 1,320 minutes against 1,005 with lanes of items 5 to 7 and 9 to 11: under a quarter saved; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `bb6a2f2`.

**D1.**
- `web/src/frame/frame.css` `.np-Frame`: `grid-template-columns: 76px var(--np-rail) 4px var(--np-properties) 4px
  minmax(0, 1fr)`, with three variants for the folds; `App.tsx` sets `--np-rail` to 44 px while folded and renders
  `Rail.tsx:FoldedRail`, a strip of the four item kinds' icons and counts. The change: a 52 px first track, a folded
  rail of 0 px with no `FoldedRail`, a properties track of 0 px while folded, and the three tracks hidden in focus.
- `ActivityBar.tsx:ActivityBar` draws `commands.ts:SUITES` as labelled buttons under *Build* and *Use* heads. The
  icons stay `icons.tsx:Icon`; each suite's chord is `chordOf("app:suite-<id>")`; the marks read
  `store.get().project.items` through `commands.ts:SUITE_KINDS` (Meso and Analysis none), as `FoldedRail` does now.
- `store.ts:FRAME_DEFAULTS` is 240, 280 and 280 px; `io/project.py:FrameSizes` defaults the same, `extra` forbidden.
  The change: 188 and 230, and `properties_folded: bool = False` and `focus: bool = False` in both; a project's saved
  sizes stand until *Reset the layout*. `PaneHead.tsx:LIMITS` keeps 160 to 480 and 200 to 560.
- The page clamps nothing today: `App.tsx` writes the store's sizes straight to the grid. The change clamps the
  drawn widths in `App.tsx` from `window.innerWidth` so 52 + rail + properties + 8 + 420 fits, the stored values kept.
- `uv run just web` prints nine `lint/style/noDescendingSpecificity` warnings, at `frame.css` 1951 to 2099; the grid,
  the suite bar's 76 px and the fixed heights at 51, 84, 153, 210, 284, 343, 510, 623 and 844 (the audit's lines).

**D2, D3.**
- `Properties.tsx:Properties` stacks three heads: `PaneHead` ("Properties", an `h2`), `.np-ItemHead` (icon and
  name) and each `Tools` section's `h3.np-ToolHead`. `focusKept` reads `.np-Tool .np-ToolHead`, which the one head
  keeps as its target.
- A `primary` action is drawn by `Form.tsx`'s section actions; five exist (`suites/continuum.py`, `molecular.py`,
  `meso.py`, `study.py` twice). The footer takes the first `primary` action of the shown form.
- The checks' notes: `suites/continuum.py`'s `id="gate"` ("Quality gate passed") and `id="refusal"`,
  `suites/molecular.py`'s `blocked`, `id="refusal"`, and `suites/meso.py`'s `id="verdict"` ("Stage 4's checks
  passed") and `id="measure"`, the passed ones in tone `info` today; `forms.py:FormNote.tone` and
  `workbench-api.d.ts`'s `Note["tone"]` hold `info`, `warning` and `error`; `FormNote.tsx:TONES` draws them.
- At the finish: `tests/tier1/test_gui_frame.py`'s VER-102 (l) finds the `primary` action inside the served tool's
  section (`SERVED`), which a footer inside that section keeps.
- A row's state is `forms.py:ToolState`, read by `Rail.tsx:useToolStates` from each tool's `served.states`.

**D4.** `frame.css`'s `@media (width < 960px)` stacks seven areas. React Aria Components 1.23.0 exports `Modal`,
`ModalOverlay` and `Dialog`, which hold and return focus; the drawer renders `Rail` and `Properties` with `head`
as they take it now.

**D5.**
- `Palette.tsx:areaOf` puts every unmatched `app:` id under *Help*, `app:new-study` and `app:changed-only`
  among them; `workbench-api.d.ts:Command` has no field that hides one.
- `gui/web/settings.py:Setting.keywords` exists; `workbench/frame.py:SettingView` and `store.ts:SettingView` omit it.
- Five plugins append the model to a tab's title: `web/plugins/{continuum,meso,molecular,physics,study}/index.ts`
  build `subject.title` as `` `${title}, ${model}` ``; `workspace.ts:ViewWidget` sets `title.label` and `caption`
  from `kind.title(context)`. At the finish: `workspace.ts:viewId` keys a view by its whole subject, title included,
  as saved workspaces and the suites' test helpers (`tests/tier1/gui_physics.py:view_id` and its kin) do, so the
  titles stay and `workspace.ts` drops a label's trailing `, <the subject item's name>`, the caption keeping it.
- §3.3's faults, each holding: `Form.tsx:Control` drops an empty number (`NaN`); `TextControl.done` commits on Enter
  and again on blur, as `given` is unchanged until the read; the field's `Label` has no `htmlFor`;
  `ChangedOnly.tsx:changedFields` keeps fields alone and `Properties.tsx:hasFields` counts fields alone;
  `Dialogs.tsx:Ask` is no form; actions show no pending state; `main.tsx` runs `applySettings` on every store change;
  `TitleBar.tsx` subscribes to neither `commands.onChange` nor `workspace.onLayout`; `Settings.tsx` writes a setting's
  scope from its source, with no toggle.

**D6.**
- `Form.tsx:Control` draws React Aria's `NumberField`, which refuses `e` as typed and takes no unit.
- Every served model value passes `suites/served.py:typed`, which refuses a non-number; `served.Exposing.write`
  refuses a range end that is not a number; Study's `suites/study.py:_typed` reads a string as YAML
  (`gui/web/study.py:parsed`, `1e-3` a number, no unit); `frame.py:FrameSide.setting` hands the value to the
  setting's pydantic `validate`.
- `io/variables.py:field_unit(path)` gives a path's unit text from its suffix; `io/expressions.py:registry()` is
  pint with exact fractions, `quantity(number, unit)` its constructor. The change: one library function beside
  `field_unit` reads `"1e-6"`, `"100 mM"` or `""` for a case path, and `typed`, `_typed` and the range ends call it
  for a string; a setting's number takes a plain number alone.

**D7.**
- `api/project/models.py:Models` has `new`, `derive` and `save_variant`, and no rename or deletion; `folder.py`
  holds the index. Measured on a fresh project: `new` gives each kind a model with no problem; a new molecular
  model refuses `structure.source.path` alone ("structure.symmetry: Field required", REV-242's first point); a new
  continuum model takes a value.
- A model is named by a study's `models.<kind>` (a file, `frame.py:_named_model`), a linked variant's
  `variant_of.model`, the project file's `built_with` and `window.current`. In memory, by name:
  `gui/web/builds.py:_MODELS`, `molecular.py:_DRAFTS` and `_STAGED`, `continuum.py:_EDITS`.
- The tree's + for *Studies* is `Rail.tsx`'s `np-HeadAdd`, running `app:new-study`.

**D8.**
- `web/src/platform/dock.ts:PressedTabBar` reads `TabBar.prototype`'s `currentIndex` descriptor and the private
  `_dragData`; `Dock.followOrder` captures Tab on the document. Lumino 2.11.0's `TabBar.IOptions` and
  `DockPanel.IOptions` offer no press-up selection and no tab order; `DockPanel.IRenderer.createTabBar` is its hook.
  `tsc` accepts `super.currentIndex` in a `TabBar` subclass. Lumino marks a drag with the class `lm-mod-dragging`.
- `commands.ts:WORKSPACE` holds split, move, grow, shrink and reset; no close, next-group or tab-bar action.

**D9.** `platform/server.ts:listen` opens one `EventSource` and handles only `changed`; `server.on` keeps every
topic's listeners in `topics`, which a reopening can run once each.

**D10.**
- `store.ts`'s reads set what any answer brings, the late one last. `served.ts:servedForm`'s `write` calls
  `written()` and the tool's topic calls `again`: two reads a write.
- `workbench/app.py`'s write publishes `context.topics` and answers `{"value": …}` alone.
- `Rail.tsx:useToolStates` reads `served.states` once per item and plugin at each topic; each suite's `states(context,
  item)` returns one item's.
- `workbench/frame.py:FrameSide.project` calls `_refused` (so `_problems`) and `listed_changes`, `problems` calls
  `_problems`, `changes` both: three walks and two listings for `served.FILE_TOPICS`.

**D11.**
- `opened.py:Opened.switch` builds a `Workbench` over the same queue, unlocked; `pump` calls `queue.tick()` on the
  loop while writes call `Queue.add` and `BuiltModel.build` (`queue.pump()`) in the thread pool, and `builds.refusals`
  iterates `_MODELS` in reads.
- `gui/web/queue.py:Entry.number` is `len(entries) + 1`; `study.py:listed_runs` and `QueuePlaces` read ended entries,
  so an entry removed would drop a failed run's row from *Runs*.

**D12.**
- `run_model.py:RunModel.progress_line` holds the stage and the rung, each of its total; a build's entry has none.
- `Queue.stop` drops every entry; `Entry.start` is cleared on starting, so a retry needs a call kept by the entry's
  maker: `builds.py:BuiltModel.build` and `runs.py:_queued`.
- `BottomPanel.tsx:Log` draws every line; React Aria 1.23.0 exports `Virtualizer`, `ListLayout` and `ProgressBar`.

**D13.**
- `.claude/scripts/gui/frame.states.json` holds 26 states; a state may name its `viewport`, which `kit.cjs`'s
  `frameLooks` honours. `kit.cjs --phase frame` records its marks and no width of the view area.
- `tests/tier1/test_gui_frame.py` serves its fixture plugin through `site` and `charged`, with `_ready`, `_state` and
  `_execute`; VER-102 runs to (p).

### Implementation details

**Item 1.** `Models.rename(kind, old, new)`: `free_name(kind, new)`; every changed body checked before any write;
the model's file written under the new name (its `name` too) and the old removed; the index's entry renamed in
place; each study whose `models.<kind>` resolves to the old file, each linked variant's `variant_of.model`,
`built_with`'s key or value, and `window.current` rewritten; one `folder.write()`. `Models.delete(kind, name)`
gathers the same names and refuses with a `ProjectError` naming each in words ("charged-tube is used by the study iv.
Choose another model there first."); else removes the file, its index entry and a `built_with` key. In
`io/variables.py`, `typed_number(path, text) -> float | int | None`: `""` is None; a number by
`^([+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?)\s*(.*)$` read by `Fraction`; a unit converted by
`expressions.quantity(...).to(field_unit(path))`; an `int` field stays `int`; a unit of another dimension raises
`InvalidValueError` with `case_paths=(path,)`, saying "3 V is not in nm.", the field's unit.

**Item 2.** `gui/web/queue.py`: `LOCK = threading.RLock()`, taken by `Queue`'s `add`, `set`, `say`, `pump`, `tick`,
`drop` and `stop`, by `builds.refusals`, which iterates a copy, and by `BuiltModel.poll`. `Entry.again: Callable[[],
None] | None` and `Entry.cleared: bool`; `BuiltModel.build` and `runs._queued`'s callers set `again` to queue the
same build or run again. `Opened` keeps `queues: dict[Path, Queue]`, `switch` taking `_lock`; `pump` ticks each,
each queue's `limit` the setting less the others' running, and names `QUEUE_TOPICS` for the open project's moves.
`Events.published` counts `publish`; `frame.register` takes `events`; `FrameSide` keeps `_problems` and
`listed_changes` keyed by `(events.published, (name, st_mtime_ns, st_size) of the project file and its item
files)`. `FrameSide` writes, each with `root`: `new-model {kind, name}` (`continuum` or `physics`), `clone-model
{item, name}`, `rename-model {item, name}` and `delete-model {item}`, the first three answering `{select}`; each
refused while an entry of the item has not ended; a rename moves, and a deletion drops, the item's keys in
`builds._MODELS`, `molecular._DRAFTS`, `_STAGED` and `continuum._EDITS`; each names `served.FILE_TOPICS`.
`clear-finished`, `cancel-all` (`Queue.stop`) and `retry {entry}`; `queue` omits `cleared` entries; `EntryView.steps
{done, of} | None` from a run's rung. `SettingView.keywords`. `app.py`'s write answers `{"value", "topics"}`.

**Item 3.** `FormNote.tone` gains `"ok"`, `FormNote.verdict: bool = False`; the notes of D3 marked, a passed gate,
`verdict` and `measure` in `ok`. Each suite's `states(context, item="")`: no item gives `{item: {tool: state}}` for
every item of its kind. `served.typed`, `study._typed` on `numeric_paths()` and `Exposing.write`'s ends call
`typed_number` for a string. The page: `workbench-api.d.ts` and `examples/plugin/src/workbench-api.d.ts` (tone
`ok`, `verdict`, `Command.hidden`, the states' shape); `FormNote.tsx`'s `ok` (✓, *Passed*, `--ok`);
`Rail.tsx:useToolStates` one read a plugin.

**Item 5.** `ActivityBar`: a vertical `Toolbar`, a `Separator` between the groups; each `Button`'s name
"<Suite>, <n> models[, changed | , blocked]" with `aria-keyshortcuts`, its tooltip the title and chord. `App.tsx`:
no `FoldedRail`; tracks `52px <rail> 4px <properties> 4px minmax(0, 1fr)`, a folded pane 0 and its separator gone,
*Focus* hiding both panes and the bottom panel; drawn widths cut, properties to 200 then the tree to 160, until
the views keep 420 px. `FrameSizes` in `store.ts` and `io/project.py`: defaults 188 and 230, `properties_folded`
and `focus` false. `Properties.tsx`: `PaneHead`'s title the icon and `item › tool`; `.np-ItemHead` and
`h3.np-ToolHead` gone, `focusKept` reading the head; the footer `.np-Footer`, `position: sticky; bottom: 0`.

**Item 6.** `matchMedia("(768px <= width < 960px)")` in `App.tsx`; there the grid is `52px minmax(0, 1fr)`, and
`button[data-drawer]` at the suite bar's head opens `ModalOverlay isDismissable` › `Modal` › `Dialog` (named
"Project and properties") holding `Rail` and `Properties`. `frame.css`: the audit's fixed sizes on the tokens, the
nine warnings' selectors reordered.

**Item 7.** `PressedTabBar`: `currentIndex` through `super`, a `pressed` flag set on `pointerdown` and cleared on
`pointerup` or Escape. `workspace.ts`: `closeActive()`, `nextGroup()` in `Dock.focusOrder`'s order, `maximise()`
(the tree kept and the saves held until restored), `closeOthers()`; the renderer adds `button.np-TabMenu` to each
bar, which opens one `Menu` in `ViewArea.tsx`, anchored by `triggerRef`. Labels set on each layout change.

**Item 9.** `server.ts`: on `error` a listener set says the loss; on `open` after one, each topic's listeners run
once; the frame's notice stays until then. `store.ts`: a generation per read name, a stale answer dropped.
`server.write` keeps the answer's `topics`, which `servedForm`'s `written()` checks. `Rail.tsx`: `FoldedRail` gone;
a `MenuTrigger` (…) per model row; the + on two heads. `Dialogs.tsx`: `new-model` and `rename-model`, a name box
each; *Delete* sets `dialog: "confirm"` itself, past `askFirst`'s setting.

**Item 10.** `Form.tsx`: the number a `TextField` (`inputMode="decimal"`) committing text, `""` as null, the last
text committed kept so leaving after Enter writes nothing, Escape restoring the value; `Label` `htmlFor` the input's
`useId`; an action disabled while its write runs; an upload's `ProgressBar` from `FileReader`'s progress.
`ChangedOnly` keeps a table's changed rows; `hasFields` counts tables, notes and actions; `Ask` a `<form
onSubmit>`; `Palette` drops `hidden`, `areaOf` a table; `TitleBar` follows `commands.onChange` and
`workspace.onLayout`; `Settings` a User or Project toggle on a project's setting and search by keywords; `main.tsx`
applies the settings when they change; the split commands' `enabled`; `[data-motion="reduce"]` in CSS.

**Item 11.** A queue row's `ProgressBar` `value` and `maxValue` from `steps`, its label "rung 7 of 20",
indeterminate while running with none; `QueueSummary` one line a running entry; *Clear finished*, *Cancel all*
(asked first) and a failed row's *Retry*. The log: `Virtualizer` with `ListLayout` (`rowSize` the row's px) over a
`ListBox`; a `SearchField` keeps lines holding its words; *Copy* writes the shown lines; new lines scroll it only
where it stood at its end.

**Item 13.** `frame.states.json`: `frame-1280` (`viewport` [1280, 800], `@reset`), `focus-1280` (then `app:focus`),
`drawer-900` ([900, 800], `[data-drawer]` pressed) and `stack-700`. `kit.cjs`'s `frameLooks` records
`[data-region="views"]`'s width in each state. `render_workbench.py --kit <out>` over `frame.states.json`, and with
`--states` over `gallery/views.states.json` and the five suites' files, is handed back as `RUN`.

### Work items

- [ ] 1. `api/project/models.py` `Models.rename`, `Models.delete`; `io/variables.py` `typed_number` (D6, D7);
  done when `tests/tier1/test_models.py` and `tests/tier1/test_variables.py` pass. **Executor:** main
- [ ] 2. `gui/web/queue.py`, `builds.py`, `runs.py`; `gui/workbench/opened.py`, `events.py`, `frame.py`, `app.py`
  (D7, D10 to D12); done when `tests/tier1/test_gui_frame_side.py`, new, and the land's push gate pass.
  **Executor:** main
- [ ] 3. `forms.py`, the five `suites/*.py`, `served.py`; `workbench-api.d.ts` and its example's copy,
  `FormNote.tsx`, `Rail.tsx` (D3, D6, D10); done when `test_gui_frame_side.py`, `test_gui_continuum_side.py`,
  `test_gui_physics_side.py`, `test_gui_frame.py` and the land's push gate pass. **Executor:** main
- [ ] 4. Compaction checkpoint. **Executor:** main
- [ ] 5. `ActivityBar.tsx`, `App.tsx`, `PaneHead.tsx`, `Properties.tsx`, `store.ts`, `commands.ts`, `frame.css`,
  `io/project.py` (D1 to D3); done when `test_gui_frame.py`'s (q) and the suites' browser tests,
  `test_gui_{physics,continuum,molecular,meso,study}.py`, pass. **Executor:** main
- [ ] 6. The drawer and the tokens in `App.tsx`, `ActivityBar.tsx` and `frame.css` (D1, D4); done when
  `test_gui_frame.py`'s (q) passes and `uv run just web` lints with no warning. **Executor:** main
- [ ] 7. `dock.ts`, `workspace.ts`, `ViewArea.tsx`, `commands.ts` (D5's labels, D8); done when `test_gui_frame.py`'s
  (c) and (q) pass. **Executor:** main
- [ ] 8. Compaction checkpoint. **Executor:** main
- [ ] 9. `server.ts`, `store.ts`, `served.ts`, `Rail.tsx`, `Dialogs.tsx`, `notices.ts` (D7, D9, D10); done when
  `test_gui_frame.py`'s (r) passes. **Executor:** main
- [ ] 10. `Form.tsx`, `ChangedOnly.tsx`, `Properties.tsx`, `Dialogs.tsx`, `Palette.tsx`, `TitleBar.tsx`,
  `Settings.tsx`, `main.tsx`, `frame.css` (D5, D6); done when `test_gui_frame.py`'s (j) and (r) pass.
  **Executor:** main
- [ ] 11. `BottomPanel.tsx`, `frame.css` (D12); done when `test_gui_frame.py`'s (r) passes. **Executor:** main
- [ ] 12. Compaction checkpoint. **Executor:** main
- [ ] 13. The measures (D13): `frame.states.json`, `kit.cjs`, a `RUN`, K4's walk, a miss fixed or put to the
  author (RUL-P7.1-8); done when `docs/design/audit/wp8.20.json` holds them and the land's push gate passes.
  **Executor:** main
- [ ] 14. Records: the ledger, REV-8.07-2, REV-8.10-2, `changelog.d/` (the interface's breaks),
  `docs/guide/plugins.md`, a knowledge note, `current.md`; done when the code and review say so.
  **Executor:** main
- [ ] 15. The digest at 700, 900, 1280, 1440 and 2560 px (`/np-gui publish`); done when its marks are collected.
  **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_models.py` | 1 | VER-110 (a), (b) | The file's imported case and a variant by `save_variant`; names read back from the files | Exact |
| `tests/tier1/test_variables.py` | 1 | VER-110 (c) | `typed_number` on `geometry.membrane.thickness_nm` and `electrolyte.concentration_M` | Exact |
| `tests/tier1/test_gui_frame_side.py`, new | 1 | VER-110 (d) to (f) | `gui/web/states.py:boot("charged-tube")` and a second `Project.create`; `Opened`, `FrameSide`, `pump` run three ticks under `asyncio.run`; walks counted by wrappers; a failed entry by `Queue.set` | Exact |
| `tests/tier1/test_gui_frame.py` | 1, `ci` | VER-102 (q), (r) | The file's `charged` server and its fixture plugin, serving a `verdict` note; `page.route` aborting `api/events`; reads counted by `page.on("request")` | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; criterion 15 and the marks are
the kept scripts'.

### Out of scope

- A new molecular model, and a study's and the store's safeguards: WP8.17 (REV-240, REV-242).
- Undo of an edit, a rename or a deletion: WP8.22 (WB-107). The shared views' second pass: WP8.21.
- A hidden suite's graphics contexts released (ledger 3-8): WP8.15.

### Open questions

None: D3 and D7 are ruled (RUL-8.20-1 to RUL-8.20-3).
