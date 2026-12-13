# WP8.20 — The frame tightened and made robust

**Status: drafted, not started; three decisions with the author.** Drafted and grounded on 13 December 2026 by Opus 5.5
at `xhigh` effort, the author's choice (Fable's quota spent). Inherits the Phase 8 plan's entry,
[the audit's ledger](audit-ledger.md), [WP8.04](wp8.04-the-frame.md), [WP8.10](wp8.10-study-and-the-runs.md) and
[the design document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.20 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

*Drafted; the completion helper writes it from the rulings.*

## Execution brief

**Scope.** The entry's Wireframe A, the frame's faults and its robustness: ledger lines 2-1 to 2-3, 2-5, 2-6, 2-8,
2-9, 3-1 to 3-7, 3-9 to 3-17, 3-19, 3-21 to 3-27, 4.3-7 and 4.1-10's footer; REV-8.07-2 and REV-8.10-2. **Depends
on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt; FR-31, FR-34, FR-35; QR-13, QR-16;
WB-13, WB-18, WB-22, WB-23, WB-31, WB-65, WB-68, WB-73, WB-103, WB-104; RUL-P8.2-9, RUL-P8.4-4 to RUL-P8.4-6,
RUL-P8.4-11, RUL-P8.4-12, RUL-P8.4-15; criteria 4 and 15; the marks K1 to K4 and K11.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Wireframe A | A suite bar of 52 px icons, each named in a tooltip and to a reader with its chord, Build and Use parted by a rule; folded, the models tree's count and state on Molecular's, Continuum's, Physics' and Study's icons, and no strip. The properties pane folds from its head's menu and `app:toggle-properties`; *Focus* (Ctrl+Shift+F) folds the tree, the properties and the bottom panel, and again restores them. Panes are drawn narrower so the view area keeps 420 px; the defaults are 188 and 230 px. Every size in `frame.css` stands on `--row`, `--pad` and `--gap`, its nine lint warnings gone | WB-22, WB-103; RUL-P8.4-4, RUL-P8.4-6; settled |
| D2. The pane's head and footer | One head, the item's kind icon, `item › tool`, and the pane's menu. A footer stuck to the pane's foot holds the form's `primary` action, moved out of its section, beside the verdict (D3) | WB-103; decided by the plan |
| D3. The footer's verdict | **The author's** (question 3). Drafted: each tool's checks' note moves into the footer; a tool with none shows its row's state | WB-103 leaves the verdict undefined |
| D4. A narrow window | From 768 to 960 px a button at the suite bar's head opens the tree and the properties in a React Aria `Modal` over the views, focus held and given back, Escape closing; below 768 px WB-73's stack stands | WB-104; RUL-P8.4-5; settled |
| D5. The frame's faults | The palette: a command's new `hidden` keeps `app:show-field`, `app:show-tool` and `app:ask` out; areas by a table of ids; the list scrolls inside the dialog; a setting found by its keywords. A tab names its item only while views of two items are open. A note of a check passed takes the tone `ok`. The audit's eight form and chrome faults (§3.3) | RUL-P8.4-12; decided by the plan |
| D6. A number typed | The box keeps the text typed and sends it; the server reads a decimal or scientific number with an optional unit, converted to the field's unit by the library, and an empty box as null, which removes the value | RUL-P8.4-12; QR-13; decided by the plan |
| D7. Models in the tree | *New model*: **the author's** (question 2). *Clone*, *Rename* and *Delete* in each model row's menu, each a frame write over the library: a clone is `derive` with no values; a rename rewrites every study, linked variant and pairing that names the model; *Delete*: **the author's** (question 1). Both refused while a build of the model waits or runs | FR-31; BC11; REV-240, REV-242 |
| D8. The dock | `workspace:close-view` (Ctrl+Alt+W), `workspace:next-group` (Ctrl+Alt+G), and a tab bar's menu: *Split right*, *Split down*, *Maximise*, *Close others*. The pressed tab's repair through `super`'s accessors and a press flag of its own: Lumino's renderer and public members alone, so no patch is kept and nothing goes upstream | RUL-P8.2-9, RUL-P8.4-12; decided by the plan |
| D9. The stream lost | A notice of the frame's says the loss and stays until the stream reopens; then every topic is read again and the notice says so | decided by the plan |
| D10. One read | Each store read kept by its generation; a write's answer names its topics, and the host reads a form again after its write only where none is the tool's; the tree's states one read a suite, every item's; the frame's problems and changes worked out once a change | decided by the plan |
| D11. The queue | One lock over the queue, `BuiltModel.poll` and `refusals`. A queue per project for the server's life, each ticked, *Solves at once* counting them all; the bottom panel shows the open project's | REV-8.07-2; decided by the plan |
| D12. The bottom panel | A run's bar counts its rungs, a build's is indeterminate, no time shown; each running job listed when several run; *Clear finished* hides ended entries from the panel alone; *Cancel all*; *Retry* queues a failed entry's work again from the files as they stand; the log virtualised, searched and copied, kept at its tail while read there | WB-23; decided by the plan |
| D13. Verification and the measures | VER-102 (q), new; the library's rename, deletion and typed numbers, and the queue's lock and projects, Tier 1. Criterion 15 by a 1280 × 800 state and a measure of the view area's width; K1 to K4 and K11 over every states file; the digest | Criteria 4 and 15; decided by the plan |
| D14. Lanes | Written with the work items | RUL-p722-1 |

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
- The checks' notes: `suites/continuum.py` `id="gate"` ("Quality gate passed"), `suites/meso.py`'s "Stage 4's
  checks passed" and `id="measure"`, each in tone `info` today; `forms.py:FormNote.tone` and
  `workbench-api.d.ts`'s `Note["tone"]` hold `info`, `warning` and `error`; `FormNote.tsx:TONES` draws them.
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
  from `kind.title(context)`. The change: plugins pass the title alone, and `workspace.ts` labels a tab with
  `, <name>` while open views name two or more items, the caption always naming it.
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
  `frameLooks` honours. `kit.cjs --phase frame` records K1, K2, K3 and K11 and no width.
- `tests/tier1/test_gui_frame.py` serves its fixture plugin through `site` and `charged`, with `_ready`, `_state` and
  `_execute`; VER-102 runs to (p).
