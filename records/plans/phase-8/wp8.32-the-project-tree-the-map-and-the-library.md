# WP8.32 — The project tree, the map and the Library

**Status: delivered, 22 December 2026.** Drafted on 22 December 2026 by Fable 5.2 at high, finished by Opus 5.6 at high and
its review's findings fixed by Fable 5.2 at high, the author's choices; one package over its word caps
(RUL-8.32-6). Inherits the Phase 8 plan's criterion 24 and
the work of [WP8.10](wp8.10-study-and-the-runs.md), [WP8.20](wp8.20-the-frame-tightened-and-made-robust.md),
[WP8.22](wp8.22-undo-and-redo.md), [WP8.23](wp8.23-the-plugin-interface-opened.md) and
[WP8.31](wp8.31-the-library-of-models.md).

**Built.** The project tree lists each study with its models and their tools, a row opens its screen and *Back*
returns (FR-31, WB-132, WB-133); a project opens on a map of its studies (WB-138); the Library lists the models of the
project, the user's library and nanopnp, and *Change…* shows how one differs before it is used (FR-50, WB-134 to
WB-137); a shared model, a fork and a run out of date are marked wherever they show (FR-32, WB-139), which closes
REV-p961-3. VER-120 (a) to (m) holds in the files under *Verification*; VER-78 (a), VER-102, VER-106 (h), VER-108 (b)
and (f), and VER-116 (q) are amended. Live: the front end counts nothing the library answers (QR-13);
`gui/web/map.py:ProjectMap` and `gui/workbench/outdated.py:stale_words` are the one source of the map's cells and of a stale
run's words; `app:show-tool`, `app:show-item` and `app:back` move between screens, so a new way in calls them; a tree
node takes `stale`, and a plugin's dialog opens by `app:dialog`, plugin interface version 0; a study keeps
`numerics.continuation` when its model changes (RUL-8.32-5). Evidence: [the measures](../../design/audit/wp8.32.json),
[the walk](../../design/audit/wp8.32-criteria.md) and [the digest's round](../../design/library/round-2/digest.json).

> **Outcome — the review and CI changed what was built in three places.** [The review](../../code_reviews/wp8.32-2.md)
> confirmed and fixed 14 findings: among them a reset of a fork's own value now follows the source again (§5.3.1,
> VER-120 (g)), a clone's sweep keeps a base that is not the source study (§5.3.5), and a cell over several studies
> offers *Change in …* for each. The longer tree gave the window's picture scrollbars the screen does not show, which
> took VER-103 (y) past its 3 % on CI; `picture()` hides them in its copy. CI's next run then found a fault that
> `main` has too: the file follower took another program's change of `results.yaml`, made during a page's read, as that
> read's own write, so the page never read again. The follower now tells the two apart (VER-115 (d), ADR-004; reviewed
> on its own diff). Left open: REV-8.32-1 to REV-8.32-7.

Measured (claude/adoring-cannon-j5qsth), against an estimate of 2 to 3 sessions, 7 to 12 agent hours and about 4
touches: 2 sessions, 11 sub-agents, 8.4 agent hours, 15 touches; claude-fable-5-2 0.20 M out, 30 M cached,
claude-opus-5-6 0.86 M out, 128 M cached. The log reaches `2104e45`: the review, the red CI's fix and the ship are not
in it. One build window read 19,647 words, over the 10,000-word limit.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.32 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The list on the left shows your project by study, and a click opens the screen that edits what you
clicked; Back returns. A project opens on a map of its studies, which scrolls sideways. A new Library lists your
models, your own library's and the shipped ones, each with a line nanopnp writes about it. Change… opens a window that
shows how each model differs from the one in use. A shared model says which studies use it and offers a copy for this
study alone; a run whose model has since changed is marked out of date. Unused models are tidied after one question,
and every change can be undone. A model in no study shows at the list's foot while you edit it.

**Cost.** About 2 to 3 sessions, 7 to 12 agent hours, and about 4 more times you act: this plan's merge, two for the
digest of its screens, and the package's merge. Nothing new is installed.

**What could go wrong.** This is one large step: a problem in the tree holds back the Library too. Models move: the
headings by kind leave the list on the left. A layout saved earlier loses its study graph, which returns as the map
when you open Study setup. Saving a model to your own library is undone in the project only; the library keeps its
copy. A study switched to the full model solves without its ladder until you turn it on; a note says so.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:* merge;
your choices are in.

## Execution brief

