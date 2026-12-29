# WP8.19 — The close of Phase 8: the open items fixed, every mark measured again, the end-of-phase report and v0.9.0

**Status: delivered, 27 December 2026.**

*Delivered.* A stack of four. Parts 1 to 3 fix 42 of the 56 open review items in the library, the page and the tooling,
with the leads each verified first; the other fourteen are closed or carried (RUL-8.19-1, RUL-8.19-4). Part 4 measures
every mark again, and all hold: K1 to K4 and K11, the speed marks, C3, the bytes and the widths, in
[the audit](../../design/audit/wp8.19.json), with its walks of [the criteria](../../design/audit/wp8.19-criteria.md)
and [the ledger](../../design/audit/wp8.19-ledger.md). Criterion 7 is met on a Tesla T4 (REV-258). One miss of K3, a
residue taken wrongly, was a fault of the workbench, found and fixed (REV-8.19-7). The *End-of-phase report* is in
[the phase plan](phase-8-the-workbench-rebuilt.md#end-of-phase-report). *Live:* the phase plan's WP8.19 entry holds the
constraints. *Left to the ship:* the three platforms, QR-07's whole solve, the fold, `CITATION.cff`, and v0.9.0's wheel in
the three install pages. *Verified by* VER-45, VER-48, VER-78, VER-102, VER-111 to VER-126 where the fixes reach them.

*Planned* 26 December 2026. Written by Fable 5.2 at high effort, for the package's signals,
under `/np-carry`: one planning helper on that model, resumed over four rounds of the author's answers; the review's
fixes by Opus 5.6 at high, the author's choice ([the review](../../code_reviews/wp8.19.md)); the build's and the
ship's helpers on the models their files set. Lanes where they pay and a stack of linked pull requests, by
the author. Grounded on `4dd6cbfe` (after WP8.18's merge, `v0.9.0-alpha.30`) and, for the fixes, on `7a0ae4c`.
Inherits RUL-P7.1-5, RUL-P7.1-8, RUL-P8.1-8, RUL-P8.2-9, RUL-P8.3-7, RUL-P8.4-1, RUL-P8.4-13, RUL-8.15-1,
RUL-8.15-4, RUL-8.16-15, RUL-8.16-16 and §8.4.6; its own rulings are
[RUL-8.19-1 to RUL-8.19-8](../../../specification/history/wp8.19-the-close.md).

The [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.19 entry, its 24 criteria and its *End-of-phase report*
set this scope, as the author's rulings at this plan widened it; `SPECIFICATION.md` governs, and where it and this
plan disagree this plan is wrong. Identifiers are pointers into it.

## In brief

**What changes.** Phase 8 closes and version 0.9.0 is released. First, 42 of the 56 open review items are fixed.
You will notice these most: a saved figure follows your Charge colours setting; a difference between two runs
offers the linear and the symmetric logarithmic scale only, and draws its contours, arrows and streamlines; a
structure can be fetched as a biological assembly, or from the OPM database with the membrane's place kept;
Prepare keeps every chain of an assembly; a notebook server no longer outlives a killed workbench. Every screen
and every speed is then measured again, and the end-of-phase report is written.

**Cost.** About six sessions and 45 to 55 agent hours, in four linked pull requests. About 20 touches of yours:
four merges, one look at three screens drawn in two variants each, one question on how Prepare treats a file from
OPM, your word that your other Colab session has ended, and one pull request to send to the dock library's
project.

**What could go wrong.** About 45 changes land shortly before a release; each has its test, and every mark is
measured after them all. No terms were found for OPM's files, and their address may move; a failed fetch says so.
The one attempt at the graphics card may be refused again; the report then says that the card's speed is not
measured. Five fixes change designs that you ruled earlier; the first two pull requests name them.

**Your call.** Will you approve this plan by merging its pull request?
*Recommendation:* yes: every choice in it is one you made in the four rounds.

Measured (claude/loving-ride-9az0rw-part4), against an estimate of about 6 sessions, 45 to 55 agent hours and about 20
touches: 3 sessions, 63 sub-agents, 17.5 agent hours, 16 touches; claude-fable-5-2 0.30 M out, 32 M cached,
claude-opus-5-6 2.17 M out, 390 M cached, claude-sonnet-5-6 0.66 M out, 122 M cached. The log reaches `bdac41e88`, so
what followed is not in it.

## Execution brief

Scope: 42 of the 56 open review items fixed, in the library, the page and the tooling; the other fourteen closed
with no change or carried; each open decision resolved or carried; each mark run again on the close's own tree,
after the fixes; one attempt at the card's measure; the *End-of-phase report*; and the records that
`/np-ship phase 8` then folds into `v0.9.0`. Depends on WP8.01 to WP8.18 and WP8.20 to WP8.32, all merged.
Pointers: QR-08, QR-13, QR-16, RSK-15, RSK-20, §8.1's Phase 8 gate, §8.4.1, §8.4.6, VER-45, VER-78.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1. The 56 open review items** | The author's rule: "I would like to fix all those that do not have a clear match with an existing phase or work package, and can be fixed already (i.e., don't have any hard prerequisites which have not been implemented yet)." As read and confirmed: 42 are fixed here, the four among them that need one choice or one look at a drawn screen (REV-8.16-5, REV-8.26-1, REV-8.32-3, REV-p888-1); five wait for the project's re-plan, because each opens with a design round (REV-8.12-7, REV-8.14-3, REV-8.16-4, REV-8.24-3, REV-8.26-2); five are closed with no change, as their reviewers advise; four are carried by a phase's match or a prerequisite that is not built. *Implementation details* gives each item's fix | §8.4.6; `np-ship/phase.md`, step 3. Ruled by the author (RUL-8.19-1, RUL-8.19-4) |
| **D2. Delivery** | a stack: part 1 (items 1 to 28: the library's and the server's fixes), part 2 (items 29 to 40: the page's fixes), part 3 (items 41 to 47: the tooling of tests and sessions), part 4 (items 48 to 60: the close, with two findings of part 1's review fixed first, the measurements, the card's attempt, the two walks, the report and the records), bottom to top | About 45 changes cannot be read in one pull request, and one failing fix would hold the release; the changelog note, the report and the stream's page are part 4's (`stack.md`, rule 6). Ruled by the author (RUL-8.19-5; RUL-p986-1) |
| **D3. Criterion 7, the speed on a graphics card** | One attempt during the close: once the author says that their other Colab session has ended, part 4 makes the second and last attempt of WP8.15's D10, by REV-258's steps, and the report holds the card's numbers or the second refusal. A miss of a line that gates on the card is D6's. It takes the chore's place. Up to three runs more may check a fix | RUL-P8.3-7; it amends RUL-8.15-5's placement. Ruled by the author (RUL-8.19-2, amended by RUL-8.19-9) |
| **D4. A positive value's colour in a saved figure** | A saved figure follows *Charge colours*: blue for a positive value by default, red where the user set it. `export_figure` and `figure` take `positive`, `"blue"` by default; the form passes the look's; `nanopnp project figure` takes `--positive blue|red`; a copied script names it in a constant | REV-p973-1's first lead. Ruled by the author (RUL-8.19-3); the argument's and the option's names decided by the plan |
| **D5. What is measured again** | Every mark that a kept script measures, on part 4's tree, after every fix, in two runs on the main checkout, in software: the audit marks (K1, K2, `cut`, `words`, K3, K11 and the view area's width) over the nine states files, and the speed and exactness marks (C1, C2, K7, P1 to P3, C3, `bytes`, `redraw`, `cold`, `control`, `big`) over the files that name them. The numbers go to `docs/design/audit/wp8.19.json`. The trial's seventeen marks and WP8.02's name their records, because the trial's screen has left the tree (criterion 1). A criterion that a kept test checks names its test, read from the land's push gate and the ship's run on three platforms | The phase plan's *End-of-phase report*; RUL-8.15-1; `np-ship/phase.md`, step 3; decided by the plan |
| **D6. A miss** | A mark that gates and misses is a fault. The close fixes it, with its test, where the fix is a small one, and measures again what the fix reaches; otherwise the build stops and the miss goes to the author before the merge. No line is argued again once its number is known. REV-8.15-2 is `fixed` where a change on the big project's map is answered within 1,000 ms at the 95th percentile, and otherwise `deferred` to the project's re-plan with its number, since its target gates nothing | RUL-P7.1-8; RUL-P8.1-8; RUL-8.15-4; settled by those rulings, the rule for REV-8.15-2 within D1's |
| **D7. The two walks** | The ledger's 125 lines are walked whole again, by four workers as WP8.16 did, into `docs/design/audit/wp8.19-ledger.md`. The criteria's walk is made whole again too: `wp8.19-criteria.md` walks WCAG 2.2's 55 A and AA criteria over every suite, the frame and the shared views, as `wp8.16-criteria.md` did, on part 4's tree and after its fixes | Criterion 14 names the close's walk of the ledger, and criterion 4 has each A and AA criterion (K4) measured by "WP8.16 and the close the whole". Decided by the plan |
| **D8. Part 1, the library and the server** | Each fix is its item's own recommendation, placed as *Implementation details* says. Where an item leaves two ways, the plan takes these: a run record that did not open, and a run whose staleness could not be read, are read again after a pause that doubles from 1 s to 60 s; a project's identity is a key of its file, written by the library when the project is made or exported, and a file without one is treated as today; a notebook server is started through a small launcher that ends it when the workbench's pipe closes, on every platform; a reproduction forgives a stage key that a library revision counter alone moved, which it proves by working the recorded key out again, reports the counter, and lets the numbers and the mesh's content hash decide; Gmsh's change of the broken-pipe signal is undone after each start, in the main thread; the fifteen leads are each verified by a failing test or a run first, and one that does not show is recorded and left | The items' recommendations; VER-124 (l), which already asks that a record which did not open is read again; RUL-p1033-1; decided by the plan |
| **D9. Part 2, the page** | Each fix as *Implementation details* says. A duplicated tab takes an identifier of its own by a mark in session storage that a tab sets while its page is loaded and clears as the page is unloaded (`pagehide`), with no message between tabs, so that no read goes out under the shared identifier. A plugin's kept values are held by project, with a second, shared store for a preference. The change to Lumino is kept as a patch file against the pinned version, applied by `patch-package`, a development dependency under the MIT licence, at each install and again at each build, which fails where the patch does not apply; the repair leaves `dock.ts`; the pull request's text is drafted, and the author sends it. The three screens with a choice (the map's column, Analysis' narrow tree, a long list in a table cell) are each drawn in two variants, shown to the author as a choice panel, and built as marked | The items' recommendations; RUL-8.16-15; RUL-P8.2-9, which allows a patch kept as a file. Decided by the plan, the three choices ruled by the author at their panel (RUL-8.19-4) |
| **D10. Part 3, the tooling** | A digest's try card plays an animated picture shot as `gallery/clips.py` shoots a gesture, which needs nothing of the gallery's host. `usage.py` gives a session's tokens by step, and a second script lists a past session's questions and hand-backs. The browser suite's scheduler is read for `load` and `worksteal` and covered where a send can fail as under `loadfile`. The unmeasured state `cut-table` and the problem of REV-8.24-1 are each looked for in a browser first, by a rule registered in *Implementation details*. REV-p822-1's second point is closed by record, its two tests being `ci` tests now, and its first by measurement: the shared context it measured no longer saves time (item 42). REV-p1058-1 sets WP8.17's and WP8.18's recorded cost beside WP8.16's baseline | The items' recommendations; decided by the plan |
| **D11. A difference's scales, the history's memory, and where a structure is fetched from** | A difference offers *Linear* and *Symmetric log* alone, and a group saved with *Log* draws its difference on *Symmetric log*. One project's undo history holds at most 1 GB or 1,000 steps, whichever is reached first; the oldest steps go first and the newest is always kept. The fetch by PDB ID takes a biological assembly from RCSB, in the command and in the workbench, and offers OPM as a second source that the user chooses, RCSB the default; Prepare gains a way to keep the height that a file came with. OPM's papers are cited wherever a file's source is named as OPM, as the author asked: the guide, the command's answer and the form. Whether the workbench keeps that height by default for a file fetched from OPM is asked at the build, before the form is built (item 24) | REV-8.16-5, REV-8.22-1, REV-8.14-1. Ruled by the author (RUL-8.19-6, RUL-8.19-7, RUL-8.19-8); the fetch's addresses, names and refusals decided by the plan |
| **D12. The records** | Each `open:` of the history's sidecars whose package has merged is dropped, a later owner kept. The phase plan's open decisions 3 and 7 read settled, and 8 and 12 carried with their owners; its WP8.19 entry is rewritten to this scope, the earlier entry kept in the phase's record. The stream's page says that the phase is closed; `docs/plans/current.md` is the ship's | `np-plan/rulings.md`, *The records of a ruling*; `np-ship/phase.md`, step 3; decided by the plan |
| **D13. The report and the release** | Part 4 fills each line of the *End-of-phase report* that runs on its tree, with its command; a line that only a record holds names its record and says so. The ship adds the three platforms, QR-07's whole solve, the fold, `CITATION.cff` and `docs/plans/current.md`; part 4's pull request is a draft until the platforms pass, macOS waived where GitHub gives no machine (RUL-8.19-11), and its merge takes `v0.9.0`. The report names `/np-plan project` as the next step, with the items carried to it | `np-ship/phase.md`, steps 3 to 5; RUL-P7.1-5; RUL-8.19-11; RUL-P8.4-13; §8.4.1; settled |
| **D14. Lanes** | lanes A (items 5 to 11) and B (items 12 to 19), joined A then B, inside part 1; every other item serial | Part 1's lane items: serial 1,120 min; in lanes 745 min, the longer lane's 730 and 15 for the start and the join; a gain of 375. Part 2 would gain under a quarter, and two of its fixes share ADR-004's text and two share `places.ts` (*Can it be split*, point 2); one split is all a plan holds (point 1). Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `4dd6cbfe`.

**D1.**

- `docs/project/review/`: 56 files read `status: open`, 39 named after a package of Phase 8 and 17 after a pull
  request. REV-258 reads `deferred` (RUL-8.15-5) and is not among them. §8.4.6 closes a phase when each item it owns
  is `fixed`, or ruled `accepted` with its later package, `deferred`, `post-1.0`, `declined` or `wontfix`.
- REV-8.32-5 asks for `--disable-lcd-text`: `tests/gui/gui_server.py:BROWSER_ARGS` holds it already.
- REV-p822-2 names three tests. VER-103 (j) and (l) are component tests over recorded answers now
  (`web/tests/views/map.test.ts`, `web/tests/views/molecule.test.ts`), and
  `tests/gui/frame/test_gui_frame.py:test_ver102_b_two_tabs_keep_their_selections_over_a_reload_and_idle_send_nothing`
  waits on `VIEWS_DRAWN` and `quiet(page)` before its idle window opens.
- REV-8.28-4: `gui/workbench/suites/study.py:LIST_TOPICS` is the `topics` of *Runs*
  and of Study's tools, and holds neither `study:run` nor `RESULTS_TOPIC`; `MAP_TOPICS` beside it, the project map's,
  holds `RESULTS_TOPIC` already. VER-122 (c) holds each recorded answer's `topics` to the live read, so the change to
  `LIST_TOPICS` moves the answers of every folder of `web/tests/answers/` that holds a Study tool.
- REV-p952-1 names four starts of Gmsh: `mesh/gmsh_backend.py:_session`, `gui/web/selftest.py:_exercise_gmsh`,
  `tests/tier1/mesh/test_mesh_gmsh.py` and `tests/tier1/mesh/test_mesh_quality.py`. The handler can be set again in
  the main thread alone.
- REV-8.15-3: `gui/web/study.py:_RECORDS` keeps `io/runs.py:held_record`'s None by the record's stamp, and
  VER-124 (k) to (r) hold what a kept answer is dropped by. REV-8.32-6: `gui/workbench/follow.py:Follow.settle` takes
  a path by its kind's topics and does not know what the write recorded. `catch_up` calls `history.py:forget` for the
  models and studies that moved: it dismisses a changed model's refusal and drops what is held of a removed one, by
  `builds.py:dismiss_held` and `held.py:move_model`, and touches no step of the history. A write's own change of a
  model does the same already.
- REV-p1078-1's first fault: `gui/web/fields.py:plain` typesets the whole message, and no rule there tells quoted
  text from the rest.

**D3.**

- RUL-8.15-5 moves the card's second and last attempt to a chore, once the author says that their other Colab
  session has ended, and leaves criterion 7 not measured. REV-258 holds the chore's steps: about 5 minutes and 0.05
  compute units, with the secret `NANOPNP_COLAB_ADC`.
- §8.1's Phase 8 gate names "the 200 ms redraw measured on a GPU (REV-258)" among the rebuild's criteria.
- In software, on the card's steps, the phase plan's Outcome of criterion 7 gives the drag at 29 ms, the zoom at
  47 ms where the empty page's takes 32, and the charge map's redraw at 122 ms at the median and 1,548 ms at the
  95th percentile, from `docs/design/audit/wp8.15.json`'s `after`.

**D4.**

- `api/project/exports.py:_palette` returns `RdBu_r` for a signed map with no colour map named, so a positive value
  is red; `tests/tier1/api/test_project_exports.py` asserts `["RdBu_r"]`.
- `plot/panels.py` draws a run's own potential and charge in `RdBu`, positive blue. On screen,
  `gui/web/analysis.py:_diverging` takes `positive`, `"blue"` by default, from the user setting `charge_colours`,
  whose default is `blue-positive` ("Positive blue, negative red").
- `api/project/exports.py:export_figure` takes no look; the form (`suites/analysis.py`), `nanopnp project figure`
  (`cli/workbench.py`) and a copied script call it through `Project.results.export_figure`.

**D5.**

- `.claude/scripts/gui/render_workbench.py:measure`: `--kit <out> --states <file>` starts the servers that the
  options ask for and runs `kit.cjs --phase frame`; `--frames <out> --states <file> [--measures <name>]` runs
  `frames.cjs --states` over the file's `measures`, or over the entry of that name in its `named_measures`. Both
  print one JSON object with `--json`, and exit 0 once measured, whether or not a mark passes. `_asked` leaves a
  file's `measures` out where `--only` names none of `c3`, `p1` and `p3`.
- The nine states files hold 227 states: `frame` 60, `molecular` 20, `meso` 21, `continuum` 14, `physics` 24,
  `study` 35, `analysis` 21, `library` 11 and `gallery/views` 21. WP8.16 measured 203.
- `measures` are named by `gallery/views` (C1, C2, K7, P2; C3, P1, P3), `physics` (C1, C2), `continuum` (C1, C2, P2,
  and `fine` for C1, C2, `control`, `bytes`, `cold`), `meso` (C1, C2, P2, `redraw`, `bytes`, `cold`; P1), `molecular`
  (P1), `analysis` (C1, C2, `bytes`, `cold`; C3, P3) and `study` (`big`): the keys of `wp8.15.json`'s `after`.
- With K1 or K2, `kit.cjs` gives each state's `view_area`, criterion 15's measure at the 1280 × 800 states.
- `exact.py points` prints the probe points; `kit.cjs --points <file> --c3 <out>` writes what the page shows;
  `exact.py check <run dir> <out>` compares the shared views' page with the fixture's run, and
  `exact.py analysis <out>` Analysis's page with its project, each within 10⁻¹².
- The fixture lies in `<git common dir>/wp8.01/fixture/`, fetched with `gh` or solved in about 36 minutes
  (`fixture.sh`); the first run on `pore` or `big` builds the project in about 12 and 17 minutes, and `big` then
  takes about 5 (`np-gui/render.md`). The speed marks run on an otherwise idle machine.
- `docs/design/trial/results/` holds the trial's records, `container.json`, `container-canvas.json`,
  `container-vtk.json`, `t4.json` and `t4-map.json`; `kit.sh` needs the trial's folder, which criterion 1 removed.
- The kept tests by criterion: 2 and 19, VER-101 and VER-113 (`tests/gui/frame/test_gui_plugins.py`,
  `tests/tier1/gui/test_gui_plugin_side.py`, `test_plugin_items.py`); 3, VER-78 (`tests/gui/states/`); 5,
  VER-102 (b) and (c) (`tests/gui/frame/test_gui_frame.py`); 9, VER-109 and VER-112
  (`tests/tier1/api/test_project_results.py`); 10, VER-126 (k) (`tests/tier1/gui/test_gui_route.py`) and VER-127 to
  VER-129 (`tests/tier1/physics/test_composition.py`, `tests/tier2/physics/test_composed_models.py`); 16, VER-103 (w)
  (`web/tests/views/molecule.test.ts`); 17, VER-111 (`tests/tier1/gui/test_gui_history.py`); 18, VER-114, VER-116 (c)
  and VER-123 (`tests/tier1/post/test_streamlines.py`, `test_results.py`, `test_datasets.py`,
  `tests/tier1/charge/test_charge_titration.py`, `tests/tier1/sweep/test_sweep_generate.py`); 20, VER-115
  (`tests/tier1/gui/test_gui_follow.py`, `test_gui_console.py`, `test_gui_notebooks.py`); 21,
  `tests/tier1/architecture/test_fixed_waits.py`; 22 and 23, VER-119 (`tests/tier1/api/test_project_forks.py`,
  `test_project_stale.py`, `test_project_library.py`); 24, VER-120 (`tests/gui/frame/test_gui_tree.py`,
  `tests/gui/suites/test_gui_library.py`). The browser suite and the `ci` tests among them run in CI alone.

**D7.**

- `docs/design/audit/wp8.16-ledger.md`: 125 lines read against the code at `d240834` by four workers on Sonnet, a
  group of sections each (§2 and §3, §4.1 to §4.3, §4.4 to §4.6, §5 and §6); 114 hold, 4 hold by a ruling, 6 were
  fixed and 1 ruled, and none is open. `audit-ledger.md`'s status line says that the close reads the walk.
- `wp8.16-criteria.md` walks WCAG 2.2's 55 A and AA criteria over the whole workbench: 40 pass, none fails, 15 are
  not applicable. `wp8.17-criteria.md` and `wp8.18-criteria.md` walk what those packages changed.

**D8 and D9, the first six fixes.**

- REV-8.17-2: `gui/web/builds.py:move_held` and `dismiss_held` walk the live `_MODELS` under `LOCK`;
  `forget_held` and `refusals` beside them take `list(...)` first, with the comment that says why.
- REV-8.29-2: `sweep/plan.py:_warnings`, its message of an axis that no warm start crosses, speaks of a coefficient
  vector, a space, an operator and Newton. `tests/tier1/sweep/test_sweep_plan.py` asserts the word `cold` of it, and
  `test_sweep_generate.py` and `test_forecast.py` filter a plan's warnings by `climb` and by the quoted axis name.
  `core/errors.py:listed` joins items in words.
- REV-8.32-2: `web/src/frame/Properties.tsx:SharedNote` writes "leaves N finished runs out of date" from
  `mark.runs`; `web/tests/frame/project.test.ts` asserts those words.
- REV-8.18-2: `Properties.tsx:useNotesSaid` calls `say` where a note is new or changed, and never where one leaves or
  where `of`, the form's tool and item, changes. The status is the pane's `<p role="status" data-said="notes">`; its
  test is
  `web/tests/frame/form.test.ts:test_ver102_o_a_note_a_write_adds_is_said_by_the_panes_status_and_the_first_draw_is_silent`.
- REV-8.16-6: `web/src/platform/workspace.ts:setActive` takes the focus from
  `[data-region="properties"] [data-follows="view"]` alone, which a tool's form is not;
  `web/tests/frame/layout.test.ts:test_ver102_q_a_number_typed_and_not_sent_goes_to_its_own_view_as_%s_is_pressed`
  is the test of a view's form.
- REV-p1078-1: `web/src/frame/Palette.tsx:settingWords` joins a setting's title, description and keywords, and
  `web/src/frame/store.ts:SettingView` carries its `unit`. `gui/workbench/suites/served.py:_open_end` formats a bound
  with `:g`; `_range_words` beside it passes the same format through `typeset`.
- REV-8.27-1: `docs/guide/workbench/physics.md` says "Each browser tab keeps its own pick, shown study, and *Show
  mesh* setting."

**D12.**

- `specification/history/`: 143 lines hold `open:` in 33 sidecars, 24 of them in `holds-now.yaml`. Those that name
  no package of Phase 8 keep a later owner, as AM2 (Phase 12), BA6 (Phase 12's close) and BC14 (`/np-plan phase 10`).
  RUL-P8.4-13 reads `open: WP8.19, then /np-plan project`; RUL-8.15-5 and RUL-P8.3-7 name the chore of REV-258, and
  RUL-8.16-15 names REV-8.16-3.
- The phase plan's *Open decisions*: rows 3 and 7 name a design round that has been held (WB-65 to WB-67 at
  WP8.04's; RUL-8.18-5 and RUL-8.18-6 at WP8.18's); row 8 waits for the author's asking (RUL-P8.3-6); row 12 is the
  re-plan's (RUL-P8.4-13). REV-273, REV-274, REV-235 and REV-237 read `accepted` or `fixed`.
- `docs/user-testing/findings.md` reads `status: closed`.

**D13.**

- `CITATION.cff`: `version: 0.8.0`. `CHANGELOG.md`: `[Unreleased]`, then `[0.8.0]`. The last tag on `main` is
  `v0.9.0-alpha.30`. `changelog.d/` holds 57 files and `knowledge/log.d/` 61, their READMEs among them.
- `.github/scripts/fold_notes.py` folds the notes and completes each folder's `index.md` of `knowledge/` and
  `specification/`, so the build runs no listing.
- `web/package.json` pins React 19.3.1, React Aria Components 1.23.0, Lumino's widgets 2.11.0, plotly.js 4.3.1 and
  vtk.js 38.2.13; Mol* and KaTeX are vendored under `web/vendor/`. `uv run just web` builds the front end into
  `src/nanopnp/gui/workbench/static/`.

**D8, the further fixes of part 1.** Read at `7a0ae4c`, by file and symbol.

- REV-8.15-3: `io/stamps.py:Stamped.__call__` keeps whatever `read` returns under the file's stamp, so
  `gui/web/study.py:record_of` keeps the `None` that `io/runs.py:held_record` returns for a record that did not open,
  until the file's stamp moves. VER-124 (l) already asks that such a record is read again. The item's second half is
  `gui/workbench/outdated.py:Outdated._read`: where `ProjectRuns.each_staleness` gives None for a run, its files or its
  study having refused, it keeps an empty `Staleness()`, which reads as not out of date, under a signature that need
  not move again.
- REV-8.17-1: `gui/workbench/frame.py:open_project` is `self.switched(context, Project.open(path))` and forgets
  nothing; `_created` alone calls `forget_project`, and before it `opened.vacate`, which stops the folder's queue and
  waits up to `VACATE_S`, 15 s, until nothing of it runs, since a solve writes into its folder until it ends; `forget`
  tells the queue to stop and does not wait. `gui/workbench/opened.py:forget` sets `self.made[root]` to a new random
  mark, in memory. `api/project/transfer.py:_write_export` copies the project file whole. `io/project.py:ProjectFile`
  forbids unknown keys and holds no identity; `PROJECT_SCHEMA` is `nanopnp/project/v0.9`, not yet released.
- REV-8.22-1: `gui/workbench/history.py` holds `LIMIT = 1000`, and `Recording` reads every tracked file before and
  after a write; `frame.py:UNRECORDED` names the writes that record no step, and the writes `workspace`, `setting`
  and `open-item` change the window's keys alone (`WINDOW_KEYS`).
- REV-8.25-1: `gui/workbench/app.py:_write_followed` holds `follow.lock` across the handler of every write but the
  console's. `suites/analysis.py`, in the write that opens a notebook, calls `self.opened.notebooks.address(...)`,
  and `notebooks.py:Notebooks.address` starts the server under its own lock and waits up to `READY_S`, 30 s. The page's
  `web/plugins/analysis/index.ts:openNotebook` opens a blank tab at the click and sends it to the `address` of the
  write's answer, `{address, file}`; `Opened.later` lets a call name topics from the pump.
- REV-8.25-2: `notebooks.py:_start` starts `marimo edit` in a session of its own on POSIX and a process group of its
  own on Windows, writes the token to its standard input and closes it, which is how Marimo's
  `--token-password-file -` learns that the token has ended. `Notebooks.stop` runs only from the
  server's lifespan (`gui/web/server.py`).
- REV-8.14-1: `structure/orient.py:orient_pore` writes the prepared file by MDAnalysis' `protein.write`, whose PDB
  chain column holds one character; `structure/ensemble.py:chain_characters` gives stage 1's export one character
  a chain. `cli/workbench.py`'s `project fetch` says "A biological assembly is not fetched", and §5.3.5 says the
  same. The workbench saves through `gui/web/molecular.py:save_prepared` and `structure/orient.py:prepared_pore`,
  which names its file by a digest of its choices, and previews by `draft_placement` and `placement`; all of them
  take `prepare_choices`' arguments from the held `Draft`. `suites/molecular.py:_save_prepared` then writes
  `structure.source.path` alone, and leaves `structure.source.chains`, which names chains of the file read before.
  `MolecularModel.record` gives None for a record that does not validate, and `raw_source` then takes the prepared
  file for the original.
- REV-8.16-2 and REV-8.16-5: `suites/analysis.py:difference` returns `_layered(drawn, (), found, results.cuts)`, no
  run passed, and `scenes.difference` gives the field no contours; `api/project/exports.py:_layers` draws the first
  run's arrows and streamlines in a saved figure. The form offers `linear`, `log` and `symlog` for every view of a
  map group, and `plot/data.py:map_scale` says that a logarithmic scale is centred on nothing; §5.3.5 says a
  difference is "centred on zero whatever the values' signs" (RUL-8.16-16).
- REV-8.28-5: `post/stage.py:_check_selection` refuses a word whose `output(word).refusal` is set, from the
  quantities' stage alone. `pipeline/checks.py:_check_outputs` is not the place: `check_document` calls it for every
  case loaded or edited, a sweep's base case and `api/sweep.py:mesh_error`'s among them, which may hold those words.
  `pipeline/run.py:run_document` is the one entry of every walk (`Session.run`, and so `nanopnp run` and a queued run;
  a sweep's point; a reproduction), and a point's case never holds the words: `sweep/plan.py` takes
  `SWEEP_ONLY_OUTPUTS` out of it.
- REV-8.31-1: `pipeline/run.py:read_run` takes the run's directory and no project folder, and `_moved_case` finds
  the project by walking up from the run's resolved place, which a linked `runs/` defeats;
  `api/project/runs.py:ProjectRuns._earlier` holds the repair for the stale check alone. Callers by the survey:
  `open_run`, `api/session.py`, `gui/render.py`, `validation/runs.py`, and `api/project/transfer.py`'s own copy.
- REV-p1001-1: `gui/web/server.py:_stop_dev` calls `worker.terminate()` once `STOP_GRACE_S` has passed;
  `gui/processes.py:end_tree` ends a tree on Windows with `taskkill /PID <pid> /T /F`. Elsewhere it signals the
  process group of a child that called `own_group`, which this worker never does, then kills the child outright; the
  item asks for the tree on Windows alone.
- REV-p1033-1: `api/reproduce.py:check_extensions` and `_keyed_by` forgive the stages that a moved extension keys;
  nothing reads `algorithm_revision` (`io/resolved.py`), `channel_axis_revision` (`structure/stage.py`) or
  `cylinder_revision` (`geometry/region.py`). The manifest holds the first alone, and `run.json` holds each stage's
  hash and no parameter. An artefact's hash is `content_hash(schema, parameters, inputs)` (`io/artefact.py`), and the
  reproduced artefact holds all three, so a recorded key can be worked out again with an earlier counter and the
  recorded hashes of its inputs. Tried on example 01, recorded, then reproduced with both of its counters raised by
  one: stages 5 and 10 gave back the recorded hash with the counter's earlier value, and stages 6 and 11 with the
  recorded inputs alone. `check_mesh` blames "A mesher that places vertices differently on
  this platform". §5.3.2's NOTE on reproduction and QR-08 say a stage's key is compared exactly.
- REV-p888-2: `api/reproduce.py:_relative` and `GAP` compare `route_agreement.relative_difference` by how far it
  moved, and every other scalar relative to itself. No example's case asks for `analyte_force`, and tier 1's
  (`tests/tier1/post/test_qoi_stage.py`) are cases that are refused. Item 27 found that no case with an analyte solves
  (REV-8.19-1), so it took the forces from `tests/tier2/physics/test_force_routes.py`'s solve.
- REV-p973-1's leads, by two surveys, each still to be shown by its test (D8): 2, a saved map ignores the group's
  scale and a sweep's range (`exports.py:_map`, `_ends`); 3 to 5, `validation/attribution.py`, `paper.py` and
  `speedup.py`; 6 and 7, `gui/web/study.py:_plan_basis` and `suites/molecular.py:structure_stamp`; 8 to 10,
  `mesh/adapter.py`, `mesh/ingest.py` and `mesh/idealised.py:write_gated_msh` with `cli/building.py`; 11 to 13,
  `cli/workbench.py:_gui`, `cli/__init__.py` and `cli/sweeping.py`, where `sweep/cluster.py` writes `--store` into
  a script that `tests/tier1/sweep/test_sweep_script.py` asserts; 14, `geometry/profile.py:_check_simple`; 15,
  `gui/web/molview.py:_table`.

**D9, the further fixes of part 2.**

- REV-8.27-1: `web/src/platform/server.ts:tab` reads the tab's identifier from session storage, which a browser
  copies into a duplicated tab. The server keys what a tab chose by it (`gui/workbench/interface.py:Context.tab`,
  `suites/physics.py`, `suites/library.py`).
- REV-8.17-3: `web/src/platform/state.ts` keeps `saved.plugins[plugin][key]` under one storage key for every
  project; `forget(own)` drops the others' values, and `web/src/frame/places.ts:dropOutlived` calls it.
  `web/src/platform/workbench.ts` gives a plugin `state.get(key)` and `state.set(key, value)`.
- REV-8.22-2: `web/src/platform/commands.ts` holds `typedIn`, the box typed in since it took the focus, and
  `leftToText` leaves a chord marked `outsideText` to it; nothing clears `typedIn` when a write commits.
- REV-8.32-1: `web/src/frame/places.ts:placeNow` makes a place of the suite, the study, the item and the tool, and
  `same` compares those four; the view in front is not among them (`store.ts:Place`).
- REV-8.16-3: `web/src/platform/dock.ts:PressedTabBar.handleEvent` changes Lumino's `_dragData` on the move that
  begins a drag. The repository holds no patch of a dependency and no tool that applies one; `just web` installs
  by `npm ci` where `package-lock.json` differs from `node_modules/.lock`, as `just web-test` does, and
  `release.yml` builds by `npm --prefix web ci` and `npm --prefix web run build`, never through `just web`. Tried on
  the published 2.11.0 in a folder of its own: the module that the bundle reads, `dist/index.es6.js`, is unminified,
  and the change is a patch of 53 lines over six places. `patch-package` 8.0.1 as the `postinstall` script applies it
  at `npm ci`, passes over a package already patched, and exits 0 on a patch that does not apply unless it is given
  `--error-on-fail`. VER-121 (j) was not run on it.
- REV-8.26-1: `web/plugins/views/map/furniture.ts:layout` keeps a column of at least 96 px and at most a third of
  the map. REV-8.32-3: `web/src/frame/frame.css` keeps a suite tree's labels on one line, and `rail_px` is 188.
  REV-p888-1: the same file caps a table cell's list at `20ch + 18px`, and `kit.cjs:cutBoxes` reads `input` alone.
- REV-8.24-1: the item's pointers are stale: its named test is a component test now
  (`web/tests/suites/analysis.test.ts`), and no browser test of the section exists.

> **Outcome — items 29 to 33, where the build differs.** The tab's id moved into a module of its own,
> `web/src/platform/tab.ts`, so that a test can load it as a second page does. The frame keeps its places and the route
> in `state.shared`, by the project's folder itself, and the example plugin's list and Comment Mode's session are
> preferences too. REV-8.16-6's number was lost; a Ctrl+Alt chord is left to the box (WB-70), so the fault needed the
> user's own key, or macOS.

**D10, the fixes of part 3.**

- REV-8.28-2: `gallery/views.states.json` runs the macro `map-and-cut` for two states on one server, and the
  second `workspace:split-right` is refused. REV-8.28-7: `tests/conftest.py:_EndedTestRunsOnce` subclasses
  `LoadFileScheduling` and acts for `loadfile` alone; CI's browser legs run `worksteal` (`ci.yml`).
- REV-p782-1: `gallery/clips.py` already shoots animated PNG files into `clips.json`; `digest.py:KINDS` and
  `digest.tpl.html` hold the try card. REV-p822-1: `tests/gui/conftest.py` opens a context a test, and
  `.claude/rules/tests.md` holds the rule on contexts; the item's two 2WCD tests are in `tests/ci_tests.txt` now.
- REV-p927-1, REV-p927-2 and REV-p1058-1: `.claude/scripts/usage.py` holds `measure`, `_entry`, `_main_summary`
  and `_page_events`, and `--summary [<branch>]` reads `.claude/measures/<branch>/*.jsonl`. WP8.16's baseline is in
  REV-p1058-1: 4 sessions, 31 sub-agents, 12.7 agent hours, 18 touches.

**D11.** The first two choices rest on the lines above: the form's three scales and RUL-8.16-16; `LIMIT` and
WP8.22's D8. For the fetch:

- `structure/fetch.py:fetch_structure` asks `<server>/<ID>.<form>.gz`, the server `$NANOPNP_STRUCTURE_SERVER` or
  RCSB's (`core/paths.py`), and refuses an answer that is not a gzip file. `orient_pore` places the registration
  residues' centroid at `centroid_z_nm`, so it does not keep the height that a file came with; it keeps the
  atoms of `select_atoms("protein")` alone. `api/project/inputs.py:fetch` and
  `gui/workbench/suites/molecular.py:_fetch` call the fetch, the second only where the setting `fetch_structures`
  is on; `cli/building.py` holds `nanopnp prepare`.
- OPM's files, fetched by this session on 26 December 2026. `https://biomembhub.org/shared/opm-assets/pdb/2wcd.pdb`
  answers 200 with a plain PDB file of 2,485,323 bytes, the same bytes as
  `https://opm-assets.storage.googleapis.com/pdb/2wcd.pdb`; `1ubq.pdb` answers 404. The file of 2WCD holds one
  dodecamer, chains A to L, no water, and 3,834 atoms of the residue `DUM` in two planes at z = ±15.4 Å. Its 3,420
  C-alpha atoms are residues 8 to 292, with their centroid at (0.00, 0.01, 56.96) Å. `1uun.pdb` holds the octamer,
  chains A to H, 380 waters, and planes at ±20.35 Å.
- OPM's site, by its own script (`https://opm.phar.umich.edu/main.js`, read as text; the pages are drawn by it and
  were not rendered). The script names a file as `https://biomembhub.org/shared/opm-assets/pdb/<id>.pdb` and its
  interface as `https://opm-back.cc.lehigh.edu/opm-backend`.
- OPM's interface. The author wrote: "they do have a public API HTTPS endpoint at
  https://opm.phar.umich.edu/download", and then: "The API is also described in this json file:
  https://opm.phar.umich.edu/swagger-opm-api.json". The script draws the page `/download` from that file, a Swagger
  2.0 description of the "OPM Data API" 1.1.0, read whole on 26 December 2026 (SHA-256 `70a4e17d…`). It names the
  host above and gives records alone: no path of it returns a structure file or names a file's address, so the
  script stays the only source of that. An entry is looked up by `/primary_structures/pdbid/<id>`, with the ID in
  lower case: `2wcd` answers one record, with `thickness` 30.8, `thicknesserror` 0.7, `tilt` 0 and
  `structure_subunits_count` 12, where `2WCD` and `1ubq` answer 404.
- OPM's terms. The description's `info` gives the interface's licence as Apache 2.0. It states no terms of use, no
  limit and no request to cite, and it does not speak of the files. No terms for the files were found in it or in
  the script's own text.
- The papers that the site asks to be cited, from the same script, each DOI checked against Crossref's record: for
  the database, Lomize, Pogozheva, Joo, Mosberg and Lomize, *Nucleic Acids Res.* 40, D370–D376 (2012),
  10.1093/nar/gkr703; for the method, Lomize, Pogozheva, Lomize and Mosberg, *Protein Sci.* 15, 1318–1333 (2006),
  10.1110/ps.062126106, and Lomize, Pogozheva and Mosberg, *J. Chem. Inf. Model.* 51, 930–946 (2011),
  10.1021/ci200020k; for its new version, Lomize, Todd and Pogozheva, *Protein Sci.* 31, 209–220 (2022),
  10.1002/pro.4219.
- The validated height of ClyA's centroid above the bilayer's centre is 5.6553 nm (`validation/geometry.py`), and
  the author's own `2wcd.pdb` holds 12 × 285 C-alpha atoms at 57.0 Å
  (`knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md`).
- By a researcher's report, resting on its quoted passages alone: OPM holds about 14,000 membrane proteins, chosen
  as representative entries; one designed pore gave 404; a file is the biological unit, one for each entry. The
  frame was read at item 22 in the paper of PPM 3.0 itself: "the origin of the coordinates corresponds to the center
  of the lipid bilayer. Z axis coincides with the membrane normal; atoms with a positive sign for its Z coordinate are
  arranged in the outer leaflet".
- Item 22 looked on OPM's site for a licence of the files, as the author's "Not sure" left it: the whole text of the
  site's script and the interface's description speak of Apache 2.0 for the interface alone, and the two files read
  carry no terms. The guide says so.

**D14.** `tests/tier1/gui/test_gui_frame_side.py` holds the tests of `builds.py:move_held`, so REV-8.17-2 goes
with REV-8.17-1 in lane B. `web/tests/answers/*/settings.json` hold `store_cap_gb`, so REV-p1078-1 moves recorded
answers and runs after the join, with REV-8.28-4. The estimates, in minutes, from this phase's fixes of like size:
lane A 390 (items 5 to 11), lane B 730 (items 12 to 19), after the review moved the check of `outputs:` to lane B and
lead 13 to a serial item, and gave lane B `outdated.py` and the page's side of a notebook.

### Implementation details

**The 56 review items (D1).** *Part* is the stack's part that fixes the item; the status is written in part 4
unless the fix's own commit writes it. A fix that changes specified behaviour amends its clause in the fix's
commit.

| Item | Part | What the package does |
|---|---|---|
| REV-8.14-1 | 1 | `orient_pore` gives each chain of a prepared file one character by `chain_characters`, the record keeps the map, and a save in the workbench writes the model's `chains` in the new names; §5.3.5 says so. The names, the fetch and the kept height as *The fetch and Prepare* says, below |
| REV-8.15-3 | 1 | Both halves. A run record that did not open is not kept by `Stamped`: `record_of` reads it again once a pause has passed, 1 s doubling to 60 s a run, and at once where its stamp moves. `Outdated` does the same with a run for which `each_staleness` gave None, or whose answer holds a refusal, and shows the last whole answer meanwhile. One helper in `io/stamps.py` keeps the pauses by path, with a clock that a test sets. VER-124 (l) names the pause and both |
| REV-8.16-2 | 1 | A difference draws its own contours, and its first run's arrows and streamlines as the saved figure does; the form leaves *Mesh* out for *Difference* and *Relative difference* |
| REV-8.16-5 | 1 | *Difference* and *Relative difference* offer `linear` and `symlog` alone. A group whose saved scale is `log` draws these two views on `symlog`, on the screen and in a saved figure, and the form shows it. §5.3.5 keeps RUL-8.16-16's sentence with no exception, and the guide's page on Analysis says which scales a difference has |
| REV-8.17-1 | 1 | `ProjectFile` gains the key `identity`, a random hexadecimal string that `api/project/folder.py:create_folder` writes when a project is made, and that `transfer.py:_write_export` writes anew in an export, which is a project of its own. Where the folder's identity is not the one that the server last held for it, `open_project` calls `opened.vacate` and then `forget_project`, as `_created` does, so that no solve of the earlier project writes into this one; where that solve does not end within `VACATE_S` the opening is refused, in words that fit an opening as well as a making. A file without the key is opened as today and keeps none. §5.3.5 and RUL-8.17-7's NOTE say so |
| REV-8.17-2 | 1 | `builds.py:move_held` and `dismiss_held` walk copies taken under the lock |
| REV-8.22-1 | 1 | The writes that change the window's keys alone record nothing and read no file; the history holds at most `BYTES_LIMIT`, 10⁹ bytes, each step counted by the bytes of the files it keeps before and after; the oldest steps go first and the newest is always kept. VER-111 and the guide's sentence on the history's limits name both bounds |
| REV-8.25-1 | 1 | The write saves the notebook and answers; a thread starts the server, and the page asks for the address by a read, as *The notebook server* says, below. VER-115 names it |
| REV-8.25-2 | 1 | `marimo edit` runs under a launcher of the package, `python -m nanopnp.gui.workbench.notebook_launcher`, which ends Marimo's tree and itself when the workbench's pipe closes, as *The notebook server* says, below. ADR-004's NOTE on notebooks says so |
| REV-8.28-4 | 1 | `suites/study.py:LIST_TOPICS`, the topics of *Runs* and of Study's tools, gains `RESULTS_TOPIC`, so that *Runs* lists an outside run at once; the recorded answers are recorded again (VER-122 (c)) |
| REV-8.28-5 | 1 | `pipeline/run.py:run_document` refuses, before its first stage and where the walk reaches the quantities' stage, each word of `outputs:` whose `output(word).refusal` is set, by the stage's own check, moved from `post/stage.py` to `post/outputs.py:check_selection` and called by both. `check_document` is left as it is: a sweep's base case and `api/sweep.py:mesh_error`'s hold those words |
| REV-8.29-2 | 1 | The warning's words, below |
| REV-8.31-1 | 1 | `read_run` takes `project: Path | None`, and `_moved_case` uses it before it walks up; `ProjectRuns`, `open_run`, `Session.read`, `gui/render.py`, `validation/runs.py` and `transfer.py` pass the folder where they know it. The narrower case of a linked `store/` is tested, and fixed where the same argument reaches it |
| REV-8.32-6 | 1 | `Follow.settle` calls `history.py:forget` for each model and study whose file it takes, changed or removed, as `catch_up` does: a refusal is dismissed, and what is held of a removed one goes. A write cannot tell its own change of a file from another program's within it, so both are treated alike, which repeats what the write's own change does already. No step of the history is touched, and a build that the write started stays |
| REV-p1078-1 | 1 | `fields.py:plain` leaves text inside quotation marks as it was typed; `store_cap_gb`'s keywords gain `gb`; `served.py:_open_end` writes its bound as `range_text` does |
| REV-p1001-1 | 1 | Once the grace has passed, `_stop_dev` ends a worker by `processes.end_tree` on Windows, and by `terminate()` elsewhere, as today: that signal only asks again, and the worker's own stop then ends its notebook servers |
| REV-p1033-1 | 1 | `reproduce` forgives a stage key that a library counter alone moved, as *A moved counter* says, below: the report names the counter's two values, and the quantities and the mesh's content hash decide. `check_mesh`'s refusal also names a moved counter where one moved. §5.3.2's NOTE and QR-08 say so |
| REV-p952-1 | 1 | One helper, in `mesh/`, sets the broken-pipe signal's handler back after `gmsh.initialize`, in the main thread; the back end and the self-test call it |
| REV-p973-1 | 1 | Lead 1 by D4, lead 2 with REV-8.16-5. Leads 3 to 15 as *The leads* says, below |
| REV-p888-2 | 1 | A tier-1 case with `analyte_force` and an uncharged pore are each solved on one thread and on four, and compared as a reproduction compares. Within `1e-6`: the item is `fixed` by the record. Past it: the build hands back `ASK` with the numbers, since the remedy amends §5.3.2's NOTE |
| REV-8.16-3 | 2 | The change is kept as the patch file `web/patches/@lumino+widgets+2.11.0.patch`, over `dist/index.es6.js`. `patch-package --error-on-fail` runs as `postinstall`, so that every `npm ci` applies it, `release.yml`'s among them, and again at the head of the script `build` and of `just web-test`, so that a build or a test run on a package not patched fails. The recipes `web` and `web-test` install again where `package-lock.json` or a file of `patches/` differs from what the last install kept in `node_modules/.lock`. `dock.ts` loses its branch and `TabDrag`; VER-121 (j) holds it, and where it fails on the patch alone the repair stays and the item says why; the pull request's text is drafted for the author to send |
| REV-8.16-6 | 2 | First a component test beside VER-102 (q)'s: a number typed in a tool's form as a key brings another item's view forward. Where the number is lost, `workspace.ts:setActive` takes the focus from the whole properties pane where the item changes; where it is kept, the test stays and the item is `fixed` by it |
| REV-8.17-3 | 2 | `state.ts` keeps a plugin's values under the project's folder; `state.shared.get` and `state.shared.set` keep a preference for every project; `web/src/workbench-api.d.ts` declares both. ADR-004's *Plugins*, the guide for plugins and the changelog say that `state.get` is now by project |
| REV-8.18-2 | 2 | The pane's status is emptied when the note it said leaves the form and when the form becomes another item's or tool's, so that a note which comes back is said again; three component tests beside VER-102 (o)'s |
| REV-8.22-2 | 2 | `commands.ts` forgets `typedIn` when a write commits the box's value; WP8.22's D5, ADR-004's *Plugins* and VER-102 (t) are amended together |
| REV-8.24-1 | 2 | Looked for as the item says: on one shared server, the section's smoke test with its current on, then VER-112 (k)'s steps, reading the problem's item and message. Where it shows, it is fixed with a browser test; where three tries do not show it, the item is `wontfix` with what was run |
| REV-8.26-1, REV-8.32-3, REV-p888-1 | 2 | Each drawn in two variants and shown to the author as a choice panel; the marked one is built. For REV-p888-1 a state with an axis of eight values joins `study.states.json` |
| REV-8.27-1 | 2 | `server.ts:tab` sets a mark in session storage as the page loads, clears it on `pagehide` alone, never on `visibilitychange`, and sets it again on `pageshow`; so a tab in the background keeps its mark, and a page that finds the mark set at its load is a copy and takes a new identifier. A tab whose page ended with no `pagehide`, by a crash or the browser's discarding it, also takes a new one, and loses its picks |
| REV-8.32-1 | 2 | `Place` gains the view in front, and *Back* shows it; VER-120 (i) and WB-133 name it |
| REV-8.32-2 | 2 | The note's words, below |
| REV-8.28-2 | 3 | The cause is looked for; where it is not found in one stretch, `cut-table` takes a server of its own |
| REV-8.28-7 | 3 | xdist's `load` and `worksteal` sends are read, and covered as `loadfile` is where one can raise |
| REV-p782-1 | 3 | A try card plays an animated PNG shot as `clips.py` shoots |
| REV-p822-1 | 3 | Both points are closed by record: a state's tests take 28 s, and a context shared by them saves nothing (item 42) |
| REV-p927-1, REV-p927-2 | 3 | `usage.py --summary` gives tokens by step; `session_events.py` lists a session's questions and hand-backs |
| REV-p1058-1 | 3 | WP8.17's and WP8.18's summaries and findings beside WP8.16's, and the verdict by the item's rule |
| REV-8.15-2 | 4 | By D6, from the mark `big` |
| REV-8.32-5, REV-p822-2 | 4 | `fixed` by record: the tree already holds each answer |
| REV-8.20-1 | 4 | `declined`, as its reviewer advises |
| REV-8.27-2, REV-8.32-4, REV-8.32-7, REV-p986-1 | 4 | `wontfix`, as their reviewers advise |
| REV-8.12-7, REV-8.14-3, REV-8.16-4, REV-8.24-3, REV-8.26-2, REV-8.18-1 | 4 | `deferred` to the project's re-plan (RUL-8.19-4; REV-8.18-1 by its own question) |
| REV-p945-1 | 4 | `deferred`: its prerequisite, a 3D view in the bottom panel, is not built |
| REV-p979-1 | 4 | `accepted`, the validation phase's |
| REV-p1090-1 | 4 | `deferred`: the spikes' repository is outside this one, and the author's |

**The fetch and Prepare (D11).**

- `fetch_structure(pdb_id, directory, *, form: Literal["cif", "pdb"] | None = None, assembly: int | None = None,
  source: Literal["rcsb", "opm"] = "rcsb")`. A `form` left out is `cif` from RCSB and `pdb` from OPM, resolved in the
  function, so that a typed value is told from a default; `ProjectInputs.fetch` and `--format` default to `None` too.
  `ProjectInputs.fetch` passes the two new arguments on, and `nanopnp project fetch` gains `--assembly <k>` and
  `--source rcsb|opm`. `fetched_name` takes the same three, since the workbench's `_fetch` asks it whether the file
  stands already.
- An assembly is RCSB's `<server>/<ID>-assembly<k>.cif.gz`, written as `<id>-assembly<k>.cif.gz`. Refused, with
  the remedy in the message: `k < 1`; an assembly asked as `pdb`; an assembly asked of OPM, which holds one file
  an entry.
- OPM's file is `<OPM server>/<id>.pdb`, the ID in lower case, the server `$NANOPNP_OPM_SERVER` or
  `https://biomembhub.org/shared/opm-assets/pdb`, the address OPM's own site names (`core/paths.py`, printed by
  `nanopnp --env`). The fetch asks OPM's interface nothing: it returns no file, and the file alone is needed. It
  arrives plain and is written as `<id>.opm.pdb.gz`, its bytes unchanged inside the gzip file, under
  `FETCH_LIMIT_BYTES` and whole or not at all, as RCSB's is. Refused: `form="cif"` asked of OPM; an answer that does not open with a
  PDB record; a 404, whose words say that OPM holds membrane proteins alone and name RCSB as the other source.
- **The kept height.** `placement`, `orient_pore` and `prepared_pore` gain `keep_height: bool = False`, and their
  `centroid_z_nm` becomes `float | None = None`, read as 0 where neither is given. With `keep_height`, the output's
  z = 0 is the point where the pore's axis, through the kept C-alpha centroid, crosses the source file's plane
  z = 0, after the flip that `cis_end` asks. Refused: a `centroid_z_nm` given with it, 0 included; an axis at right
  angles to the file's z, which crosses no such plane. `Placement` and `PreparationRecord` gain
  `height: Literal["typed", "file"]`, `"typed"` by default, and their `centroid_z_nm` holds the height that
  resulted. `prepared_pore` puts `keep_height` and the height as resolved among the choices that its file's digest
  covers. `nanopnp prepare` gains `--keep-height`, and `--centroid-z-nm` defaults to `None`.
- **The kept height in the workbench.** `gui/web/molecular.py:Draft` gains `keep_height: bool = False`; `draft`
  sets it from the record's `height`, `prepare_choices` hands it on with no `centroid_z_nm`, and so `estimate`,
  `draft_placement` (which *Orientation* previews by) and `save_prepared` all follow it. While it is set, the box
  *Centre, z* shows the placement's own height, and a height typed clears it. A file from OPM is known by its
  name's ending, `.opm.pdb.gz`.
- **The chains' names.** `PreparationRecord` gains `chain_names: dict[str, str]`, each character of the prepared file
  to the source file's name for that chain, empty by default, so that an older `.prepare.json` still reads. It stays
  empty, and the names stand, where every kept chain's name is one character already. Otherwise `chain_characters`
  names every protein chain of the source file, those not kept included, so that the map turns both ways; it refuses a
  file of more than 62 such chains, as stage 1's export does. While the record beside a model's file holds a map, the
  model's `structure.source.chains` is in its characters:
  - `suites/molecular.py:_save_prepared` writes `chains` with `path`, in one write, each name translated and the
    commas and the `+` of a group kept; `all` stays `all`.
  - `MolecularModel` translates back wherever Prepare reads the original file: `prepare_choices`, the chain list's
    ticks (`_chains_of`) and `_chain`, which writes a tick in characters. Where the original file is gone and
    `raw_source` gives the prepared one, nothing is translated.
  - `_source` writes the source's names back where the model comes to name another file.
  - `nanopnp prepare` prints each chain that it renamed, and the guide says that a case's `chains` names the
    prepared file's.
- The `DUM` atoms and the waters of an OPM file are left out by the protein selection that Prepare already makes; a
  test holds that.
- OPM's four papers of *Grounding* join `bibliography/references.yaml`. The guide says what OPM is, that its z
  axis is the membrane's normal and its origin the bilayer's centre, that it holds membrane proteins alone, and
  cites the four. A fetch from OPM prints, after the file's path and hash, the sentence that asks the user to
  cite the database's paper, with its DOI, and `--json` carries it as `cite`; the form shows the same sentence
  under *Source* where OPM is chosen. The workbench's fetch stays behind its setting, whose description names
  both addresses.
- OPM's description of its interface settles what a browser was to look for on `/download`: it names no other
  address for a file and states no terms that bear on the fetch (*Grounding*, D11). The guide gives the interface's
  licence as Apache 2.0, and says that no terms were found for the files.
- The `ASK` of item 24, one question: "When you prepare a file fetched from OPM in the workbench, should
  Prepare keep the membrane's place that the file came with?" Options: kept by default for such a file, the
  height's box showing the value and still open to typing (recommended, since the placement is why OPM is
  chosen); or a choice *Height* that is *Typed* by default for every file. The form is built as answered, and
  the answer is recorded as a ruling of the build.
  > **Outcome — kept by default, the carrying session's choice.** The author was away and had delegated it; the
  > [record](../../../specification/history/wp8.19-the-close.md) holds it as a NOTE, open to their change. An
  > emptied box gives the file's height back.

**The notebook server (REV-8.25-1, REV-8.25-2).**

- The write `analysis/notebook` saves the notebook, has `Notebooks.start(root)` start the project's server in a
  thread where none stands or starts, and answers `{file}`, with no address.
- A new read, `analysis/notebook_address`, takes `root` and `file`, never waits, and answers `{address, refused}`:
  both null while the server starts, the address once `/health` has answered, and the refusal's words where Marimo
  ended first or did not answer within `READY_S`. The thread's end names the topic `analysis:notebook` through
  `Opened.later`. `Notebooks`' lock is held only to read and set a project's state, never across a start, and
  `forget` and `stop` end a server that is still starting. A refusal is dropped at the next write, which tries again.
- `web/plugins/analysis/index.ts:openNotebook` opens the blank tab at the click, listens to the topic, writes, then
  reads until it has either: the address sends the tab there, and a refusal closes the tab and is said as the
  command's. It gives up after 40 s, in the words of the refusal, so that a lost event leaves no blank tab.
- The launcher's framing: the workbench writes the token and one line end to the launcher's standard input, and
  holds that pipe open for as long as it runs. The launcher reads the one line, starts `marimo edit` as `_start`
  does today with a second pipe as Marimo's standard input, writes the token into it and closes it, so that Marimo
  never reads the first. It then waits on two things: the end of its own input, at which it ends Marimo's tree and
  itself as `_end` does, and Marimo's own end, at which it exits too, so that `poll()` on the launcher still says
  that the server has gone. The launcher stands in the session or process group that Marimo has today, so `_end`
  ends both.

**A moved counter (REV-p1033-1).** Three stages carry a counter in their key: stage 1 `channel_axis_revision`, stage 5
`cylinder_revision` and stage 10 `algorithm_revision`. Where the hash of one of them differs from the recorded one,
`reproduce` works the recorded hash out again from the reproduced artefact: its schema, its parameters, and its
inputs, each upstream hash put back to the recorded one. The counter is left out, then set to each value from 1 to the
present one. The first that gives the recorded hash is the recorded value, "none" where it was left out, and it proves
that the counter alone moved the stage's own key; the report names it with both values. That stage, and each that
reads it, is then excused as `_keyed_by` excuses a moved extension's, and the numbers decide. A later stage is not
proven the same way, because an input of some is a key derived from an artefact, as `density/stage.py:atoms_key` is,
and cannot be put back. Where no value gives the recorded hash the stage stays a drift, as today, and so does a run
recorded by a later version. Nothing is read from the manifest or the store, so a run recorded before a counter
existed is told like any other. Since `check_mesh` stops the command before the stages are compared, the same function
serves its message.

**The leads (D8).** Each is first shown. Lead 3: the attribution lists a quantity that a compared run lacks,
with the run. Lead 4: the paper's table names the `nanopnp` version that each run's manifest records, beside
the commit at which the table is written. Lead 5: the speed study says where its runs' manifests name different
machines, and gives no speed-up across them. Lead 6: the kept plan's basis takes the stamps of the installed
correction files that the case names. Lead 7: the drawing's address takes every frame's stamp. Lead 8: two
unnamed groups of one number are told apart by their dimension. Lead 9: the refusal says how to save the file
so that it reads. Lead 10: `nanopnp mesh --out` refuses a name whose suffix is not `.msh`, and names it. Lead 11:
`nanopnp gui <new folder>` looks for the built page before it makes the project. Lead 12: Ctrl-C prints that
the command was interrupted. Lead 13: where `sweep collect` reads no store, `--store` leaves its parser and the
script that `sweep/cluster.py` writes, with that script's test. Lead 14: `_check_simple` gives the same verdicts
on the test file's outlines and on one of 2,000 points, whose time is recorded in the item and gates nothing.
Lead 15: the atom table is read once for each stamp of its file.

Lead 13 is serial (item 25), because it amends VER-123 (h), whose collecting job names the store, and lane A does not
write that file; the changelog says that a cluster script written earlier calls `sweep collect` with the option and
needs it taken out of its last command, or the script written again.

**The lanes (D14).** `specification/07-verification/02-tier-1.md`, `05-software-design/03-5-project-folder.md`
and `06-architecture-decisions.md` are lane B's; `05-software-design/03-2-artefacts.md` and
`03-requirements.md` are lane A's. A lane A test cites the identifier of the file it extends.

| Lane | Items | Files it writes | Test files |
|---|---|---|---|
| A, the library | 5 to 11 | `sweep/plan.py`, `api/reproduce.py`, `mesh/`, `gui/web/selftest.py`, `gui/web/server.py`, `validation/attribution.py`, `validation/paper.py`, `validation/speedup.py`, `cli/__init__.py`, `cli/building.py`, `geometry/profile.py` | Those of items 5 to 11, under `tests/tier1/sweep/`, `mesh/`, `pipeline/test_extensions.py`, `pipeline/test_idealised_pore.py`, `validation/`, `cli/`, `geometry/`, and `gui/test_gui_selftest.py`, `test_gui_solver_process.py`, `test_gui_server.py` |
| B, the server | 12 to 19 | `gui/web/study.py`, `gui/web/builds.py`, `gui/web/molview.py`, `gui/workbench/` (`frame.py`, `opened.py`, `history.py`, `notebooks.py`, `notebook_launcher.py`, `follow.py`, `outdated.py`, `app.py`, `suites/analysis.py`, `suites/molecular.py`), `web/plugins/analysis/index.ts`, `io/stamps.py`, `io/project.py`, `api/project/folder.py`, `api/project/runs.py`, `api/project/transfer.py`, `api/session.py`, `pipeline/run.py`, `post/outputs.py`, `post/stage.py`, `gui/render.py`, `validation/runs.py` | Those of items 12 to 19, under `tests/tier1/gui/` (`test_gui_study_side.py`, `test_gui_frame_side.py`, `test_gui_history.py`, `test_gui_notebooks.py`, `test_gui_follow.py`, `test_gui_turn.py`, `test_gui_molecular_side.py`), `tests/tier1/api/`, `tests/tier1/pipeline/test_run.py`, `tests/tier1/post/test_qoi_stage.py`, `tests/gui/frame/test_gui_first_study.py`, `web/tests/suites/analysis.test.ts` |

**The panel of item 38.** Two variants a screen, at 1440 × 900 in both themes. The map's column: (a) the bar's
title along its strip, the unit said once, a key's entry shortened; (b) the same, with the key below the plot
where the map is limited by its width. Analysis' narrow tree: (a) a run's name wraps onto a second line; (b) it
ends in an ellipsis and its full name is the row's tooltip. A long list in a cell: (a) the box wraps onto more
lines past its cap; (b) a list may scroll and `cutBoxes` fails a single number alone.

> **Outcome — B for the map, A for the tree and the list, the carrying session's choice, which the author confirmed on
> 27 December 2026 (RUL-8.19-10).** The author was away and had
> delegated it; the [record](../../../specification/history/wp8.19-the-close.md) holds it as a NOTE, open to their
> change, and WB-120, WB-159 and WB-160 hold the rules. Built beyond the panel: a row's mark stays while the row is
> selected or pointed at, which the drawn variants hid, and the menu's button covers no name; every legend goes under the
> plot with the key, where the map is drawn no smaller for it; and in a low map the notes wrap less, so that the bar
> keeps its numbers. On a pore cut to residues 100 to 130, at 1440 × 900, Charge map's plot is 274 px wide and Outline's
> 302, where both were 214.

**The words of two fixes.** REV-8.29-2's warning: "axis NAME varies A and B. No solve can start from a
neighbouring point's result across such a change, so each value of this axis is solved from scratch: N points of
this sweep start with no neighbour and take longer", its paths joined by `core/errors.py:listed`. REV-8.32-2's line
ends "and leaves N finished runs out of date, each point of a sweep counted."

**The earlier designs that a fix changes**, each amended in its fix's commit and named in part 1's or part 2's
pull request: a project's identity in its file (RUL-8.17-7, §5.3.5; item 13); the history's second bound (WP8.22's
D8, VER-111; item 14); Ctrl+Z after a committed box (WP8.22's D5, VER-102 (t); item 32); a reproduction's forgiving
of a moved counter (§5.3.2's NOTE, QR-08; item 6); and the fetch of an assembly and from OPM (WP8.14's plan, §5.3.5;
items 21 to 24). RUL-8.15-5's placement and RUL-8.16-15's later chore are met here, by RUL-8.19-2 and RUL-8.19-1.
This plan's commit amends the Phase 8 plan's WP8.19 entry, its criterion 7, its row of WP8.15's tests and its
*What the author supplies*, the earlier text kept in [the phase's record](phase-8-record.md), and REV-258.

**The two runs (D5), as drafted.** `G` is `$(git rev-parse --path-format=absolute --git-common-dir)/wp8.19`, `S` is
`.claude/scripts/gui`, and `R` is `uv run python $S/render_workbench.py`. Each command's JSON goes to the file
named after its folder, and its other output to a log beside it.

| Run | Commands, in order |
|---|---|
| The audit marks, `alone: no` | `uv run just web`; `npm ci --prefix $S`; then for each of the nine states files, `$R --kit $G/audit/<name> --states $S/<file> --json --only k1,k2,cut,words,k3,k11 --shots $G/audit/<name>/shots` |
| The speed and exactness marks, `alone: yes` | `$R --frames $G/speed/<name> --states $S/<file> --marks <marks> --json` for `gallery/views` (`c1,c2,k7,p2`), `physics` (`c1,c2`), `continuum` (`c1,c2,p2`), `continuum` with `--measures fine` (`c1,c2,control,bytes,cold`), `meso` (`c1,c2,p2,redraw,bytes,cold`), `analysis` (`c1,c2,bytes,cold`) and `study` with `--measures big` (`big`); `uv run python $S/exact.py points > $G/speed/points.json`; `$R --kit … --only c3,p1,p3 --points $G/speed/points.json --c3 $G/speed/c3-views.json --json` for `gallery/views`, `--only p1` for `meso` and `molecular`, `--only c3,p3 … --c3 $G/speed/c3-analysis.json` for `analysis`; then `exact.py check <the fixture's run> $G/speed/c3-views.json` and `exact.py analysis $G/speed/c3-analysis.json` |

> **Outcome — how the two are run.** The audit measures K1, K2, `cut` and `words` over six states at a time, and K3 and
> K11 once a file, as WP8.16 did, so that a run that is stopped goes on where it was. The fixture's run is not built by
> `render_workbench.py`, which refuses without it: `fixture.sh` makes it first, and the projects `pore`, `fine` and `big`
> are built before the speed marks are taken alone. `--measures` stands straight after the states file.

### Work items

Each item of a fix reads its review item's file first and writes the item's status with its commit: `fixed`, with
one line on what was done. Where an item says "first shown", the test or the run that shows the fault comes before
the fix; a fault that does not show is recorded in the review item with what was run, and its code is left. Paths
without a root are under `src/nanopnp/`.

**Part 1: the library and the server.**

- [x] 1. `api/project/exports.py` (`export_figure`, `_palette`, `_drawn`), `api/project/results.py` (`figure`),
  `api/project/scripts.py`, `cli/workbench.py` (`project figure --positive`) and
  `gui/workbench/suites/analysis.py:export`: a saved figure follows *Charge colours*, with §5.3.5's sentence and
  the guide's page on Analysis (D4; REV-p973-1's lead 1); done when `tests/tier1/api/test_project_exports.py`,
  `tests/tier1/api/test_project_scripts.py` and `tests/tier1/gui/test_gui_analysis_side.py` pass.
  **Executor:** main
- [x] 2. The form of a map group in `gui/workbench/suites/analysis.py`, `gui/workbench/scenes.py`,
  `exports.py:_map` and `_ends`, and `plot/groups.py:map_figure`: a difference's two scales, and a saved map that
  draws the group's scale and a sweep's common range (D11; REV-8.16-5, lead 2); done when the three test files of
  item 1 and `web/tests/suites/analysis.test.ts` pass. **Executor:** main
- [x] 3. `scenes.difference` and `suites/analysis.py:difference`: a difference's contours, its first run's arrows
  and streamlines, and no *Mesh* in its form (D8; REV-8.16-2); done when
  `tests/tier1/gui/test_gui_analysis_side.py` (its `ci` tests run by name), `tests/tier1/gui/test_gui_scenes.py`
  and `web/tests/suites/analysis.test.ts` pass, the recorded answers recorded again where VER-122 (c) asks.
  **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `sweep/plan.py:_warnings`, the warning's words (D8; REV-8.29-2); done when
  `tests/tier1/sweep/test_sweep_plan.py`, `test_sweep_generate.py` and `test_forecast.py` pass.
  **Executor:** np-builder, lane A
- [x] 6. `api/reproduce.py`: a moved revision counter forgiven and named, as *A moved counter* says, with §5.3.2's
  NOTE and QR-08 (D8; REV-p1033-1); done when `tests/tier1/pipeline/test_extensions.py` passes.
  **Executor:** np-builder, lane A
- [x] 7. A helper in `mesh/gmsh_backend.py` that `gui/web/selftest.py` also calls: the broken-pipe signal's
  handler set back after Gmsh starts (D8; REV-p952-1); done when `tests/tier1/mesh/test_mesh_gmsh.py` and
  `tests/tier1/gui/test_gui_selftest.py` pass. **Executor:** np-builder, lane A
- [x] 8. `gui/web/server.py:_stop_dev`: on Windows a worker's whole tree ended once the grace has passed, and
  elsewhere the worker asked again, as today (D8; REV-p1001-1); done when `tests/tier1/gui/test_gui_solver_process.py`
  passes, and `test_gui_server.py`'s `ci` test of the reloading server by name. **Executor:** np-builder, lane A
- [x] 9. `validation/attribution.py`, `validation/paper.py` and `validation/speedup.py`, each first shown (D8;
  leads 3 to 5); done when `tests/tier1/validation/test_attribution.py`, `test_paper_comparison.py` and the test
  file that the item adds for the speed study pass. **Executor:** np-builder, lane A
- [x] 10. `mesh/adapter.py`, `mesh/ingest.py`, `mesh/idealised.py:write_gated_msh` and `cli/building.py`, each
  first shown (D8; leads 8 to 10); done when `tests/tier1/mesh/test_mesh_adapter.py`, `test_mesh_ingest.py`,
  `tests/tier1/pipeline/test_idealised_pore.py` and `tests/tier1/cli/test_cli.py` pass.
  **Executor:** np-builder, lane A
- [x] 11. `cli/__init__.py` and `geometry/profile.py:_check_simple`, each first shown (D8; leads 12 and 14); done
  when `tests/tier1/cli/test_cli.py` and `tests/tier1/geometry/test_contour.py` pass.
  **Executor:** np-builder, lane A
- [x] 12. `gui/web/study.py:record_of` and `gui/workbench/outdated.py`, with the pauses in `io/stamps.py`: a record
  that did not open, and a run whose staleness could not be read, read again, with VER-124 (l) (D8; REV-8.15-3);
  done when `tests/tier1/gui/test_gui_study_side.py` passes. **Executor:** np-builder, lane B
- [x] 13. `io/project.py:ProjectFile`, `api/project/folder.py`, `api/project/transfer.py:_write_export`,
  `gui/workbench/frame.py:open_project` and `gui/workbench/opened.py`: a project's identity, and the earlier
  project's solves ended before another opens in its folder, with §5.3.5; and `gui/web/builds.py:move_held` and
  `dismiss_held` (D8; REV-8.17-1, REV-8.17-2); done when
  `tests/tier1/api/test_project.py`, `test_project_copies.py`, `tests/tier1/gui/test_gui_frame_side.py` and
  `tests/gui/frame/test_gui_first_study.py` pass. **Executor:** np-builder, lane B
- [x] 14. `gui/workbench/history.py` and `frame.py`: the window's writes unread and the history's 1 GB, with
  VER-111 and the guide's sentence (D11; REV-8.22-1); done when `tests/tier1/gui/test_gui_history.py` passes.
  **Executor:** np-builder, lane B
- [x] 15. `gui/workbench/notebooks.py`, `suites/analysis.py` (the write `notebook` and the read
  `notebook_address`) and `web/plugins/analysis/index.ts:openNotebook`: a notebook's server started outside the
  write's turn, and its address or its refusal read by the page, as *The notebook server* says, with VER-115 (D8;
  REV-8.25-1); done when `tests/tier1/gui/test_gui_notebooks.py`, `test_gui_follow.py`,
  `test_gui_turn.py` and `web/tests/suites/analysis.test.ts` pass. **Executor:** np-builder, lane B
- [x] 16. `gui/workbench/notebook_launcher.py`, new, and `notebooks.py:_start`: Marimo ended with its launcher's pipe,
  its token handed on by a second pipe, as *The notebook server* says, with ADR-004's NOTE and the guide's page on
  Python (D8; REV-8.25-2); done when `tests/tier1/gui/test_gui_notebooks.py` passes. **Executor:** np-builder, lane B
- [x] 17. `gui/workbench/follow.py:Follow.settle`: what is held of a model or a study forgotten where its file moved
  during a write (D8; REV-8.32-6); done when
  `tests/tier1/gui/test_gui_follow.py` passes. **Executor:** np-builder, lane B
- [x] 18. `pipeline/run.py:read_run` and `_moved_case`, `api/project/runs.py`, `api/project/transfer.py`,
  `api/session.py`, `gui/render.py` and `validation/runs.py`: a moved project whose runs are linked elsewhere; and
  `pipeline/run.py:run_document` with `post/outputs.py:check_selection`: a sweep's word refused before a run's first
  stage (D8; REV-8.31-1, REV-8.28-5); done when `tests/tier1/api/test_project_results.py`,
  `test_project_stale.py`, `test_session.py`, `tests/tier1/pipeline/test_run.py` and
  `tests/tier1/post/test_qoi_stage.py` pass. **Executor:** np-builder, lane B
- [x] 19. `gui/web/study.py:_plan_basis`, `gui/workbench/suites/molecular.py:structure_stamp` and
  `gui/web/molview.py:_table`, each first shown (D8; leads 6, 7 and 15); done when
  `tests/tier1/gui/test_gui_study_side.py` and `test_gui_molecular_side.py` pass.
  **Executor:** np-builder, lane B
- [x] 20. Join lanes A and B (D14); done when both lanes' commits are on the branch and it lands.
  **Executor:** main
- [x] 21. `structure/orient.py:orient_pore` and `PreparationRecord.chain_names`; `gui/web/molecular.py`
  (`prepare_choices`, the chain list) and `gui/workbench/suites/molecular.py` (`_save_prepared`, `_chain`,
  `_chains_of`, `_source`); `cli/building.py:_prepare`: one character a chain, the map in the record and the model's
  `chains` in the file's names, with §5.3.5 and the guide's page on structures (D8; REV-8.14-1); done when
  `tests/tier1/structure/test_structure_axis.py` and `tests/tier1/gui/test_gui_molecular_side.py` pass.
  **Executor:** main
- [x] 22. `structure/fetch.py`, `core/paths.py`, `api/project/inputs.py:fetch` and `cli/workbench.py`'s
  `project fetch`: an assembly from RCSB and a file from OPM, with §5.3.5, `nanopnp --env`, the guide's page on
  structures and OPM's four papers in `bibliography/references.yaml` (D11); done when
  `tests/tier1/structure/test_structure_fetch.py`, `tests/tier1/api/test_project.py` and
  `tests/tier1/cli/test_cli.py` pass. **Executor:** main
- [x] 23. The kept height: `structure/orient.py` (`placement`, `Placement`, `orient_pore`, `prepared_pore`,
  `PreparationRecord.height`), `gui/web/molecular.py` (`Draft`, `draft`, `prepare_choices`, and through them
  `estimate`, `draft_placement` and `save_prepared`) and `nanopnp prepare --keep-height`, with §5.3.5 and the guide
  (D11); done when `tests/tier1/structure/test_structure_axis.py`, `tests/tier1/gui/test_gui_molecular_side.py` and
  `tests/tier1/cli/test_cli.py` pass. **Executor:** main
- [x] 24. The author's choice of *Prepare structure*'s default for a file from OPM, handed back as `ASK` as
  *Implementation details* drafts it; then `gui/workbench/suites/molecular.py`: the form's *Source* and *Biological
  assembly* beside *PDB ID*, and the kept height in the box *Centre, z*, with the guide's page on Molecular (D11);
  done when `tests/tier1/gui/test_gui_molecular_side.py`, `web/tests/suites/molecular.test.ts` and
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 25. `cli/workbench.py:_gui`: the built page looked for before a project is made; and `cli/sweeping.py` with
  `sweep/cluster.py`: `sweep collect` with no `--store`, with VER-123 (h) amended in the same commit, each first
  shown (D8; leads 11 and 13); done when `tests/tier1/cli/test_cli.py` and
  `tests/tier1/sweep/test_sweep_script.py` pass. **Executor:** main
- [x] 26. `gui/workbench/suites/study.py`: `RESULTS_TOPIC` in `LIST_TOPICS`, which *Runs* and Study's forms read;
  `gui/web/fields.py:plain`, `gui/web/settings.py` and `gui/workbench/suites/served.py:_open_end`; and each folder of
  `web/tests/answers/` that the two changes move, recorded again by `uv run just web-answers` (D8; REV-8.28-4,
  REV-p1078-1); done when `tests/tier1/gui/test_gui_study_side.py`, `test_gui_settings.py`,
  `test_gui_physics_side.py`, `test_gui_answers.py`, `web/tests/suites/study.test.ts` and
  `web/tests/frame/settings.test.ts` pass.
  **Executor:** main
- [x] 27. The two solves of REV-p888-2 on one thread and on four, handed back as `RUN` (`alone: no`), and the
  verdict by D8's rule (D8); done when the review item holds the numbers and the code and review say so.
  **Executor:** main
- [x] 28. Close part 1 (D2); done when it lands and its pull request is open. **Executor:** main

**Part 2: the page.**

- [x] 29. `web/patches/`, `web/package.json` with its lock (`patch-package`, `postinstall`, `build`), the `justfile`'s
  recipes `web` and `web-test`, and `web/src/platform/dock.ts`: Lumino's change as a patch file that every install
  applies and every build checks, the repair gone, with ADR-004's packaging NOTE, and the pull request's text in
  `docs/project/review/REV-8.16-3.md` (D9); done when `web/tests/suites/study.test.ts` passes with its `ci` test of
  VER-121 (j); `npm --prefix web ci` and `npm --prefix web run build`, `release.yml`'s two commands, build from an
  empty `node_modules`; `just web-test` on a checkout installed before the item installs again; and a build over a
  package that the patch does not fit fails. **Executor:** main
- [x] 30. `web/tests/frame/layout.test.ts`, then `web/src/platform/workspace.ts:setActive` where the test fails
  (D9; REV-8.16-6); done when that file passes. **Executor:** main
- [x] 31. `web/src/platform/state.ts`, `workbench.ts`, `web/src/workbench-api.d.ts` and `web/src/frame/places.ts`: a
  plugin's values by project, and `state.shared` in the published interface, with ADR-004's *Plugins* and the guide
  for plugins (D9; REV-8.17-3); done when `web/tests/frame/plugins.test.ts` and `web/tests/frame/route.test.ts` pass.
  **Executor:** main
- [x] 32. `web/src/platform/commands.ts` and `web/src/frame/Form.tsx`: the box typed in forgotten at a commit,
  with ADR-004's *Plugins*, VER-102 (t) and the three pages that describe it (D9; REV-8.22-2); done when
  `web/tests/frame/undo.test.ts` and `tests/gui/frame/test_gui_frame_undo.py` pass. **Executor:** main
- [x] 33. `web/src/platform/server.ts:tab`: a copied tab's own identifier, with VER-118 (l) and the guide's
  sentence (D9; REV-8.27-1); done when `web/tests/frame/route.test.ts` and
  `tests/gui/frame/test_gui_frame.py` pass. **Executor:** main
- [x] 34. Compaction checkpoint. **Executor:** main
- [x] 35. `web/src/frame/Properties.tsx`: the status emptied, and the note's words (D9; REV-8.18-2,
  REV-8.32-2); done when `web/tests/frame/form.test.ts` and `web/tests/frame/project.test.ts` pass.
  **Executor:** main
