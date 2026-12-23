# WP0.1015 — Move most browser tests down to fast component tests

**Status: delivered, 23 December 2026.** Written on 22 December 2026 by Opus 5.6 at `xhigh`, for `judged small`, the author's
choice against the recommended Fable. One helper drafted it at `fe7c083` and finished it at `ef4b195`, resumed with the
author's three answers; a fresh helper, Opus 5.6 at high, applied [the review's ten
findings](../../code_reviews/wp0.1015.md) at `e7ab1bd`. Inherits
[WP8.30](../phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md)'s browser suite and its rules.

**Delivered.** 298 of the 364 browser test functions are component tests in `web/tests/`, run by `uv run just web-test`:
Vitest draws one view, or the whole page, in a real Chromium over answers recorded from the workbench's server. VER-122
holds those answers to a live server's. The other 66 keep driving the real workbench, and Tier 1 holds what the moved
tests asserted of a file, a scene or the library (VER-79 (d); VER-102 to VER-108, VER-112, VER-115 to VER-118, VER-120,
VER-121 (i) to (m), VER-123 (m); §7.1; §7.6). CI runs two browser legs and two component legs, whose jobs take a median of 20 minutes of
machine time where the eight browser legs took 42. Live: D1's rule places each new GUI test; a component test over 3 s
carries the tag `ci`; a change to what a read answers has its folder recorded again by `uv run just web-answers`; two
legs whose times drift apart are cut again by `uv run just gui-seconds`. Evidence: item 23's Outcome;
[where the suite's time goes](../../../knowledge/07-software-stack/where-the-per-push-suites-time-goes.md);
[what a component test needs](../../../knowledge/07-software-stack/component-tests-over-recorded-answers.md).
Merged, it takes the next alpha tag of the open series. [The review](../../code_reviews/wp0.1015-2.md) left one
item to the author, [REV-0.1015-1](../../project/review/REV-0.1015-1.md), fixed the same day on the author's word: a
component test fails where the page sends a write that the server would refuse.

This plan has no parent phase plan:
[RUL-0.1015-1](../../../specification/history/wp0.1015-browser-tests-to-component-tests.md) sets its scope.
`SPECIFICATION.md` governs; every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Nothing on screen. Of the 334 tests that drive the whole workbench in a browser, 269 become small
tests that draw one part of the page, in the same kind of browser, from answers recorded from the workbench's server.
The 65 that stay open every screen on live data, edit or build in each suite, and check reloads, restarts, two tabs and
plugins. On a finished pull request both kinds together take about 20 minutes of machine time, where the browser tests
took 42. The new tests that take at most 3 seconds also run before a push that changes the workbench, so most broken
screens stop that push.

**Cost.** About 3 to 4 sessions, 10 to 16 agent hours and 8 times you act, among them the merges of this plan and of
three linked pull requests. A push that changes the workbench took 5 minutes 20 seconds, for an estimated 6. One new test
tool, for development only.

**What could go wrong.** A fault that shows only when one screen meets the live server can slip past; you would see it
in use. The recorded answers could fall behind the server; a test fails when a field, a column or a label differs,
though not when a number does. A check could be lost in the move; every moved test is listed with where each of its
checks went, and the names are compared before and after. A few tests may change sides once their code is read.

**Your call.** Do you approve the plan? *Recommendation:* approve it after its review; your three answers are in it.

> **Outcome — WP8.28's tests sorted in.** WP8.28 merged with 26 more browser tests, so the base holds 360 at `5be778d`,
> not 334. By D1's rule 66 stay and 294 move: of the new ones only `ver103_aa_a_columns_edge_dragged…` stays, because it
> claims what a reload gives back. The counts and times below are those of the plan's base, except where an item says.

> **Outcome — WP8.29's tests sorted in.** WP8.29 merged with 4 more browser tests, the `ver123_m` of
> `suites/test_gui_study.py`, so the base holds 364 at `854cc02`: 66 stay and 298 move. All four move, with item 18.
> Two claim what the page alone lays out or opens. The other two edit the sweep's file, and Study's one edit followed to
> its file is already `ver108_c_a_value_typed…`. Served forms gained the key `tips`, among other changes, so every folder
> of answers is recorded again.

## Scope

The author's request: "Move most browser tests down to fast component tests". Ruled by the author (RUL-0.1015-1).

**It delivers** a component test suite for the workbench's front end, in `web/tests/`, and moves 269 of the 334 browser
test functions into it. A component test draws one view, or the whole page, in a real Chromium over answers recorded
from the workbench's server, with no server running. The 65 functions under *What stays* keep driving the real
workbench in `tests/gui/`. They took 527 s of the browser suite's 3,027 s of recorded test time; the 269 took 2,500 s.

**It leaves out** any change to what a screen shows, new claims about the workbench, a component test for a part that no
browser test covers today, and the front end's speed.

**Completion criteria:**

1. Each browser test function of the base is on the list of what stays or is the name of a component test, by the
   command under *Implementation details*.
2. Each assertion a moved test made of the page stands in its component test, and each it made of the server in a Tier 1
   test, by the lists in the items' commit bodies, at review.
3. A recorded answer that differs from what the server gives on the same state, in its keys, its fields, tools,
   columns, titles or labels, or its model, fails a Tier 1 test (VER-122). Numbers and running text are not compared.
4. The component suite passes in its own CI legs, and its tests of at most 3 s in the push gate for a change that
   reaches the workbench.
5. The browser legs fall from eight to two, and five runs of one head pass with no test rerun. The times before and
   after are recorded and gate nothing, as RUL-P8.5-3 has it.

**Why neither a chore nor a phase's work.** It takes several sessions and held three decisions for the author, so it is
more than a chore. No entry or criterion of Phase 8's plan covers it: criterion 21, the tests' steadiness, closed with
WP8.30.

**Overlaps.** No other pull request is open. WP8.28 is planned and not yet built. It changes
`tests/gui/views/test_gui_views_others.py`, `tests/gui/suites/test_gui_study.py` and `web/plugins/views/table/`, so it
merges first, and item 1 sorts its new tests by D1's rule. The later packages of Phase 8 place their tests by the same
rule once part 1 has merged.

## Execution brief

**Dependencies.** WP8.28's merge. **Requirements.** VER-122, new; VER-102 to VER-108, VER-112, VER-115 to VER-118,
VER-120, VER-121 (i) to (m) and VER-123 (m), whose claims about the page change their place and not their content; VER-78, VER-79 (d);
CON-09; §7.1, §7.6;
RUL-0.1015-1 to RUL-0.1015-5, RUL-8.30-4, RUL-8.30-6, RUL-P8.5-3, RUL-P8.5-4, RUL-p1000-6. No open `OPN-` item lies in
its area.

**The specification, amended by this plan's commit:** VER-122 defined, with its row in §7.2 and its lines in the
traceability matrix, and the three rulings recorded. The build amends the rest with what it builds: item 2 §7.1 and
VER-79 (d), item 4 §7.6, items 9 and 10 the matrix's paths.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What stays on the real workbench | A browser test stays only where its claim needs the page and the server together: every tool of a state drawn from live answers; one edit and one build per suite, followed to the file or the store; what outlives a page (a reload, a second tab, a restart, a cut stream, a rebuild); an installed plugin, the console, Comment Mode and the QA agent; a file the server renders; and the window's picture against the browser's own. *What stays* lists the 66 | The page's half and the server's half of every other claim can each be checked alone, and faster; ruled by the author (RUL-0.1015-1) |
| D2. The tool | Vitest 5.1.2 in its browser mode, in headless Chromium through Playwright 1.65.2: `vitest`, `@vitest/browser-playwright` and `playwright`, development packages of `web/` alone | 147 of those that move need a layout, a canvas or a drag, which a simulated page lacks; measured, a real Chromium is as fast; ruled by the author (RUL-0.1015-2) |
| D3. Where it runs | Two legs of its own on every ready pull request, `tests (web-1)` and `tests (web-2)`, cut by the files' times on CI; and in the push gate where the change reaches `web/`, `src/nanopnp/gui/` or `docs/design/tokens.css`, less the tests tagged `ci`, each over 3 s | A draft runs no test, so a broken screen would first be seen once the pull request is ready. The author was told about a minute more a push. At item 13 the stage took over two minutes on four cores, and the author chose the quick tests alone; `gate.sh` says where it passes two minutes again. One leg, as first built, took 688 s, longer than the slowest browser leg before (416 s); ruled by the author (RUL-0.1015-3, RUL-0.1015-4), the number of legs decided at item 23 |
| D4. The answers | Recorded from the real server and committed under `web/tests/answers/<suite>/<state>/`, one folder with its own index for each suite, or `gallery`, `panes` and `project`, and each state its tests need; 8 MB at most in all. Every answer of a folder comes from that one state. A Tier 1 test holds each to a live read of its state (VER-122): the same keys, the same ids, columns, titles and labels in the same order, and the same model of the server's; the glossary and the list of settings are equal | A hand-written answer drifts unseen; a live one brings back the server's cost. Answers of two states would describe two projects on one page. Numbers and running text are not compared, because a mesh and a run's time move; decided by the plan |
| D5. Two ways to mount | `mountView` draws one view over a stand-in for the plugin interface; `openPage` starts the whole page over one folder's recorded answers, once per test file, and `fresh()` takes it back to where it started before each test | The shared views need nothing of the frame. The frame's modules are singletons of the page, and a start for each test would cost 1.7 s where `fresh()` costs 0.2 s; decided by the plan |
| D6. A moved test is split, not dropped | What it asserts of the page goes to the component test; what it asserts of a file, a scene or the library goes to the suite's `_side` test in Tier 1, unless one there already asserts it. The item's commit body lists each moved test with both places | *Regression discipline*: no kept test is weakened; decided by the plan |
| D7. Names | A component test's title is the name of the browser test it replaces, `test_ver103_m_…`; where one becomes several, one keeps the name and the others begin with it. VER-79 (d) reads the titles of `web/tests/` too | The knowledge tags, the `VER-` rows and criterion 1 stay checkable by name; decided by the plan |
| D8. No fixed wait | The guard of RUL-P8.5-4 also reads `web/tests/`, and refuses a `setTimeout` or `setInterval` there off a line marked `fixed-wait:` with its reason | The rule holds for every GUI test; decided by the plan |
| D9. Delivery | A stack of three parts, bottom to top: part 1 (items 1 to 5: the answers and their guard, the tool with the table's tests, the whole page with the form's, the gate and CI); part 2 (items 6 to 13: the other shared views, the frame and the project tree); part 3 (items 14 to 23: the suites, the browser legs cut to two, the records) | Each part passes the gate alone, since a moved test leaves `tests/gui/` in the commit that adds its replacement; ruled by the author (RUL-p986-1). The three parts get one review together, whose fixes stand on part 3 only, so the stack is best merged together; ruled by the author for this package alone (RUL-0.1015-5) |
| D10. Lanes | In part 2, lane A (items 6 to 8, the shared views) and lane B (items 9 to 11, the frame and the project tree), joined A then B at item 12; in part 3, lane A (items 14 to 16: Meso, Molecular, Continuum) and lane B (items 17 to 20: Analysis, Study, Physics, Library), joined A then B at item 21 | About 970 minutes serial and 690 in lanes: 280 saved, 29 %. A moved test is taken at 2.5 minutes: some 5,000 tokens written, assumed, at the 130,000 to 210,000 an agent hour that WP8.31 and WP8.32 measured. Each lane has its own answers, component and Tier 1 files; ruled by the author (RUL-p722-1) and decided by the plan |
| D11. The answers' layout | Each JSON answer has a table's row to a line, and keeps on one line any array or object that holds plain values alone or fits in 120 characters; `.gitattributes` marks `web/tests/answers` as generated, so that GitHub folds it in a diff. `uv run python -m tests.gui.gui_answers [<suite>/<state> ...]` lays folders out again with no server, every folder where none is named, so a rebase's conflict in an answer is resolved by taking the upper part's file and running it | At an indent of 1 the answers were most of the lines of each pull request; ruled by the author on 23 December 2026 during part 3 ("Yes shorten and fold."), to "Write each table row on one line" and "Mark the folder as generated" |

### What stays

By file under `tests/gui/`; every function not listed moves.

| File | Stays |
|---|---|
| `states/` (3 files) | all 4 |
| `frame/test_gui_plugins.py`, `test_gui_comment_mode.py`, `test_gui_frame_console.py`, `test_gui_qa_agent.py` | all 22 |
| `frame/test_gui_frame.py` | 8: `ver102_a`, `_b`, `_c`, `_e`, `_f`, `_i`, `_x`, and `ver102_p_create_study_makes_its_file…` |
| `frame/test_gui_frame_robust.py` | 4: `ver78_k`, and of `ver102_r` the cut stream, the restarted server and the restart notice after a rebuild |
| `frame/test_gui_frame_undo.py` | 2 of `ver102_t`: Ctrl+Z outside a box, and the second page |
| `frame/test_gui_tree.py` | 3: `ver120_i_back_returns…`, `ver120_j_a_new_tab…`, `ver120_m_an_edit_marks…` |
| `views/test_gui_views_map.py` | 2: `ver103_a`, `ver103_c` |
| `views/test_gui_views_others.py` | 3: both of `ver103_y`, and `ver103_aa_a_columns_edge_dragged…` |
| `suites/test_gui_physics.py` | 2: `ver104_a`, `ver104_b` |
| `suites/test_gui_continuum.py` | 3: `ver105_a`, `ver105_b`, `ver105_c` |
| `suites/test_gui_molecular.py` | 3: `ver106_a`, `ver106_c`, `ver116_q` |
| `suites/test_gui_meso.py` | 3: `ver107_a`, `ver107_k`, `ver107_m` |
| `suites/test_gui_study.py` | 3: `ver108_a`, `ver108_c_a_value_typed…`, `ver108_i` |
| `suites/test_gui_analysis.py` | 3: `ver112_i_each_node_selected…`, `ver112_k_a_probe_placed…`, `a_groups_save_the_figure…` |
| `suites/test_gui_library.py` | 1: `ver120_l_a_model_is_made_cloned…` |

`frame/test_gui_frame_layout.py` and `views/test_gui_views_linked.py` keep none and are deleted.

### Grounding

Checked at `fe7c083`, D2 and D4 again at `ef4b195`, and what the review questioned at `e7ab1bd`. "The spike" is a
throwaway copy of `web/` with Vitest 5.1.2, outside the repository, on this 4-core host with the container's Chromium
build 1243.

**D1, what stays.**

- `tests/gui/seconds.json` holds each function's mean seconds on CI, 334 functions in 22 files, 3,027 s. A module
  fixture's set-up falls on the first test that uses it, so a file's sum is firmer than one test's figure.
- The list of what stays was sorted by the tests' names, by a scan of what each test and its module's helpers touch, and
  by a reading of about a tenth of the test files' lines. A test that turns out to need both sides during the build
  stays, and one listed that does not moves; the item's commit body names it.
- `ver102_x` stays: it asserts that a duplicated theme's typed colour, written to the user's settings, colours the page
  after a reload, and `ver102_e` covers only the choice of a shipped theme. Two tests that move also reload, and each
  only to have the page read what the test wrote behind it: `ver102_r_deleting_an_unused_model…` a spare model and a
  setting, `ver104_h` a second study. A component test changes those answers and calls `changed` instead.
- Each suite's screens are the server's: `web/plugins/<suite>/index.ts` (54 to 371 lines) registers tools whose forms
  are `served`, and the views draw the scene their `source` reads (`web/plugins/views/source.ts:Source`). What a suite's
  test checks of the page is therefore the frame's form and the shared views, over that suite's answers.
- The server half already has 11 `_side` files in `tests/tier1/gui/` besides `test_gui_scenes.py`. They do not hold
  every moved assertion: none asserts the clip planes of one subunit's wedge, which `ver107_d` does.

**D2, the tool.**

- The spike's times, each test after its file's first: a table 0.05 s, a plot 0.02 s, a WebGL field map 0.07 s, a drag
  or a wheel on a plot 0.2 s, a Mol* molecule 1.8 to 2.4 s. A file's first test costs 0.6 to 1.8 s more. The same views'
  browser tests take 3 to 21 s each on CI. 95 tests in 21 files took 22 s on two workers and 26 s on four.
- The same table and plot tests took 0.03 to 0.17 s in `happy-dom` once Plotly had loaded; `jsdom` lacks the
  `ResizeObserver` that `web/plugins/views/table/view.ts:mount` constructs. Neither lays out a page or draws WebGL.
- A real drag, a wheel and a click that picks a residue in Mol* work through a Vitest browser command that calls
  Playwright's `page.mouse`, its coordinates offset by the test frame's box. The residue's place is found in a
  screenshot of the canvas, as `tests/gui/gui_views.py:drawn_points` finds it.
- The three packages bring 39 to `web/package-lock.json`: 35 MIT, 3 Apache-2.0 and 1 ISC (CON-09). `web/build.mjs` ships
  only what a build bundles (`rendered`, `licences`), so none reaches the wheel.
- `playwright` is pinned at the version `uv.lock` holds for Python's Playwright, 1.65.2: both want Chromium build 1255,
  so one download serves both suites. The sessions' container has neither; the build it holds is linked as
  `$PLAYWRIGHT_BROWSERS_PATH/chromium_headless_shell`, which the spike ran from. With no browser at all Vitest exits 1,
  naming the missing executable and `npx playwright install`.
- The dependencies the page imports are listed in `optimizeDeps.include`. Without that Vite found them during the first
  run, reloaded the page and failed the file.
- Tried in the spike at the review: a command calling `page.emulateMedia` turned the dark scheme on and off for the
  page's own CSS; a key held by `userEvent.keyboard` reached the `mouse` command's click; a middle press and a double
  click arrived; `userEvent.upload` filled a hidden file input with its bytes. The real clipboard refuses a read without
  a permission, and is one for every worker, so the tests stand in for it.
- With `--browser.trace=retain-on-failure` alone, a trace goes to `__traces__/` beside the test file. With
  `browser.trace.tracesDir` set in the configuration, the same flag keeps that folder, and the trace, its copy and the
  failure's screenshot all lie under `web/.vitest/`.
- Under `NODE_ENV=test`, which Vitest sets, React Aria's virtualiser draws every row whatever its box, and throws on a
  `process` the browser lacks: the log's tab took the frame down. The configuration defines it as `development`.
- Files that one worker runs share the page's `sessionStorage`: a second file read what the first had left.

**D3, where it runs.**

- `.claude/hooks/gate.sh` runs `uv run just web`, then pytest with `(tier1 or tier2) and not ci`, then the self-test. A
  component stage stands after `just web`. The changed paths that its prose check reads tell whether it runs; no
  component test reads `tests/gui/`, so a change there alone does not start it.
- `.github/workflows/ci.yml`: `tests` is a matrix of `tier1`, `tier2` and `gui-1` to `gui-8`; a step counts the `gui-`
  lines, and `tests/gui/gui_shards.py:shares` cuts the suite into as many. `ci-result` needs `tests`, so a `web` line in
  the matrix is required with no other change. A draft's run skips `tests` (RUL-p988-7).
- The suite's estimate is about a minute and a half on two workers: the spike's 95 tests in 22 s, scaled to 269, and
  `fresh()` before each of the 190 that open the whole page. About 20 are Mol*'s, and the files are about 30.
- Measured at `c660e10`, with 180 component tests: the gate's stage took 167 s and the rest of the gate 229 s; run alone,
  the suite took 178 s, its files' times summing to 453 s over Vitest's three workers. Four workers took 179 s, so the
  processor is the limit. Without the six walks of `ver120_i_each_row…` it took 115 s, and without the 36 tests over
  3 s, 55 s. A test tagged `ci` was left out by `--tags-filter='!ci'`.
- Estimated from it: part 3's 127 tests add about 330 s of test time, 184 s at the least (each tool of the recorded
  `project/charged-tube` shown alone took 2.7 s in Meso and Molecular, 0.9 s elsewhere) and up to 700 s (the browser
  tests' seconds times the ratio of the views' or the frame's moved tests), so the stage would take about 5 minutes,
  between 4 and 7.
- Measured again once every wait asks anew and WP8.29 has merged, one run each on four cores, alone: all 180 took 162 s,
  and the 146 without the tag 55 s. WP8.29's four bring part 3's 310 to 314, one of them tagged
  `ci`, so 214 run before a push.
- Two more runs of all 180, before the tags, gave 32 and 29 tests over 3 s, and 34 took over 3 s in one or the other.
  Those 34 carry `ci`; the other 146 took 41 s, run alone.
- Measured at the join of item 21, with all 310 component tests, run alone on four cores: twice 310 s, the files' times
  summing to 862 s and 871 s; 91 took over 3 s in one or the other. The 99 tagged `ci` leave 211 for the push gate,
  which took 78 s.
- Measured at item 23 on CI, in the early run 51294177243 of `4be77fa21`: the one leg `web` took 688 s as a job and 629 s
  of tests, its files' times summing to 1,839 s, beside 429 s for `tier1`, 373 s for `tier2`, and 271 s and 307 s for
  the browser legs. On the 4-core host, alone, the suite took 336 s and 347 s with the trace of every test that this leg
  recorded, and 258 s without: a trace costs about a third more. Item 21's two runs, also without, took 310 s, so the
  host's own spread is up to a fifth. Without it the one leg would still take about 530 s.
- Estimated from those: each of two legs would take about 4.5 minutes of tests and 50 s of set-up, so about five and a
  half minutes as a job. Measured by the five runs of criterion 5: a median of 4.3 minutes of tests and 5.3 as a job. The
  longest file, then Meso's, took 281 s of the leg's and bounds a leg from below, so a third leg would save nothing. On
  the 4-core host the two took 132 s and 137 s.
- `actions/upload-artifact` leaves out a hidden folder unless `include-hidden-files` is set.

**D4, the answers.**

- The scenes are Pydantic models of `src/nanopnp/gui/workbench/scenes.py`, the forms, tools and tool states of
  `forms.py`, and the frame's reads of `frame.py` (`ProjectView`, `QueueView`, `LogLines`, `SettingView`, `Term`,
  `ProblemView`, `ChangedItem`), of `gui/web/tree.py` (`TreeView`, `MarksView`) and of `io/project.py` (`Workspace`);
  `study/map` is `suites/study.py:MapScene`. Recorded or live answers of each of these kinds came back equal from
  `model_validate` and `model_dump(mode="json")`, but a tool's state, which is sent without its null `tip`: so a key
  left out counts as null. `PlotScene` lets an unknown key through, so of Plotly's own part of a plot the guard sees
  nothing.
