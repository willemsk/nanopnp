# WP8.22 — Undo and redo

**Status: delivered, 15 December 2026.** Drafted at `a069e02` and finished, written on 15 December 2026 by Fable 5.2 at
high, the author's choice; lanes where they pay; review fixes, Opus 5.5 at high. Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md), [WP8.20](wp8.20-the-frame-tightened-and-made-robust.md) and [the design
document](../../../docs/design/workbench.md).

**Delivered.** Undo and redo (WB-107, WB-110; RUL-P8.4-3; RUL-8.22-1 to RUL-8.22-5; criterion 17): one history per
project in the server's memory, 1,000 steps shared by its tabs, records every served write but `export` and `quit`,
a plugin's too, as the tracked files and held edits it changed; no write names its inverse. Ctrl+Z and Ctrl+Shift+Z
(`outsideText`), the *Edit* menu naming the step, and the palette's *Edit* reach it; a notice with *Show* says what
was undone. An undo never overwrites an outside change, never undoes a build, and keeps a copied input (RUL-8.22-4).
Reset, *Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit* ask nothing (RUL-8.22-2). VER-111 (a) to
(g), VER-102 (t) and (u), VER-107 (k) and VER-108 (g) pass; K1 to K4 and K11 met ([the measures](../../design/audit/wp8.22.json),
[the walk](../../design/audit/wp8.22-criteria.md)); the ledger's 3-18 and 3-20 fixed; the digest's nine cards kept
([the review](../../design/reviews/2026-12-15-frame.md)). Plugin interface still version 0, its additions in the
changelog.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.22 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The workbench gains undo and redo. Ctrl+Z takes back your last edit and Ctrl+Shift+Z puts it back,
from the keyboard, a new Edit menu and the command palette. Every edit but a setting is covered: a value set or
reset, a model or study made, renamed or deleted, an outline's vertices and, as you chose, the values a tool holds
before saving, such as Prepare structure's orientation and staged charge edits. The menu names the step, and a
notice says what was undone, with a Show link, as an undo can reach another suite. Reset, Stop exposing, Remove
variable, Remove axis and Discard edit no longer ask first; deleting a model, Cancel all, Reset the layout and Quit
still do. The history lasts until the workbench stops; the project's tabs share it.

**Cost.** One to two sessions, 6 to 12 agent hours and three more touches: this plan's merge, the digest's cards and
the package's merge. No dependency is added. A project's edits now run one at a time, so a long one, such as a large
import, holds the next back.

**What could go wrong.** A kind of edit the history missed would not undo; the test lists each kind and compares the
files byte for byte. An undo never overwrites a file changed outside the workbench: it is refused and the history is
emptied. A structure file copied into the project stays there after its undo. A stray Discard edit now acts at
once, Ctrl+Z restoring it.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; the five open choices are ruled.

## Execution brief