- [x] 36. `web/src/frame/store.ts:Place`, `places.ts` and `commands.ts`: *Back* shows the view that was in
  front, with VER-120 (i) and WB-133 (D9; REV-8.32-1); done when `web/tests/frame/project.test.ts` and
  `tests/gui/frame/test_gui_tree.py` pass. **Executor:** main
- [x] 37. The problem of REV-8.24-1 looked for in a browser, by D10's rule (D10); done when
  `tests/gui/suites/test_gui_analysis.py` passes, or the review item holds what three tries ran.
  **Executor:** main
- [x] 38. Two variants each of the map's column (`web/plugins/views/map/furniture.ts`), Analysis' narrow tree
  (`web/src/frame/frame.css`, `SuiteTree.tsx`) and a long list in a table cell (`frame.css`), drawn as
  `/np-gui` draws a choice panel and handed back for the author's marks (D9; REV-8.26-1, REV-8.32-3,
  REV-p888-1); done when the code and review say so. **Executor:** main
- [x] 39. The marked variants built, the state of a long axis in `.claude/scripts/gui/study.states.json`,
  `kit.cjs:cutBoxes`, and the rules in `docs/design/workbench.md` (WB-120, WB-127) (D9); done when
  `web/tests/views/map.test.ts`, `web/tests/suites/analysis.test.ts` and `web/tests/suites/study.test.ts`
  pass. **Executor:** main