**Scope.** Every screen of WB-132 to WB-139, from boards A, B, D and E (`docs/design/concepts/library/`) (RUL-P8.6-3).
Each list, count and number shown is an answer of WP8.31's library (QR-13); the calls it lacks are built there first
(BC11). **Depends on** nothing unmerged. **Pointers:** FR-31, FR-32, FR-50; IF-09; VER-120; WB-20, WB-99, WB-103,
WB-107, WB-110, WB-126. **Amended with the plan:** VER-120, with Appendix A's FR-50 row; WB-134; WB-137; WB-138; [the
ruling record](../../../specification/history/wp8.32-the-project-tree-the-map-and-the-library.md) (RUL-8.32-1 to
RUL-8.32-6);
the Phase 8 plan's open decision 15. **Amended with their items:** §5.3.5's NOTEs (items 1 and 2), ADR-004's and
§5.5's on the plugin interface (item 2), VER-78 (a), VER-102, VER-106 (h) and VER-116 (q) (item 6), VER-108 (b) and
(f) (item 8).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The project tree | Under the project's name stand the studies, each with its three models, their tools across their suites, *Charge map*, Study's tools and *Results*. The study's own row is Overview. Only the open study unfolds. A row keeps its item's changed and blocked marks, and the changed values' filter keeps a study that is changed or names a changed model. An installed plugin's kinds keep their branches below; the heads by kind and their + go. The foot counts the unused models, and holds the selected model, with its tools, while it stands under no study | WB-132, WB-36; board E; decided by the plan. The foot's model: WB-137, ruled by the author (RUL-8.32-4) |
| D2. A row and *Back* | Selecting a row shows its suite at its tool; a model's own row shows the tool last shown for it in this tab, else its first. `app:back`, Alt+Left outside a text field and in *Go*, returns to the suite, study, item and tool before, over a trail of 50 the tab keeps | WB-133; decided by the plan |
| D3. The map | One view kind, `study:map`, replaces `study:graph`: with no study the project map, a column per study and a row per stage; with one, that column, Study setup's view. Each cell and tool is a button; a model that neighbouring studies share spans them, one shared apart carries the link mark, and the cells downstream of the one hovered or focused light. No line is drawn. A project opens on it, in Study, whatever its layout saved | WB-138; WB-99 as amended; RUL-P8.6-4; decided by the plan |
| D4. Many studies | Each study keeps a full column; the map scrolls sideways, the stage names pinned and the open study in view | Ruled by the author (RUL-8.32-2) |
| D5. The Library suite | A new own plugin `library` heads the suite bar in a group of its own, on Ctrl+Alt+0, so that no chord moves. Its tree holds the sources and *In use*, *Unused* and *Updates*, each counted; its views are *Models*, a table, and *Matrix*, a tab beside it; its form holds the picked model's answers and actions. *Tidy unused* is one question and one `tidy`, held in a project with no study, where no model counts as unused; an update is taken by its ticked rows; a matrix's dot asks first | WB-134, WB-135, WB-139; board D; decided by the plan |
| D6. What the table says | *Model*, *What it is*, *Used by*, *State* and *Source*. *What it is* is written from the model's values at each read, and shown by the chooser and the map too | Ruled by the author (RUL-8.32-1) |
| D7. The chooser | Board E's three columns: the sources, their models under *Find*, and only the values that differ. *Copy in and use* is one write, which leaves no copy where the study refuses it. *Change…* replaces Study setup's three lists. The host gains `app:dialog` and the library `ProjectLibrary.differences` | Ruled by the author (RUL-8.32-3); the command and the call decided by the plan |
| D8. Shared, forked, out of date | Above any tool's form of a model several studies use, a note names them, counts the finished runs an edit would leave stale and offers *Fork for this study*. `ToolState` gains `stale`, *out of date*. Counts that read run records are read apart from the rows. Molecular's forms set a fork's values | WB-136, WB-139, WB-20; decided by the plan |
| D9. A study cloned or made | `ProjectStudies.clone` copies the study's file and its sweep under the new name: the same three models, no run. A study made with, or given, a physics model that admits `numerics.continuation: none` alone has that key written, and says so. No later change of model removes it: where the study's model then admits the default ladder, the chooser and Study setup say that continuation is off, and *Turn the ladder on* removes the key. A study's headline is its newest finished run's current | RUL-P8.6-4; BC11; WP8.31's outcome on `pnp-nacl`; decided by the plan. The key kept: ruled by the author (RUL-8.32-5) |
| D10. The library's folder | `library_root()` reads `$NANOPNP_LIBRARY`, else the user's setting `library_folder`, else `library/`, on every surface. *Open my library* opens it as the project | RUL-8.31-1; FR-50; decided by the plan |
| D11. Verification | VER-120, its screens on a new state `shared` | Criterion 24; N1; decided by the plan |
| D12. Lanes | Serial: about 520 minutes, or 475 with the Library beside the tree and the map, which saves under a quarter | Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified at `6a20a78`; the review's facts at `4833ec5`; read again at `be1ad17`, after pull requests 957 and 961.