- Plain dictionaries, with no model: `frame/history`, whose two keys are null until a step is made, `analysis/tree`, and
  the Library's `tree`, `matrix`, `choices` and `differences`, the last of which needs a source that differs, such as
  `nacl-fork` of the state `shared`. `states.py:share` adds two studies, a fork and a spare model to `solved`, so an
  answer of one state never stands in a folder of the other.
- Each of the seven states was built twice, apart, and every read of a walk over its tools compared, 570 in all, by the
  outline VER-122 (c) defines. All agreed but `analysis/tree`, whose ids hold each run's folder, twelve hexadecimal
  digits that differ from build to build; the recorder replaces them. A round trip through the model alone would pass a
  form whose field the server had since renamed.
- What each moved test needs, by the fixture it asks for: the table under *Implementation details*. A page over the
  state `refused` lists its boot's refusal only until `gui_server.reset` opens the project again, so neither the
  recorder nor the guard resets a server.
- `gui_server.Servers` takes a `pytest.TempPathFactory` and skips or fails through pytest, so the recorder runs inside
  pytest. `gui_server._ask` parses every body as JSON; the answers also need an arrays body, a plugin's file and a read
  answered as text (`interface.py:Text`, a molecule's file).
- `web/src/scenes.d.ts` mirrors the scenes by hand, and no test compares the two; this package adds none.
- A recorded answer holds the project's temporary folder, in the JSON head of some arrays bodies too (a map's chooser),
  and the package's version. The recorder replaces both.