- [x] 40. Close part 2 (D2); done when it lands and its pull request is open. **Executor:** main

**Part 3: the tooling.**

- [x] 41. `tests/conftest.py`: xdist's `load` and `worksteal` sends read, and covered where one can raise (D10;
  REV-8.28-7); done when `tests/tier1/architecture/test_worker_ended.py` passes. **Executor:** main
- [x] 42. `tests/gui/conftest.py` and `.claude/rules/tests.md`: one browser context a state for the states'
  tests (D10; REV-p822-1); done when `tests/gui/states/` passes for one state, its time set beside the item's
  88 s. **Executor:** main

  > **Outcome — no shared context.** One state takes 28 s, not 88 s, since a test walks a suite and not a screen.
  > The shared context was built and saved nothing, so neither file changes
  > ([REV-p822-1](../../project/review/REV-p822-1.md)).
- [x] 43. `.claude/scripts/gui/gallery/views.states.json` or `kit.cjs`: the state `cut-table` measured (D10;
  REV-8.28-2); done when the kit's run over that file reports the state, and the code and review say so.
  **Executor:** main

  > **Outcome — measured with no change.** The kit reports `cut-table`, and the refusal does not show on any tree since
  > 25 December 2026 that was tried ([REV-8.28-2](../../project/review/REV-8.28-2.md)).