**Every write (pull request 957).** A write of the project runs inside `ProjectFolder.changing()`, by the decorator
`_changing` on the parts' methods: it holds the project's lock, reads the project file again, saves it at the
outermost end and puts the index back where anything raises. `ProjectFolder.write` is gone. A file to delete goes to
`gone()`, which removes it once the index is saved. The files of items are the method's own to put back. `path()`
refuses a name that is no item name. An undo holds the lock. `Project.problems` may hold a problem with no item.

**D1, D2.**

- `web/src/frame/Rail.tsx:Rail` draws `suitebox.kinds()` as heads over `project.items[kind]`, from the frame's read
  `project` (`gui/workbench/frame.py:FrameSide.project`), which stays: `ActivityBar.tsx` and `commands.ts` read it.
  Each item, a study too, carries `changed` and `refused`, which mark its row; `changedOnly` keeps the changed ones.
- `frame.py:_named_model` gives a study's model, None for a file outside the project or a study that does not read.
  `ProjectModels.unused` and `studies_of` read every study and sweep file and raise `ProjectError` where one is not
  YAML (`api/project/models.py:_read`).
- Tool rows are the shown suite's alone, their states one read a plugin (`useToolStates`). Meso and Continuum both
  name the kind `continuum`; `PhysicsSide` serves no `states`, so its rows carry no mark. Meso's `charge` is the
  study's *Charge map* row.
- *Charge map* runs Study's write `open` with the box `charge` (`suites/study.py:StudySide.open`), which asks before
  it changes a pairing and answers `{select, tool}`.
- `commands.ts:showTool` shows a tool's suite and selects its row; `selectItem` writes `open-item`; `app:show-item`
  and `app:show-tool` run them. `store.ts` holds `suite` and `tool`, no study and no trail. The suite bar sets `suite`
  alone, and Analysis and the Library edit no kind of item.
- Only one study unfolds, so an item's tool rows are unique: `data-tool-row` stays `<item>#<tool>` and `data-item`
  stays `<item>`, which every test helper reads. `gui_states.py:walk` chooses each row and must now take the suite's
  own.
- A user reaches a tool by its row alone. The fixture `pore` (`.claude/scripts/gui/pore.py:build`) and the user's
  library hold no study; `tests/gui/gui_molecular.py:select_item` clicks `[data-item]`. `test_ver116_q_…` presses the
  + of *Molecular models*, and `test_ver106_h_…` reads the rows of a variant no study uses
  (`tests/gui/suites/test_gui_molecular.py`).
- `web/src/platform/suites.ts:place` numbers the chords by the listing's order.

**D3, D4.**

- `web/plugins/study/graph.ts:mountGraph` draws `StudySide.graph` over `gui/web/study.py:graph`, whose boxes carry
  `item`, `tool`, `field` and `question`; `StudySide.open` answers them.
- `web/src/main.tsx` and `commands.ts:layOutDefault` open the default views. `platform/workspace.ts:made` drops a
  saved view of a kind no longer registered. The dock keeps an arrangement for each suite, and a page's start restores
  the suite last shown (`main.tsx:showSuite`, `workspace.restore`), so a saved layout can name a `study:map`, Study
  setup's, without showing the project's.
- `ProjectModels.built_on` names no molecular model for a continuum model with an outline of its own, yet
  `charge_case` deposits `molecular_for`'s charge under a supplied profile, and refuses a model that draws its own
  pore or supplies its mesh.
- Beside the tree and the properties the view area is 970 px at 1440 px and 810 px at 1280 px.

**D5, D6.**

- An own plugin is a folder of `web/plugins/` with its side in `suites/__init__.py:SIDES` and its suite in `OWN`,
  whose order is the bar's. `core/plugins.py:PluginSuite.group`, `app.py`'s listed suite and `web/src/wire.d.ts` hold
  `build` and `use`; `ActivityBar.tsx` draws those two.