- Sizes, measured by walking each state: a page's start reads about 25 kB in all; the shared views' gallery 1.1 MB, the
  revolution 480 kB of it; the charged tube's density map 823 kB, the pore's 1.4 MB, its mesh 676 kB and its structure
  240 to 477 kB; every other read at most 207 kB. Indented, a state's other reads are 280 to 870 kB over all its suites,
  so the folders come to about 5 MB, and about 7 MB with the pore's density map and mesh.
- As recorded by item 1 and laid out by D11, `gallery/solved` holds 27 answers in 1.4 MB, its charts 437 kB of it, and
  `panes/charged-tube` 34 in 0.1 MB. D11 took the two folders' JSON from 55,946 lines to 7,027, and from 992 kB to
  772 kB. No test asserts what the potential's revolution draws, so it is not recorded.
- The states come up in 1 to 2 s, but `solved` in 15 s and the pore in 19 to 23 s. The guard's cases on `solved`,
  `shared` and the pore are marked `ci`, so the push gate leaves them to CI's Tier 1 leg.

**D5, the mounts.**

- `web/plugins/views/index.ts` registers each kind with `mount(element, context, workbench)`. A stand-in that implements
  `WorkbenchApi`'s `server`, `views`, `state` and `drawn` draws all six kinds, checked for the table, plot, map,
  equations and molecule. `web/src/platform/server.ts:decodeArrays` is exported and reads a binary answer.