**Scope.** The entry's history of every edit: ledger lines 3-18 and 3-20, and what WP8.26 needs for 4.2-1.
**Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; FR-31, FR-32, FR-34; QR-16; WB-107, WB-110;
RUL-P8.4-3, RUL-8.20-1; criteria 4 and 17; the marks K1 to K4 and K11. **Amended with the plan:** WB-107; VER-111,
new, and Appendix A; the Phase 8 plan's entry and criterion 17; [the ruling
record](../../../specification/history/wp8.22-undo-and-redo.md) (RUL-8.22-1 to RUL-8.22-5).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. How a step is recorded | The one write route runs every plugin's write inside `History.recording`, which reads the project's tracked files and held edits before and after, and keeps what changed as one step; a write that changes none records none. No write names its inverse | RUL-P8.4-3's "every served write" then holds by construction, a plugin's writes too; decided by the plan |
| D2. What is tracked | The project file by key, `results.yaml`, each item's file and each `sweeps/<study>.sweep.yaml`. Not `inputs/`, the store, the runs or the user's settings: an input a write added stays after its undo. A change of the window's keys alone (`open`, `current`, `layout`, `workspace`, `settings`) or of `schema` is no step | What is read decided by the plan; no build undone (RUL-P8.4-3), an input kept (RUL-8.22-4) and a setting no edit (RUL-8.22-5) ruled by the author |
| D3. A tool's unsaved values | Each held edit is in the history through a holder: the outline's edit, Prepare's draft while typed, the staged charge edits, a range's typed end and the note of a model chosen. A pick, a probe, an overlay and a row being typed are not | Ruled by the author (RUL-8.22-1) |
| D4. Undo and redo | Undo sets the last step's files, project-file keys and held edits back; redo is the reverse; a new step empties redo. A tracked file or a key outside the window's changed since outside the history refuses the undo in words and empties the history; a window key is set back only where it still holds the step's value, and an item whose file goes leaves the open items, the current one and the saved views. A build not ended of an item whose file would go refuses the undo, the history kept. No build, run or stored result is touched: a stage's state is read from the files as before | RUL-P8.4-3; decided by the plan |
| D5. Reaching it | `app:undo` (Ctrl+Z) and `app:redo` (Ctrl+Shift+Z), rebound in the settings; an *Edit* menu after *File*; the palette's area *Edit*. A command marked `outsideText` leaves its chord to a box that takes typed text while text typed there since it took the focus is not yet committed. Meso's *Undo* and *Redo* buttons run the same history | The keys, the menu and the palette ruled by the author (RUL-P8.4-3; WB-107); `outsideText` and Meso's buttons decided by the plan |
| D6. What an undo says | The *Edit* menu names the step. After an undo or a redo a notice says it, with *Show*, which opens its item, and its field where the step names one; nothing moves by itself, and the log keeps a line | Ruled by the author (RUL-8.22-3) |
| D7. Questions no longer asked | The suites' own actions that the history reverses ask nothing: a value's *Reset*, *Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit*. *Delete*, *Cancel all*, *Reset the layout* and *Quit* still ask, and a plugin's `confirm` still works | Ruled by the author (RUL-P8.4-3, RUL-8.22-2; RUL-8.20-1) |
| D8. Limits | One history per project folder for the server's life, shared by its tabs; 1,000 steps, the oldest dropped; one step per write, none merged; a project's writes run one at a time; `export`, which writes outside the project, and `quit` are not recorded | Ruled by the author (RUL-P8.4-3) and decided by the plan |
| D9. Verification | VER-111, new, Tier 1 with no browser: criterion 17 over each kind of step; the menu, the keys, the notice and the questions as VER-102 (t) and (u); K1 to K4 and K11 on the states files; the digest | Criteria 4 and 17; decided by the plan |
| D10. Lanes | Serial | 570 minutes serial, 495 in lanes (the holders beside the page): under a quarter saved; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `a069e02`.

**D1.**
- `gui/workbench/app.py:install`'s `write` route, `async`, is the one path by which a page changes anything: it
  builds a `Context` on the loop's thread, runs `_call("writes", …)` by `run_in_threadpool` and publishes
  `context.topics` on a 200; `_call` builds the answer, topics included, once the handler returns. The recording
  therefore goes inside `_call`, around the handler alone, in the worker's thread: on the loop's thread its `RLock`
  would admit a second write, block the loop and deadlock `frame/undo`. It is over the history of the project open
  when the write arrives, so that a write that swaps the project records against the one it left.
- `_call` answers 422 for a `NanopnpError` raised after the handler has written, as Physics' `undo` action may: a
  step is kept whatever the status, and its topics are published with it.
- `FrameSide.switched`, `import_case` and `new_study` name `frame._PROJECT_TOPICS`, which the page reads again after
  a switch; `frame:history` joins them, so the Edit menu follows the project open.
- `opened.py:Opened` keeps `queues: dict[Path, Queue]` by root across `switch`; `histories` goes beside it, with
  `history()` for the project open, else None.