- A suite with no kind serves its own tree, as `web/plugins/analysis/index.ts` does. `scenes.py:table` takes `keys`,
  `pick`, `groups` and `filter` and picks rows alone, so the matrix needs a view kind.
- `project.library.models()` took 16 ms and holds no description. With no source it raises `ProjectError` where the
  user's library's project file is refused; `models(source)` reads one source.
- The values the line needs are in `read_model_file(kind, path).body` where the file sets them: `physics.model` (no
  registered model has a display name), `electrolyte.species`, `concentration_M` and `trans_concentration_M`;
  `geometry.pore`, `inputs.profile`, `numerics.mesh.maxh_nm` and `size_scale`; `structure.source`, `inputs.pqr` and
  `charge.ph`, the last absent for a PQR file. `ProjectModels.new` writes a model that holds no value;
  `io/case_paths.py:schema_default` gives `epnp-ns`, a size scale of 1 and pH 7.5, and none for the species and the
  concentration, which a case requires. `poisson`'s declaration leaves the concentration in `unread`.
- A project with no study, as the user's library (`ProjectLibrary._refuse_itself`), has every model in
  `models.unused()`.
- `library.save` also writes the project's own model's `origin`, so the history records it: left in
  `frame.py:UNRECORDED`, the next undo that touches that file would be refused.
- `Rail.tsx:deleteModel` and `store.ts:Dialog`'s dialogs run `new-model`, `clone-model`, `rename-model` and
  `delete-model`.

**D7.**

- `Dialogs.tsx` holds the frame's dialogs; a plugin can only ask (`app:ask`). `workspace.embed` mounts a view kind
  outside the dock.
- `ProjectLibrary.update` compares two readings of a model by `leaves` and `_as_taken`. `library.take` returns the
  name the model has in the project; `ProjectStudies.set_value` names it in a study. `take` writes inside
  `api/project/transfer.py:importing`, whose clean-up removes each file written where an error leaves it; the server
  records a write refused after it wrote as a step (`app.py:_write`).
- Study setup's three lists are `suites/study.py:_Form._model_fields`; its *Continuation* section holds
  `_continuation`'s field, and `gui/workbench/forms.py:FormNote` takes `actions`.

**D8.**

- `Properties.tsx` draws the head, the form and the footer. `gui/web/builds.py:RowState` and `Rail.tsx:GLYPHS` hold
  five states.
- `suites/study.py:run_state` gives a run's state; `runs.staleness` gives `changes`, `sets` and `missing`. On
  `solved`, `runs.stale` took 43 ms, one `models.impact` 50 ms and `models.unused` 4 ms; `FrameSide._once` keeps a
  read for 3 s.
- `suites/molecular.py:_unlinked`, which the suite's writes call, refuses a PQR model (`PQR_HELD`), a model with no
  structure yet (`NO_STRUCTURE`) and, last, a linked variant's values (`LINKED_HELD`); `_Form.held` holds the same
  three, and `_Form.notes` says the last. `ProjectModels.set_values` writes a fork's values.
- Study's tools and scenes read again on `suites/study.py:SCENE_TOPICS`, `study:study` and `frame:queue`. A write of
  a model's file, and its undo, name the suite's topic and `suites/served.py:FILE_TOPICS`, `frame:project` among them.

**D9, D10.**

- `ProjectStudies` has no `clone`; `new` calls `ProjectFolder.free_name` first, and `_checked_study` writes a study
  only once it reads as a case. `gui/web/runs.py:sweep_file` names a sweep's file, whose `name` and `base` both name
  its study: `ProjectRuns.sweeps` finds a study's sweeps by the plan's `name`, written from that key.
- `pipeline/checks.py:_check_strategy` refuses a strategy `physics/registry.py:declaration(model).strategies` lacks;
  `pnp`, `pb`, `pb-linear` and `poisson` admit `none` alone, `epnp-ns` and `pnp-ns` it and the default ladder, the
  schema's default.
- `gui/web/study.py:record_quantities` gives a record's current with its unit.
- `core/paths.py:library_root` reads the variable, then `config_root() / "library"`. `gui/web/settings.py` holds
  `SETTINGS_FILENAME`; `frame.py:SettingView` has no reason a setting is held.

