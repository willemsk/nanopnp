# WP8.32 — The project tree, the map and the Library

**Status: planned, not started; a draft, its three author's decisions asked and not yet ruled.** Drafted on 22 December
2026 by Fable 5.2 at high, for the package's signals. Lanes: where they pay, by the author (D12). Inherits the Phase 8
plan's entry, its criterion 24 and its open decision 15, [WP8.31](wp8.31-the-library-of-models.md)'s library,
[WP8.10](wp8.10-study-and-the-runs.md)'s graph, [WP8.20](wp8.20-the-frame-tightened-and-made-robust.md)'s tree and
suite bar, [WP8.22](wp8.22-undo-and-redo.md)'s history and [WP8.23](wp8.23-the-plugin-interface-opened.md)'s plugin
interface.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.32 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

Every screen of WB-132 to WB-139 at once, from boards A, B, D and E (`docs/design/concepts/library/`), with no second
design round (RUL-P8.6-3): the project tree by study, a row bringing up its suite, the project map and the study's
map, the Library suite with its table, matrix and chooser, forks and stale runs marked, and the setting for the user's
library. Every list, count and number shown is an answer of WP8.31's library (QR-13); three calls the screens need and
the library lacks are built there first (BC11; D7, D9, D10).

### Decisions

D4, D6 and D7's layout are the author's and are asked; each names the recommended choice until it is ruled. Twelve
rows: the entry holds four screens, and each of open decision 15's three details is a row.

| Decision | Choice | Why/source |
|---|---|---|
| D1. The project tree | The frame's new read `tree`: the project's name as the root row, then each study with its three models, each model's tool rows across its suites (Meso's `density` and `outline` before Continuum's), then *Charge map*, Study's `setup`, `sweep` and `runs`, and *Results*. The study's own row is Overview. Only the open study unfolds. An installed plugin's kinds keep their branches after the studies. The foot counts the unused models and shows the Library's *Unused*. The heads by kind and their + go | WB-132, WB-137; board E puts Overview on the study's row; decided by the plan |
| D2. A row's selection and *Back* | A row is a place: a study, an item and a tool. Selecting it shows the tool's suite; a model's own row shows the tool last shown for it in this tab, else its first row. `app:back`, Alt+Left and in *Go*, returns to the place before, over a trail of 50 the tab keeps | WB-133; decided by the plan |
| D3. The map | One view kind, `study:map`, replaces `study:graph`. With no study it is the project map, a column per study in the project's order and a row per stage; with a study, that column alone, Study setup's view, with *Change…* on each model's cell and *Clone study* at its head. A cell and each of its tools is a button; a model that neighbouring studies share spans them, one shared apart carries the link mark, and a model's cell selected lights the cells downstream of it. No line is drawn: *Solve* and each output are chips of Setup's cell. The root row and a project's opening show the project map. *New study* and a not-run study's *Run* stand on it; *Run all not run* is WP8.28's | WB-138; WB-99 as amended; RUL-P8.6-4; board B; decided by the plan |
| D4. The map with many studies | *Recommended:* each study keeps a full column, the map scrolls sideways with the stage names pinned, and the open study's column is brought into view | Open decision 15; **the author's, asked** |
| D5. The Library suite | A new own plugin `library` heads the suite bar in a group of its own. Its tree holds the sources and the filters *In use*, *Unused* and *Updates*, each with its count; its one tool opens *Models*, a `views:table` grouped by kind with a filter box, and *Matrix*, a tab beside it. The properties pane holds the picked model's form: its answers from the library and its actions, a model made, cloned, renamed, deleted, forked, sent back, saved to the user's library and taken into the project. *Tidy unused* is *Unused*'s form: each unused model ticked, one question, one `tidy`. An update is its rows, ticked, then taken or left. A matrix's dot pressed asks first | WB-134, WB-135, WB-139; board D; the table needs the view area's width at 1280 px; decided by the plan |
| D6. The table's columns | *Recommended:* *Model*, *What it is*, *Used by*, *State* and *Source*, *What it is* a line written from the model's values at each read; no picture of a model | Open decision 15; WP8.31's *Out of scope*; **the author's, asked** |
| D7. The chooser | The host gains `app:dialog`, which mounts a registered view kind in its modal dialog. `library:chooser` lists one kind's models from the three sources and, for the one picked, the values in which it differs from the study's model, from the new `ProjectLibrary.differences`. *Use* takes a model from outside the project and names it in the study, in one write. *Change…* replaces Study setup's three lists of names. *Recommended layout:* board E's three columns | WB-134; board E; BC11; the layout **the author's, asked**; the rest decided by the plan |
| D8. Shared models, forks and stale runs | Above the form of any tool of a model several studies use, the frame draws a note: the studies, the count of their finished runs an edit would leave stale, and *Fork for this study*. The tree's and the map's marks read those counts apart from their rows, so no row waits for a run's record. `ToolState` gains `stale`, in the warning colour with its own glyph and the words *out of date*: on Runs' row, the map's Runs cell and each stale row of *Runs*, its tooltip naming what changed. Molecular's forms let a fork's values be set | WB-136, WB-139, WB-20; one `impact` took 50 ms over three runs; decided by the plan |
| D9. A study cloned or made, and its headline | `ProjectStudies.clone`, built in the library first, copies the study's file and its sweep's under the new name: the same three models, no run. A study made, or given a physics model whose registered model admits `numerics.continuation: none` alone, has that key written. The headline is the newest finished run's current at its bias | RUL-P8.6-4; BC11; WP8.31's outcome on `pnp-nacl`; WB-139; decided by the plan |
| D10. The library's folder, set in the workbench | The user's setting `library_folder`, *My library folder*. `library_root()` reads `$NANOPNP_LIBRARY`, else that setting in the user's `workbench.yaml`, else `library/`, so the command line and Python follow what the workbench sets; while the variable is set the setting is held with its reason. *Open my library* opens that folder as the project, made empty where missing | RUL-8.31-1; FR-50, one library for every surface; decided by the plan |
| D11. Verification and the fixture | VER-120 claims the tree, the map and the Library in the browser (criterion 24) and their sides with no browser, on a new state `shared`: three studies, a shared model, a fork, an unused model and a preset taken. VER-78 (a) walks the new tree's rows, VER-108 (b) and (f) the study's map, and VER-111 (a) each new write | The phase plan's verification row; N1; decided by the plan |
| D12. Lanes | Judged at the plan's completion from the items' estimates. The candidate: after the library's calls and the seams, lane A the Library suite and lane B the tree and the map | Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified at the draft's commit, on `d48f5f2`.