- Outside the route only the pump's `Opened.later` calls act, in a worker thread: `ContinuumSide._rebuild` starts a
  build, and `MesoSide._poll_assess` replaces a model's outline editor on `Seeded` (`hold_edit`), so it records
  itself through `History.recording`: an earlier outline step is then never undone over the traced loop.
- `history.py`, new in `gui/workbench`, adds no `docs/project/modularity-layering.yaml` row, `gui` importing `api`,
  `io` and `core` already, and no registry entry.

**D2.**
- An item's file is `ProjectFolder.path`: `<FOLDERS[kind]>/<name>.yaml` over the five `ITEM_KINDS`;
  `ProjectFolder.index` globs `*.yaml` there, as the history does. `io/results.py:RESULTS_FILENAME` is `results.yaml`
  at the root. `gui/web/runs.py:sweep_file` is `sweeps/<study>.sweep.yaml`, beside the sweeps' result folders, which
  the history does not read.
- `io/project.py:ProjectFile` holds `name`, `library` and `built_with` beside the window's `open`, `current`,
  `layout`, `workspace` and `settings`. `main.tsx:save` writes `frame/workspace` by itself after a layout change,
  `commands.ts:selectItem` writes `open-item`, and `frame/setting` with the scope `project` writes `settings`: none
  is an edit. `ProjectModels.rename` and `delete` change `library`, `built_with`, `open`, `current` and, through
  `_without_views`, `workspace` in one write. `read_project` reads an `UPGRADED_SCHEMAS` file as this release's, which
  the next write saves: `schema` is no key of a step.
- `ProjectInputs.add` copies a file under its own name, answers the one there of equal hash and refuses another.
  Inputs are written inside a write by `MolecularSide._take` (an upload of at most `FILE_MOST_BYTES`, 64 MB),
  `_write`'s `SOURCE` (a path, of any size), `gui/web/molecular.py:save_prepared` and `ContinuumModel.save_edit`;
  only `save_edit`'s own failure removes one.
- A stage's state is `BuiltModel.states` over `_artefacts`, the store read by the content hash of the model as it is:
  files set back read as built where the store holds their walk, and as not built otherwise.

**D3.**
- The held edits: `gui/web/continuum.py:_EDITS` (a `ProfileEditor` by root and name, set by `start_edit` and
  `hold_edit`, dropped by `drop_edit` and `save_edit`); `gui/web/molecular.py:_DRAFTS` (`Draft`: tilt, azimuth,
  cis end, registration, centre, `typed`) and `_STAGED`; `gui/web/physics.py:_CHOSEN`; `suites/served.py:Exposing.ends`,
  one `Exposing` as `self.exposing` of `PhysicsSide`, `ContinuumSide` and `MolecularSide`.
- `molecular.py:draft` runs in reads and fills an untyped draft from the prepared record; `save_prepared` sets
  `typed` False. A draft is therefore held only while `typed`; a holder is set back without comparison, and states
  are compared per model, so one model's step leaves another's alone.
- `gui/geometry.py:ProfileEditor` keeps `_undo` and `_redo`, and `changed` is `seeded or can_undo`; today's shell
  (`gui/web/meso_tools.py`) calls `undo`, `redo` and `can_undo` until WP8.13. The holder's state is the editor's
  `vertices`, `parent_digest`, `parent_name`, `start` and `seeded`, frozen; `changed` becomes `seeded or vertices !=
  start`, which is what its docstring says, in both shells.
- `MesoSide._edited` bumps `_Held.edits`, drops `assessed` and sets `chosen` after each outline edit. An outline set
  back must do the same, so `MesoSide` owns the outline's holder.
- A side is built again at each `app.py:register_own`: a holder registers on `Opened` by name and replaces the one of
  that name.
- Not held, being shown or typed: `PhysicsSide.picked`, `shown_in` and `meshed`;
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
- `ProjectModels.delete` takes the item from `open`, `current` and, by `models.py:_without_views`, the workspace;
  an undone creation would not, the page writing `open-item` apart after a creation's `select`
  (`commands.ts:selectItem`). `_without_views` moves to `api/project/window.py`, and `ProjectWindow.close_item(item)`,
  new, does those three and writes the file.
