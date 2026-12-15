# WP8.22 — Undo and redo

**Status: planned, not started.** A draft, written on 15 December 2026 by Fable 5.2 at high, the author's choice;
lanes where they pay. D3, D6 and D7 wait for the author; *Implementation details* is drafted, and the other
sections are written at the plan's completion. Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md),
[WP8.20](wp8.20-the-frame-tightened-and-made-robust.md) and [the design document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.22 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry's history of every edit: ledger lines 3-18 and 3-20, and the half of 4.2-1 that WP8.26 reaches
through this package. **Depends on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt, its
*Plugins*; FR-31, FR-32, FR-34; QR-16; WB-107, WB-110; RUL-P8.4-3, RUL-8.20-1; criteria 4 and 17; the marks K1 to K3
and K11.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. How a step is recorded | The one write route runs every plugin's write inside `History.recording`, which reads the project's tracked files and held edits before and after, and keeps what changed as one step; a write that changes none records none. No write names its inverse | RUL-P8.4-3's "every served write" then holds by construction, a plugin's writes too; decided by the plan |
| D2. What is tracked | The project file by key, `results.yaml`, each item's file and each `sweeps/<study>.sweep.yaml`. Not `inputs/`, the store, the runs or the user's settings: an input a write added stays after its undo. A change of the window's keys alone (`open`, `current`, `layout`, `workspace`, `settings`) is no step | RUL-P8.4-3 (no build is undone); an input has no size limit and is only ever added; decided by the plan |
| D3. A tool's unsaved values | **The author's, question 1.** Drafted: each held edit is in the history through a holder: the outline's edit, Prepare's draft, the staged charge edits, a range's typed end and the note of a model chosen. A pick, a probe, an overlay and a row being typed are not | Pending |
| D4. Undo and redo | Undo sets each file of the last step back to its bytes before, each key of the project file back where it still holds the step's value, and each held edit back; redo is the reverse; a new step empties redo. A tracked file changed since outside the history refuses the undo in words and empties the history; a queue entry not ended that names an item whose file would be removed refuses it too. No build, run or stored result is touched: a stage's state is read from the files as before | RUL-P8.4-3; decided by the plan |
| D5. Reaching it | `app:undo` (Ctrl+Z) and `app:redo` (Ctrl+Shift+Z), rebound in the settings; an *Edit* menu after *File*; the palette's area *Edit*. A command marked `outsideText` leaves its chord to a box that takes typed text. Meso's *Undo* and *Redo* buttons run the same history | Ruled by the author (RUL-P8.4-3; WB-107) |
| D6. What an undo says | **The author's, question 3.** Drafted: the *Edit* menu names the step, and a notice says what was undone, with *Show*, which opens its item; nothing moves by itself | Pending |
| D7. Questions no longer asked | **The author's, question 2.** Drafted: an action the history reverses asks nothing: *Reset*, *Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit*. *Delete* (RUL-8.20-1), *Cancel all*, *Reset the layout* and *Quit* still ask | RUL-P8.4-3 rules *Reset*; the rest pending |
| D8. Limits | One history per project folder for the server's life, shared by its tabs; 1,000 steps, the oldest dropped; one step per write, none merged; a project's writes run one at a time; `export` and `quit` are not recorded | Ruled by the author (RUL-P8.4-3) and decided by the plan |
| D9. Verification | VER-111, new, Tier 1 with no browser: criterion 17 over each kind of step; the menu, the keys and the notices as new letters of VER-102; K1 to K3 and K11 on the frame's states; the digest | Criteria 4 and 17; decided by the plan |
| D10. Lanes | Set at the plan's completion | RUL-p722-1 |

### Grounding

Facts at `a069e02`.

**D1.**
- `gui/workbench/app.py:install`'s `write` route is the one path by which a page changes anything: it builds a
  `Context`, runs `_call("writes", …)` in the threadpool and publishes `context.topics` on a 200. The recording goes
  in this route, around `_call`, over the history of the project open before the handler runs, so that a write that
  swaps the project records against the one it left.
- `_call` answers 422 for a `NanopnpError` raised after the handler has written, as Physics' `undo` action may: a
  step is kept whatever the status.
- `opened.py:Opened` keeps `queues: dict[Path, Queue]` by project root across `switch`; `histories` goes beside it,
  with `history()` for the project open, None with none.
- Outside the route, only the pump's `Opened.later` calls act. `ContinuumSide._rebuild` starts a build.
  `MesoSide._poll_assess` replaces a model's outline editor on `Seeded` (`hold_edit`), so it records itself through
  `History.recording`: an earlier outline step is then never undone over the traced loop.
- `history.py` is a new module of `gui/workbench`. `gui` already imports `api`, `io` and `core`
  (`docs/project/modularity-layering.yaml`), so no row changes; no registry gains an entry.

**D2.**
- An item's file is `ProjectFolder.path`: `<FOLDERS[kind]>/<name>.yaml` over the five `ITEM_KINDS`;
  `ProjectFolder.index` globs `*.yaml` there, as the history does. `io/results.py:RESULTS_FILENAME` is `results.yaml`
  at the root. `gui/web/runs.py:sweep_file` is `sweeps/<study>.sweep.yaml`, beside the sweeps' result folders, which
  the history does not read.
- `io/project.py:ProjectFile` holds `name`, `library` and `built_with` beside the window's `open`, `current`,
  `layout`, `workspace` and `settings`. `main.tsx:save` writes `frame/workspace` by itself after a layout change,
  `commands.ts:selectItem` writes `open-item`, and `frame/setting` with the scope `project` writes `settings`: none
  is an edit. `ProjectModels.rename` and `delete` change `library`, `built_with`, `open`, `current` and, through
  `_without_views`, `workspace` in one write.
- `ProjectInputs.add` copies a file under its own name, answers the one there where its hash is equal and refuses a
  different one. Inputs are written inside a write by `MolecularSide._take` (an upload of at most `FILE_MOST_BYTES`,
  64 MB), `_write`'s `SOURCE` (a path, of any size), `gui/web/molecular.py:save_prepared` and
  `ContinuumModel.save_edit`; only `save_edit`'s own failure removes one.
- A stage's state is `BuiltModel.states` over `_artefacts`, the store read by the content hash of the model as it is:
  files set back read as built where the store holds their walk, and as not built otherwise.

**D3.**
- The held edits: `gui/web/continuum.py:_EDITS` (a `ProfileEditor` by root and name, set by `start_edit` and
  `hold_edit`, dropped by `drop_edit` and `save_edit`); `gui/web/molecular.py:_DRAFTS` (`Draft`: tilt, azimuth,
  cis end, registration, centre, `typed`) and `_STAGED`; `gui/web/physics.py:_CHOSEN`; `suites/served.py:Exposing.ends`,
  one `Exposing` as `self.exposing` of `PhysicsSide`, `ContinuumSide` and `MolecularSide`.
- `molecular.py:draft` runs in reads and fills an untyped draft from the prepared record, so a held edit changes
  outside a write. A holder is therefore set back with no comparison, and compared per model, so that one model's
  step leaves another's draft alone.
- `gui/geometry.py:ProfileEditor` keeps `_undo` and `_redo`, and `changed` is `seeded or can_undo`; today's shell
  (`gui/web/meso_tools.py`) calls `undo`, `redo` and `can_undo` until WP8.13. The holder's state is the editor's
  `vertices`, `parent_digest`, `parent_name`, `start` and `seeded`, frozen; `changed` becomes `seeded or vertices !=
  start`, which is what its docstring says, in both shells.
- `MesoSide._edited` bumps `_Held.edits`, drops `assessed` and sets `chosen` after each outline edit. An outline set
  back must do the same, so `MesoSide` owns the outline's holder.
- A side is built again at each `app.py:register_own`: a holder registers on `Opened` by name and replaces the one of
  that name.
- Not held edits, being what is shown or a row being typed: `PhysicsSide.picked`, `shown_in` and `meshed`;
  `ContinuumSide.domain`, `part`, `colour`, `band` and `probes`; `MolecularSide.edits`, `dismissed` and the looks;
  `MesoSide._Held` apart from its editor; `StudySide._Held` (`boxes`, `more`, `mode`, `picked`, `whole`).

**D4.**
- `Project` keeps the project file in memory as `ProjectFolder.file`, read once by `Project.open`; every part reads
  `self._folder.file`. A project file set back on disk needs `Project.reload()`, new, which reads it again by
  `read_project`. `write_project` dumps the model in its fields' order, so equal models give equal bytes.
- `FrameSide.rename_model` and `delete_model` refuse through `_idle` while a queue entry of the item is not ended,
  and `_move` carries what the server holds of the model: `builds.move_held`, `move_drafts`, `move_edits`,
  `move_chosen`, and each entry's `again`. `builds.refusals` lists a refusal for every name `_MODELS` holds, so an
  undo forgets a removed item's by `move_held(root, kind, name, None)` and a changed model's as `BuiltModel.dismiss`
  does, by `builds.dismiss_held(root, kind, name)`, new.
- `FrameSide._once` keeps the problems and changes by `events.published` and the files' stamps: an undo's event and
  writes renew both. The page closes the views of an item its `project` read no longer lists (`commands.ts`'s
  `listed`), so an undone creation or rename needs nothing more there.
- Meso's form actions `undo` and `redo` (`MesoSide._step`) run inside `meso/set`, itself recorded: `History.undo`
  called inside a recording makes that recording keep nothing, and `frame/undo` uses the same path.

**D5.**
- `web/src/frame/commands.ts:APP` lists the host's commands; `TitleBar.tsx:MENUS` holds File, View, Go and Help;
  `Palette.tsx:AREAS` files an `app:` id it does not match under *Plugins*. `Settings.tsx` lists every registered
  command with its chord (`platform/keys.ts`), so the rebinding is there already. `Accel Z` and `Accel Shift Z` are
  bound by nothing.
- `platform/commands.ts:listen` hands every keydown to Lumino except a Ctrl+Alt chord in a box that takes typed
  text (`typing`). Lumino 2.3.4's `CommandRegistry.keystrokeForKeydownEvent(event)`, which `Settings.tsx` already
  calls, gives the keystroke as `registry.keyBindings` hold it. `workbench-api.d.ts:Command` has no such flag:
  `outsideText?: boolean` is new, plugin interface version 0.
- `store.ts:PROJECT_WRITES` names the frame's writes that carry `root`; `start`'s `topics` maps each `frame:` topic
  to its read.

**D6.** `platform/notices.ts:notify(owner, text, link)` takes a link `{label, command, args}`;
`app:show-field {item, path}` and `commands.ts:selectItem` exist. `gui/web/fields.py:label_of` words a case path, and
the frame's writes already word a log line each (`queue.say`).

**D7.** `store.askFirst` is called by `Form.tsx`'s field reset; `BottomPanel.tsx:askReset`; `Form.tsx:runAction`
for an action's `confirm`, which `served.py:Exposing.section` (*Stop exposing*), `suites/study.py` (*Remove
variable*, *Remove axis*) and `suites/meso.py` (*Discard edit…*) set; `BottomPanel.tsx`'s *Cancel all…*;
`commands.ts`'s `workspace:reset-layout` and `app:quit`; and `Rail.tsx`'s delete, asked whatever the setting.
`gui/web/settings.py`'s `confirm` is titled "Ask before resetting or quitting" and described "Reset, Reset layout
and Quit ask first."; `Dialogs.tsx:Confirm` names it, and today's shell reads it too.