**D1, D2 (the tree and a row).**

- `web/src/frame/Rail.tsx:Rail` draws the kinds of `suitebox.kinds()` as heads and `project.items[kind]` under them,
  from the frame's read `project` (`gui/workbench/frame.py:FrameSide.project`, `ProjectView.items`). The new read
  `tree` is added beside it in `FrameSide.reads`; `project` stays, since the folded bar's counts
  (`ActivityBar.tsx`) and `commands.ts`'s closing of a removed item's views read it.
- A study's model is `frame.py:_named_model(project, study, kind)`, which reads the file the study names and returns
  None for a file outside the project; the tree shows such a row by its file's name, with no tool row.
- Tool rows today are the shown suite's alone (`Rail`, `rows = kind === toolKind ? tools : []`), and their states
  come from one read a plugin, `useToolStates`. In the new tree the open study's rows are the tools of every suite
  whose `kind` is the model's (`suitebox.kindOf`; Meso and Continuum both name `continuum`, Meso first in
  `suites/__init__.py:OWN`), so `useToolStates` takes those suites' tools together. Meso's `charge`
  (`gui/web/meso.py:TOOLS`) is left out under the model: it is the study's *Charge map* row.
- *Charge map* runs Study's write `open` with the box `charge` (`suites/study.py:StudySide.open`,
  `gui/web/study.py:pair_charge_map`), which asks before it changes a continuum model's pairing and answers
  `{select, tool}`; the row calls that write, so the question stays.
- `commands.ts:showTool(item, id)` already shows a tool's suite and selects its row; `selectItem` writes `open-item`.
  A row's selection calls `showTool`. The store (`store.ts`) holds `suite` and `tool` and no study: it gains the open
  study, the tool last shown by item, and the trail, on which a move by the suite bar or a map's cell is a place
  too. `state.select` stays per tab (§5.3.5's NOTE on a project's settings).
- A model under two studies is one item: a row's key is `<study>|<item>#<tool>`, kept in `data-tool-row`, which
  `tests/gui/gui_states.py:TOOL_ROWS` reads.
- An installed plugin's kind is listed by `frame.py:_listed_kinds` and drawn by the same loop; its branch, its + and
  its row menu stay as they are, after the studies.
- A study is not `managed` (`suites/__init__.py:_kind`), so a study's row has no menu today; it gains one holding
  *Clone study* alone.

**D3, D4 (the map).**

- `study:graph` is registered in `web/plugins/study/index.ts` and mounted by `graph.ts:mountGraph`; its scene is
  `suites/study.py:StudySide.graph` over `gui/web/study.py:graph`, and Study setup opens it (`VIEWS.setup`). Both are
  replaced: `StudySide.map(context, study="")` and `web/plugins/study/map.ts`.
- `graph`'s boxes carry `item`, `tool`, `field` and `question`, and `StudySide.open` answers them; the map's cells
  and chips keep those four, so a press goes through `open` as today.
- A cell's tools' states are each suite's `states` read (`suites/served.py:every_state`), called by the side, not by
  the page.
- The default views open in `web/src/main.tsx` (`if (first) layOutDefault(suite)`) and in
  `commands.ts:layOutDefault`; a project's opening adds the project map in front there, the saved views behind it.
- The map's rows are Molecular model, Continuum model, Charge map, Physics model, Setup, Runs and Results.
- At 1440 px the view area is 970 px (52 px bar, 188 px tree, 230 px properties; WB-103), and at 1280 px 810 px:
  with the stage names' column, four columns of 200 px fit, then three.

**D5, D6 (the Library suite).**