- `ProjectResults._forget`, run by a read, changes `library` outside any write, as the console will (WP8.25).
- `FrameSide._once` keeps the problems and changes by `events.published` and the files' stamps: an undo's event and
  writes renew both. The page closes the views of an item its `project` read no longer lists (`commands.ts`'s
  `listed`).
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
  `outsideText?: boolean` is new, plugin interface version 0; `examples/plugin/src/workbench-api.d.ts` is its copy,
  which `test_gui_plugins.py` compares.
- `store.ts:PROJECT_WRITES` names the frame's writes that carry `root`; `start`'s `topics` maps each `frame:` topic
  to its read.

**D6.** `platform/notices.ts:notify(owner, text, link)` takes a link `{label, command, args}`.
`app:show-field {item, path}` refuses an empty path, and no command selects an item alone: `app:show-item {item}`,
hidden, is new, over `commands.ts:selectItem`. `gui/web/fields.py:label_of` words a case path.

**D7.** `store.askFirst` is called by `Form.tsx`'s field reset; `BottomPanel.tsx:askReset`; `Form.tsx:runAction`
for an action's `confirm`, which `served.py:Exposing.section` (*Stop exposing*), `suites/study.py` (*Remove
variable*, *Remove axis*) and `suites/meso.py` (*Discard edit…*) set; `BottomPanel.tsx`'s *Cancel all…*;
`commands.ts`'s `workspace:reset-layout` and `app:quit`; and `Rail.tsx`'s delete, asked whatever the setting.
`gui/web/settings.py`'s `confirm` is described "Reset, Reset layout and Quit ask first."; `Dialogs.tsx:Confirm`
names it, and today's shell reads it too. VER-107 (k) and VER-108 (g) state a question; `test_gui_frame.py`'s (j),
`test_gui_study.py`'s (c) and (g) and `test_gui_meso.py`'s (k) press one, as steps of the five suites' states files
in `.claude/scripts/gui/` do (`[role="alertdialog"]`).

**Tests.** `tests/tier1/test_gui_frame_side.py`'s `opened` is `Opened(boot("charged-tube", tmp_path / "work"))`, and
it calls a side's methods with a `Context`, as the other `test_gui_*_side.py` files do. `gui_molecular.py:pore`
loads `.claude/scripts/gui/pore.py`, whose `build(folder, residues)` makes a project with a structure, with no
browser. `tests/tier1/test_gui_workbench.py:served` starts `nanopnp gui --state …` by `_start` and speaks HTTP by
`_get`, on the built front end, which the push gate builds, its `NANOPNP_REQUIRE_BROWSER=1` failing (g) rather than
skipping it. `test_gui_frame.py` holds VER-102's browser
letters, (s) the last; its fixture plugin's `set_value` changes no file, so its writes record no step, and its
`charged` server's Physics form is reached by `gui_physics.py`'s `show_physics`, `select_tool`, `field` and `root`.

### Implementation details