- [x] 44. `.claude/scripts/gui/shoot.cjs`, `digest.py` and `digest.tpl.html`: a try card's animated picture
  (D10; REV-p782-1); done when the code and review say so. **Executor:** main
- [x] 45. `.claude/scripts/usage.py`, tokens by step, and `.claude/scripts/session_events.py`, new (D10;
  REV-p927-1, REV-p927-2); done when the code and review say so. **Executor:** `general-purpose` on Sonnet at
  high effort
- [x] 46. REV-p1058-1's comparison written into its file, from `usage.py --summary` of WP8.17's and WP8.18's
  branches (D10); done when the code and review say so. **Executor:** main
- [x] 47. Close part 3 (D2); done when it lands and its pull request is open. **Executor:** main

**Part 4: the close.**

- [x] 59. Two findings that part 1's review left open in older code
  ([its report](../../code_reviews/wp8.19-2.md), findings 5 and 15), fixed before anything is measured, by the carrying
  session's decision (the [record](../../../specification/history/wp8.19-the-close.md)'s last NOTE).
  `gui/workbench/suites/molecular.py:_chain` and `gui/web/molecular.py`: every chain ticked is `all` only where the
  model's file holds them all, with §5.3.5 and VER-116 (a). `api/project/runs.py:_Now.outside` and
  `pipeline/run.py:case_project`: a model is the project's own only where the run's case stood in the same project, with
  §5.3.5 and VER-119 (b). Each is first shown by a failing test. Done when
  `tests/tier1/gui/test_gui_molecular_side.py` and `tests/tier1/api/test_project_stale.py` pass. **Executor:** main

  > **Outcome — the form had the first fault too.** With `all` over a prepared file that holds some of
  > the chains, the form ticked every chain of the original file, and a save in Prepare would have brought them back.
  > Both now read the prepared file's own.