- The page loads Mol*, KaTeX and the tokens from addresses that `web/build.mjs` fills by copying. A middleware of the
  test configuration that sends those files from where they lie loaded all three; Vite's own handling rewrites them.
- `web/src/main.tsx` starts the page as it is imported, on `#workbench`. With `fetch` and `EventSource` replaced before
  the import, the listing's `base` and `module` pointed at the plugins' sources, and 33 recorded answers, the page was
  ready in 1.7 s. A value typed in the served form then reached the write in 0.1 s, naming the project's folder.
- A page cannot reload inside a component test, because the reload ends the test's own frame. None that moves needs one
  (D1).
- `web/src/platform/server.ts:upload` sends its form with `XMLHttpRequest`, not `fetch`. A stand-in for it in the spike
  took the page's upload, its file's name and its bytes.
- `web/src/platform/state.ts` reads `sessionStorage` as it is imported, and `frame/places.ts:takeKept` opens the page on
  the place kept there under the project's folder, which the recorder makes `/project` in every folder.
- `fresh()` was built in the spike over the page's own modules: `frame/store.ts:store`,
  `platform/workspace.ts:workspace`, `platform/state.ts:state` and `platform/notices.ts:notices`. After tests that
  folded the tree and the properties, narrowed the window, showed another suite, opened a dialog and typed in a form,
  the page's `state()` equalled the start's, in any order of the tests, in 0.1 to 0.5 s. Waiting out the layout's save,
  300 ms (`main.tsx:save`), made it 0.3 to 1.1 s.
- The fixture plugin `panes` (`tests/gui/gui_frame.py:PANES_SOURCE`, `PANES_MODULE`) is Python behind a front end of its
  own: its front end is served as it is, and its answers are recorded.

**D7 and D8, the guards.**

- `tests/tier1/architecture/test_written_architecture.py`: `_tag_misses` and `_test_files` read Python under `tests/`
  alone. 24 knowledge tags in 8 notes name a test that moves, four of them by path. The change adds the titles of
  `web/tests/**/*.test.ts` to the names defined, and accepts a tag's and a specification's path under `web/tests/`.
- `tests/tier1/architecture/test_fixed_waits.py:GLOBS` reaches `tests/` alone, through `TESTS`.
- `web/tsconfig.json` includes `src` and `plugins`; with `tests` added, `tsc` passed on a test, the typed `mouse`
  command and Vitest's types. `web/biome.json` reads every file under `web/`, so the recorded answers are left out of
  it.

**The specification.** Item 2 adds a NOTE to §7.1, after the browser suite's: what a component test is; D1's rule; and
that a `VER-` row's claim about the page may be checked over the recorded answers of the state it names, its server half
in Tier 1, so that VER-102 to VER-120 stand as they read. Three lines of the matrix name a browser file for a test that
moves, VER-102 (d), (u) and (w) under FR-34 and FR-35; items 9 and 10 give them the new paths. Item 4 adds to §7.6 the
leg, in the table's first row, and the gate's stage, in the per-push and front-end NOTEs.

### Implementation details

**Item 1, the answers.** A folder is `web/tests/answers/<suite>/<state>/`, the state one of the fixture states or the
pore's project, and its `index.json` both asks for the answers and names them:

```json
{
  "plugin": "gallery",
  "answers": {
    "gallery/table": { "file": "table.json", "type": "json", "model": "gui.workbench.scenes.TableScene" },
    "gallery/field?quantity=potential": { "file": "field.bin", "type": "arrays", "model": "gui.workbench.scenes.MapHead" },
    "meso/map?model=charged-tube": { "like": "gallery/solved:gallery/field?quantity=potential", "type": "arrays", "model": "gui.workbench.scenes.MapHead" },
    "analysis/tree": { "file": "tree.json", "type": "json", "model": null }
  }
}
```

A key is a read, `<plugin>/<name>` and its query sorted by name; `api/plugins` and a file under `plugins/` are keys too.
A key's values stand as they are, not percent-encoded, and `/project` in one is the live project's folder when it is
asked. `type` is `json`, `arrays` or `file`, the last for a plugin's file and a read answered as text, whose entry the
recorder gives the media type sent, `media`. A `json` file holds the read's value alone. The entries' order is the order
they are asked in: the gallery's outline gives its marks their vertices, so `gallery/marks` stands after it. `plugin` is `gallery`
(`gui_server.GALLERY_SITE`), `panes` (`gui_frame.PANES_SITE`) or null. `model` is a path under `nanopnp`, with `[]`
after it for a list of it and `{}` for tool states by item and tool. An answer over 250 kB is recorded only where a test
asserts something of what it draws; elsewhere its entry names with `like` another's entry of the same model, which
answers in its place. `frame/log` is recorded at `after=0`, and `openPage` answers its later reads from it.