**D11.** `gui/web/states.py:boot` builds `solved`, one study with three finished runs, two of them its sweep's points,
in 15 to 28 s; it stands outside `STATES`. `tests/gui/gui_server.py:fixture_project` shares one build between workers.
The state `shared` was grown from it by a script in 0.04 s, with no solve; its first continuum model reads its own
profile under a PQR molecular model, and `cylinder-2nm` draws its own pore. `tests/tier1/api/test_project_library.py`
builds its projects with `_tube` and `_saved`, and its `shelf` sets `$NANOPNP_LIBRARY`.

### Implementation details

**Item 1.** `ProjectLibrary.differences(kind, name, other, *, source="project")` returns `(path, value, other's)` for
each path of the two merged bodies' leaves that differs, an absent one as `schema default`, `other` read from
`source`. `ProjectStudies.clone(study, name)` calls `free_name("study", name)` first, writes the study through
`_checked_study`, then the sweep with its `name` and `base` the clone's; an error after the first write, the saving of
the index among them, removes the study and puts back whatever stood at the sweep's path. A sweep left under the new
name goes where the source has none. `ProjectStudies.ladder_off(name, physics=None)` says whether a study sets `none`
under a model that admits the default ladder. `ProjectLibrary.take` gains `study=`, which names the taken
model in that study before `importing` leaves, so that a study's refusal removes the copy; `Project` hands the library
its `studies`. `new` and `set_value("models.physics", …)` write `numerics.continuation: none` where the study sets
none and the default ladder is not among the strategies; no key is removed on a later change of model. `library_root`
reads the setting with `yaml` in `core/paths.py`, where `SETTINGS_FILENAME` moves.

**Item 2.** `app:dialog {kind, subject, title}` opens the host's modal and embeds the view kind in it; the view closes
it with `app:dialog-close`. `SettingView` gains `held`, a sentence or None, and `Settings.tsx` draws the field fixed
under it, as `library_folder` is while `$NANOPNP_LIBRARY` is set. `shared` is grown from `solved` by the library's
calls alone: `second`, over the first study's physics model, a new molecular model `blank` and the preset
`cylinder-2nm`, taken; `third`, over the first's molecular and continuum models and a physics fork `nacl-fork` at 0.5
M; and `spare`, a physics model no study names. `solved` already holds the first study's sweep. The frame's reads:

| Read | Answer |
|---|---|
| `tree` | `{project, studies: [{name, refused, models: {kind: {name, item, fork, users}}, runs, sweep}], unused}`; `item` None for a model outside the project. Every study of the index is listed; `users` and `unused` are None where their read raises, and `unused` where the project holds no study |
| `marks` | `{models: {item: {studies, runs}}, studies: {name: {stale, headline, tip}}}`; a study whose runs do not read is left out, and a model whose read raises |

**Item 3.** `gui/web/library.py:what_it_is(project, kind, path, look)`, numbers by `Look.text`, an absent value read
at `schema_default`:

| Model | Line |
|---|---|
| Physics | `ePNP-NS, NaCl, 0.15 M`; two reservoirs `0.15 M cis, 1 M trans`; no species set `ePNP-NS, salt not set`; a concentration the model's declaration leaves unread is left out. The titles are `ePNP-NS`, `PNP-NS`, `PNP`, `Poisson-Boltzmann`, `linear Poisson-Boltzmann` and `Poisson`; another registered name stands as it is. A salt is its cation and anion without charges, else its ions listed |
| Continuum | `built on <molecular model>` (`built_on`), `own pore, <shape>, <radius>`, `own profile, <file>` or `no outline yet`; then `mesh <maxh> nm`, else `mesh size × <scale>` |
| Molecular | `<structure file>, pH <value>`; `<structure file>, no charge`; `<file>, a PQR file`; `no structure` |
| Fork | `fork of <source>, <n> values changed` |

The equations' titles are `ModelDeclaration.title`, since `gui/` may name no case value (IF-09). The
frame gains `open-library` too, which makes the folder where missing, and `gui/workbench/held.py` holds what a rename
or a deletion moves beside a model's file.