- An own plugin is a folder of `web/plugins/`, built by `web/build.mjs`, with its side in `suites/__init__.py:SIDES`
  and its suites and kinds in `OWN`, whose order is the bar's (`gui/workbench/app.py:listing`).
- `core/plugins.py:PluginSuite.group` is `"build" | "use"`, as are `app.py`'s listed suite and `web/src/wire.d.ts`;
  `ActivityBar.tsx` draws those two groups. Each gains `"library"`, drawn first.
- A suite with no kind serves its own tree (`workbench-api.d.ts:Tree`), as Analysis does: a node's tool gives the
  form and the views. `gui/workbench/scenes.py:table` takes `keys`, `pick`, `groups` and `filter`, which the table
  needs; a picked row is held by the side, by project, and the tool's form reads it.
- `Project.library.models()` lists the three sources (16 ms on the fixture); `models.used_by`, `built_on`,
  `studies_of`, `unused`, `tidy`, `fork`, `send_back(check=)`, `library.take`, `save`, `update` and `take_update`
  exist with these names. `LibraryModel` holds no description: *What it is* has no source but the values.
- `frame.py`'s `new-model`, `clone-model`, `rename-model` and `delete-model` and the page's dialogs
  (`store.ts:Dialog`) stay and are run from the Library; `Rail.tsx:deleteModel` moves with them.
- The tree's nodes are *All models*, *This project*, *My library* and *Shipped*, then *In use*, *Unused* and
  *Updates*. The form's rows are what the model is, what it is built on, who uses it, its changed values, its source
  and version and its file; its actions *Use in a study…*, *Clone*, *Rename*, *Fork*, *Send back*, *Save to my
  library*, *Take into the project*, *Delete…* and, the primary one, *Open in* its suite. A dot's question names the
  study and both models.
- `library.save` writes outside the project, as `export` does: its write joins `frame.py:UNRECORDED`. Every other
  write of the side is recorded by the history, which tracks each model's, study's and sweep's file
  (`gui/workbench/history.py:tracked`).

**D7 (the chooser).**

- A plugin can ask one question (`app:ask`) and open no dialog; the frame's dialogs are React components the frame
  owns (`Dialogs.tsx`). `app:dialog` with `{kind, subject, title}` mounts a view kind in the host's dialog.
- `ProjectLibrary.update` compares two readings of one model by `leaves` and `_as_taken`; `differences` compares two
  models of a kind the same way, a fork read with its source's values.
- `ProjectStudies.set_value(name, "models.<kind>", model)` names a model in a study and is refused where the three
  form no case; `library.take` returns the name the model has in the project.
- Study setup lists `models.<kind>` as three `choice` fields (`suites/study.py:_Form._model_fields`).

**D8 (shared, forks, stale).**

- `web/src/frame/Properties.tsx` draws the head, the form and the footer; the note is drawn between head and form
  for any item that is a model, so no suite's form changes.
- `ToolState.state` (`workbench-api.d.ts`) and `gui/web/builds.py:RowState` hold five states and no `stale`;
  `Rail.tsx:GLYPHS` and `frame.css`'s `.np-ToolState[data-state]` draw them, and `--warn` is the warning colour.
- `suites/study.py:run_state` and `gui/web/study.py:listed_runs` give Runs' state and rows; `Project.runs.staleness`
  gives a run's `changes`, `sets` and `missing`.
- Measured on the state `solved`, three finished runs: `runs.stale` 43 ms, `models.impact` 50 ms, `unused` 4 ms.
  The frame's `_once` keeps a read until an event is sent, a file of the project changes or 3 s pass.
- `suites/molecular.py:_unlinked` refuses a linked variant's values with `LINKED_HELD`; `ProjectModels.set_values`
  already writes a fork's own value (WP8.31's D4).

**D9, D10 (studies, the setting).**

- `ProjectStudies` has `new`, `set_value` and `set_variable`, and no `clone`. A study's sweep is
  `sweeps/<study>.sweep.yaml` (`gui/web/runs.py:sweep_file`).
- `pipeline/checks.py` refuses a `physics.model` that does not admit the study's `numerics.continuation`, naming the
  admitted ones; the frame's `new-study` writes no key today.
- `gui/web/study.py:record_quantities` gives a record's potential, current and conductance, each with its unit;
  `Look.text` writes them.
- `core/paths.py:library_root` reads the variable, then `config_root() / "library"`, and already imports `yaml`.
  `gui/web/settings.py` holds `SETTINGS_FILENAME`, `SECTIONS` and `load`; the file's name moves to `core/paths.py`.
  `cli/workbench.py:_environment` prints `library`.

**D11 (tests).**

- `gui/web/states.py:STATES` holds four states, each of one study, and `SOLVED` stands outside them; `shared` stands
  beside `SOLVED`, grown from it with no further solve. `boot("solved")` took 28 s here.
- `tests/gui/gui_states.py:walk` shows a suite and chooses each `data-tool-row`; it keeps a test a state and a suite.
- `tests/tier1/gui/test_gui_history.py` holds VER-111's assertions over a `bench` fixture; VER-119 is the highest
  claimed identifier.