`tests/gui/gui_server.py` gains `fetched(served, method, path, body=None) -> tuple[int, str, bytes]`, the status, media
type and body as they are, out of `_ask`, which then parses what it gives. `tests/gui/gui_answers.py` holds what the
recorder and the guard share: `live(served, key)`, by `fetched`; `standing(served)`, the pairs of what each build
changes and what stands for it, applied to every string of a JSON body and of an arrays body's head, and backwards to a
key before it is asked: the project's root and `/project`, the version and `0.0.0`, and the twelve hexadecimal digits of
each run's folder that `analysis/tree` names and `000000000001` onwards, in that tree's order; `outline(value)`, as
VER-122 (c) defines it; and `record(folder, served)`, which writes each JSON answer as `laid_out(value)` gives it (D11).

The recorder is the guard's own fixture. `tests/conftest.py` declares `--record-answers FOLDER`, `all` for every folder,
beside `--record-ci-tests`; `uv run just web-answers <folder>` passes it to `tests/tier1/gui/test_gui_answers.py` under
`NANOPNP_REQUIRE_BROWSER=1`. The file's module fixture has a `Servers` of its own, never reset and never written to, and
records a folder the option names, from a server apart, before the tests compare it. A new folder starts as an `index.json` written by hand.
The guard has one test per letter of VER-122, (b) and (c) for each folder. `biome.json` leaves `tests/answers` out, and
`.gitattributes` gives `web/tests/answers/**/*.bin` `-text`.

The folders, by the state each moved test asks for today:

| Folder of `web/tests/answers/` | Plugin | Item | Its tests |
|---|---|---|---|
| `gallery/solved` | `gallery` | 1 | every test of a shared view |
| `panes/charged-tube` | `panes` | 1, then 9 and 10 | the frame's, Undo's over Physics' form among them |
| `panes/empty` | `panes` | 9 | `ver102_w_modified_only…`, and the empty project's half of `ver102_h` |
| `panes/refused` | `panes` | 9 | `ver102_d` |
| `project/shared` | null | 11 | the tree's and the map's; three cases of the walk `ver120_i_each_row…`, one of `ver120_i_models_carry…` |
| `project/charged-tube`, `project/uncharged`, `project/refused` | null | 11 | a case each of the walk; for `refused`, also one of `ver120_i_models_carry…` |
| `meso/pore`, `molecular/pore` | null | 14, 15 | the suite's |
| `meso/charged-tube`, `molecular/charged-tube` | null | 14, 15 | `ver107_n`; `ver106_k` |
| `continuum/charged-tube`, `continuum/refused` | null | 16 | the suite's; `ver105_i` |
| `analysis/solved`, `analysis/charged-tube` | null | 17 | the suite's; `test_before_any_run…` |
| `study/solved`, `physics/charged-tube`, `library/shared` | null | 18, 19, 20 | the suite's |

A page draws one folder, so the tests of a file's second state stand in `<name>.<state>.test.ts` beside it, such as
`continuum.refused.test.ts`, and a test over several states becomes one test for each (D7).

**Item 2, the tool.** `web/vitest.config.mjs`, not type-checked, as `build.mjs` is not:

- `include` is `tests/**/*.test.{ts,tsx}`, `expect.poll`'s timeout `PATIENCE_MS` of `web/tests/patience.ts`, 30 s, which
  every other wait takes too, and `testTimeout` and `hookTimeout` twice that; the browser is headless Chromium at
  1440 × 900 with `gui_server.BROWSER_ARGS`' four flags; `optimizeDeps.include` names each package of `dependencies` the
  page imports, and `react/jsx-dev-runtime`.
- `executablePath` is `NANOPNP_CHROMIUM`; else Playwright's own where it is installed; else
  `$PLAYWRIGHT_BROWSERS_PATH/chromium_headless_shell` where that stands.
- `browser.trace.tracesDir` is `.vitest/traces`, the mode `off` unless the flag of item 4 sets it.
- A middleware sends `/plugins/views/molstar/`, `/katex/` and `/tokens.css` from `vendor/` and `docs/design/`, as they
  are.

What a moved test needs of the browser past Vitest's own `userEvent`, all of it in item 2, since a lane changes neither
the configuration nor these files. The three commands stand in the configuration; `web/tests/browser.ts`
types them and holds the stand-ins, each undone after its test:

| Need | How | First tests |
|---|---|---|
| A real mouse | command `mouse(steps)`, through `page.mouse`, each point offset by the test frame's box: a move, a press and a release of a named button, a double click, the wheel; `userEvent.keyboard("{Shift>}")` holds a key through it | `ver103_d`, `ver103_s_a_middle_drag…`, `ver117_k` |
| An element clicked | `press(() => element, "double"?)`, the real mouse at the middle of its box, once `aim` finds it still for two frames and with nothing over it, asked for anew at each try; `drag(from, by)` drags. `userEvent.click` and `getByRole` misread the name of an element whose style adds a glyph with a spoken text, `content: "▲" / ""`, as every table head and row button here has, and wait 30 s for it | all |
| An element's role and spoken name | command `named(role, name)`, how many have exactly both, by Playwright's own reading | `ver103_z_a_rows_button…` |
| The dark scheme | command `scheme("dark" \| null)`, through `page.emulateMedia`; `mountView`'s `state.theme()` follows the media query, as the page's does | `ver103_i`, `ver103_x_a_maps_save_png…` |
| The clipboard | `clipboard()` stands for `navigator.clipboard`: `writeText`, `write` and `readText` over one text the test reads and sets | the copies of `ver103_x`, `ver102_r_the_log…`, `ver117_k`, `ver117_l`, `ver115_m` |
| A download | `saved()` lists each link clicked with a `download` name, with its name and its `Blob`, and starts none; a picture is read by `createImageBitmap` | the four `…save_png…` and `…save_svg…` of `ver103_x` |
| A new tab | `tabs()` stands for `window.open` and lists each tab with the address it was sent to | `ver115_m_copy_python…` |
| A file of this computer | `userEvent.upload` with a `File` | `ver102_m_a_file_from_this_computer…`, `ver106_i`, `test_a_section_plot…` |
| The window's size; a picture of a canvas | `page.viewport`; `page.screenshot` with `save: false` | `ver102_q`; `ver103_l` |

`uv run just web-test [arguments]` installs `web/`'s packages as `just web` does and runs `npx vitest run`. `.gitignore`
gains `.vitest/`.

```ts
// web/tests/answers.ts: a folder's recorded answers by read, each asked for a fresh copy. A value may be a function of
// the query, and either may give a promise, so that a test holds an answer back. `write/<plugin>/<name>` answers a write.
export type Answers = Record<string, unknown | ((parameters: Record<string, unknown>) => unknown)>;
export function answersOf(folder: string): Promise<Answers>;
/** A write sent: its values, and each file sent with it by its part, the name and the bytes in the `File`. */
export interface Write { name: string; values: Record<string, unknown>; files: Record<string, File> }
// web/tests/mount.ts
export interface Mounted {
  element: HTMLElement;
  handle: ViewHandle;
  drawn(): number;
  refusal(): string | null;
  writes: Write[];
  asked: string[];
  changed(...topics: string[]): void;
  execute(id: string): unknown;                  // a command the views' plugin registered
  commands: ReadonlyMap<string, Command>;
  executed: { id: string; args?: Record<string, unknown> }[];  // what the view asked the workbench to run
  notices: string[];
}
export function mountView(kind: string, subject: Record<string, string>, answers: Answers, size?: [number, number]): Promise<Mounted>;
// web/tests/page.ts
export interface OpenPage {
  answers: Answers;
  writes: Write[];
  asked: string[];
  errors: string[];                              // what the page wrote to the console as an error
  streamed(channel: string, data: unknown): void;
  probe(view: string): Record<string, unknown> | undefined;
  measure(view: string, name: string): unknown;
  quiet(): Promise<void>;                        // no request in flight, no save waiting
  changed(...topics: string[]): void;
  execute(command: string, parameters?: Record<string, unknown>): Promise<unknown>;
  state(): Record<string, unknown>;
  fresh(): Promise<void>;
}
export function openPage(folder: string, change?: (answers: Answers) => void): Promise<OpenPage>;
```