`suites/library.py:LibrarySide` serves the reads `tree`, `models`, `matrix`, `choices` (the chooser's sources and
models), `differences` and `form`, and the writes `pick`, `act`, `use`, `tidy`, `take-update` and `assign`; the frame
gains `clone-study` and `fork-for-study`. Each source is read alone, by `models(source)`: one that raises stands with
its refusal's sentence and no model. `use {study, kind, source, name}` is `take(…, study=)`, or `set_value` for the
project's own model. `differences` also answers `ladder_off`, true where the study sets `numerics.continuation: none`
and the candidate admits the default ladder; the chooser then says "Continuation stays off for this study." The form's
rows are what the model is, what it is built on, who uses it, its changed values, its
source and version, and its file. Its actions are *Open in* its suite (primary), *Use in study* beside a choice of
study, *Clone*, *Rename*, *Fork*, *Send back* (asked with its values, studies and runs), *Save to my library*, *Take
into the project* and *Delete…*. *State* is `in use`, `unused` or `update offered`, and for a model of another source
`taken` where the project holds one from it, else blank. *Source* is `this project`, with `from <source>, version <n>`
for a taken one, or the source and version. *Unused* and *In use* filter the project's own. *This project*'s form
makes a model of each kind, *My library*'s holds *Open my library*, which makes it empty where missing, *Unused*'s
lists the unused models, ticked, over *Tidy unused*, and *Updates*' lists each offered model's rows, ticked, with the
value here, as taken and there. Where `tree`'s `unused` is None, *Unused*, *State* and the foot show no count and
`tidy` refuses, saying that the project holds no study, or which file does not read. The matrix is studies across,
the project's models down by kind; a dot pressed asks "Use <model> in <study> instead of <other>?".

**Item 4.** The chooser is 900 px wide, or the window less 48 px, its columns 160 px, 300 px and the rest, each
scrolling alone; the model in use is marked and not offered. The primary button reads *Use* for a model of the
project. *Matrix* and the chooser are `library:matrix` and `library:chooser`. `library:choose {study, kind}` opens the
chooser from anywhere, for item 8's *Change…*. The naming dialogs answer a command given `answer: true` with the item
made, so that a clone or a renamed model stays picked in the Library.

**Item 6.** The foot's count shows the Library's *Unused*. Meso's `density` and `outline` stand before Continuum's
tools, and Study's as `setup`, `sweep` and `runs`. `store.ts` gains `study`, `shown` (the last tool by item) and
`trail`, kept in the tab by the project's root. A place is `{suite, study, item, tool}`, pushed when any of the four
changes by whatever route and not by `app:back`; a place whose item is gone is skipped. A model's and a study's row
take `changed` and `refused` from `project.items`; `changedOnly` hides a model's row with no changed value, and a
study with none and no model row left. The selected model that stands under no study of `tree` has a row above the
foot's count, under *In no study*, with its suite's tool rows, until the selection moves; `select_item` runs
`app:show-item` where no row stands. VER-116 (q) then makes its model in the Library and opens it in its suite, and
VER-106 (h) reads the saved variant's row at the foot. Selecting an item of another study unfolds that study; a model
in several studies keeps the open one. A name too long for its row is cut at its end, whole in its tooltip
(REV-p961-3). A model's row's menu holds *Change…*, *Fork for this study* and *Show in
Library*; a study's holds *Clone study*. *Results* shows Analysis. A model outside the project is named by its file,
with no tool row.