- [x] 48. The audit run, handed back as `RUN` (`alone: no`) with *The two runs*' first block (D5); done when
  each of the nine files' results is under `<git common dir>/wp8.19/audit/`. **Executor:** main

  > **Outcome — every mark holds, one of them at its second taking.** K1, K2, `cut` and `words` hold on 228 states at
  > `1b56aeb`. K3 missed one action of 440 there: a residue typed in *Charge edit* was taken as another one. Item 60
  > found the cause and fixed it ([REV-8.19-7](../../project/review/REV-8.19-7.md)). K3 and K11 were taken again over
  > all nine files at `f7e094f`, and hold: 440 of 440.
- [x] 49. The speed and exactness run, handed back as `RUN` (`alone: yes`) with the second block (D5); done when
  each mark's result is under `<git common dir>/wp8.19/speed/`. **Executor:** main

  > **Outcome — every mark that gates holds, once an instrument followed the page.** Analysis's C3 failed on names and
  > units with every number equal: `exact.py` and `kit.cjs` still read the page as WP8.12 had measured it, before
  > RUL-8.12-7, RUL-8.12-15 and REV-p961-1. Corrected with no change to the tolerance, it holds.
- [x] 50. The card: an `ASK` for the author's word that their other Colab session has ended, then a `RUN` of
  `.claude/scripts/gui/colab.sh --workbench <out>` by REV-258's steps, once (D3); done when REV-258 holds the
  card's numbers or the second refusal. **Executor:** main

  > **Outcome — each line that gates holds, on the second of the four runs that RUL-8.19-2 and RUL-8.19-9 allow.** The
  > first run found the empty page's zoom timed 16 ms short, and a redraw of 814.5 ms from a fault of the reads' order,
  > fixed here with its test. The second gives the drag 28.8 ms and the redraw 92.8 ms, and the zoom is reported at
  > 46.3 ms beside the empty page's 45.3 ([REV-258](../../project/review/REV-258.md)). Through Vulkan the browser takes
  > the molecule's graphics context, whose cause is not known ([REV-8.19-6](../../project/review/REV-8.19-6.md)).