`asked` lists the reads sent, by key. A read with no answer rejects, and fails the test by its name after it.
`mountView` waits for the first draw, and every view it mounts is disposed after the test. `changed` runs the listeners
of a topic, so that the view reads again.

**Item 3, the whole page.** `openPage`, called once in a file's `beforeAll`, clears `sessionStorage`, so that the page
opens on no place an earlier file left; replaces `fetch`, `EventSource` and `XMLHttpRequest`; and gives the page's own
plugins their sources as modules (`base` `/plugins/<name>/`, `module` `index.ts`) and a fixture plugin its recorded
front end. It then lets `change` alter the answers the page starts on, which only what the page reads once needs, such
as a plugin whose module is missing (`ver102_w_a_suite_whose_plugin…`, in a file of its own); imports
`web/src/main.tsx`; and waits for `data-ready` and for `state().pending` to be 0. It keeps that start: the store's whole
state, the layout, the selection, each plugin's kept values and `state()`.

The stand-in for `XMLHttpRequest` answers an address under `/api/write/` alone, with what `server.ts:upload` uses:
`open`, `setRequestHeader`, `upload.onprogress`, `send`, `abort`, `status`, `responseText` and the three handlers. It
takes the values and the files from the form sent and answers as a write does. Any other address goes to the browser's
own request, by which Mol* reads a molecule's files. A write answers null and names no topic unless `answers` holds its key. The page's save of
its layout, `frame/workspace`, is answered and left out of `writes`.

`fresh()`, in `beforeEach`, takes the page back to its start, in this order: the window's size, 1440 × 900, and the
focus let go; the recorded answers given back; once no request is in flight (`server.pending()`), the notices withdrawn
and each value a plugin kept set back, or to undefined where the start had none; every view closed, the store's state
set and the layout restored under `keepingSelection`; the selection; two animation frames later, once *Back*'s trail has
heard the move, the trail, the tools shown, the study and the tool again; then `writes` and `asked` emptied. The
settings, and so the theme and the keys, follow the store's. It ends by comparing `state()`, less `mounts`, `revs`,
`notices`, `probes`, `boxes` and `pending`, with the start's, and fails the test where they differ, so that a leak is
named where it happens.

It leaves what a module or a drawn component holds that `state()` does not show: the tree's branches shut by hand, the
log's search, the queue's list or table, the palette's recent commands, the maps' and molecules' linked cameras, and the
form of the tool the page starts on. A test that changes one of these stands in a file of its own.

**Each moved test** (items 2, 3, 6 to 11 and 14 to 20), one file at a time:

1. List its assertions. One about the page goes to a component test under the same name; one about a file, a scene or
   the library goes to the suite's `_side` file, or `test_gui_scenes.py` for a shared view, unless a test there holds
   it.
2. Where a step went through the server, the component test asserts the write the page sends, then changes the recorded
   answer in the keys that write changes, calls `changed` and asserts what the page draws. The Tier 1 test asserts that
   the write gives that answer; a write that the fixture plugin `gallery` or `panes` answers has no such half, because
   its answer is the tests' own.
3. A reload that only had the page read what the test wrote behind it becomes a changed answer and `changed`. A test
   that claims something of a reload stays in the browser (D1), so no component test sets `sessionStorage`.
4. Wait with `expect.element`, `expect.poll` or `vi.waitFor`, never a timer, and for what comes to rest with `still` of
   `web/tests/views/helpers.ts`, which counts frames: a frame may take over 1 s on CI. A reading taken once, right after
   an action, is right only where the action itself draws it; what a read, a frame or a layout draws is asked for until
   it stands, and a wait's function finds its element anew at each try. `pressed` and `focused` of
   `web/tests/frame/frame.ts` and `page.execute` wait until the page has no request in flight, because an answer may draw
   the button again under a press. A value shown is compared with the answer's own text.
5. Run the file twice more with `--sequence.shuffle.tests`, so that no test leans on the one before it.
6. Give each test that takes over 3 s in a run of every component test the tag `ci`, `{ tags: ["ci"] }` after its title
   (RUL-0.1015-4), by the `duration` that `uv run just web-test --reporter=json --outputFile=<file>` writes. A lane
   shares the computer with the other, so it tags by a run of its own files, and the join runs them all and corrects.
7. Delete the browser test in the same commit, and list `name | component file | Tier 1 test` in the body.

A test that proves to need both sides stays and joins *What stays*, and the body says why.

**Criterion 1's command**, at each part's close, `B` being the base's commit, `854cc028a` with 364 browser test
functions since WP8.29 merged; it prints nothing:

```bash
comm -23 <(git grep -hoE '^def test_\w+' "$B" -- tests/gui | cut -c5- | sort -u) \
  <({ git grep -hoE '^def test_\w+' -- tests/gui | cut -c5-; git grep -hoE '"test_\w+"' -- web/tests | tr -d '"'; } | sort -u)
```