As built, `web/src/frame/places.ts` holds the places, the trail and the study unfolded, and `RowStates.tsx` holds the
rows' states. The tool last shown for an item leaves out *Charge map*, which stands for the pair. The project's name
heads the tree and holds the + of *New study*; a study's headline stands under its name. A model is cloned, renamed
and deleted in the Library or by command, so a model's row in the tree offers none of the three. Three commands serve
the rows: `study:open` (item 8 replaces it), `library:show` (a model, or a node of the Library's tree) and
`app:clone-study`.

**Item 7.** `StudySide.map(context, study="")` answers `{stages, columns: [{study, headline, open}], cells: [{id,
stage, first, span, item, title, line, state, word, link, fork, tools, question, change, downstream}], topics,
context}`. The stages are Molecular model, Continuum model, Charge map, Physics model, Setup, Runs and Results. A
model is downstream-linked thus: a molecular model to the continuum models built on it, and to its studies' Charge
map unless the study's continuum model draws its own pore or supplies its mesh; a continuum model to its studies'
Charge map; every model to its studies' Setup, Runs and Results. States are each suite's own `states`, called by the
side. `SCENE_TOPICS` gains `frame:project`, and `topics` are those.

As built, `gui/web/map.py:ProjectMap` works out the columns and the cells. A column carries its headline's tooltip in
place of `open`, because the study unfolded is the tab's own and the front end reads it there. A model reaches the
linked forks that follow it and their studies too, and a not-run study's Runs cell carries `held`, why it cannot run.

**Item 8.** *Solve* and each output are chips of Setup's cell. A model's cell holds *Change…*, the map's head *New
study*, a study's head *Clone study*, and a not-run study's Runs cell *Run*. A column is 200 px wide, the stage names'
110 px and `position: sticky; left: 0`. The map is a CSS grid of buttons, reached by Tab and moved in by arrow keys.
The root row shows Study and brings `study:map` with no study forward, opening it where Study's arrangement lacks it.
A page that starts with no place kept for the project's root does the same once its layout is restored; a reload
keeps its own. `_Form`'s *Continuation* section carries the note `ladder-off`, a warning, "Continuation is off for
this study.", with the action `ladder-on`, *Turn the ladder on*, wherever the study sets `none` and its physics model
admits the default ladder; the tool's write removes the study's key for it, by `set_value`.

As built, `study:project-map` opens the map and stands in the palette, and `study:charge-map`, in `charge.ts`, takes
the place of `study:open`; `app:open-study` gives the map the study unfolded. A model's name in a cell shows its
kind's own suite, and each tool in the cell shows its own. The studies' heads stay at the top as the map scrolls down.
Study setup's three models are rows with *Change…*, which `app:show-field` focuses. A new tab selects the study the tree unfolds
where its layout selects none.

**Item 10.** `Properties.tsx` draws the note between head and form from `marks`, for any item that is a model; it is
absent where one study uses the model. The stale glyph is ↻, in `--warn`. Its tooltip names the first change,
"<model>: <label> was <recorded>, now <now>", and counts the rest. Runs' row and *Runs* read again on `frame:project`
(item 7). Of `_unlinked` and `_Form.held` the linked branch alone goes, with `LINKED_HELD` and the note `linked`; the
PQR and no-structure guards stay. The fork's form says which values are its own. Analysis' tree of results marks a
stale run as *Runs* does, and Study's *Overview* no longer calls such a run solved without the mark (REV-p961-3).

As built, `gui/workbench/outdated.py`, which `main` gained first with pull request 975, holds the one answer and
`stale_words` its one wording: a list waits 0.1 s at most, a watch reads the rest and names `study:stale`, and a
parameter set or another file a run read is watched beside the models. The package's own mark, built apart, went at the
rebase; its map's cell and count, its amber notes and its values in words stay. The word in the tree and on the map is
"out of date", the first change in its tooltip; *Runs* draws "solved ↻", why in the row's tooltip, and *Overview*,
*Picked run* and Analysis' form of a run say it in a note. A node of a suite's tree takes `stale`, drawn beside its
mark. The shared note offers the fork to the
study unfolded, where it names the model itself, and shows the fork at the same tool. `served.py:Fork` says a fork's own
values, and beside each the source's in place of the default, in Molecular, Physics and Continuum alike. A fork over a
source that leaves out a chain holds every chain as its own value.

As built, `.claude/scripts/gui/library.states.json` is new and the other suites' states files name rows by
`app:show-tool`, `app:show-item` and type-ahead, no longer by the old tree's selectors; the states that need an edited
or a switched project have servers of their own. The kit and the criteria's walk found four faults, fixed with the item: a map column's
accessible name left out the text it shows; the project tree's rows lay under its foot, below the target size, so the
rows now scroll in `np-RailScroll` above the foot; a row's menu drew a white ground on the selected row; and the
chooser's three columns ran out of a 320 px window, so they stack below 640 px. The map's *Runs* cell counts the
study's own runs out of date, no longer its sweep's points too.

The author ruled on item 12's digest while item 11 was built. Offered the package's pull request as soon as the
screens are ready, with the review and CI run while they mark, and a round of about six cards on the project tree, the
map, the Library's table, the *Change…* window, the ladder's note and the out-of-date marks, they answered: "Yes, run
review and CI while I mark, about 6 cards". The marks are collected and applied before the merge, and item 12 is
ticked then.

### Work items

- [x] 1. `api/project/{library,studies,__init__}.py`, `core/paths.py`, `gui/web/settings.py`; §5.3.5's NOTEs
  (D7, D9, D10); done when VER-120 (a) and (b) in `tests/tier1/api/test_project_library.py` pass. **Executor:** main
- [x] 2. The seams: `builds.py:RowState`, `Rail.tsx:GLYPHS`, the two `workbench-api.d.ts`, `PluginSuite.group`,
  `app:dialog`, `SettingView.held`, `states.py`'s `shared`, the reads `tree` and `marks`; §5.3.5's, §5.5's and
  ADR-004's NOTEs (D1, D5, D7, D8, D10, D11); done when VER-120 (c) in `tests/tier1/gui/test_gui_library_side.py` and
  `test_gui_plugin_side.py` pass. **Executor:** main
- [x] 3. `gui/web/library.py`, `suites/library.py`, the frame's two writes (D5 to D7); done when VER-120 (e) and (f)
  in `test_gui_library_side.py` pass. **Executor:** main
- [x] 4. `web/plugins/library/` with its matrix and chooser, `ActivityBar.tsx`, `suites.ts:place` (D5 to D7); done
  when VER-120 (l), and (k) opened by command, in `tests/gui/suites/test_gui_library.py` and
  `tests/gui/frame/test_gui_plugins.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `Rail.tsx`, `store.ts`, `commands.ts`, `TitleBar.tsx`, `gui_states.py`, `tests/gui/gui_molecular.py` and the
  tests naming the old heads; VER-78 (a), VER-102, VER-106 (h), VER-116 (q) (D1, D2); done when VER-120 (i) in
  `tests/gui/frame/test_gui_tree.py`, `tests/gui/states/`, `tests/gui/frame/` and `tests/gui/suites/` pass.
  **Executor:** main
- [x] 7. `gui/web/study.py`, `suites/study.py:map` beside `graph`, `SCENE_TOPICS` (D3, D4, D8); done when VER-120 (d) in
  `tests/tier1/gui/test_gui_study_side.py` passes. **Executor:** main
- [x] 8. `web/plugins/study/map.ts` in place of `graph.ts` and both `graph`s, `study.css`, `main.tsx`, `_model_fields`
  replaced by *Change…*, the note `ladder-off`; VER-108 (b) and (f) (D3, D4, D7, D9); done when VER-120 (j) and (k) in
  `test_gui_tree.py` and `test_gui_library.py`, and `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 9. Compaction checkpoint. **Executor:** main
- [x] 10. `Properties.tsx`, `suites/study.py:run_state` and *Runs*, `suites/molecular.py`, Analysis' run rows (D8;
  REV-p961-3); done when VER-120 (g)
  and (h) in the two side tests, (m) in `test_gui_tree.py`, `tests/tier1/gui/test_gui_molecular_side.py` and the
  land's push gate pass. **Executor:** main