**Tests.** `tests/tier1/test_gui_frame_side.py`'s `opened` is `Opened(boot("charged-tube", tmp_path / "work"))`, and
it calls a side's methods with a `Context`, as `test_gui_physics_side.py`, `test_gui_continuum_side.py` and
`test_gui_study_side.py` do; a history test wraps each call in `History.recording`.
`tests/tier1/test_gui_workbench.py:served` starts `nanopnp gui --state …` and speaks HTTP with no browser, on the
built front end: the route's wiring is tested there. `test_gui_frame.py` holds VER-102's browser letters, (s) the
last.

### Implementation details

Drafted by part; the completion orders it by work item.

**The history.** `gui/workbench/history.py`. A `Holder` has `title`, `held(root) -> dict[str, object]`, each
model's state by its name, frozen or a private copy and compared by `==`, and `hold(root, states)`, which sets each
named state and removes one given as None. A `Step` is frozen: `label`, `item` and `path` (what *Show* opens, either
None), `files: dict[Path, tuple[bytes | None, bytes | None]]`, `keys: dict[str, tuple[JsonValue, JsonValue]]` of the
project file, `held: dict[str, dict[str, tuple[object | None, object | None]]]` by holder and model, and `topics`.
`History(root)` keeps an `RLock`, the steps done and undone, and:

- `recording(context, values=None, label=None)`, a context manager under the lock. Before and after its body it
  reads `results.yaml`, each `<FOLDERS[kind]>/*.yaml` and each `sweeps/*.sweep.yaml` as bytes, the project file as
  `yaml.safe_load` gives it, and each holder's `held(root)`. A step is kept where a file, a key outside the
  window's five, or a held state differs; it then carries every key that differs, the window's too, and
  `context.topics`. Kept, it empties the undone steps, drops the oldest beyond 1,000 and names `frame:history`;
  with no context, as in `_poll_assess`, the caller names it from the recording's `kept`.
- The label where none is given: `values["field"]` worded by `label_of` where `FIELDS` holds it, then "of" and the
  item in words ("Temperature of physics model default"); else by the files, "New …", "Deletion of …", "Rename of …
  to …" for one created and one removed of a kind, "Change of …"; for held states alone, the holder's `title` and the
  model.
- `undo(opened, context)` and `redo(opened, context)`, under the lock. A file of the step that no longer holds the
  bytes the history last left there raises `InvalidValueError` and empties both lists. A queue entry not ended
  whose `item` is one whose file would be removed raises as `frame.py:_idle` words it, the lists kept. Then each
  file is written by `atomic_write_bytes` or unlinked; each key of the project file that still holds the value the
  history last left is set, the file written by `write_project` over `ProjectFile.model_validate` and read by
  `Project.reload()`; each holder is set by `hold`. Each removed item goes from `builds` by `move_held(root, kind,
  name, None)` with its entries' `again` cleared, and each changed model by `dismiss_held`. The step's topics,
  `frame:history` and `frame:log` are named, and the queue says "undid" or "redid" and the label. Called inside a
  recording, it makes that recording keep nothing.

**The route and the frame.** `Opened.histories`, `history()` and `hold(name, holder)`. `app.py`'s `write` enters
`recording(context, values)` around `_call`, except for `frame.UNRECORDED` (`export`, `quit`). `FrameSide` gains the
read `history`, `{undo, redo}`, each the next step's label or null, and the writes `undo` and `redo`, which answer
`{label, item, path}`; `frame.TOPICS` gains `frame:history`.

**The page.** `store.ts`: `history` in the state, read at `frame:history`; `undo` and `redo` in `PROJECT_WRITES`.
`commands.ts`: `app:undo` (`Accel Z`) and `app:redo` (`Accel Shift Z`), each `outsideText` and enabled while the
store names a step. `platform/commands.ts:listen` returns before Lumino where `typing(event.target)` and the event's
keystroke is bound to a command marked `outsideText`. `TitleBar.tsx:MENUS` gains *Edit* after *File*, and
`Palette.tsx:AREAS` an area *Edit*.

### Open questions

- D3, D6 and D7, put to the author at this draft.