- [x] 51. `docs/design/audit/wp8.19.json` from the three runs, each mark beside its line; a miss by D6;
  REV-8.15-2's status (D5, D6); done when the code and review say so. **Executor:** main

  > **Outcome — no line that gates is missed** ([the audit](../../design/audit/wp8.19.json)). A change on the big project's
  > map is answered within 595 ms at the 95th percentile, so REV-8.15-2 is `fixed` (D6).
- [x] 52. Compaction checkpoint. **Executor:** main
- [x] 53. `docs/design/audit/wp8.19-ledger.md`: the ledger's 125 lines walked again (D7); done when the code
  and review say so. **Executor:** four `general-purpose` workers on Sonnet at high effort, a share of the lines
  each; the verdicts read by main

  > **Outcome — 122 lines held, two were fixed and one ruled.** The frame's bars, forms and route card now follow the
  > density and the spacing (3-5), a table's chevron follows reduced motion (3-17), and the 3D revolution's colours are
  > carried by REV-8.16-4 (4.6-3; the [record](../../../specification/history/wp8.19-the-close.md)'s last NOTE). Fixed
  > beside them: *Delete* in Analysis' tree no longer asks (WB-107), and the column *Figure*, which WP8.14 left to WP8.26
  > and WP8.27, reads *Value*.
- [x] 54. `docs/design/audit/wp8.19-criteria.md`: WCAG 2.2's 55 A and AA criteria walked over the whole workbench
  (D7; criterion 4); done when the code and review say so.
  **Executor:** main

  > **Outcome — 46 pass, 9 are not applicable and none fails,** with eight faults found by the walk and fixed. Criterion
  > 4's K4 is met.
- [x] 55. The statuses of the seventeen review items that no fix closes, as *Implementation details* gives
  them, and a new review item for OPM as the default source, `deferred` to the project's re-plan (D1, D11);
  done when `uv run .claude/scripts/decisions.py --check` passes. **Executor:** `general-purpose` on Sonnet at
  high effort
- [x] 56. The records of D12: the sidecars' `open:` lines, the phase plan's open decisions and its delivered
  entry for WP8.19; done when `uv run .claude/scripts/decisions.py --check` passes.
  **Executor:** `general-purpose` on Sonnet at high effort

  > **Outcome — two records follow their own items.** The card's `open:` lines (AR7, RUL-P8.1-5, RUL-P8.3-7, RUL-8.15-5,
  > RUL-8.19-2) end with item 50, and the phase plan's delivered entry, with RUL-8.19-5's line, is written as the build
  > finishes.