- [x] 11. `docs/guide/workbench.md`, `docs/guide/plugins.md`, `docs/design/workbench.md`'s areas and tools,
  `changelog.d/wp8.32.md`, the digest's states `.claude/scripts/gui/{library,study,frame,molecular}.states.json`; done
  when the code and review say so. **Executor:** main
- [x] 12. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main

### Verification

Oracles: the library's own reads, files' bytes and lists written by hand; the one tolerance, 10⁻¹² relative, is
criterion 24's. Each file runs as `uv run pytest <file>`, the browser's after `uv run just web`. (a) and (b) build
their projects with the file's `_tube`, `_saved` and `shelf`, a sweep's file written by hand; a study refuses a taken
model as `tests/tier1/api/test_project_stale.py`'s models form no case. Side tests boot `shared` once a module; (d)
makes its continuum model with no value, and (e) its project with no study and its library's refused project file.
The browser's take a copy of one build; (k) sets `none` in Study setup first. VER-120's row lists each assertion.

| Test file | Tier | Identifiers |
|---|---|---|
| `tests/tier1/api/test_project_library.py` | 1 | VER-120 (a), (b) |
| `tests/tier1/gui/test_gui_library_side.py`, new | 1 | VER-120 (c), (e), (f), (g) |
| `tests/tier1/gui/test_gui_study_side.py` | 1 | VER-120 (d), (h) |
| `tests/gui/frame/test_gui_tree.py`, new | browser | VER-120 (i), (j), (m) |
| `tests/gui/suites/test_gui_library.py`, new | browser | VER-120 (k), (l) |
| `tests/gui/states/` | browser | VER-78 (a) |
| `tests/gui/frame/test_gui_frame_robust.py` | browser | VER-102 |
| `tests/gui/suites/test_gui_study.py` | browser | VER-108 (b), (f) |
| `tests/gui/suites/test_gui_molecular.py` | browser | VER-106 (h), VER-116 (q) |

### Out of scope

- *Run all not run*, Runs and Outputs: WP8.28.
- The first study from a dropped structure: WP8.17.
- The map's speed: WP8.15.
- A picture, title or note of a model, and a source in another project: the project's re-plan.
- A run whose study has since named another model (REV-8.31-1): the author's.

### Open questions

None.