**Item 4, the gate and CI.** In `gate.sh run`, after `just web`: where the changed paths its prose check reads match
`^(web/|src/nanopnp/gui/|docs/design/tokens\.css$)`, `check "component tests" uv run just web-test`, from item 13 with
`--tags-filter=!ci` (RUL-0.1015-4), whose failure over a missing browser adds "Install it with `uv run playwright install chromium`, or name one in NANOPNP_CHROMIUM." In
`ci.yml`, the matrix gains `- shard: web` (since item 23 `web-1` and `web-2`), for which the browser is installed as for a
`gui-` leg, `just web` and pytest are skipped, and `uv run just web-test --shard=K/2` runs, which `web/vitest.config.mjs` cuts by `web/tests/seconds.json`.
It records no trace; where it fails, its failed files run once more with `--browser.trace=retain-on-failure`, and the leg
stays failed. A failure uploads `web/.vitest/`, which holds the traces, the screenshots and the first run's report, with
`include-hidden-files: true`. The texts that say where a GUI test goes and
which command runs it are brought into line: `.claude/rules/tests.md` (D1's rule, and `web/tests/**` in its `paths`),
`tests/README.md`, `CLAUDE.md`'s command table, `CONTRIBUTING.md` (by `.claude/rules/user-docs.md`),
`.claude/workflow/helper.md`, `np-implement/SKILL.md`, `np-chore/SKILL.md`, `np-plan/wp.md` and `steward/failures.md`.
`docs/project/updating-a-dependency.md` says that the two Playwrights move together.

**The lanes.** A lane writes what the table names and its test files, and only reads `test_gui_answers.py`. Neither
writes `web/tests/{answers,browser,mount,page}.ts`, `web/vitest.config.mjs` or `tests/gui/gui_*.py`; a helper that only one file needs stands in it.

| Part, lane | Items | Writes | Its test files |
|---|---|---|---|
| 2, A | 6 to 8 | `web/tests/views/`, `web/tests/answers/gallery/`, `tests/gui/views/`, the knowledge note on Mol*'s pick buffer | those of `web/tests/views/`, `tests/gui/views/`, `test_gui_scenes.py` |
| 2, B | 9 to 11 | `web/tests/frame/`, `web/tests/answers/{panes,project}/`, `tests/gui/frame/`, the matrix | those of `web/tests/frame/`, `tests/gui/frame/`, `test_gui_frame_side.py`, `test_gui_settings.py`, `test_gui_history.py` |
| 3, A | 14 to 16 | `web/tests/suites/{meso,molecular,continuum}*.test.ts`, `web/tests/answers/{meso,molecular,continuum}/`, their browser and `_side` files, the knowledge note on the structure's layers | the same |
| 3, B | 17 to 20 | `web/tests/suites/{analysis,study,physics,library}*.test.ts`, `web/tests/answers/{analysis,study,physics,library}/`, their browser and `_side` files | the same |

| Part | Items | Its pull request |
|---|---|---|
| 1 | 1 to 5 | `feat: WP0.1015 — fast component tests for the workbench (part 1 of 3)` |
| 2 | 6 to 13 | `feat: WP0.1015 — fast component tests for the workbench (part 2 of 3)` |
| 3 | 14 to 23 | `feat: WP0.1015 — fast component tests for the workbench (part 3 of 3)` |

### Work items

The counts are those of `fe7c083`, with WP8.28's tests added in items 2 and 18 and WP8.29's in item 18.

- [x] 1. This plan's *What stays*, brought up to `main` by D1's rule; `tests/gui/gui_answers.py`,
  `tests/gui/gui_server.py`, `tests/conftest.py`, `justfile`, `.gitattributes`, `web/biome.json`,
  `web/tests/answers/gallery/solved/` and `panes/charged-tube/`, `tests/tier1/gui/test_gui_answers.py` (D1, D4); done
  when `tests/tier1/gui/test_gui_answers.py` passes. **Executor:** main
- [x] 2. `web/package.json`, its lock, `web/vitest.config.mjs`, `web/tsconfig.json`, `justfile`, `.gitignore`,
  `web/tests/{answers,browser,mount}.ts`, `web/tests/views/table.test.ts`: the tool, every
  command and stand-in of *Implementation details*, `mountView` and the table's 24 tests moved, those of its paced read among them; `test_written_architecture.py` and `test_fixed_waits.py` reading `web/tests/`; §7.1's NOTE
  and VER-79 (d) (D2, D5 to D8); done when `web/tests/views/table.test.ts`,
  `tests/tier1/architecture/test_written_architecture.py`, `tests/tier1/architecture/test_fixed_waits.py` and
  `tests/gui/views/test_gui_views_others.py` pass. **Executor:** main
- [x] 3. `web/tests/page.ts`, `web/tests/frame/form.test.ts`: `openPage`, `fresh()` and the 5 tests of `ver102_j` and
  `ver102_s` moved (D5, D6); done when `web/tests/frame/form.test.ts`, `tests/tier1/gui/test_gui_answers.py` and
  `tests/gui/frame/test_gui_frame.py` pass. **Executor:** main
- [x] 4. `.claude/hooks/gate.sh`, `.github/workflows/ci.yml`, §7.6 and the texts *Implementation details* names (D3);
  done when the land's push gate passes, its log naming the component tests. **Executor:** main
- [x] 5. Close part 1 (D9); done when it lands and its pull request is open. **Executor:** main
- [x] 6. `web/tests/views/{map,linked}.test.ts`: the map's 27 tests and the linked views' one moved, and
  `tests/gui/views/test_gui_views_linked.py` deleted (D6, D7); done when both component files,
  `tests/tier1/gui/test_gui_scenes.py` and `tests/gui/views/test_gui_views_map.py` pass. **Executor:** np-builder, lane
  A
- [x] 7. `web/tests/views/{plot,equations,revolved}.test.ts`: 24 tests moved (D6, D7); done when the three component
  files, `tests/tier1/gui/test_gui_scenes.py` and `tests/gui/views/test_gui_views_others.py` pass. **Executor:**
  np-builder, lane A
- [x] 8. `web/tests/views/molecule.test.ts`: 17 tests moved, a residue found in a screenshot of the canvas (D6, D7);
  done when it, `tests/tier1/gui/test_gui_scenes.py` and `tests/gui/views/test_gui_views_others.py` pass. **Executor:**
  np-builder, lane A
- [x] 9. `web/tests/frame/{form,tools,dialogs,settings,plugins}.test.ts`, `settings.empty.test.ts` and
  `problems.refused.test.ts` beside them, `web/tests/answers/panes/`: the other 31 tests of `test_gui_frame.py` moved,
  by what each drives (D4, D6, D7); done when the seven component files, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_frame_side.py`, `tests/tier1/gui/test_gui_settings.py` and `tests/gui/frame/test_gui_frame.py` pass. **Executor:** np-builder, lane B
- [x] 10. `web/tests/frame/{layout,robust,undo}.test.ts`: 31 tests moved, and `test_gui_frame_layout.py` deleted (D6,
  D7); done when the three component files, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_history.py`,
  `tests/gui/frame/test_gui_frame_robust.py` and `tests/gui/frame/test_gui_frame_undo.py` pass. **Executor:**
  np-builder, lane B
- [x] 11. `web/tests/frame/project.test.ts` and its files for `charged-tube`, `uncharged` and `refused`,
  `web/tests/answers/project/`: the project tree's and the map's 7 tests moved (D4, D6, D7); done when the four,
  `tests/tier1/gui/test_gui_answers.py` and `tests/gui/frame/test_gui_tree.py` pass. **Executor:** np-builder, lane B
- [x] 12. Join lanes A and B (D10); done when both lanes' commits are on the branch and it lands. **Executor:** main
- [x] 13. Close part 2, with the component stage's time read from the land's log and the author's answer to it built
  (D3, D9; RUL-0.1015-4); done when it lands and its pull request is open. **Executor:** main
- [x] 14. Meso's 24 tests moved: `web/tests/suites/meso.test.ts` and `meso.charged-tube.test.ts`,
  `web/tests/answers/meso/` (D4, D6, D7); done when both,
  `tests/tier1/gui/test_gui_answers.py`, `tests/tier1/gui/test_gui_meso_side.py` and
  `tests/gui/suites/test_gui_meso.py` pass. **Executor:** np-builder, lane A
- [x] 15. Molecular's 15, the same files by its name (D6, D7); done when `web/tests/suites/molecular.test.ts`,
  `web/tests/suites/molecular.charged-tube.test.ts`,
  `tests/tier1/gui/test_gui_answers.py`, `tests/tier1/gui/test_gui_molecular_side.py` and
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** np-builder, lane A
- [x] 16. Continuum's 15 (D6, D7); done when `web/tests/suites/continuum.test.ts`,
  `web/tests/suites/continuum.refused.test.ts`, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_continuum_side.py` and `tests/gui/suites/test_gui_continuum.py` pass. **Executor:**
  np-builder, lane A
- [x] 17. Analysis's 24 (D6, D7); done when `web/tests/suites/analysis.test.ts`,
  `web/tests/suites/analysis.charged-tube.test.ts`, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_analysis_side.py` and `tests/gui/suites/test_gui_analysis.py` pass. **Executor:**
  np-builder, lane B
- [x] 18. Study's 35 (D6, D7); done when `web/tests/suites/study.test.ts`, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_study_side.py` and `tests/gui/suites/test_gui_study.py` pass. **Executor:** np-builder, lane
  B
- [x] 19. Physics' 10 (D6, D7); done when `web/tests/suites/physics.test.ts`, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_physics_side.py` and `tests/gui/suites/test_gui_physics.py` pass. **Executor:** np-builder,
  lane B
- [x] 20. The Library's 8 (D6, D7); done when `web/tests/suites/library.test.ts`, `tests/tier1/gui/test_gui_answers.py`,
  `tests/tier1/gui/test_gui_library_side.py` and `tests/gui/suites/test_gui_library.py` pass. **Executor:** np-builder,
  lane B
- [x] 21. Join lanes A and B (D10), the tag `ci` checked by a run of every component test; done when both lanes' commits
  are on the branch and it lands. **Executor:** main
- [x] 22. `.github/workflows/ci.yml`: legs `gui-1` and `gui-2` alone; the helpers of `tests/gui/gui_*.py` that no test
  uses deleted; `tests/ci_tests.txt` recorded again by `uv run just ci-tests`; `tests/README.md`'s leg names (D3); done
  when `tests/gui/states/` passes and the land's push gate does. **Executor:** main
- [x] 23. `tests/gui/seconds.json` by `uv run just gui-seconds`, the five runs of criterion 5 and the times before and
  after; a knowledge note, *Component tests over recorded answers*, with the note on where the suite's time goes;
  `changelog.d/wp0.1015.md`; this plan's Outcome, status and the hand-off (D9); done when the land's push gate passes
  and the code and review say so. **Executor:** main

  > **Outcome — five runs of one head passed, and the browser legs' machine time fell by half.** Run 51362528932 of
  > `deda55cc3`, attempts 1 to 5: every job passed and no test was rerun (criterion 5). Before, the medians of five runs
  > of eight browser legs; after, those of two browser and two component legs. Each figure is a median of its own, so
  > the two kinds do not add up to their total:
  >
  > | | Before | After |
  > |---|---|---|
  > | The legs' tests together | 2,018 s | 950 s: 459 s browser, 544 s component |
  > | The legs' jobs together | 2,520 s | 1,208 s |
  > | The slowest leg's tests | 340 s | 295 s |
  > | The slowest leg's job | 416 s | 349 s |
  >
  > Three earlier heads had failed a component test on CI, each because a test did not wait for the page; the shared
  > waits of `web/tests/` answer that. The slowest job is now `tests (tier1)`, a median of 440 s.
  >
  > **The push.** Part 3's land took 320 s in its gate, within the 6 minutes that the author chose on (RUL-0.1015-4), and
  > part 2's 226 s. The records hold no estimate of the component stage alone; with the rest of the gate then taking 229 s,
  > the 6 minutes left it about 130 s. It took 120 s, 42 s more than the 78 s that item 21 measured for its tests alone,
  > and stands at the limit past which the gate asks for more tags. Pytest took 183 s, 3 s past the
  > gate's usual 180 s. A run of all 314 component tests, in two halves on four cores, then showed nine untagged tests
  > over 3 s, at 3.0 to 4.1 s; §7.1 has them tagged `ci`, which leaves 205 for the push: 85 s, run alone.

  > **Outcome — one review of the three parts, and the whole package's cost.** The review (RUL-0.1015-5, base
  > `3ce3555e`, head `bad701d1`) made nine findings: eight are fixed on part 3, most of them checks of what the server
  > sends that no test held once a test had moved, and one was left to the author,
  > [REV-0.1015-1](../../project/review/REV-0.1015-1.md). The fixes add Tier 1 tests, seven of them tagged `ci` by
  > hand. Part 3's push gate then took 236 s, of it 85 s the component tests. The In brief estimated 3 to 4 sessions,
  > 10 to 16 agent hours and 8 touches. Measured over part 3's branch, which carries the log of all three, before this
  > record: 3 sessions and 30 sub-agents, 13.8 agent hours, 19 touches, 1.82 M tokens written and 286 M read from the
  > cache. Five windows of `np-implement` read 11,244 to 17,212 words before their first edit, over the 10,000-word
  > limit.
  >
  > That item was fixed on 23 December 2026, on the author's word ("Resolve the open item as well."), in a commit of
  > its own on part 3 (VER-122 (f), (g)). The component tests run with the check sent no write that the server would
  > refuse, so none was corrected. It adds three component tests, to 317, of them 208 for the push, and six quick Tier 1
  > tests.