- [x] 60. REV-8.19-7: a residue typed in *Charge edit* and taken as another one, tried before the release by the carrying
  session's decision (the [record](../../../specification/history/wp8.19-the-close.md)'s last NOTE). The keys of K3 sent
  at least a hundred times to the real screen, with the machine free and beside a second kit; the cause fixed in
  `web/src/frame/Form.tsx:SearchControl` for every box that finds its choice by typing, with VER-125 (q); and K3 taken
  again on Molecular and Study. Done when `web/tests/frame/form.test.ts`, `web/tests/suites/molecular.test.ts` and
  `web/tests/suites/study.test.ts` pass. **Executor:** main

  > **Outcome — the typed residue was never taken, and the held one stayed.** The box can be drawn before its value, and a
  > value that lands in a box with the focus stood before the keys, so that the text matched nothing and Enter kept what
  > was held. Two tests written first, and a third for a second way to the same fault, fail without the fix. The guard
  > that the item recommended would not have helped and was not built.
  > K3 and K11 hold again on both suites, 114 actions of 114. No markup, style or word changed, so no other mark was
  > taken again.
- [x] 57. The *End-of-phase report* in the phase plan, each line with its number, its command or its record
  (D13); done when the code and review say so. **Executor:** main
- [x] 58. `changelog.d/wp8.19.md`, with `sweep collect`'s option gone and `state.get` by project among its lines;
  the knowledge notes with their log entries (OPM's files and frame; what
  the close measured), `docs/plans/phase-8/current.md` and the hand-off (D13); done when the land's push gate
  passes. **Executor:** main
  - Part 1's items 5 to 26 left these lines for the changelog note:
    - `nanopnp reproduce` forgives a stage key that only a library revision counter moved, and reports the counter's
      two values; `--strict-environment` refuses it.
    - An unnamed surface and an unnamed curve of one number are read as `surface-<n>` and `curve-<n>`, and a case that
      maps such a group in `inputs.mesh.groups` must name it so. A Gmsh file saved with all elements is refused with
      how to save it, and `nanopnp mesh --out` takes a `.msh` name only.
    - A sweep's warning of an axis solved from scratch is in plain words. Ctrl-C says that the command was
      interrupted. A write to a closed pipe no longer ends a process that used Gmsh.
    - On Windows, a `--dev` server that stops slowly leaves no notebook server running.
    - The check that an outline does not cross itself is about 20 times faster at 2,000 points.
    - `nanopnp validate`'s attribution report gains `incomplete`.
    - A project's file holds an `identity`, also read as `Project.identity`.
    - A click on a map is shown before the views beside it are read again (item 50).
    - The undo history holds at most 1 GB.
    - `read_run`, `open_run` and `Session.read` take `project=`.
    - A run that asks for an output only a sweep gives is refused before its first stage.
    - *Open in Marimo* answers before its server stands, and a killed workbench leaves no notebook server behind.
    - A prepared file keeps every chain of a biological assembly, each under one character; its record's `chain_names`
      holds the original names, and the workbench writes a model's `chains` to match.
    - `nanopnp project fetch` and `Project.inputs.fetch` take a biological assembly (`--assembly`) and a file from the
      OPM database (`--source opm`), and `nanopnp --env` prints OPM's address, `NANOPNP_OPM_SERVER`.
    - `nanopnp prepare --keep-height`, and `keep_height` of `orient_pore`, keep the height that a file came with.
    - *Prepare structure* fetches a biological assembly, or a structure placed in its membrane from OPM, whose place it
      keeps unless a height is typed.
    - `nanopnp sweep collect` no longer takes `--store`, which it never read. A cluster script written earlier calls it
      with the option: take it out of the script's last command, or write the script again.
    - `nanopnp gui <new folder>` makes no project where the front end is not built.
    - *Runs* lists a run made outside the workbench at once. A message quotes an expression as it was typed. The command
      palette finds the store's size cap by "GB".
  - Parts 2 to 4 left these:
    - A plugin's `state.get` is held by project, and `state.shared` holds a preference for them all; a field may hold
      `lists`, and a line a `label`.
    - Every chain ticked over a prepared file that holds only some keeps those chains, and a run whose study names
      another project's model is no longer always out of date (item 59).
    - Eight faults of the frame, the forms and the plots on a narrow page, at 200 % and under wide text spacing are
      fixed (item 54).
    - *Delete* in Analysis' tree asks nothing first, since undo takes it back. The compact density and the tight spacing
      reach the guided route's card, the status line and a form's switches. A table's chevron follows *Reduced motion*. A column
      headed *Figure* reads *Value* (item 53).
  - The guide's pictures of Analysis, Continuum and Meso show the map's earlier column, and those of a built tool's form
    the heading *Figure*: they are taken again. Of the eight pictures these three alone showed either.
  - For the ship: `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md` install v0.8.0's wheel. Its commit
    that folds the notes names v0.9.0's in all three, because the merge publishes that wheel and an earlier change would
    point at nothing (RUL-8.04-3).