**Item 1.** `gui/workbench/history.py`. A `Holder` has `title`, `held(root) -> dict[str, object]`, each state by
its key (a model's name), frozen or a private copy and compared by `==`, and `hold(root, states)`, which sets each
named state and removes one given as None. A `Step` is frozen: `label`, `item` and `path` (what *Show* opens, either
None), `files: dict[Path, tuple[bytes | None, bytes | None]]`, `keys: dict[str, tuple[JsonValue, JsonValue]]` of the
project file, `held: dict[str, dict[str, tuple[object | None, object | None]]]` by holder and key, and `topics`.
`History(root)` keeps an `RLock`, the steps done and undone, and:

- `recording(context, values=None, label=None)` answers a `Recording`, a context manager under the lock whose
  `kept` is the step kept, else None. Before and after its body it
  reads `results.yaml`, each `<FOLDERS[kind]>/*.yaml` and each `sweeps/*.sweep.yaml` as bytes, the project file as
  `yaml.safe_load` gives it, and each holder's `held(root)`. A step is kept where a file, a key outside the
  window's five and `schema`, or a held state differs; it then carries every key that differs but `schema`, and
  `context.topics`. Kept, it empties the undone steps, drops the oldest beyond 1,000 and names `frame:history`;
  with no context the caller names it from the recording's `kept`.
- The label where none is given: `values["field"]` worded by `label_of` where `FIELDS` holds it, then "of" and the
  item in words ("Temperature of physics model default"), `path` that field; else by the files, "New …", "Deletion
  of …", "Rename of … to …" for one created and one removed of a kind, "Change of …"; for held states alone, the
  holder's `title`, "of" and the model. `item` is the one item named or changed.
- `undo(opened, context)` and `redo(opened, context)`, under the lock, each answering the step. A file of the step
  that no longer holds the bytes the history last left there, or such a key that no longer holds its value, raises `InvalidValueError` ("`<file>` was changed
  outside the workbench since this edit, so it is not undone. The history is cleared.") and empties both lists. A
  queue entry not ended whose `item` is one whose file would be removed raises "`<name>` is being built. Wait for
  the build to end, or cancel it, before you undo this.", the lists kept. Then each file is written by
  `atomic_write_bytes` or unlinked; each key is set, a window key only where it still holds the value the history
  last left, the file written by `write_project` over `ProjectFile.model_validate` and read by `Project.reload()`;
  each item whose file was unlinked is closed by `ProjectWindow.close_item`; each holder is set by `hold`. Each removed item goes from `builds` by `move_held(root, kind, name, None)` with its
  entries' `again` cleared, and each changed model by `dismiss_held`. The step's topics, `frame:history` and
  `frame:log` are named, and the queue says "undid" or "redid" and the label. Called inside a recording, it makes
  that recording keep nothing.

`Opened` gains `histories`, `history()` and `hold(name, holder)`, the holders given to each `History`. The test's
local `written(opened, call)` runs a side's call inside `opened.history().recording(context)`.

**Item 2.** `ProfileEditor.state()` answers a frozen `EditorState` and `restore(state)` sets it;
`ProfileEditor.from_state` makes an editor. Each module answers its states by model for a root and sets them:
`continuum.py:held_edits`, `hold_edits`; `molecular.py:held_drafts` (a copy of each `typed` draft), `hold_drafts`,
`held_staged`, `hold_staged`; `physics.py:held_chosen`, `hold_chosen`; `Exposing.held`, `hold`, keyed
`<model>:<path>`. The sides register on `Opened`: `MesoSide` "outline" (*Outline*), whose `hold` then bumps
`edits`, drops `assessed` and bounds `chosen` for each model named; `MolecularSide` "prepare" (*Prepare's values*)
and "staged" (*Staged edits*); `PhysicsSide` "chosen" (*Model chosen*); each `Exposing` `<kind>:ends` (*Range*).
`MesoSide._step`'s `undo` and `redo` call the history, the form's two buttons `held` by its labels;
`_poll_assess` holds a seed inside `recording(None, label="Outline traced")`.

**Item 3.** `app.py:_call` gains `recording: Recording | None = None`, entered by `with` around
`handler(context, **parameters)` alone, so that `frame:history` is named before the answer is built. The `write`
route passes `history.recording(context, values)`, none for `frame.UNRECORDED` (`export`, `quit`) or with no project,
and publishes `context.topics` on a 200, or whatever the status where the recording's `kept` is a step. `FrameSide` gains the read `history`, `{undo, redo}`, each the next
step's label or null, and the writes `undo` and `redo`, which answer `{label, item, path}`, `item` null where the
project no longer holds it; `frame.TOPICS` and `_PROJECT_TOPICS` gain `frame:history`.

**Item 5.** `store.ts`: `history` in the state, read at `frame:history`; `undo` and `redo` in `PROJECT_WRITES`.
`commands.ts`: `app:undo` (`Accel Z`) and `app:redo` (`Accel Shift Z`), each `outsideText` and enabled while the
store names a step; each notifies "Undone: …" or "Redone: …" with *Show*, `app:show-field` where the answer holds a
path, else `app:show-item`, and none where it holds no item; a refusal is a notice. `platform/commands.ts:listen`
returns before Lumino where `typing(event.target)` and the event's keystroke is bound to a command marked
`outsideText`. `TitleBar.tsx:MENUS` gains *Edit* after *File*, its two items worded "Undo" or "Redo" and the
store's label; `Palette.tsx:AREAS` gains *Edit*.

> **Outcome — a box keeps the chord only once typed in.** A *Reset* that hides itself leaves the focus in its field's
> box (`Properties.tsx:focusKept`), as *Stop exposing* and *Remove axis* leave it in their section's first control,
> so a chord left to every box would make Ctrl+Z after a reset undo nothing (found by VER-108 (c) at item 6).
> `listen` leaves it to the box typed in since it took the focus alone; D5, ADR-004's *Plugins*, the interface's
> comment and VER-102 (t) and (u) say so.

> **Outcome — a commit ends the box's hold on the chord.** Since WP8.19's item 32 the box typed in is forgotten once a
> write takes its value, because a form that writes the text anew leaves the browser nothing to undo there
> (REV-8.22-2). A refused value keeps the chord in its box.

**Item 6.** `Form.tsx`'s reset and `BottomPanel.tsx:askReset` write at once. `confirm` leaves the four actions of
D7's grounding, *Discard edit* losing its ellipsis. The setting's description becomes "When off, an action that asks
first, such as Reset layout, Cancel all, Quit or a plugin's own, acts at once.", which holds in both shells;
`Dialogs.tsx:Confirm`'s comment follows. Each test and states file of D7's grounding loses its confirming press;
`test_gui_study.py`'s (c) and (g) and `test_gui_meso.py`'s (k) also press Ctrl+Z and read the value back.

**Item 8.** `frame.states.json` gains a state with *Edit* open after a write and one showing the notice.
`render_workbench.py --kit` runs over it and the five suites' states files, handed back as `RUN`.

### Work items

- [x] 1. `gui/workbench/history.py`, new, `opened.py`, `api/project/__init__.py:Project.reload`,
  `api/project/window.py:close_item`, `api/project/models.py`, `gui/web/builds.py:dismiss_held` (D1, D2, D4, D8); done when `tests/tier1/test_gui_history.py`'s VER-111 (a) and
  (c) to (f) pass. **Executor:** main
- [x] 2. `gui/geometry.py`, `gui/web/{continuum,molecular,physics}.py`, `suites/served.py`,
  `suites/{meso,molecular,physics,continuum}.py` (D3, D5); done when `test_gui_history.py`'s VER-111 (b),
  `tests/tier1/test_meso.py` and, `ci`, `tests/tier1/test_gui_meso.py` pass. **Executor:** main
- [x] 3. `app.py`, `frame.py`, ADR-004's *Plugins* amended for the recorded write (D1, D5, D6); done when
  `tests/tier1/test_gui_workbench.py`'s VER-111 (g), `tests/tier1/test_gui_frame_side.py` and the land's push gate
  pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `workbench-api.d.ts` and the example's copy, `platform/commands.ts`, `frame/commands.ts`, `store.ts`,
  `TitleBar.tsx`, `Palette.tsx`; VER-102 (t) and ADR-004's *Plugins* amended for `outsideText` (D5, D6); done when
  `tests/tier1/test_gui_plugins.py` and, `ci`, `tests/tier1/test_gui_frame.py` pass. **Executor:** main
- [x] 6. `Form.tsx`, `BottomPanel.tsx`, `Dialogs.tsx`, `suites/{served,study,meso}.py`, `gui/web/settings.py`,
  the five suites' states files; VER-102 (u), VER-107 (k) and VER-108 (g) amended (D7); done when the land's push
  gate and, `ci`, `test_gui_frame.py`, `test_gui_meso.py` and `tests/tier1/test_gui_study.py` pass.
  **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. The measures (D9): `frame.states.json`, a `RUN`, K4's walk, a miss fixed or put to the author
  (RUL-P7.1-8); done when `docs/design/audit/wp8.22.json` holds them and the land's push gate passes.
  **Executor:** main
- [x] 9. Records: the ledger's 3-18 and 3-20, `changelog.d/wp8.22.md` (the interface's additions),
  `docs/guide/workbench.md`, `docs/guide/plugins.md`, `current.md`; done when the code and review say so.
  **Executor:** main
- [x] 10. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main

  > **Outcome — nine cards kept.** Round 3 of the topic `frame` ([its cards](../../design/frame/round-3/picks.json)),
  > against the frame's round 2: one feel card and eight detail cards over D3, D5, D6 and D7 on screen, built from the
  > kit's `frame` and `molecular` renders of the `RUN` at `25868d6`, 11 of their 90 shots judged.
  > [The record](../../design/reviews/2026-12-15-frame.md): all nine `keep`, with no note and no pin, so the Edit menu
  > stays between File and View, the palette's Edit group stays alphabetical (Redo before Undo), the setting keeps
  > the name *Ask before resetting or quitting*, and Reset and *Discard edit* act at once as D7 built them.

  > **Outcome — the review found three faults and fixed them.** [The report](../../code_reviews/wp8.22-2.md): a
  > sweep file made or gone was treated as its study's own removal or creation (`History.is_sweep` now sets it
  > apart); a project file that could not be read made every recorded write answer a server error (the write now
  > runs unrecorded and the history empties); an undo that failed partway was kept as a new step. Outline's
  > *Undo* and *Redo* follow `frame:history`, the frame's reset names its step by its `path`, and `_stored` compares
  > bytes. Two tests outside the scope were dropped. Open: REV-8.22-1 (the history's cost) and REV-8.22-2 (a typed-in
  > box after a commit). Measured (`usage.py --summary`): not measured here, the main session's log carries it.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_gui_history.py` | 1 | VER-111 (a) to (f); criterion 17 | `Opened(boot("charged-tube", …))`, each side built over it and each write run by `written`, `open-item` too between a creation and its undo; the tracked files' bytes read before each edit. (b)'s molecular holders on `gui_molecular.pore().build(…)`, opened as a `Workbench` | Exact: bytes, and `==` of held states |
| `tests/tier1/test_gui_workbench.py` | 1 | VER-111 (g) | `_start("--state", "charged-tube", …)`; the model's file under the folder the `project` read names; a POST beside `_get`, `open-project` of that folder for the switch | Exact |
| `tests/tier1/test_gui_frame.py` | 1, `ci` | VER-102 (t), (u) | The `charged` server: Physics' `electrolyte.temperature_K` typed and reset, its model's file read under `gui_physics.root`; `page.keyboard` in and outside a box; a second page for the shared history. The fixture form only for its reset written at once, counted by `_writes` | Exact |
| `tests/tier1/test_gui_meso.py`, `test_gui_study.py` | 1, `ci` | VER-107 (k), VER-108 (g) | Each file's own served project; the action pressed with the confirmations on, the file or the held edit read, then Ctrl+Z | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; the marks by kept scripts.

### Out of scope

- The outline editor's own tools, *Move* and its keys: WP8.26. A plugin's own held values in the history: WP8.23.
- A change made from the console or a notebook reaches the files outside the history, where D4's refusal guards
  it: WP8.25. The results tree's edits are recorded by D2 once WP8.12 writes them, and tested there.
- Today's shell gains no history and keeps its questions until WP8.13 removes it.
- Steps merged, and a history kept on disk: not built, and the author's to ask for (RUL-P8.4-3).

### Open questions

None.
