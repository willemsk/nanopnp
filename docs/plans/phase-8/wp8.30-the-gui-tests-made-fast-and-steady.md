# WP8.30 — The GUI tests made fast and steady

**Status: planned, not started.** Drafted at `23a9a1d` and finished on 17 December 2026 by Opus 5.5 at `xhigh`, the
author's choice, the draft's helper resumed with the author's two answers. Lanes: serial (D8). Amended in flight on
17 December 2026 at the author's word, "I will execute on the reorg in this WP": D9 to D14 drafted after item 12 by
Opus 5.5 at `xhigh`, the author's choice, from [the reorganisation's note](../sessions/test-reorganisation.md); their
rulings asked. Inherits the Phase 8
plan's entry and criterion 21, [RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)
(its open decision 13 is this plan's), [RUL-8.30-1 and RUL-8.30-2](../../../specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md),
chore PR #893's research, and [WP8.23](wp8.23-the-plugin-interface-opened.md)'s merged tests.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.30 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The workbench's browser tests take 14 to 17 minutes of every pull request's checks and sometimes
fail by chance: they wait fixed times and start a browser and a workbench for almost every file. After this
package each parallel worker keeps one browser and one workbench per test state, and each test puts back what it
reads before it starts. Two slow test projects are built once per run. Tests wait for what they need,
never for a set time, and the page reports how many requests it still has in flight, so a check that nothing was
sent is exact. A lint rule and a guard test refuse fixed waits from now on. On macOS, a finished workbench that
nothing has collected yet reads as stopped. Nothing on screen changes.

**Cost.** About 2 sessions, 5 to 10 agent hours and 2 more touches: this plan's merge and the package's. About 4
hours of CI while the sessions wait: three timed runs before, five in a row after, and one on all three platforms.

**What could go wrong.** Tests sharing a workbench could see each other's leftovers; that shows as a failed run among
the five, which is fixed and never rerun. The saving may fall short of the predicted 10 to 12 minutes; it is
recorded only. The macOS fix is checked before the merge only by the three-platform run. A failure
rooted in the workbench's own code is fixed in the package, or comes to you if it is large.

**Your call.** Do you approve the plan? *Recommendation:* merge it; both your answers are in it.

## Execution brief

Scope: the GUI tests under `tests/tier1/` (`test_gui_*.py`, the helpers `gui_*.py`, `conftest.py`), CI's test jobs,
ruff's configuration, `.claude/rules/tests.md`, the page's test hook (RUL-8.30-1) and
`src/nanopnp/gui/web/background.py:process_alive`. It follows WP8.23's merge (RUL-P8.5-1). Pointers: CON-13; VER-78
and VER-101 to VER-113, whose tests are converted with their assertions unchanged; §7.6; criterion 21. No screen
changes, so no digest. No clause changes: the hook is not specified, and the test servers keep VER-78's `--state`
and temporary configuration folder.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Measures and the steady runs | Before: three runs of the PR's first head, which adds only `--durations=30`; after: the first three of five steady runs, a push and four whole reruns of one head. Each is `tests (tier1)`'s seconds. A failed run is a flake fixed in the package and the count restarts; a cause outside `tests/` needing more than a small fix goes to the author | Criterion 21 (RUL-P8.5-3); the reading decided by the plan |
| D2. One Chromium and one server per state per worker | Session `browser` and `servers` fixtures in `tests/tier1/conftest.py`; a server per state and fixture plugin. At its entry a test stops the queue, resets the files, reopens the project, and resets the user settings and suite values it reads; it asserts only on what it adds to a log that only grows. One that changes the items or store, or reads the boot's refusal, keeps a private server; a file walking the history or leaving delayed calls keeps its own | RUL-P8.5-2; a switch of project drops the booted refusal and walk, so the reset (open decision 13) is decided by the plan |
| D3. Fixture projects under a lock | `solved` and the pore built once per run for every worker under `FileLock`, keyed by name and build arguments, nothing kept between runs; each server serves a copy | RUL-P8.5-2; a cache between runs would key its builder's code, so the key and lock (open decision 13) are decided by the plan |
| D4. Waits on conditions | `gui_server.until` keeps the one `time.sleep` (`noqa: TID251`); page conditions by `expect(...)` or `wait_for_function`; "nothing more happens" waits for the action's end, then the hook's `pending` at nought; the idle test on `context.clock` | RUL-P8.5-2, RUL-P8.5-4; the `noqa`'s helper decided by the plan; the count ruled by the author (RUL-8.30-1) |
| D5. A fixed wait refused | TID251 bans `time.sleep` in `tests/tier1/{test_gui_*,gui_*}.py` alone; `tests/tier1/test_fixed_waits.py` refuses `wait_for_timeout`, `networkidle` and a `time.sleep` off a `noqa: TID251` line there; *Determinism and speed* names both and D2's reset | Ruled by the author (RUL-P8.5-4) |
| D6. CI | `--durations=30` on every CI pytest call; `--dist worksteal` on the PR's Tier 1 shard alone; `test_gui_frame.py` split into four; the browser download cached, kept only if its step's median falls 5 s or more | RUL-P8.5-2; Tier 2's module fixtures would be set up again in each worker that steals, so worksteal's reach is decided by the plan; the cache ruled by the author (RUL-8.30-2) |
| D7. A macOS zombie read as ended | Without `/proc`, `process_alive` reads `ps -o stat=`; a leading `Z` has ended. A test of an ended, unreaped child; a dispatched three-platform run before the merge | RUL-P8.5-2; with no structure to misread where no PR leg checks, `ps` over libproc is decided by the plan |
| D8. Lanes | Serial: about 465 min; lanes A (items 7, 9) and B (items 8, 10) about 370 min; 95 min saved is under a quarter of serial | *Does it pay* fails; ruled by the author (RUL-p722-1) and decided by the plan |
| D9. The reorganisation in this package | *Drafted; the author's, asked.* WP8.30 takes it as items after 14 and before the records, in this pull request; its plan then holds about 6,500 words against 3,850, the caps waived for this plan alone, as RUL-7.08-4 waived WP7.08's | The author's words of 17 December 2026; `np-plan/wp.md`'s *Scope* splits a package its caps cannot hold, so the waiver is the author's |
| D10. The order of proof | Item 13's ubuntu and Windows passes stand. Item 14 reads three whole reruns of the PR's run on `9f827df`, which hit the cache: the cache's verdict, and the converted suite's `tests (tier1)` median before the move. Then D12, D11, D13 and D14, a dispatched run of the moved tree, the records, and the five steady runs of the final head, each test leg's median recorded and the slowest set against 931 s. *The macOS leg is the author's, asked* | Criterion 21's five runs prove the head that merges, and the cache's steps settle before that head; decided by the plan |
| D11. The browser suite | `tests/gui/` (`frame/`, `states/`, `suites/`, `views/`), outside the tiers, marked `gui` by its `conftest.py`: the 17 files with a `browser` test, the nine browser helpers and `gui_server.py`; `test_gui_frame.py`'s server test goes to `tests/tier1/gui/test_gui_server.py`. `addopts` selects `tier1 or tier2 or gui`; the push gate's selection stands and runs none; `ci` marks Tier 2's heavy tests alone; Tier 1's `conftest.py` refuses a test of its tier taking `browser`. CI's legs `gui (suites)` (suites, states) and `gui (frame)` (frame, views) spread by worksteal; Tier 1 by loadfile, without Playwright | Ruled by the author in the discussion of 17 December 2026, to be recorded; the legs and their spread decided by the plan. Amends §7.1, §7's index, §7.6, VER-78, VER-101 to VER-108 and §8.4.4 |
| D12. pytest-playwright | 0.10.0 in `dev`. `tests/gui/conftest.py` overrides `browser_type_launch_args` (`BROWSER_ARGS`, `NANOPNP_CHROMIUM`), `browser` (VER-78's skip or fail, `expect`'s 30 s) and `browser_context_args` (1440 × 900); pages come from `page`, `context` and `new_context`, but in two module fixtures; `_launch` goes. The legs pass `--tracing retain-on-failure --screenshot only-on-failure` and upload `test-results/` on a failure, kept 7 days. Built first, the files where they are; a misfit goes to the author | Ruled by the author, to be recorded; the overrides and the vetting decided by the plan |
| D13. Folders and imports | Tier 1's and Tier 2's files move, names unchanged, into folders named after §5.1's subpackages, by name prefix, else the subpackage a file imports most; `tier1/architecture/` holds the guards and `records` tests, `tier2/examples/` the examples' tests. `__init__.py` in `tests/` and each folder beneath; imports absolute from `tests.`; `tests/__init__.py`'s `REPOSITORY` and `TESTS` replace each `Path(__file__)…parents[k]`; no `.git-blame-ignore-revs` | The folders ruled by the author, to be recorded; packages over `importlib` mode, which bars the 16 imports between test modules, decided by the plan |
| D14. Records and guards | One scripted commit moves the files and rewrites the 109 live records and `tests/data/ledger.json`'s test names; dated records stay as written. A `records` test fails a knowledge `[tested: …]` tag or a specification path naming a missing test file, test or class, and two test modules of one name. TID251 holds in `tests/{gui,tier1/gui}/**/*.py`, and `test_fixed_waits.py` reads both folders at any depth | RUL-P8.5-4 follows its files; decided by the plan |

### Grounding

**D1.**
- `.github/workflows/ci.yml:tests` runs `uv run pytest -rs -n auto --dist loadfile -m "$SHARD and not slow"` and
  appends `### tests ($SHARD): N s, pytest exit S` to `$GITHUB_STEP_SUMMARY` only; no API reads a step summary.
- The pytest step of `tests (tier1)` took 888, 846, 1,037, 1,034 and 878 s, and `playwright install --with-deps
  chromium` 23 to 30 s, in pull-request runs 50054819726, 50049498789, 50014561370, 49951714340 and 49913630706
  (GitHub's jobs API, 16 and 17 December 2026).
- The PR's legs run on ubuntu alone; a `workflow_dispatch` without `full` runs `platforms` (`changes`' mode `main`).

**D2.**
- `tests/tier1/gui_views.py:browser`, `gui_states.py:browser` and `test_gui_frame.py:browser` are module fixtures,
  each a Playwright and a Chromium, imported by test files; `test_gui_plugins.py` calls `gui_server._launch` in
  `loaded` and in one test. A session fixture imported into two modules runs once per module (pytest 9.2.0,
  checked), so one per worker must live in a `conftest.py`.
- Once `sync_playwright().start()` runs, its loop is the thread's running loop until `stop()`: there `asyncio.run`
  raises `RuntimeError` and a second `sync_playwright().start()` raises, while `asyncio.run` in a new thread runs
  (Playwright 1.65.2, checked). `asyncio.run` stands once each in `test_gui_frame_side.py` and
  `test_gui_plugin_side.py`, nowhere else under `tests/`.
- `tests/tier1/conftest.py:pytest_collection_modifyitems` marks `ci` by the name `browser` in `item.fixturenames`.
- Servers today: a module fixture per file and state (`gui_views.serve`, `gui_physics.served`,
  `gui_molecular.served`), and per test in 19 `with _serve(...)` blocks of `test_gui_frame.py` and in
  `test_gui_physics.py:test_ver104_a_…`. The frame's `charged`, `tight`, `robust` and `undoing` are all
  `charged-tube` with the panes plugin (`site`, from `tests/conftest.py:extension_distribution`).
- Each file's `shown` fixture restores its files at teardown and sends its suite's resets
  (`test_gui_continuum.py:shown`: `set … action=cancel`, `pick … id=None`, `clear`; `test_gui_study.py:shown`;
  `test_gui_molecular.py:shown`; `test_gui_physics.py:shown`: `equations action=dismiss`).
- `api/project/window.py:ProjectWindow`'s `current`, `workspace` and `settings` read the project file held in
  memory, which each window write saves to disk; only `Project.reload` (an undo, `states.py`'s comparison) and
  `frame/open-project` (`Project.open`, then `Opened.switch`) read it again.
- `src/nanopnp/gui/workbench/opened.py:Opened` keeps a queue, log and history per project folder for the server's
  life; `Opened.switch` keeps the folder's queue and history and builds a `Workbench` with no `refusal` or `held`,
  which only `frame.py`'s `_problems`, `store` and `clean_store` read. `cap_store` removes nothing with no cap set,
  the default.
- `Opened.later` holds delayed calls no read shows: continuum's `_rebuild`, 0.5 s after a grip's `handle` write,
  which only `test_gui_continuum.py` sends, and meso's polls of its own processes outside the queue. Study's
  `_follow` only reads and ends once every entry has. `frame/cancel-all` stops the queue; `frame/queue` gives each
  entry's `status` (`waiting`, `running`, `done`, `failed`).
- `frame.py:Frame.setting` with `scope="user"` loads the user's file, saves it and calls `reload_settings`;
  `value=None` takes a setting back. `Frame.clear_finished` and `cancel_all` take no value, `open_project` takes
  `path`, and `app._unbound` answers 422 to a value a handler cannot take.
- `test_gui_frame.py`'s `tight`, `robust` and `undoing` are module servers whose tests each write their own values,
  and walk the history, on that server alone; elsewhere a test undoes only the step it made (`test_gui_physics.py`'s
  `c`, `test_gui_study.py`, `test_gui_meso.py`).
- The panes plugin (`PANES_SOURCE`) holds `VALUES`, `WRITES` and `SHOWN` in the server's memory.
- Tests that change the project's items or store, read its refusal or open another project: `test_gui_physics.py`'s
  study `other`, `test_gui_frame.py`'s `d` (`refused`'s refusal), `i` (opens a copy), `p` (creates a study), `q` at
  700 (`new-model`), `r` (clone, rename, delete), `v` (deletes a node) and `y` (cleans the store).
- Python sends a write with the cookie the server sets for `/?token=`, as `gui_server._status` and
  `test_gui_workbench.py` do; a write that calls `frame._project` names the project's root.

**D3.**
- `src/nanopnp/gui/web/states.py:boot` took 12.2 s for `solved` (a solve, two sweep points, a comparison), 0.5 to
  0.8 s for `charged-tube`, 0.3 s for `uncharged` and none for `refused`, after imports, on this 4-core host.
  `.claude/scripts/gui/pore.py:build` took 15.8 s; `gui_molecular.served`, `test_gui_meso.py` and
  `test_gui_history.py:pored` each build it.
- `solved` boots in `test_gui_analysis.py`, `test_gui_study.py` and, through `gui_views.served`, the three
  `test_gui_views_*.py`; `--state solved` builds it anew each time.
- `src/nanopnp/gui/web/server.py:main`'s `--project` sets `walk=True`, so `_boot` calls `boot_project`, as `boot`
  does for a state; `nanopnp gui <folder>` (`cli/workbench.py:_gui`) opens without a walk, as the pore is served.
- A copied project (13 MB `solved`, 36 MB pore) copies in about 10 ms. Its run records name the old folder and
  store; `gui/web/runs.py` and `api/project/runs.py` read the project's own store first. Walked again, a copy's
  `case` hash differs and its protonation, region, mesh and charge hashes are equal (measured).
- `tests/conftest.py:shared_directory` with `FileLock` and a staged rename (`cylindrical_pore_case`) is the pattern.

**D4.**
- `time.sleep` is called 33 times in eleven `test_gui_*.py` and two helpers, 17 in `test_gui_frame.py`; one more
  is a child's program in `test_gui_detach.py` (`-c "import time; time.sleep(120)"`). `wait_for_timeout` stands
  21 times in six test files and once in `gui_states.py:_choose`; `networkidle` nowhere. `asyncio.sleep` in
  `test_gui_frame_side.py` is not a fixed wait of criterion 21.
- `until` is written five times (`test_gui_analysis.py`, `test_gui_study.py`, `test_gui_physics.py`,
  `gui_continuum.py`, `gui_molecular.py`) with `time.sleep(0.1)`.
- Fixed waits by kind: polls of a file, a read or a process (`_becomes`, `_writes`, `test_gui_detach.py`); a save
  before a reload (`SAVED_WAIT_S` = 2 s, four times); "nothing more happens" (`SETTLE_S` = 1 s six times, 300 to
  1,000 ms windows); a fake server's or job's hold; and the idle test, `test_ver102_b_…_idle_send_nothing`,
  `IDLE_S` = 10 s.
- The holds are source run elsewhere: `test_gui_detach.py`'s `SILENT` (`Handler.do_GET`) in a child Python, `RUN`'s
  `sleep_until_cancelled` in a spawned `SolverProcess` given the `multiprocessing` event `cancel`, and
  `test_gui_plugin_side.py`'s `wait` job in its server, polling `job.cancelled`, for which `jobs.py` offers no wait.
- `web/src/main.tsx`'s `nanopnp.state()` holds no count of requests in flight; `save` arms a 300 ms timer
  (`SAVE_AFTER_MS`). `web/src/platform/server.ts:server`'s `listing`, `read`, `arrays`, `send` and `upload` make
  the page's requests (`write` calls `send`); `upload` is not `async`, a `Promise` around an `XMLHttpRequest`; two views fetch a file directly (`views/revolved/view.ts`, `views/molecule/view.ts`).
- Playwright 1.65.2: `clock.install` fakes `setTimeout`, `requestAnimationFrame` and `performance`; `pause_at` then
  `run_for` fires the timers due; `expect` waits 5 s unless `expect.set_options`; `page.expect_response` waits for a
  matching response.

**D5.**
- `pyproject.toml` selects no `TID` rule; `RUF` (with RUF100) is selected. Ruff 0.17.6, checked:
  `[tool.ruff.lint.flake8-tidy-imports.banned-api] "time.sleep"` with `"!tests/tier1/{test_gui_*,gui_*}.py" =
  ["TID251"]` flags `time.sleep` and `from time import sleep` in those files alone, and `# noqa: TID251 - <reason>`
  passes RUF100.

**D6.**
- `.github/actions/tier12/action.yml` passes `--durations=20`; `ci.yml`'s `nightly` and `tier3` jobs pass none.
- 48 Tier 2 and 77 Tier 1 files hold module fixtures; pytest-xdist 3.8.0's `worksteal` splits the collection
  evenly, then moves half a queue, so a module's fixture is set up in each worker running one of its tests.
  `gate.sh run` and `justfile` keep `--dist loadfile`.
- `test_gui_frame.py` holds 77 tests by server: `charged` or the test's own (`a` to `p`, `s`, `v`, `w` to `y`),
  `tight` (`q`), `robust` (`r`), `undoing` (`t`, `u`).
- Playwright's CI guide advises against caching the browser: its restore takes about as long as the download, and
  the system packages install each run. `uv.lock` pins `playwright` 1.65.2.

**D7.**
- `src/nanopnp/gui/web/background.py:process_alive` reads `/proc/<pid>/stat` after `os.kill(pid, 0)` and returns
  true without `/proc`; `same_process`, which `find` and `stop` call, calls it. `test_gui_detach.py:_reap` reaps
  the server its test parents (chore PR #893).

**D9.**
- Outside its Outcomes the plan holds 3,773 words, 1,620 of them outside `### Grounding` and `### Implementation
  details` (caps 3,850 and 1,650). RUL-7.08-4 waived the caps for WP7.08's plan alone, at the author's choice.
- Only Phase 8's stream is open (`docs/plans/current.md`), so moving the test files conflicts with no other
  package's branch.

**D10.**
- PR run 50124241966 on `9f827df`, worksteal's first: `tests (tier1)` 1,359 s (2,556 passed in 1,356.19 s),
  `tests (tier2)` 341 s, the browser's install a cache miss of 25 s. Like item 2's runs it had two workers: `-n auto`
  counts physical cores through psutil. Its 30 slowest ran 1.2 to 2.0 times item 2's attempt 1, non-GUI setups
  among them (`test_models.py`'s 70.37 s against 56.48 s).
- Dispatched run 50124274109 on `9f827df`: ubuntu and Windows passed; on attempts 1 and 2 no hosted runner took the
  macOS leg ("Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times").
  Since chore PR #893 merged, three pushes to `main` passed on the three platforms and a fourth's macOS leg found no
  runner.
- `ci.yml:concurrency` puts a pull request's runs in one group with `cancel-in-progress`, so a push cancels a rerun of
  an older run still going.
- AZ8: a package's `/np-ship` reads no platform leg and dispatches no run. The Phase 8 plan's criterion 13 asks the
  three platforms on the close's own run (AY4), its pull request a draft until then (RUL-P7.1-5).

**D11.**
- 282 of Tier 1's 2,556 tests take `browser` and so carry `ci` (`tests/tier1/conftest.py:pytest_collection_modifyitems`),
  in 17 files: `test_gui_frame{,_layout,_robust,_undo}.py`, `test_gui_plugins.py`, the three `test_gui_states_*.py`,
  `test_gui_{analysis,continuum,meso,molecular,physics,study}.py` and `test_gui_views_{map,others,linked}.py`. Each
  of their tests takes it but `test_gui_frame.py::test_ver102_g_…`; the other 18 `test_gui_*.py` (247 tests) take none.
- `gui_{analysis,continuum,frame,meso,molecular,physics,states,study,views}.py` are imported by browser files alone;
  `gui_server.py` also by nine non-browser `test_gui_*.py` and `test_cli.py` (`require_front_end`).
- `pyproject.toml`'s `addopts` selects `(tier1 or tier2)`, `gate.sh run` `(tier1 or tier2) and not ci`, CI's `tests`
  legs `"$SHARD and not slow"`; `platforms` and `full-matrix` run `uv run pytest` through `.github/actions/tier12`,
  where no browser is installed and the browser tests skip.
- Each tier's `conftest.py` marks by `Path(item.path).is_relative_to(_TIER_DIR)`, which holds in a subfolder.
- VER-78 and VER-101 to VER-108 name CI's tier-1 leg as where `NANOPNP_REQUIRE_BROWSER=1` fails a missing browser;
  §7.6's front-end NOTE names CI's Tier 1 leg; §8.4.4's restructuring rule names Tiers 1 and 2 and the `ci` tests;
  §7's index says a test's tier is its directory.
- With four workers at items 7 to 10: the frame's four files 66 s, the seven suite files 181 s (with History's 48
  tests, which take no browser), the views' three 109 s.

**D12.**
- pytest-playwright 0.10.0 (PyPI, 8 October 2026; Microsoft; Apache-2.0) needs `playwright>=1.18`, `pytest>=7,<10`
  and `python-slugify>=6,<10`; `pytest-base-url` (MPL-2.0) comes only with its `base-url` extra. python-slugify 9.2.1
  is MIT and needs text-unidecode 1.3, Artistic or GPL-2+. None is in `uv.lock`; a dependency group never reaches a
  wheel. Playwright's Python documentation names the plugin; PyPI holds no PEP 740 provenance for 0.10.0.
- Its source: `browser` is `launch_browser()`, `browser_type.launch(**browser_type_launch_args)`; the session
  `playwright` fixture runs `sync_playwright().start()`, so `gui_server._launch`'s second start would raise;
  `pytest_generate_tests` parametrizes `browser_name` (`[chromium]`) on each test whose fixtures include `page`,
  `context`, `new_context`, `browser` or `browser_type`; traces and screenshots cover contexts from `new_context`
  alone; an autouse session fixture deletes `--output` (`test-results/`, not ignored by git) at each worker's start;
  a `pytest11` entry point loads it in every run.
- 85 `new_page(` and 3 `new_context(` calls open the browser tests' pages, each at 1440 × 900;
  `test_gui_views_others.py:page` is the module's own fixture over `browser`; `test_gui_plugins.py:noted` and
  `test_gui_views_map.py:run_fields` open pages in module fixtures. No other test takes a fixture of the plugin's names.

**D13.**
- Tier 1 holds 169 test files and 11 others, Tier 2 69 and 4; no two test modules share a name; no `__init__.py`
  stands under `tests/`; pytest 9.2.0 imports in `prepend` mode.
- Test modules import one another 16 times (`test_project.py` from `test_models.py`, `test_mesh_error.py` from
  `test_mms.py`, …), and 75 lines import the GUI helpers, by bare name.
- propka 3.5.1 installs a top-level `tests` package in `site-packages`; `tests/conftest.py` registers itself as
  `tests.conftest` for `gui_server.py`, `gui_frame.py` and `test_forces.py`.
- Probed with this pytest: given `__init__.py` in `tests/` and each folder, the repository leads `sys.path`, `tests` is
  the repository's, and two `test_same.py` collect as `tests.gui.test_same` and `tests.tier1.mesh.test_same`.
- 54 test and helper files reach the repository by `Path(__file__)…parents[2]`, or `tests/` by `parents[1]`, 61 times; a folder
  deeper they point into `tests/`, and `test_mesh_sizing.py:SHIPPED_CASES` would glob nothing.
- `git blame` follows a whole-file rename (git 2.43, checked): an unchanged line keeps its commit. GitHub's rebase
  merge rewrites SHAs, so an ignore list written in the pull request names no commit of `main`.

**D14.**
- 466 tracked files outside `tests/` name `tests/tier1` or `tests/tier2`. Live: 109, with 1,048 such lines: 72
  knowledge notes, `specification/` outside `history/`, the matrix, `.claude/` rules, skills and two scripts,
  `examples/*/README.md`, four `data/` files, five `docs/project/` files, `docs/design/kernel.md`, `docs/sweeps/`,
  `docs/validation/`, `CONTRIBUTING.md`, `pyproject.toml`, `.gitattributes` and `.github/`. Dated: `docs/code_reviews/`,
  `docs/plans/`, `specification/history/`, `docs/project/review/` (44 items, all `fixed`), `docs/design/audit/`,
  `CHANGELOG.md`, `knowledge/log.md`.
- 67 knowledge notes hold 524 `[tested: tests/tier…]` references, each to an existing file and each `::` name to an
  existing test or class; the specification names 73 test files, all existing. Five live records name a missing file,
  each a history (`git show 3782c43:…`, "since withdrawn") or the template's `test_x.py`.
- `tests/data/ledger.json` names 81 tests by path (`tests/conftest.py:LEDGER_FILE`; `docs/scripts/generate.py`).
- Ruff 0.17.6, probed: `"tests/*"`'s ignores reach nested files, and `"!tests/tier1/{test_gui_*,gui_*}.py"` lifts
  TID251 from a moved file, so its `time.sleep` would pass; `"!tests/{gui,tier1/gui}/**/*.py"` bans it in both
  folders at any depth and nowhere else. Moved, `test_fixed_waits.py:_files` reads none and fails `FEWEST_FILES`.
- The gate runs the `records` tests on a prose-only change (`gate.sh`; `.github/scripts/prose-only.sh`).

### Implementation details

**Items 2 and 17, the measures.** Once the PR's run on the head ends, `gh run rerun <run id>` (the whole run, never
`--failed`), each after the last attempt ends; read an attempt with `gh run view <id> --attempt <k> --log | grep
'### tests (tier1)'` and the Playwright step's seconds from `--json jobs`. Item 2 records the three seconds, their
median, the Playwright step's median and attempt 1's 30 slowest tests; item 17 does so over five passing attempts of
one head, the after median of attempts 1 to 3. A failure is fixed and landed, and item 17 restarts at attempt 1.

**Item 4, the hook.** `server.ts`: a counter raised on entry and lowered in a `finally` of `listing`, `read`,
`arrays` and `send`, and in `upload`'s promise's `.finally(...)`, read by `server.pending()`. `main.tsx`: `saveArmed`, true while `save`'s timer waits; `nanopnp.state()` gains
`pending: server.pending() + (saveArmed ? 1 : 0)`.

**Item 5, the seams.** In `tests/tier1/gui_server.py`:
- `until(test, what, timeout_s=30.0)` polls every 0.05 s and fails naming `what`; its sleep carries `# noqa: TID251
  - the poll's interval, in a loop that ends on its condition or its deadline`. `quiet(page)` waits
  `window.__nanopnp.state().pending === 0`.
- `Served` (`url`, `origin`, `config`, `root`, `cookie`) moves here from `gui_views.py` and `test_gui_frame.py`.
  `Servers.get(state, site=None, own=None)` starts a server on first use and keeps it by `(state, site, own)`, `own`
  naming one for a file's tests alone, which `reset` is not sent to; `Servers.private(state, site=None)` is a
  context manager for one test; `close()` stops all. `empty`,
  `charged-tube`, `uncharged` and `refused` start by `--state` through `CLI`; `solved` by `MODULE` `--project
  <copy>`; the pore by `CLI` `<copy>`. Sites: none, `gallery` (`gui_views.gallery().install`), `panes` (the frame's
  folder, built once per worker).
- `fixture_project(tmp_path_factory, name)` builds `solved` with `states.boot(SOLVED, built)` or the pore with
  `gui_molecular.pore().build(built, RESIDUES)` (the project's root inside `built = shared / f"gui-{key}"`) under
  `FileLock(shared / f"gui-{key}.lock")` unless `shared / f"gui-{key}.built"` stands, which it then writes; keys
  `solved` and `pore-100-130`. A server copies it with `shutil.copytree`. The build is not renamed into place: a
  run record names its folder and store, and a reader given no store reads the one it names.
- At the ready line `Servers` snapshots every file under the project's root but `store/`, and the configuration
  folder. `reset(served)`, by `post(served, owner, name, values)`: `frame/cancel-all` with no value, `until`
  `frame/queue` lists no `waiting` or `running` entry, `frame/clear-finished` with no value; rewrites each changed
  file and deletes added files and empty folders outside `store/`; where the state has a project, `frame/open-project`
  with `path` the root; restores the configuration folder; `frame/setting` for `theme` with the snapshot's value
  (`null` where unset) to reload it.
- `run_apart(main)` runs `asyncio.run(main())` in a new thread and returns its value or raises its error; the
  `asyncio.run` of `test_gui_frame_side.py` and `test_gui_plugin_side.py` call it. `test_gui_plugins.py`'s two
  `_launch` calls become the session `browser`; each test file drops `browser` and `Served` from its imports.
- `tests/tier1/conftest.py`: session `browser` (`gui_server._launch`) and `servers`; `expect.set_options(timeout=30_000)`.
- `gui_views.py`, `gui_states.py` and `test_gui_frame.py` lose `browser`; `gui_views.served` becomes
  `servers.get("solved", "gallery")`; `gui_physics.served` and `gui_molecular.served` take `servers`;
  `gui_states._choose`'s loop becomes `wait_for_function(..., polling=SETTLE_MS)`, the last view list kept on
  `window`; the `until`s of `gui_continuum.py` and `gui_molecular.py` call `gui_server.until`.

**Items 7 to 10, the conversions.** Each test of a shared server calls `reset(served)` and its suite's reset (today's
teardown writes, moved to `reset_<suite>` in the suite's helper) before opening its page.

| Today | Now |
|---|---|
| A Python poll with `time.sleep` | `gui_server.until` |
| `time.sleep(SAVED_WAIT_S)` before a reload | `page.expect_response` on the save's write around the action |
| A 300 to 1,000 ms or `SETTLE_S` window | the action's end (an `expect(...)`, a probe's count, its response), then `quiet(page)` |
| `wait_for_timeout` in a poll loop | `wait_for_function` on its predicate |
| A wait after a style change | `wait_for_function` on the measure standing over two animation frames |
| The idle test | `context.clock.install()` before both `goto`; after `VIEWS_DRAWN`, `pause_at`, listen, `run_for(IDLE_S * 1000)`, `quiet`, assert |
| `SILENT`'s `do_GET` | a wait on a module `threading.Event` that its `do_POST` sets |
| `RUN`'s `sleep_until_cancelled` | `cancel.wait()` |
| The `wait` job's poll of `job.cancelled` | kept, its line marked `# noqa: TID251 - the job's cancel, polled; jobs offer no wait` |
| A child that sleeps | `[sys.executable, "-c", "import sys; sys.stdin.read()"]`, ended by closing its input |

The frame's helpers, constants and `PANES_SOURCE` go to `gui_frame.py`, whose panes plugin gains a write `reset`
emptying `VALUES` and `SHOWN`, sent at each entry; `q` goes to `test_gui_frame_layout.py`, `r` to
`test_gui_frame_robust.py`, `t` and `u` to `test_gui_frame_undo.py`. `tight`, `robust` and `undoing` become
`servers.get("charged-tube", "panes", own=<name>)`, and `test_gui_continuum.py` and `test_gui_meso.py` take one of
their own, each keeping today's resets; D2's item-changing tests use `private`.
`test_gui_history.py:pored` and the pore servers use `fixture_project`. Run browser files with
`NANOPNP_REQUIRE_BROWSER=1`; a file over about 4 minutes goes to a `RUN` hand-back.

**Item 10, the zombie.** Without `/proc`, `process_alive` runs `ps -o stat= -p <pid>` (5 s bound): empty output or a
leading `Z` is ended; an `OSError` or a timeout keeps `True`. The test starts `[sys.executable, "-c", "pass"]`,
waits `until` `process_alive` is false (10 s), then reaps it with `wait`.

**Item 12.** `pyproject.toml`: `"TID251"` in `select`, the ban's message naming `gui_server.until`, and the negated
ignore of D5. The guard test reads both globs, is parametrized on the three tokens, asserts the list of `file:line`
hits is empty, and that it read at least 40 files. `ci.yml`: `--dist ${{ matrix.shard == 'tier1' && 'worksteal' ||
'loadfile' }}`; a step writing Playwright's locked version to `$GITHUB_OUTPUT`, `actions/cache@v6` on
`~/.cache/ms-playwright` keyed `playwright-${{ runner.os }}-<version>`, then `playwright install-deps chromium` on a
hit, else `playwright install --with-deps chromium`. `tests.md` names TID251, the guard, `until`, `quiet` and
`reset`, and drops its WP8.30 deferral.

**Items 13 and 14.** `gh workflow run ci.yml --ref <branch>`. The cache stays if three completed `tests (tier1)`
runs that hit it have a median of the version, cache-restore and install steps' summed seconds at least 5 s below
item 2's Playwright step median; otherwise its steps are removed.

### Work items

- [x] 1. `ci.yml`'s `tests`, `nightly` and `tier3` pytest calls and `tier12/action.yml`: `--durations=30`; the summary line through `tee -a` (D1, D6); done when the code and review say so, alone on the PR's first head. **Executor:** main
- [x] 2. The before measure in this plan (D1); done when the code and review say so, its numbers in its Outcome. **Executor:** main

  > **Outcome — the before median is 931 s, the Playwright step's 38 s.** CI run 50072258545 on the PR's first head
  > `db800ee`, job `tests (tier1)`, three whole-run attempts: attempt 1 913 s (pytest exit 1, 2551 passed and 1 failed
  > in 911.17 s), attempt 2 1224 s (2552 passed in 1221.17 s), attempt 3 931 s (2552 passed in 929.44 s); median
  > 931 s. Attempt 1's failure was a flake: `test_gui_views_others.py::test_ver103_m_…` on worker gw0 waited 30.13 s
  > for `input[data-read='12.5']` after Enter and timed out. The `uv run playwright install --with-deps chromium`
  > step took 38, 31 and 52 s; median 38 s. Attempt 1's 30 slowest, in seconds, `call` unless marked `setup`:
  > `test_models.py::test_fr39_a_…` 56.48 setup; `test_gui_views_others.py::test_ver103_m_…` 30.13;
  > `test_gui_molecular.py::test_ver106_a_…[pore_served]` 26.17; `test_project.py::test_fr39_a_…` 25.76 setup;
  > `test_gui_molecular.py`: `test_ver106_h_…` 23.79; `test_gui_meso.py::test_ver107_m_…` 22.64;
  > `test_gui_molecular.py`: `test_ver106_m_…` 19.80, `test_ver106_e_…` 18.56; `test_gui_meso.py::test_ver107_f_…`
  > 17.23; `test_gui_frame.py::test_ver102_b_…` 16.22; `test_gui_meso.py::test_ver107_a_…[pore_served]` 16.00;
  > `test_gui_views_others.py::test_ver103_f_…` 15.53 setup; `test_gui_study.py::test_ver108_i_…` 14.52;
  > `test_gui_molecular.py::test_ver106_a_…[charged_tube]` 14.22; `test_gui_analysis.py::test_ver112_i_…` 14.21
  > setup; `test_project.py::test_fr32_qr08_a_…` 13.98 setup and 12.83; `test_sweep_plan.py::test_ver36_…` 13.12
  > setup; `test_gui_molecular.py::test_ver106_l_…` 12.98; `test_gui_study.py::test_ver108_a_…` 12.52 setup;
  > `test_backend_registries.py::test_ver66_…` 12.41; `test_gui_molecular.py`: `test_ver106_g_…` 11.83,
  > `test_ver106_b_…` 11.65; `test_gui_views_linked.py::test_ver103_d_…` 11.50 setup;
  > `test_gui_molecular.py::test_ver106_c_…` 11.48; `test_gui_analysis_side.py::test_ver112_b_…` 11.45 setup;
  > `test_gui_plugins.py::test_ver101_i_…` 10.87 setup; `test_gui_views_map.py::test_ver103_a_…` 10.82 setup;
  > `test_gui_meso.py::test_ver107_i_…` 10.64; `test_gui_study_side.py::test_study_side_a_…` 10.55 setup. Of the 30,
  > 24 are `test_gui_*` tests, nine of them `test_gui_molecular.py`'s. Attempt 2's seven slowest were the same tests
  > at 1.4 to 1.7 times attempt 1's seconds, `test_models.py::test_fr39_a_…`'s setup first at 82.93 s.
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. `web/src/platform/server.ts`, `web/src/main.tsx`: `state().pending` (RUL-8.30-1; D4); done when `uv run just web` builds and `tests/tier1/test_gui_states_charged.py` passes. **Executor:** main
- [x] 5. `tests/tier1/conftest.py`, `gui_server.py`, every other `gui_*.py` helper onto them, and the test files' imports, `_launch` and `asyncio.run` (D2 to D4); done when `uv run pytest tests/tier1 --collect-only -q` passes and the three `tests/tier1/test_gui_states_*.py` pass in one run with `test_gui_plugins.py`, `test_gui_frame_side.py` and `test_gui_plugin_side.py`. **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. `test_gui_frame.py` split into it, `test_gui_frame_layout.py`, `test_gui_frame_robust.py` and `test_gui_frame_undo.py` over `gui_frame.py`, converted (D2, D4, D6); done when the four pass. **Executor:** main

  > **Outcome — the four files pass in 66 s, from 123 s for the one.** 81 passed in 66 s with four workers, three
  > runs, and in 106 s in one process. (v) keeps the shared `charged`: its deleted node lives in the fixture
  > plugin's memory, which its `reset` empties, not among the project's items. The item-changing tests of `tight`
  > and `robust`, (q)'s new model and (r)'s clone, rename, delete and new model, stay on those servers, which no
  > `reset` reaches; (d), (i), (p)'s create and (y) start a private one. (i)'s two tabs hear no event, so neither
  > saves its workspace into the copy, which replaces its 1 s settle.
- [x] 8. `test_gui_analysis.py`, `test_gui_continuum.py`, `test_gui_meso.py`, `test_gui_molecular.py`, `test_gui_physics.py`, `test_gui_study.py`, `test_gui_history.py` (D2 to D4); done when those seven pass. **Executor:** main

  > **Outcome — the seven files pass in 181 s with four workers.** 137 passed in 181 s with `-n 4 --dist load`;
  > apart, Physics and History in 29 s, Study and Analysis in 80 s, Molecular in 58 s, Continuum and Meso in 76 s.
  > Analysis needs no suite reset: its teardown restored only the results file, which `reset` puts back. Physics
  > (h) and Molecular (h), whose study or variant is a new item, start a private server. Study's run tests, (i),
  > (j), (k) and VER-112 (l), keep a server of the file's own (`own="study"`), so the one run `_ran` finds serves
  > them all; each puts back the study's files. Continuum's 1 s window before its teardown's wait is `quiet`: the
  > grip's test waits for each rebuild (`_rebuilt`), so none is pending at the restore.
- [x] 9. `test_gui_views_map.py`, `test_gui_views_others.py`, `test_gui_views_linked.py` (D2, D4); done when the three pass. **Executor:** main

  > **Outcome — the three files pass in 109 s with four workers.** 75 passed in 109 s with `-n 4 --dist load`, twice,
  > once in file order and once shuffled. The gallery gains a write `reset`, `clear` with the outline's vertices and
  > the molecule's framing taken back, which `gui_views.reset_views` sends at each entry after `gui_server.reset`.
  > `test_gui_views_others.py`'s module page becomes one page per test, about 1.3 s of setup each, since a page held
  > across tests would outlive each entry's reopened project. The staged rename of item 5's `fixture_project` left
  > `solved`'s run records naming a folder that no longer stood, so a read given no store found no solve
  > (`test_ver112_d_…`'s `RunData.mesh()`); the build now stands where it is made, and the gallery reads fields
  > through `project.results.fields`, the open project's store first. A style change's wait is
  > `gui_views.stands`, moved there from `test_gui_analysis.py`'s `_stands`.
- [x] 10. `test_gui_detach.py`, `test_gui_server.py`, `test_gui_solver_process.py`, `test_gui_plugin_side.py`, `test_gui_plugins.py`, `test_gui_continuum_side.py`; `process_alive` and its test (D4, D7); done when those six pass. **Executor:** main

  > **Outcome — the six files pass in 19 s with four workers.** 46 passed in 19 s with `-n 4 --dist load`. Each
  > poll is `gui_server.until`: the detach test's children ending, the reloading server's health, a spawned run's
  > end (`_settle`, its last event or its process's exit), a plugin job's entry, the note's written file, and
  > Continuum's pump, which ticks the queue inside the condition. The `ps` branch of `process_alive` was also
  > checked on this host with `/proc` hidden: a running child reads alive, its zombie ended.
- [x] 11. Compaction checkpoint. **Executor:** main
- [x] 12. `pyproject.toml`, `tests/tier1/test_fixed_waits.py`, `.claude/rules/tests.md`, `ci.yml`'s worksteal and cache (D5, D6); done when `tests/tier1/test_fixed_waits.py` and the land's push gate pass. **Executor:** main

  > **Outcome — ruff and the guard refuse a fixed wait.** The guard's three cases pass over 45 files; a planted
  > `wait_for_timeout` and `time.sleep` in `gui_server.py` fail two of them, and ruff flags `time.sleep` and `from time
  > import sleep` in a `gui_*.py` file and not in another `tests/tier1` file. The cache's key reads Playwright's
  > version from the installed package, which `uv.lock` pins.
- [ ] 13. A dispatched CI run of the branch (D7); done when its three `tier 1-2` legs pass `tests/tier1/test_gui_detach.py` and the land's push gate's selection. **Executor:** main
- [ ] 14. `ci.yml`'s cache kept or removed (RUL-8.30-2); done when the code and review say so, its median in the Outcome. **Executor:** main
- [ ] 15. `changelog.d/wp8.30.md`; the zombie's and the suite's-time notes in `knowledge/07-software-stack/` with a `knowledge/log.d/` entry; the holds of RUL-P8.5-2 to RUL-P8.5-4, RUL-8.30-1 and RUL-8.30-2; criterion 21's Outcome; done when the land's push gate passes. **Executor:** main
- [ ] 16. Compaction checkpoint. **Executor:** main
- [ ] 17. The five steady runs and the after measure in this plan (D1); done when the code and review say so: five consecutive runs of one head passed, the medians in the Outcome. **Executor:** main

### Verification

| Test | Tier | Identifiers | Oracle | Command |
|---|---|---|---|---|
| `tests/tier1/test_fixed_waits.py` | 1 | Criterion 21; RUL-P8.5-4 | Per token, no `file:line` in the two globs, over at least 40 files read | `uv run pytest tests/tier1/test_fixed_waits.py` |
| Ruff's TID251 | — | RUL-P8.5-4 | A `time.sleep` there fails the commit hook | `uv run ruff check tests/tier1` |
| `test_gui_detach.py::test_a_child_ended_and_not_reaped_reads_as_ended` | 1 | CON-13 | `process_alive` false within 10 s, before the reaping; ubuntu here, three platforms in item 13 | `uv run pytest tests/tier1/test_gui_detach.py` |
| Items 5 and 7 to 10's browser files | 1, `ci` | VER-78, VER-101 to VER-113 | Each assertion unchanged, its waits conditions, from the worker's servers | `NANOPNP_REQUIRE_BROWSER=1 uv run pytest <file>` |
| The steady runs | — | Criterion 21; RUL-P8.5-3 | Five consecutive passing runs of one head, no failure rerun | The PR's checks (item 17) |

The medians are recorded and gate nothing; tolerances: none.

### Out of scope

- `gui_views.still`'s quiet window, a condition on a view's draws that criterion 21 does not name: that helper's next change.
- `tests/tier2/test_gui_geometry_2wcd.py`'s polling, a condition outside criterion 21's files: that file's next change.
- `--dist worksteal` beyond the PR's Tier 1 shard, and the push gate's selection (RUL-p822-2): a chore if the durations ask.
- The two views' direct fetches, which `pending` does not count: those views' next change.

### Open questions

None.