### Verification

Each test obtains its object as its row says; no row needs a network, a card or a solve of more than a minute.

| Test file | Tier | Identifiers | Oracle and how the object is obtained | Tolerance | Command |
|---|---|---|---|---|---|
| `tests/tier1/api/test_project_exports.py`, `test_project_scripts.py` | 1 | VER-114 (i), (j), VER-125 (d), VER-115 (a) | A signed group of a solved fixture project, saved with `positive` unset, `"blue"` and `"red"`: the figure's colour map is the screen's for each; a copied script names the choice; a `log` group saves a logarithmic norm and a sweep's group one range for all points | exact | `uv run pytest tests/tier1/api/test_project_exports.py tests/tier1/api/test_project_scripts.py` |
| `tests/tier1/gui/test_gui_analysis_side.py`, `test_gui_scenes.py` | 1 | VER-112 (f), VER-114 (k), VER-125 (d) | The form of a map group of the fixture's two runs: under *Difference* and *Relative difference* the scale's choices are `linear` and `symlog` and no *Mesh* is offered; a saved `log` is drawn `symlog`; the scene holds contour levels, arrows and streamlines where they are set | exact | `uv run pytest tests/tier1/gui/test_gui_analysis_side.py tests/tier1/gui/test_gui_scenes.py` |
| `tests/tier1/pipeline/test_run.py`, `tests/tier1/post/test_qoi_stage.py` | 1 | FR-23 | `Session.run` on a case built in the test that asks for `rectification`, and for `mesh_error`: refused with the stage's words, a counting `on_stage` never called. The same case loads, takes an edit by `with_`, runs with `upto="region"`, and plans as a sweep's base | exact | `uv run pytest tests/tier1/pipeline/test_run.py tests/tier1/post/test_qoi_stage.py` |
| `tests/tier1/pipeline/test_extensions.py` | 1 | QR-08 | Two objects. (1) With no solve, the function on artefacts that the test builds: stage 1's from `structure_parameters` of a `C1` and of an `axis: cavity` structure, stage 5's from the declared cylinder, stage 10's from a resolved case. Each recorded hash is taken from the same artefact with its counter lowered, and with it left out: the function gives the recorded value and "none", and gives nothing where any other parameter moved too. (2) The declared cylinder of example 01, about 3 s a solve, recorded as it is and reproduced with `SOLVE_ALGORITHM_REVISION` and `CYLINDER_REVISION` raised by one through `monkeypatch`, the recorded hashes so differing: the report is `reproduced`, names both counters' two values and compares every quantity, and without the fix it is not. A moved mesh hash still refuses, its words naming the counter | exact, and QR-08's for the quantities | `uv run pytest tests/tier1/pipeline/test_extensions.py` |
| `tests/tier1/structure/test_structure_axis.py` | 1 | VER-48, VER-116 (a) | A structure written by the test with nine chains, two of them named `A-2` and `B-2`: the prepared file reads back nine chains of one character, and `chain_names` gives each its source name; a file whose kept chains have one character each gets an empty map; a record written with neither new field reads. With `keep_height`, a file whose axis crosses z = 0 at a known point: that point is at z = 0 in the output, for both values of `cis_end`, and the record says the height is the file's; a `centroid_z_nm` of 0 beside it is refused; `prepared_pore` gives two files for the kept height and for the same height typed | 10⁻³ nm, a PDB file's digits | `uv run pytest tests/tier1/structure/test_structure_axis.py` |
| `tests/tier1/structure/test_structure_fetch.py` | 1 | VER-116 (e) | A server of the test's own on the loopback, as the file's tests use: the assembly's address asked and its file written; an entry asked of OPM with no `form` fetched, and with `form="cif"` refused; OPM's plain PDB written as a gzip file with the same bytes inside; each refusal of *Implementation details*, one assertion a refusal. In `tests/tier1/cli/test_cli.py`, a fetch from OPM prints the sentence that names the paper to cite, and `--json` carries it | exact | `uv run pytest tests/tier1/structure/test_structure_fetch.py` |
| `tests/tier1/gui/test_gui_study_side.py` | 1 | VER-124 (l), VER-121 | A run folder whose record is unreadable, then written whole under the same stamp, the clock the test's: read again once the pause has passed, and not before; the pause doubles to 60 s. A run out of date whose `each_staleness` the test makes give None once: its last answer stands, and the whole one is read after the pause, with no file moved. The topics of *Runs* and of each of Study's tools hold `analysis:results` | exact | `uv run pytest tests/tier1/gui/test_gui_study_side.py` |
| `tests/tier1/api/test_project.py`, `test_project_copies.py`, `tests/tier1/gui/test_gui_frame_side.py` | 1 | VER-126 (p) | A project made by the library in a folder that the test's server held for another, whose queue holds an entry that the test keeps running: the opening waits until the entry has ended, then the server has forgotten what it held; an entry that does not end refuses the opening. The new file holds `identity`, an export holds one of its own, and a file without the key opens as before | exact | `uv run pytest tests/tier1/api/test_project.py tests/tier1/api/test_project_copies.py tests/tier1/gui/test_gui_frame_side.py` |
| `tests/tier1/gui/test_gui_history.py` | 1 | VER-111 (c), (d) | A history whose byte limit the test sets small: the oldest steps go once it is passed, the newest stays though it alone is larger, and the writes `workspace`, `setting` and `open-item` read no tracked file (a reader that counts) | exact | `uv run pytest tests/tier1/gui/test_gui_history.py` |
| `tests/tier1/gui/test_gui_notebooks.py`, `test_gui_follow.py`, `test_gui_turn.py` | 1 | VER-115 (d), (k) | A stand-in for Marimo that the test starts slowly: a second write is answered while the first notebook's server starts, and the address is null until it stands; one that never answers gives the refusal's words. A launcher whose standard input the test closes: the stand-in read the token to its end while the launcher's own pipe stayed open, and it and its child have ended within 5 s, on each platform. A model with a held refusal changed, and one with a held build removed, by the test during a write of their kind: at the settle the refusal and the build are gone, and the history's steps stand | exact | `uv run pytest tests/tier1/gui/test_gui_notebooks.py tests/tier1/gui/test_gui_follow.py tests/tier1/gui/test_gui_turn.py` |
| `tests/tier1/api/test_project_results.py`, `test_project_stale.py` | 1 | VER-112 (e), VER-119 (b) | A fixture project moved by the test with its `runs/` linked elsewhere: `open_run`, `Session.read` and the stale check read its inputs in the new folder; a link is skipped where the platform refuses one, as the file's tests do | exact | `uv run pytest tests/tier1/api/test_project_results.py tests/tier1/api/test_project_stale.py` |
| `web/tests/suites/analysis.test.ts` | component | VER-115 (m) | *Open in Marimo* over recorded answers: the blank tab is sent to the address read once the topic is heard, and never to one that is not known; a refusal closes the tab and is said | exact | `uv run just web-test tests/suites/analysis.test.ts` |
| `tests/tier1/gui/test_gui_molecular_side.py` | 1 | VER-116 (a), VER-48 | A model over a file of the test's with chains `A`, `A-2`, `B` and `B-2`, its `chains` a group of each: the save writes the file and the same groups in the prepared file's characters, and stage 1 selects them; the form still ticks the source's names, a tick writes a character, and a second save starts from the original file. With the height kept, *Orientation*'s placement and the saved file have one height, and a height typed clears it | exact; 10⁻³ nm for the height | `uv run pytest tests/tier1/gui/test_gui_molecular_side.py` |
| `web/tests/frame/form.test.ts`, `layout.test.ts`, `undo.test.ts`, `plugins.test.ts`, `route.test.ts`, `project.test.ts` | component | VER-102 (o), (q), (t), VER-118 (l), VER-120 (i) | The page over recorded answers: the status empties in each of REV-8.18-2's three cases; a number typed in a tool's form is sent as a key shows another item; Ctrl+Z after a committed box undoes the edit; a plugin's value is not seen from another project's folder and a shared one is; a page that loads with the tab's mark set takes a new identifier, a reloaded one keeps its own, and a page hidden by `visibilitychange` keeps its mark, where `pagehide` clears it and `pageshow` sets it again; *Back* shows the map | exact | `uv run just web-test tests/frame/` |
| `web/tests/suites/study.test.ts` | component, `ci` | VER-121 (j) | The dock of the installed, patched package: a tab dragged in a scrolled bar lands where it is let go, with no repair in `dock.ts` | exact | `uv run just web-test tests/suites/study.test.ts` |
| `tests/gui/frame/test_gui_frame.py`, `test_gui_frame_undo.py`, `test_gui_tree.py`, `tests/gui/suites/test_gui_molecular.py` | browser | VER-102 (b), (t), VER-120 (i), VER-116 (h) | A page opened by `window.open` from a tab, in front and then in the background, keeps its own picks; the chord after a commit; *Back* to the map; the fetch's form against the test's own server | exact | `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui/frame/test_gui_frame.py tests/gui/frame/test_gui_frame_undo.py tests/gui/frame/test_gui_tree.py tests/gui/suites/test_gui_molecular.py` |
| The kept scripts (D5) | by observation | Criteria 4, 6 to 8, 13 to 16; QR-16 | `render_workbench.py` and `exact.py` over the nine states files, on part 4's tree | Each criterion's own line | *The two runs* |

Every other fix's test is named by its work item and asserts its review item's fault; a lead that is first shown
has its test as the showing.

### Out of scope

- The five design rounds: a material system (REV-8.12-7), the layer list (REV-8.14-3), customising a plot
  (REV-8.16-4), Export's expansion (REV-8.24-3) and help on a form's labels (REV-8.26-2). Owner: the project's
  re-plan (RUL-8.19-4).
- Terms typed as mathematics (REV-8.18-1): the re-plan. A test that needs a 3D view in the bottom panel
  (REV-p945-1): the package that builds that view. A reference case's identity (REV-p979-1): the validation
  phase. The spikes' repository (REV-p1090-1): the author.
- OPM as the default source, with RCSB behind it, and OPM's thickness offered for the membrane: the re-plan, by
  the review item that item 55 files. The author has not ruled either.
- Terms for OPM's files: none were found, and the author was told so; the interface's own licence is Apache 2.0.
  Owner: the author; the fetch cites OPM's papers and redistributes no file. OPM's interface, which gives an
  entry's thickness and tilt at `/primary_structures/pdbid/<id>`, is not read: the re-plan, with OPM's thickness.
- Sending the pull request to Lumino, and removing the patch once a release holds the change: the author sends;
  the chore that raises the pin removes.
- The three platforms (macOS as RUL-8.19-11 says), QR-07's whole solve, the fold of the notes, `CITATION.cff` and
  `docs/plans/current.md`: `/np-ship phase 8`.
- A second split into lanes, in parts 2 and 3: not taken (D14).

### Open questions

None blocks the build. Two questions are the author's and are asked in it, each drafted in *Implementation
details*: Prepare's default for a file from OPM (item 24) and the three screens' variants (item 38). A third
arises only if the force runs drift past `1e-6` (item 27).