### Verification

A component test obtains its view from `mountView` or its page from `openPage`, over a folder of `web/tests/answers/`.
A Tier 1 test uses its file's `Bench` or fixture, and a browser test that stays keeps its fixture.

| Test file | Where | Claim | Oracle |
|---|---|---|---|
| `tests/tier1/gui/test_gui_answers.py` | Tier 1 | VER-122 (a), files, entries and size; (b), each answer and its live read by its model; (c), each answer's outline and its live read's; (d), the glossary and the settings; (e), a key and a field's id renamed, a field dropped, and an answer of another model, one assertion each | The server's models; a live read of the folder's own state, through the file's own `gui_server.Servers`, never reset, with no browser; the changed copy failing |
| `tests/tier1/gui/test_gui_answers.py`, added after the review | Tier 1 | VER-122 (f): the arguments of each write in `web/tests/writes.json`; an argument renamed, removed, added or newly required, and a write added or removed | The handlers registered, asked by the server's own check of a write |
| `web/tests/writes.test.ts`, added after the review | component | VER-122 (g): each stand-in fails the test that sends a write the server would refuse | A write misnamed, one with an argument too many and one without an argument it needs |
| `web/tests/views/*.test.ts` | component | VER-103 (b), (d) to (x), VER-112 (d), VER-117 (k) and VER-118 (p), on the page's side | The recorded scene's own values and texts, the write sent |
| `web/tests/frame/*.test.ts` | component | VER-102 (d), (h), (j) to (y), VER-112 (k) and VER-120 (i), (j), (m), on the page's side | The recorded form, tree or map; the write sent; the box measured |
| `web/tests/suites/*.test.ts` | component | VER-104 to VER-108, VER-112, VER-115 (m), VER-116 to VER-118, VER-120 (k), (l), VER-121 (i) to (m) and VER-123 (m), on the page's side | The suite's recorded form, table and scene; the write sent |
| `tests/tier1/gui/test_gui_scenes.py`, `test_gui_*_side.py`, `test_gui_history.py`, `test_gui_settings.py` | Tier 1 | The same rows on the server's side, where no test there holds an assertion yet | The library's own read; the file written |
| `tests/gui/` | browser | What stays: VER-78, VER-101 and the 66 functions' letters | As today |
| `tests/tier1/architecture/test_written_architecture.py` | Tier 1 | VER-79 (d): a tag naming a component test's title or path passes, and one naming no title fails | A tag planted in the test |
| `tests/tier1/architecture/test_fixed_waits.py` | Tier 1 | No `setTimeout` or `setInterval` in `web/tests/` off a marked line | The files' text; a planted line |

The gate's stage, the CI leg and criteria 1, 2 and 5 are checked by their logs, the command above and review. No
tolerance changes: a tolerance a moved test holds against the library goes with that assertion to Tier 1.

```bash
uv run just web-test
uv run pytest tests/tier1/gui/test_gui_answers.py tests/tier1/architecture/test_written_architecture.py \
  tests/tier1/architecture/test_fixed_waits.py
NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load <the item's files of tests/gui/>
```

### Out of scope

- A test that `web/src/scenes.d.ts` equals the server's models: none planned. A changed scene fails VER-122, its answer
  is recorded again, and the component test over it shows what the page then draws.
- The speed of the page and of its views: WP8.15.
- Component tests on Windows and macOS: none; browser rendering is tested on Linux alone (`.claude/rules/tests.md`).
- Component tests of the example plugin and Comment Mode, whose browser tests stay: none planned.
- The open review item of the browser suite, REV-8.24-1: Phase 8, as its file says.

### Open questions

None.
