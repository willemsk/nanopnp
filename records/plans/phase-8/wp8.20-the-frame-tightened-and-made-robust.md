# WP8.20 — The frame tightened and made robust

**Status: delivered, 14 December 2026.** Drafted at `bb6a2f2` and finished on 13 December 2026 by Opus 5.5 at `xhigh`, the
author's choice (Fable's quota spent); review fixes at `434611f` by Opus 5.5 at high. Inherits the Phase 8 plan's
entry, [the audit's ledger](audit-ledger.md), [WP8.04](wp8.04-the-frame.md), [WP8.10](wp8.10-study-and-the-runs.md)
and [the design document](../../../docs/design/workbench.md).

**Delivered.** Wireframe A in the rebuilt workbench (WB-103, WB-104, WB-110; RUL-P8.4-4 to RUL-P8.4-6;
RUL-8.20-1 to RUL-8.20-3): a 52 px suite bar of icons carrying the folded tree's counts, both panes folding and
*Focus*, one pane head and a sticky footer with the tool's verdict and main action, the panes at 188 and 230 px,
narrower to keep the views 420 px and wider above 1440 px, and a drawer from 768 to 960 px. The tree makes, clones,
renames and deletes models (`ProjectModels.rename`, `delete`); a number is typed with its unit (`typed_number`); the
dock closes a view, moves between areas and has a tab bar's menu; the server keeps a queue per project (REV-8.07-2)
and reads once a write; a lost stream is said and recovered; the bottom panel has progress, *Retry* and a searched
log. VER-110 and VER-102 (q), (r) pass; criterion 15 measured 802 and 1,228 px; K1 to K3 and K11 met
([the audit](../../design/audit/wp8.20-criteria.md)); REV-8.10-2 fixed; the digest's marks in
[the review](../../design/reviews/2026-12-14-frame.md). Plugin interface still version 0, its breaks in the changelog.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.20 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The suite bar becomes a slim column of icons, showing the tree's counts while it is folded; the
properties pane folds too, and Focus mode (Ctrl+Shift+F) hides both and the bottom panel. At 1280 pixels the views get
at least 760 pixels, not 676. Each tool's main button and its checks' result stay in view below its settings. Between
768 and 960 pixels the tree and settings slide over the views. The tree makes new continuum and physics models and
clones, renames and deletes any model; a model in use is never deleted, and a deletion always asks first. A number may
be typed as 1e-6 or as 100 mM. A lost connection is said and recovered, each project keeps its own queue, and the
bottom panel gains progress bars, Retry and a searchable log.

**Cost.** About three carried sessions, 18 to 28 agent hours, and six touches: the three questions, this plan's
merge, the digest's cards and the package's merge.

**What could go wrong.** The package is large; it may take a fourth session. A frame change can break a screen
measured earlier, so every screen's accessibility marks are measured again. A change in how page and server talk could
leave a form showing old values; the tests count the reads.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge.

## Execution brief

**Scope.** The entry's Wireframe A, the frame's faults and its robustness: ledger lines 2-1 to 2-3, 2-5, 2-6, 2-8,
2-9, 3-1 to 3-7, 3-9 to 3-17, 3-19, 3-21 to 3-27, 4.3-7 and 4.1-10's footer; REV-8.07-2 and REV-8.10-2. **Depends
on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt; FR-31, FR-34, FR-35; QR-13, QR-16;
WB-13, WB-18, WB-22, WB-23, WB-31, WB-65, WB-68, WB-73, WB-103, WB-104; RUL-P8.2-9, RUL-P8.4-4 to RUL-P8.4-6,
RUL-P8.4-11, RUL-P8.4-12, RUL-P8.4-15; criteria 4 and 15; the marks K1 to K4 and K11. **Amended with the plan:**
ADR-004's *Plugins*; WB-103; WB-110, new; VER-102 (q), (r); VER-110, new, and Appendix A; REV-240's and
REV-242's placings; the ruling record (RUL-8.20-1 to RUL-8.20-3).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Wireframe A | A 52 px suite bar of icons named with their chords; folded, the models tree's count and state on Molecular's, Continuum's, Physics' and Study's, no strip. The properties pane folds (`app:toggle-properties`, Ctrl+Alt+B); *Focus* (`app:focus`, Ctrl+Shift+F) folds and restores both panes and the bottom panel. Panes drawn narrower to keep the views 420 px; defaults 188 and 230 px. `frame.css`'s sizes on the tokens, no lint warning | WB-22, WB-103; ruled by the author (RUL-P8.4-4, RUL-P8.4-6) |
| D2. The pane's head and footer | One head, the icon and `item › tool` (else the view's or suite's title). With an item, a sticky footer, the pane's last child, holds the form's first `primary` action and the verdict | WB-103; decided by the plan |
| D3. The verdict | A note a suite marks `verdict` moves into the footer with its actions and detail, passed in `ok`, two lines shown, the rest under *Details*; else the row's state | Ruled by the author (RUL-8.20-3) |
| D4. A narrow window | From 768 to 960 px a button at the suite bar's head opens the tree and the properties in a React Aria `Modal`; below 768 px WB-73's stack | Ruled by the author (RUL-P8.4-5) |
| D5. The frame's faults | `Command.hidden` keeps three internal commands out of the palette, whose areas come from a table, list scrolls and settings match keywords. A tab's label drops its item's name while the views name one item. §3.3's eight faults; a narrow pane's file buttons a line each; ids by `useId` | RUL-P8.4-12; decided by the plan |
| D6. A number typed | Sent as typed; the library reads a number and optional unit exactly in the field's unit, an empty box as null, a plugin's field a plain number; Study keeps other text an expression | RUL-P8.4-12; QR-13; decided by the plan |
| D7. Models in the tree | A + on *Continuum models* and *Physics models*; *Clone*, *Rename*, *Delete* in a model's menu, by the library. A rename follows each name; a deletion is refused while a study, a linked variant or a pairing over it names the model, else always asked. Either closes its views, and is refused while its build waits or runs | Ruled by the author (RUL-8.20-1, RUL-8.20-2) |
| D8. The dock | `workspace:close-view` (Ctrl+Alt+W), `workspace:next-group` (Ctrl+Alt+G), a tab bar's menu (split right or down, maximise, close others). The pressed tab repaired by a `TabBar` given through `DockPanel`'s `renderer` option, by `super` and a flag: no prototype or private member read | Ruled by the author (RUL-P8.4-12: Lumino's options, `renderer` one; RUL-P8.2-9) and decided by the plan |
| D9. The stream lost | A notice until it reopens, a closed source opened again; then each topic read | Decided by the plan |
| D10. One read | Store reads kept by generation; a write's answer names its topics, a form read again after it only where none is the tool's; the tree's states one read a suite; problems and changes worked out once a change | Decided by the plan |
| D11. The queue | One lock over the queue, `BuiltModel.poll` and `refusals`; a queue per project, each ticked, *Solves at once* over all; the panel the open project's | REV-8.07-2; decided by the plan |
| D12. The bottom panel | A run's bar counts rungs, a build's is indeterminate; each running job listed; *Clear finished* hides ended entries; *Cancel all*; *Retry* queues the work again from the files as they are; the log virtualised, searched, copied | WB-23; decided by the plan |
| D13. Verification | VER-102 (q), (r); VER-110, new; criterion 15 by a width measure; K1 to K4 and K11 on every states file; the digest | Criteria 4, 15; decided by the plan |
| D14. Lanes | Serial | 1,320 minutes serial, 1,005 in lanes (items 5 to 7, 9 to 11): under a quarter saved; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `bb6a2f2`.

**D1.**
- `web/src/frame/frame.css:.np-Frame`'s columns are `76px var(--np-rail) 4px var(--np-properties) 4px minmax(0,
  1fr)`, with three fold variants; folded, `App.tsx` sets `--np-rail` to 44 px and renders `Rail.tsx:FoldedRail`.
  The change: a 52 px track, folded panes 0 px, no `FoldedRail`, three tracks hidden in focus.
- `ActivityBar.tsx` draws `commands.ts:SUITES` as labelled buttons under *Build* and *Use*; icons `icons.tsx:Icon`,
  chords `chordOf("app:suite-<id>")`. `commands.ts:SUITE_KINDS` maps Meso to `continuum` too, so the marks take a
  fixed list of the four suites over `store.get().project.items`.
- `store.ts:FRAME_DEFAULTS` and `io/project.py:FrameSizes` (`extra` forbidden) default to 240, 280 and 280 px. The
  change: 188 and 230, `properties_folded` and `focus` false; saved sizes stand until *Reset the layout*;
  `PaneHead.tsx:LIMITS` keeps 160 to 480 and 200 to 560.
- `App.tsx` writes the stored sizes to the grid unclamped. The change clamps the drawn widths from
  `window.innerWidth` so 52 + rail + properties + 8 + 420 fits.
- React Aria 1.23.0's `Button` drops `aria-keyshortcuts` (`filterDOMProps` passes `aria-label` and kin alone), so
  `ActivityBar.tsx` writes it on the button in a layout effect.

> **Outcome — the new widths moved two Meso views (item 5).** At the views' new width VER-107 (e)'s probe label
> overran the map's frame, because `map/furniture.ts:wrapWithin` broke lines by an average letter's width; it now
> measures each line. VER-107 (m)'s 9 by 9 pick grid found no atom of the cut molecule in its 473 by 404 px area
> (2 of 81 before *Charge map* was chosen); `molecule/view.ts:FRONT_GRID` is 17. VER-107 (g) reads *Build* in the
> footer, amended in the specification, and (j) opens the verdict's *Details* before reading its lines.
- `uv run just web` warns nine times (`noDescendingSpecificity`) in `frame.css`: the `> .np-Input` rules under
  `.np-TablePart`, `.np-TableStack .np-TableCell` and `.np-TableCell`; `.np-TableCell .np-SelectButton`;
  `.np-TableLabel`; `.np-FieldHead .np-SelectButton`. The audit's fixed sizes: the 76 px track, `.np-TitleBar`,
  `.np-Suite`, `.np-PaneHead`, `.np-Button`, `.np-Input`, `.np-Field`, `.np-StatusLine`, `.np-ToolHead`.

**D2, D3.**
- `Properties.tsx:Properties` stacks `PaneHead` ("Properties", `h2`), `.np-ItemHead` and each tool's
  `h3.np-ToolHead`; `focusKept` reads `.np-Tool .np-ToolHead`. With no item it shows the active view's `ViewForm` or
  the suite's tool sections; with one, a `ViewForm` may follow the tool's section.
- `Form.tsx` draws a section's `primary` action; five exist (`suites/continuum.py`, `molecular.py`, `meso.py`,
  `study.py` twice).
- The checks' notes: `suites/continuum.py`'s `gate` ("Quality gate passed") and `refusal`, `molecular.py`'s `blocked`
  and `refusal`, `meso.py`'s `verdict` ("Stage 4's checks passed") and `measure`, passed ones in `info`. A refusal
  note holds actions (a field's link, *Dismiss*) and `detail`. `forms.py:FormNote.tone` and `workbench-api.d.ts`'s
  `Note["tone"]` hold `info`, `warning`, `error`, drawn by `FormNote.tsx:TONES` and worded by
  `Properties.tsx:TONE_WORDS`, a `Record<Note["tone"], string>`.
- At the finish: VER-102 (l) finds the `primary` action under `SERVED` (`[data-tool='panes:served']`), which the
  footer carries. A row's state is `forms.py:ToolState`, read by `Rail.tsx:useToolStates`.

**D4.** `frame.css`'s `@media (width < 960px)` stacks seven areas; it becomes `(width < 768px)`. React Aria Components
1.23.0 exports `Modal`, `ModalOverlay` and `Dialog`, which hold and return focus; the drawer renders `Rail` and
`Properties` with `head`.

> **Outcome — the drawer (item 6).** React Aria's `Tree` keeps Escape to clear its selection (`escapeKeyBehavior`'s
> default), so Escape from the tree's selected row left the drawer open; `Rail.tsx`'s tree sets it to `none`, as the
> frame's selection is never emptied there. The drawer's grid names the areas `rail` and `properties`, which the
> panes' own `grid-area`s take; unnamed, both panes fell into one implicit cell. The drawer draws the panes at
> `drawnWidths` of the window; closed, the frame still draws both hidden, so their reads go on. Moving the nine
> warnings' rules surfaced a tenth, `.np-TableCell`'s boxes' `min-width` after `.np-TableStack`'s widths, now before
> them; no two of the moved rules set one property on one element, so nothing drawn changes.

**D5.**
- `Palette.tsx:areaOf` puts every unmatched `app:` id, `app:new-study` and `app:changed-only` among them, under
  *Help*; `workbench-api.d.ts:Command` cannot hide one. `gui/web/settings.py:Setting.keywords` exists;
  `workbench/frame.py:SettingView` and `store.ts:SettingView` omit it.
- `web/plugins/{continuum,meso,molecular,physics,study}/index.ts` build `subject.title` as `` `${title}, ${model}` ``;
  `workspace.ts:ViewWidget` sets `title.label` and `caption` from it, and Lumino writes the caption to a tab's `title`.
  `workspace.ts:viewId` keys a view by its whole subject, as saved workspaces and the suites' test helpers
  (`tests/tier1/gui_physics.py:view_id` and kin) do, so titles stay and the label alone drops `, <item name>`.
  `workspace.activeTitle()` reads `title.label` for `ViewForm`'s "Active view"; `meso.states.json` and
  `molecular.states.json` select `.lm-TabBar-tab:has-text("Structure, pore")` and kin.
- `.np-File`'s buttons are `white-space: nowrap`; a held action's note's id is `` `${action.id}-held` ``, repeated
  where two forms show the action.
- §3.3's faults hold: `Form.tsx:Control` drops an empty number (`NaN`); `TextControl.done` commits on Enter and on
  blur, `given` unchanged until the read; `Label` has no `htmlFor`; `ChangedOnly.tsx:changedFields` and
  `Properties.tsx:hasFields` count fields alone; `Dialogs.tsx:Ask` is no form; actions show no pending state;
  `main.tsx` runs `applySettings` on every store change; `TitleBar.tsx` follows neither `commands.onChange` nor
  `workspace.onLayout`; `Settings.tsx` writes a setting's scope from its source, with no toggle.

**D6.**
- `Form.tsx:Control` draws React Aria's `NumberField`, which refuses `e` and takes no unit.
- `suites/served.py:typed` refuses a non-number, as `served.Exposing.write` a range end; `suites/study.py:_typed`
  reads a string by YAML (`gui/web/study.py:parsed`: `1e-3` a number, `v` a string, an expression);
  `frame.py:FrameSide.setting` hands a value to pydantic.
- `io/variables.py:field_unit` raises `UnknownNameError` on a path without a unit; `_numeric_leaf(parts)` matches a
  concrete path (`electrolyte.species.1.z`) to its generic entry and kind, `int` or `float`, `_site_unit` its unit.
  `io/expressions.py:registry()` is pint with exact fractions, `quantity(number, unit)` its constructor.
- `examples/plugin/nanopnp_example_plugin/__init__.py:set_value` refuses a valence not `int | float`; the fixture's
  `set_value` compares the value with 0; VER-102 (j) asserts `"value": 3` and `-5`.

> **Outcome — the form's faults and a number typed (item 10).** `Field.set` takes a number's text, or null for an
> emptied box, in both `workbench-api.d.ts`; the map view's three number fields read it as a plain number, refusing
> other text at the field. A setting a project may hold is written to the user's file or the project's by a
> *Set for* choice under it, and a number setting's text is read by `FrameSide.setting` as a plain number. The
> palette lists a setting under *Settings* once a typed word matches its title, description or keywords, choosing
> it opening the settings searched for its title, as VER-102 (r) reads; the settings' own search takes the keywords
> too. A choice's label focuses its button by its own press, as a label's `for` would open the list. The fixture
> gains *Salt*, a number in M read as `electrolyte.concentration_M`, for `100 mM`. (l) reads the held reason by
> the id its action names, now prefixed by the form's `useId`.

**D7.**
- `api/project/models.py:ProjectModels` has `new`, `derive` and `save_variant`, no rename or deletion; `folder.py`
  holds the index. Measured: `new` gives each kind a model with no problem; a new molecular model refuses
  `structure.source.path` alone ("structure.symmetry: Field required", REV-242's first point).
- A model is named by a study's `models.<kind>` (a file, `frame.py:_named_model`), a variant's `variant_of.model`
  (read by a linked one alone), and `io/project.py:ProjectFile`'s `built_with` (continuum to molecular), `open`,
  `current` (`<kind>/<name>`) and `workspace.dock`'s view ids, whose subject holds `item`; the page saves its dock
  whole. `api/project/results.py` drops a comparison from `open` and `current`. In memory:
  `gui/web/builds.py:_MODELS`, `molecular.py:_DRAFTS`, `_STAGED`, `continuum.py:_EDITS`.
- *Studies*' + is `Rail.tsx`'s `np-HeadAdd` (`app:new-study`).

**D8.**
- `web/src/platform/dock.ts:PressedTabBar` reads `TabBar.prototype`'s `currentIndex` descriptor and the private
  `_dragData`; `Dock.followOrder` captures Tab. Lumino 2.11.0's `TabBar.IOptions` and `DockPanel.IOptions` offer no
  press-up selection or tab order; the `renderer` option's `createTabBar`, which `dock.ts:Renderer` fills, makes the
  bar. `tsc` accepts `super.currentIndex` in a subclass; a drag carries `lm-mod-dragging`.
- `commands.ts:WORKSPACE` holds only split, move, grow, shrink, reset.

> **Outcome — the dock (item 7).** `PressedTabBar` holds a tab's change only while Lumino handles the
> `pointerdown`, so code that sets the tab during a press is not held; Escape drops the held change, and so does
> `releaseMouse`, which the dock calls when a tab is dragged out of the bar. While an area is maximised the project
> file keeps the whole arrangement, with the maximised area's views grafted in place, so a reload brings back every
> area; nothing waits to be saved. The area menu's button, *Arrange this area*, is a stop of each area after its tab.
> *Close the other views* closes the area's others, as an editor's tab menu does. The fixture's `panes:open` takes
> an `item`, so (q)'s labels run on the fixture: Study's *Case* view counts as the study's item.

**D9.** `platform/server.ts:listen` opens one `EventSource`, handling `changed` alone; `server.on` keeps each topic's
listeners. An `EventSource` whose response ends reconnects after its `retry:` time; one refused by an HTTP status
closes. Playwright's `page.route` sees only later requests.

**D10.**
- `store.ts`'s reads keep the late answer. `served.ts:servedForm`'s `write` calls `written()` and the tool's topic
  `again`: two reads a write. `workbench/app.py`'s write publishes `context.topics` and answers `{"value": …}`.
- `Rail.tsx:useToolStates` reads `served.states` per item and plugin at each topic; every `states(context, item)`,
  the example plugin's and the fixture's too, gives one item's. `app.py:_call` answers a read missing an argument
  with 422, which `useToolStates` takes as no state.
- `workbench/frame.py:FrameSide`'s `project`, `problems` and `changes` walk the problems three times and list the
  changes twice for `served.FILE_TOPICS`.

> **Outcome — the stream, the reads and the tree's models (item 9).** A *Delete* is checked before it is asked:
> `delete-model` takes `check`, and `ProjectModels.delete(..., check=True)` refuses as the deletion would and writes
> nothing, so a model in use is refused in a notice naming its users and never asked about. The lost stream's notice
> stays until it is withdrawn (`notices.notify(..., stays)`, `notices.withdraw`); `server.send` answers a write's
> value with its topics. Beside the dialogs' `workspace.forget`, a project read that no longer lists an item closes
> its views, so another tab follows a rename or a deletion. The tab-label test's `new-model` had named no `root`
> and was refused; it now names it.

**D11.**
- `opened.py:Opened.switch` builds a `Workbench` over the same queue, unlocked; `pump` calls `queue.tick()` on the
  loop while writes call `Queue.add` and `BuiltModel.build` in the thread pool, and `builds.refusals` iterates
  `_MODELS` in reads.
- `gui/web/queue.py:Entry.number` is `len(entries) + 1`; `study.py:listed_runs` and `QueuePlaces` read ended entries.

**D12.**
- `run_model.py:RunModel.progress_line` holds the stage and the rung, each of its total; a build's entry has none.
- `Queue.stop` drops every entry; `Entry.start` is cleared on starting, so a retry needs a call kept by
  `builds.py:BuiltModel.build` or `runs.py:_queued`.
- `BottomPanel.tsx:Log` draws every line; React Aria 1.23.0 exports `Virtualizer`, `ListLayout` and `ProgressBar`.

> **Outcome — the bottom panel (item 11).** The log's `Virtualizer` lays out a `GridList`, not a `ListBox`: a
> notice's line holds its link, a button, which a list box's option cannot hold. A line that wraps is measured as
> drawn (`estimatedRowSize`, `shouldObserveItemSize`), so a long line is never cut. The folded line names each
> running entry. Molecular's structure file showed *From this computer…* running past the pane at 1280 px, as its
> buttons stood in the label's column; under 280 px a file field now stands under its label.

**D13.**
- `.claude/scripts/gui/frame.states.json` holds 26 states; a state's `viewport` is honoured by `kit.cjs`'s
  `frameLooks`; `kit.cjs --phase frame` records no width of the view area.
- `tests/tier1/test_gui_frame.py` serves its fixture plugin through `site` and the module's `charged`, shared by (b)
  to (p); `_serve(site, state, tmp_path_factory)` serves a test's own; VER-102 runs to (p).
- `gui/web/states.py:boot(state, work)`. `tests/tier1/test_project.py` imports `write_charged_tube`'s case and holds
  `MOLECULAR`, a model `save_variant` takes; `test_models.py` holds no project.

### Implementation details

**Item 1.** `ProjectModels.rename(kind, old, new)`: `free_name(kind, new)`; every body checked before any write;
the file written under the new name (its `name` too), the old removed, the index's entry renamed in place; each
study's `models.<kind>` resolving to the old file, each variant's `variant_of.model`, `built_with`'s key or value
and `<kind>/<old>` in `open` and `current` rewritten; one `folder.write()`. `ProjectModels.delete(kind, name)`
refuses with a `ProjectError` naming each study whose `models.<kind>` resolves to it, linked variant naming it and
continuum model whose `built_with` value it is ("charged-tube is used by the study iv. Choose another model there
first."); else removes the file, its index entry, its own `built_with` key, a copied variant's `variant_of`, and it
from `open` and `current` as `results.py` does. Both drop the model's views from `workspace.dock`, with an emptied
area and suite. `io/variables.py:typed_number(text, path=None) -> Fraction | int | None`:
`""` is None; text not `^([+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?)\s*(.*)$` with an empty or pint-parsed unit, or a
path `_numeric_leaf` does not know, raises `UnknownNameError`; the number a `Fraction`, converted by
`expressions.quantity(...).to(unit)` to `_site_unit`'s unit, dimensionless with no path; an `int` field's an `int`.
A unit of another dimension, or a fraction for an `int`, raises `InvalidValueError`, `case_paths=(path,)` ("3 V is
not in nm.", "2.5 is not a whole number."). Callers store a float field's `float`.

**Item 2.** `gui/web/queue.py`: `LOCK = threading.RLock()`, taken by `Queue`'s `add`, `set`, `say`, `pump`, `tick`,
`drop` and `stop`, by `builds.refusals`, which iterates a copy, and by `BuiltModel.poll`. `Entry.again: Callable[[],
None] | None`, set by `BuiltModel.build` and `runs._queued`'s callers, and `Entry.cleared: bool`. `Opened` keeps
`queues: dict[Path, Queue]`, `switch` taking `_lock`; `pump` ticks each, each queue's `limit` the setting less the
others' running, naming `QUEUE_TOPICS` for the open project's. `Events.published` counts `publish`; `frame.register`
takes `events`; `FrameSide` keeps `_problems` and `listed_changes` keyed by `(events.published, (name, st_mtime_ns,
st_size) of the project file and its item files)`. `FrameSide` writes, each with `root`: `new-model {kind, name}`
(`continuum` or `physics`), `clone-model {item, name}`, `rename-model {item, name}` and `delete-model {item}`, the
first three answering `{select}`; each refused while an entry of the item has not ended; a rename moves, a deletion
drops, the item's keys in `builds._MODELS`, `molecular._DRAFTS`, `_STAGED` and `continuum._EDITS`; each names
`served.FILE_TOPICS`. `clear-finished`, `cancel-all` (`Queue.stop`), `retry {entry}`; `queue` omits `cleared` entries;
`EntryView.steps {done, of} | None` from a run's rung. `SettingView.keywords`. `app.py`'s write answers `{"value",
"topics"}`.

**Item 3.** `FormNote.tone` gains `"ok"`, `FormNote.verdict: bool = False`; the grounding's checks' notes marked, a
passed gate, `verdict` and `measure` in `ok`. Each suite's `states(context, item="")`, the example's and the fixture's
(items studies): no item gives `{item: {tool: state}}` for every item. `served.typed` and `Exposing.write`'s ends call
`typed_number` for a string; `study._typed` too, an `UnknownNameError` falling back to `parsed`, so `v` stays an
expression. The page: `workbench-api.d.ts` and `examples/plugin/src/workbench-api.d.ts` (tone `ok`, `verdict`,
`Command.hidden`, the states' shape); `FormNote.tsx`'s `ok` (✓, `--ok`); `TONE_WORDS`'s `ok: "Passed"`;
`useToolStates` one read a plugin.

**Item 5.** `ActivityBar`: a vertical `Toolbar`, a `Separator` between the groups; each `Button` named its title,
then, on D1's four while the tree is folded, ", 1 model" or ", <n> models" (Study's "study", "studies") and
", changed" or ", blocked"; `aria-keyshortcuts`; its tooltip the title and chord. `App.tsx`: no `FoldedRail`; tracks
`52px <rail> 4px <properties> 4px minmax(0, 1fr)`, a folded pane 0 and its separator gone; drawn widths cut,
properties to 200 then the tree to 160, until the views keep 420 px. `Properties.tsx`: `PaneHead`'s title as D2;
`.np-ItemHead` and `h3.np-ToolHead` gone, `focusKept` reading the head; with an item, `.np-Footer` after any
`ViewForm`, `data-tool` its tool's, `position: sticky; bottom: 0`, its note drawn by `FormNote` with its actions and
`detail`.

**Item 6.** `App.tsx`'s `matchMedia("(768px <= width < 960px)")`: the grid `52px minmax(0, 1fr)`, and
`button[data-drawer]` at the suite bar's head opens `ModalOverlay isDismissable` › `Modal` › `Dialog` ("Project and
properties") holding `Rail` and `Properties`. `frame.css`: D4's query; D1's fixed sizes on the
tokens; the nine warnings' selectors reordered.

**Item 7.** `PressedTabBar`: `currentIndex` through `super`, a `pressed` flag set on `pointerdown` and cleared on
`pointerup` or Escape. `workspace.ts`: `closeActive()`, `nextGroup()` in `Dock.focusOrder`'s order, `maximise()`
(the tree kept, saves held until restored), `closeOthers()`; the renderer adds `button.np-TabMenu` to each bar,
opening one `Menu` in `ViewArea.tsx` by `triggerRef`. Labels set on each layout change; `activeTitle` reads
`title.caption`; the states files select `.lm-TabBar-tab[title="Structure, pore"]` and kin.

**Item 9.** `server.ts`: on `error` a listener set says the loss, and a closed source (`readyState` 2) is opened after
1 s; on `open` after a loss each topic's listeners run once, and the notice goes. `store.ts`: a generation per read
name, a stale answer dropped. `server.write` keeps the answer's `topics` for `servedForm`'s `written()`. `Rail.tsx`: a
`MenuTrigger` (…) per model row; the + on two heads. `Dialogs.tsx`: `new-model` and `rename-model` with a name box;
*Delete* sets `dialog: "confirm"` itself, past `askFirst`'s setting; after either, `workspace.forget(item)` closes the
model's views, kept trees included.

**Item 10.** `Form.tsx`: the number a `TextField` (`inputMode="decimal"`) committing text, `""` as null, the last
text committed kept so leaving after Enter writes nothing, Escape restoring the value; `Label` `htmlFor` the input's
`useId`; an action disabled while its write runs, its held note's id prefixed by `useId`; an upload's `ProgressBar`
from `FileReader`; under `@container (width < 280px)` each `.np-File` button on a line. The example's `set_value`
and the fixture's read the text by `typed_number(value)`; (j) asserts `"3"` and `"-5"`. `ChangedOnly` keeps a
table's changed rows; `hasFields` counts tables, notes, actions; `Ask` a `<form onSubmit>`; `Palette` drops
`hidden`, `areaOf` a table; `TitleBar` follows `commands.onChange` and `workspace.onLayout`; `Settings` a User or
Project toggle on a project's setting and search by keywords; `main.tsx` applies settings when they change; the
split commands' `enabled`; `[data-motion="reduce"]` in CSS.

**Item 11.** A queue row's `ProgressBar` from `steps` ("rung 7 of 20"), else indeterminate while running;
`QueueSummary` a line a running entry; *Clear finished*, *Cancel all* (asked first), a failed row's *Retry*.
The log: `Virtualizer` with `ListLayout` (`rowSize` the row's px) over a `ListBox`; a `SearchField` keeps lines
holding its words; *Copy* writes the shown lines; new lines scroll it only from its end.

**Item 13.** `frame.states.json`: `frame-1280` (`viewport` [1280, 800], `@reset`), `focus-1280` (then `app:focus`),
`drawer-900` ([900, 800], `[data-drawer]` pressed) and `stack-700`; `frameLooks` records `[data-region="views"]`'s
width. `render_workbench.py --kit <out>` over `frame.states.json`, and with `--states` over
`gallery/views.states.json` and the five suites' files, is handed back as `RUN`.

**Tests.** (q) and (r), which write the project, each run on a `_serve(site, "charged-tube", tmp_path_factory)` of
their own. (r) routes `**/api/events` before `page.goto`: the first request fulfilled with `retry: 200` and
`: listening`, so the stream opens and ends; later ones aborted while the test writes a value over the server's API,
then continued; `page.wait_for_function` awaits the notice gone and the value shown, within 10 s.

### Work items

- [x] 1. `api/project/models.py`, `io/variables.py` (D6, D7); done when `tests/tier1/test_project.py` and
  `tests/tier1/test_variables.py` pass. **Executor:** main
- [x] 2. `gui/web/queue.py`, `builds.py`, `runs.py`; `gui/workbench/opened.py`, `events.py`, `frame.py`, `app.py`
  (D7, D10 to D12); done when `tests/tier1/test_gui_frame_side.py`, new, and the land's push gate pass.
  **Executor:** main
- [x] 3. `forms.py`, `suites/*.py`, the example's and the fixture's `states`; both `workbench-api.d.ts`,
  `FormNote.tsx`, `Properties.tsx`, `Rail.tsx` (D3, D6, D10); done when `test_gui_frame_side.py`,
  `test_gui_continuum_side.py`, `test_gui_physics_side.py`, `test_gui_frame.py` and the land's push gate pass.
  **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `ActivityBar.tsx`, `App.tsx`, `PaneHead.tsx`, `Properties.tsx`, `store.ts`, `commands.ts`, `frame.css`,
  `io/project.py` (D1 to D3); done when `test_gui_frame.py`'s (q) and the suites' browser tests,
  `test_gui_{physics,continuum,molecular,meso,study}.py`, pass. **Executor:** main
- [x] 6. `App.tsx`, `ActivityBar.tsx`, `frame.css` (D1, D4); done when `test_gui_frame.py`'s (q) passes and
  `uv run just web` lints with no warning. **Executor:** main
- [x] 7. `dock.ts`, `workspace.ts`, `ViewArea.tsx`, `commands.ts`, `meso.states.json`, `molecular.states.json` (D5,
  D8); done when `test_gui_frame.py`'s (c) and (q) pass. **Executor:** main
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. `server.ts`, `store.ts`, `served.ts`, `Rail.tsx`, `Dialogs.tsx`, `notices.ts`, `workspace.ts` (D7, D9, D10);
  done when `test_gui_frame.py`'s (r) passes. **Executor:** main
- [x] 10. `Form.tsx`, `ChangedOnly.tsx`, `Properties.tsx`, `Dialogs.tsx`, `Palette.tsx`, `TitleBar.tsx`,
  `Settings.tsx`, `main.tsx`, `frame.css`, the example's and the fixture's `set_value` (D5, D6); done when
  `test_gui_frame.py`'s (j) and (r) pass. **Executor:** main
- [x] 11. `BottomPanel.tsx`, `frame.css` (D12); done when `test_gui_frame.py`'s (r) passes. **Executor:** main
- [x] 12. Compaction checkpoint. **Executor:** main
- [x] 13. The measures (D13): `frame.states.json`, `kit.cjs`, a `RUN`, K4's walk, a miss fixed or put to the
  author (RUL-P7.1-8); done when `docs/design/audit/wp8.20.json` holds them and the land's push gate passes.
  **Executor:** main
- [x] 14. Records: the ledger, REV-8.07-2, REV-8.10-2, `changelog.d/` (the interface's breaks),
  `docs/guide/plugins.md`, a knowledge note, `current.md`; done when the code and review say so. **Executor:** main
- [x] 15. The digest at 700, 900, 1280, 1440 and 2560 px (`/np-gui publish`); done when its marks are collected.
  **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_project.py` | 1 | VER-110 (a), (b) | `write_charged_tube`'s case imported; `MOLECULAR` as `pore`, a linked and a copied variant (`save_variant`), `set_built_with`; the files read back | Exact |
| `tests/tier1/test_variables.py` | 1 | VER-110 (c) | `typed_number` on `geometry.membrane.thickness_nm`, `electrolyte.concentration_M`, `electrolyte.species.1.z`; `Fraction`s compared | Exact |
| `tests/tier1/test_gui_frame_side.py`, new | 1 | VER-110 (d) to (f) | `boot("charged-tube", tmp_path / "work")`, a second `Project.create`; `pump` ticking thrice under `asyncio.run`; walks counted by wrappers; a failed entry by `Queue.set` | Exact |
| `tests/tier1/test_gui_frame.py` | 1, `ci` | VER-102 (q), (r) | Each test's own server and fixture plugin, with a `verdict` note; the stream cut per *Tests*; reads counted by `page.on("request")` | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; criterion 15 and the marks by
kept scripts.

### Out of scope

- A new molecular model, and a study's and the store's safeguards: WP8.17 (REV-240, REV-242).
- Undo, a rename's and a deletion's too: WP8.22 (WB-107). The shared views' second pass: WP8.21.
- A hidden suite's graphics contexts released (ledger 3-8): WP8.15.

### Open questions

None.
