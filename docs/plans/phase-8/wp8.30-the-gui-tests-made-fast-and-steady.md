# WP8.30 — The GUI tests made fast and steady

**Status: delivered, 17 December 2026; its five steady runs restarted by the review on 18 December.** Amended in flight on 17 December 2026. Drafted at `23a9a1d` and finished
on 17 December 2026 by Opus 5.5 at `xhigh`, the author's choice, the draft's helper resumed with the author's two
answers. Lanes: serial (D8). Amended after item 12 at the author's word, "I will execute on the reorg in this WP":
D9 to D14 and items 13 to 23 drafted at `fdaab08` and finished by Opus 5.5 at `xhigh`, the author's choice, the
draft's helper resumed with the author's three answers (RUL-8.30-3 to RUL-8.30-8), from
[the reorganisation's note](../sessions/test-reorganisation.md). D10's method amended at item 14 by the author's
answer (RUL-8.30-9). The amendment's
[review](../../code_reviews/wp8.30-2.md) was fixed by Fable 5.2 at high, the author's choice. Its caps are waived for
this plan alone (RUL-8.30-3).
Inherits the Phase 8 plan's entry and criterion 21, [RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)
(its open decision 13 is this plan's), [RUL-8.30-1 to RUL-8.30-9](../../../specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md),
chore PR #893's research, and [WP8.23](wp8.23-the-plugin-interface-opened.md)'s merged tests.

**Delivered.** The browser tests are a suite of their own, `tests/gui/`, outside the tiers, run by two CI legs side by
side and never by the push gate (RUL-8.30-4; §7.1, §7.6, VER-78, VER-101 to VER-108, §8.4.4). Each worker keeps one
Chromium through pytest-playwright's fixtures and one server per state, each test resetting what it reads, and a
failing test leaves its trace and screenshot (RUL-8.30-6). Ruff's TID251 and `test_fixed_waits.py` refuse a fixed
wait (RUL-P8.5-4); the page's hook counts its requests in flight (RUL-8.30-1); the browser cache stays (RUL-8.30-2).
Tiers 1 and 2 sit in folders named after the library's subpackages, and VER-79 (d) holds every test path the records
name to the tree (RUL-8.30-5). On macOS a zombie reads as ended (CON-13), checked on the three platforms (item 20).
Five whole runs of one head passed every leg; the slowest leg's median is 639 s against 931 s before (item 23;
criterion 21). Open: REV-8.30-2, and RUL-8.30-7's chore.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.30 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The workbench's browser tests took 14 to 17 minutes of each pull request's checks and failed
by chance. The first part is built: each parallel worker keeps one browser and one workbench per test state,
each test puts back what it reads, and tests wait for what they need instead of fixed times, which two checks now
enforce. On macOS, a finished workbench reads as stopped. Added at your word: the browser tests move to a folder of their own and run as two checks side by side, the
other tests sit in folders named after the library's parts, and a failing browser test leaves a trace and a
screenshot with its check. Nothing on screen changes.

**Cost.** About 2 to 3 more sessions and 8 to 12 agent hours on top of the 2 sessions spent, and one more touch, the
package's merge. About 3 hours of checks waited out: one run on the platforms, five in a row at the end, again after
any code fix. One new dependency, for tests alone.

**What could go wrong.** A move could drop or skip a test unseen; the full list of tests is compared before and after
each move. Tests sharing a workbench could see each other's leftovers, which shows as a failed run among the final
five. The built part's runs took 15 to 23 minutes against 15 before, apparently on machines of varying speed; the
final five will tell.
If no macOS machine is free, that check is owed after the merge.

**Your call.** Do you approve the amended plan? *Recommendation:* approve it after its fresh review; your three
answers are in it.

## Execution brief

Scope: the GUI tests under `tests/tier1/` (`test_gui_*.py`, the helpers `gui_*.py`, `conftest.py`), CI's test jobs,
ruff's configuration, `.claude/rules/tests.md`, the page's test hook (RUL-8.30-1) and
`src/nanopnp/gui/web/background.py:process_alive`; from item 15, every Python file under `tests/`, `pyproject.toml`,
`uv.lock`, `.gitignore`, `ci.yml`, the live records that name a test (D14) and the clauses below. It follows WP8.23's
merge (RUL-P8.5-1). Pointers: CON-13; VER-78 and VER-101 to VER-113, whose tests are converted and moved with their
assertions unchanged; VER-62, whose check reads Tier 2's files; VER-79; §7.1; §7.6; §8.4.4; criterion 21. No screen
changes, so no digest. Items 1 to 14 change no clause: the hook is not specified, and the test servers keep VER-78's
`--state` and temporary configuration folder. Item 17 amends §7.1, §7's index, §7.6, VER-78, VER-101 to VER-108 and §8.4.4 (RUL-8.30-4); item 18 amends
VER-79 (RUL-8.30-5).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Measures and the steady runs | Before: three runs of the PR's first head, which adds only `--durations=30`; after: the first three of five steady runs of one head, the package's last that changes more than prose, a push and four whole reruns, each test leg's seconds, the slowest leg set against the before; between, item 14's three runs of the converted suite give its `tests (tier1)` before the move. A failed run is a flake fixed in the package and the count restarts; a cause outside `tests/` needing more than a small fix goes to the author | Criterion 21 (RUL-P8.5-3; RUL-8.30-3); the reading decided by the plan |
| D2. One Chromium and one server per state per worker | Session `browser` and `servers` fixtures in `tests/tier1/conftest.py`; a server per state and fixture plugin. At its entry a test stops the queue, resets the files, reopens the project, and resets the user settings and suite values it reads; it asserts only on what it adds to a log that only grows. One that changes the items or store, or reads the boot's refusal, keeps a private server; a file walking the history or leaving delayed calls keeps its own | RUL-P8.5-2; a switch of project drops the booted refusal and walk, so the reset (open decision 13) is decided by the plan |
| D3. Fixture projects under a lock | `solved` and the pore built once per run for every worker under `FileLock`, keyed by name and build arguments, nothing kept between runs; each server serves a copy | RUL-P8.5-2; a cache between runs would key its builder's code, so the key and lock (open decision 13) are decided by the plan |
| D4. Waits on conditions | `gui_server.until` keeps the one `time.sleep` (`noqa: TID251`); page conditions by `expect(...)` or `wait_for_function`; "nothing more happens" waits for the action's end, then the hook's `pending` at nought; the idle test on `context.clock` | RUL-P8.5-2, RUL-P8.5-4; the `noqa`'s helper decided by the plan; the count ruled by the author (RUL-8.30-1) |
| D5. A fixed wait refused | TID251 bans `time.sleep` in `tests/tier1/{test_gui_*,gui_*}.py` alone; `tests/tier1/test_fixed_waits.py` refuses `wait_for_timeout`, `networkidle` and a `time.sleep` off a `noqa: TID251` line there; *Determinism and speed* names both and D2's reset | Ruled by the author (RUL-P8.5-4) |
| D6. CI | `--durations=30` on every CI pytest call; `--dist worksteal` on the PR's Tier 1 shard alone; `test_gui_frame.py` split into four; the browser download cached, kept only if its step's median falls 5 s or more | RUL-P8.5-2; Tier 2's module fixtures would be set up again in each worker that steals, so worksteal's reach is decided by the plan; the cache ruled by the author (RUL-8.30-2) |
| D7. A macOS zombie read as ended | Without `/proc`, `process_alive` reads `ps -o stat=`; a leading `Z` has ended. A test of an ended, unreaped child; a dispatched run before the merge (item 13), macOS retried at item 20 and owed if no runner takes it | RUL-P8.5-2; with no structure to misread where no PR leg checks, `ps` over libproc is decided by the plan; the retry ruled by the author (RUL-8.30-8) |
| D8. Lanes | Serial: about 465 min; lanes A (items 7, 9) and B (items 8, 10) about 370 min; 95 min saved is under a quarter of serial; items 15 to 18 run in sequence, each writing `pyproject.toml`, `ci.yml` and the browser fixtures' `conftest.py`, so *Can it be split* fails for them | *Does it pay* fails; ruled by the author (RUL-p722-1) and decided by the plan |
| D9. The reorganisation in this package | WP8.30 takes it as items 15 to 20, after item 14 and before the records, in this pull request; its plan holds about 7,900 words against 3,850, the caps waived for this plan alone | Ruled by the author (RUL-8.30-3) |
| D10. The order of proof | Item 13 counts the ubuntu and Windows legs of run 50124274109. Item 14 reads the pull request's runs 50140001051, 50147150031 and 50151799294, which test `9f827df`'s code and hit the cache: the cache's verdict, and the converted suite's `tests (tier1)` median. Items 15 to 18 build D12, D11, D13 and D14; item 20 dispatches a run of the moved tree, with `full` if a plain dispatch no longer reaches Windows and macOS, and retries macOS; item 23's five steady runs prove one head that holds the layout that merges, the package's last that changes more than prose, each test leg's median recorded and the slowest set against 931 s. Prose committed afterwards and the rebase merge leave the five standing; a later change beyond prose restarts them | Criterion 21's five runs prove the layout that merges (RUL-8.30-3), on the last head whose tests could differ, since the Outcome's commit, a review's fixes and the rebase merge each make a later head; the cache's steps settle before it; both decided by the plan. The macOS retry ruled by the author (RUL-8.30-8); item 14's three runs in place of three reruns, by the author (RUL-8.30-9) |
| D11. The browser suite | `tests/gui/` (`frame/`, `states/`, `suites/`, `views/`), outside the tiers, marked `gui` by its `conftest.py`: the 17 files with a `browser` test, the nine browser helpers and `gui_server.py`; `test_gui_frame.py`'s server test goes to Tier 1's `test_gui_server.py`. `addopts` selects `tier1 or tier2 or gui`; the push gate's selection stands and runs none; `ci` marks Tier 2's heavy tests alone; Tier 1's `conftest.py` refuses a test of its tier taking `browser`. CI's legs `tests (gui-suites)` (suites, states) and `tests (gui-frame)` (frame, views) spread by worksteal; Tier 1 by loadfile, without Playwright | Ruled by the author (RUL-8.30-4), amending §7.1, §7's index, §7.6, VER-78, VER-101 to VER-108 and §8.4.4; the legs and their spread decided by the plan |
| D12. pytest-playwright | 0.10.0 in `dev`. Session overrides of `browser_type_launch_args` (`BROWSER_ARGS`, `NANOPNP_CHROMIUM`), `browser` (VER-78's skip or fail, `expect`'s 30 s) and `browser_context_args` (1440 × 900); pages come from `page`, `context` and `new_context`, but in three module fixtures; `_launch` goes. The browser legs pass `--tracing retain-on-failure --screenshot only-on-failure` and upload `test-results/` on a failure, kept 7 days. Built first, the files where they are; a misfit goes to the author | Ruled by the author (RUL-8.30-6); the overrides and the vetting decided by the plan |
| D13. Folders and imports | Tier 1's and Tier 2's files move, names unchanged, into folders named after §5.1's subpackages by the rule of item 18, with `architecture/` for the guards and `examples/` for Tier 2's examples. `__init__.py` in `tests/` and each folder beneath; imports absolute from `tests.`; `tests/__init__.py`'s `REPOSITORY` and `TESTS` replace each `Path(__file__)…parents[k]`; no `.git-blame-ignore-revs` | The folders ruled by the author (RUL-8.30-5); the rule, and packages over `importlib` mode, which bars the 16 imports between test modules, decided by the plan |
| D14. Records and guards | Each move's commit rewrites the live records naming a moved file, and `tests/data/ledger.json`'s test names; dated records stay as written, and so does a live record's pointer to a file at a commit (`<sha>:tests/…`). VER-79 gains (d): a knowledge `[tested: …]` tag that names a test, by its path or by its bare name, or a specification path, naming a missing test file, test or class fails, and so do two test modules of one name. TID251 holds in `tests/{gui,tier1/gui}/**/*.py`, and `test_fixed_waits.py` reads both folders at any depth | VER-79 ruled by the author (RUL-8.30-5); RUL-P8.5-4 follows its files; the rest decided by the plan |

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
- Before this amendment, outside its Outcomes, the plan held 3,773 words, 1,620 of them outside `### Grounding` and `### Implementation
  details` (caps 3,850 and 1,650). RUL-7.08-4 waived the caps for WP7.08's plan alone, at the author's choice.
- Only Phase 8's stream is open (`docs/plans/current.md`), so moving the test files conflicts with no other
  package's branch.

**D10.**
- PR run 50124241966 on `9f827df`, worksteal's first: `tests (tier1)` 1,359 s (2,556 passed in 1,356.19 s),
  `tests (tier2)` 341 s, the browser's install a cache miss of 25 s. Like item 2's runs it had two workers: `-n auto`
  counts physical cores through psutil. Its 30 slowest ran 1.2 to 2.0 times item 2's attempt 1, non-GUI setups
  among them (`test_models.py`'s 70.37 s against 56.48 s).
- PR runs 50140001051, 50147150031 and 50151799294, on `74a2a7e`, `3a7432a` and `317d71e`, each hit the cache's key
  `playwright-Linux-1.65.2`; `git diff --name-only 9f827df 317d71e` passes `.github/scripts/prose-only.sh`, so the
  three test `9f827df`'s code.
- Dispatched run 50124274109 on `9f827df`: ubuntu and Windows passed; on attempts 1 and 2 no hosted runner took the
  macOS leg ("Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times").
  Since chore PR #893 merged, three pushes to `main` passed on the three platforms and a fourth's macOS leg found no
  runner.
- `ci.yml:concurrency` puts a pull request's runs in one group with `cancel-in-progress`, so a push cancels a rerun of
  an older run still going.
- `changes` reads a pull request's `code` over its whole diff (`PR_BASE...PR_HEAD`), so each push to this one runs
  its test legs, a commit of prose alone too. Item 23's Outcome is a commit after its five runs, `/np-ship`'s review
  and fixes follow it, and GitHub's rebase merge rewrites each SHA: no five runs can be of the head that merges.
  `.github/scripts/prose-only.sh` passes Markdown outside `src/`, `data/` and `examples/`, and `.claude/`.
- `changes` gives a dispatch without `full` the mode `main`, the mode of a push to `main`, which RUL-8.30-7's chore
  narrows to ubuntu; the branch is rebased onto `main` where it is behind. With `-f full=true`, `full-matrix` runs
  `full tier 1-2 (<os>, py<version>)` on the three platforms and Python 3.12 to 3.14 with `--nightly` and the `slow`
  tests, bound 240 min. `np-ship/phase.md`'s step 3 dispatches with no inputs and reads the `platforms` legs.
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
  `test_gui_views_others.py:page` is the module's own fixture over `browser`; `test_gui_plugins.py`'s `loaded` and
  `noted` and `test_gui_views_map.py:run_fields` open pages in module fixtures. No other test takes a fixture of the plugin's names.
- `ci.yml`'s `tier3` job uploads its report with `actions/upload-artifact@v7`.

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
- `tests/tier1/test_number_stability_file.py:_asserted_walks` lists `(TESTS / "tier2").glob("test_*.py")`, without
  recursion. With Tier 2's files in folders it reads none of the eight that call `number_stability`, and
  `test_ver62_every_golden_walk_is_asserted_by_exactly_one_test` fails on the golden's walks against an empty set.
  No other test or script lists test files without recursion but `test_fixed_waits.py` (D14).
- `git blame` follows a whole-file rename (git 2.43, checked): an unchanged line keeps its commit. GitHub's rebase
  merge rewrites SHAs, so an ignore list written in the pull request names no commit of `main`.
- Item 18's rule, run at `fdaab08` over the files that stay in the tiers, places Tier 1's 152 test files in 20
  folders (`gui/` 21, `mesh/` 19, `physics/` 15, `charge/` 12, `pipeline/` 12, `validation/` 11, …) and Tier 2's 69
  and `ver58_sphere.py` in 15 (`mesh/` 11, `physics/` 10, `examples/` 9, `numerics/` 9, …). Only
  `test_public_api.py` (VER-45) names no subpackage; `test_charge_potential_off_axis.py` and `ver58_sphere.py` reach
  `charge/` by its name and imports.
- §5.1's table lists `core/`, `structure/`, `density/`, `symmetry/`, `geometry/`, `mesh/`, `numerics/`, `charge/`,
  `materials/`, `physics/`, `solve/`, `post/`, `plot/`, `sweep/`, `io/`, `pipeline/`, `api/`, `cli/`, `gui/`,
  `validation/` in that order, and `case.py` at the top level.

**D14.**
- 466 tracked files outside `tests/` name `tests/tier1` or `tests/tier2`. Live: 109, with 1,048 such lines: 72
  knowledge notes, `specification/` outside `history/`, the matrix, `.claude/` rules, skills and two scripts,
  `examples/*/README.md`, four `data/` files, five `docs/project/` files, `docs/design/kernel.md`, `docs/sweeps/`,
  `docs/validation/`, `CONTRIBUTING.md`, `pyproject.toml`, `.gitattributes` and `.github/`. Dated: `docs/code_reviews/`,
  `docs/plans/`, `specification/history/`, `docs/project/review/` (44 items, all `fixed`), `docs/design/audit/`,
  `CHANGELOG.md`, `knowledge/log.md`.
- The knowledge base outside its log holds 584 `[tested: …]` tags. 524, in 67 notes, name a path under `tests/`, 12
  of them inside backticks and four in Tier 3: each an existing file and, in 522, a `::` name that is a test or class
  of it. 60 name no path: 54 a bare `test_…` name, 53 defined once under `tests/` and one by no file
  (`test_continuum_side_each_region_…` in `knowledge/07-software-stack/the-continuum-suite-in-the-rebuilt-workbench.md`,
  never a test's name in the history of `tests/`); one a bare file name, `test_region_faces.py`, which stands; four
  the template's `<test>`; one `the same test`. The specification names 73 test files, all existing. Five live records
  name a missing file, each a history (`git show 3782c43:…`, "since withdrawn") or the template's `test_x.py`.
- Six test-evidence notes, in `knowledge/04-clya-geometry-and-charge/` to `knowledge/07-software-stack/`, cite a test
  file of Tier 1 or Tier 2 as it stood at `3782c43`: 19 paths follow `3782c43:`, nine in front matter (`resource:
  git:3782c43:tests/tier2/…`) and ten in footnotes (`git show 3782c43:tests/tier2/…`), 18 of them to files that still
  stand and so would move; nine `title:` lines of those sources name the same files. Five more paths follow
  `3782c43:` to `tests/conftest.py` and Tier 3, which stay; the live records pin a test path at no other commit.
- `tests/data/ledger.json` names 81 tests by path (`tests/conftest.py:LEDGER_FILE`; `docs/scripts/generate.py`).
- Ruff 0.17.6, probed: `"tests/*"`'s ignores reach nested files, and `"!tests/tier1/{test_gui_*,gui_*}.py"` lifts
  TID251 from a moved file, so its `time.sleep` would pass; `"!tests/{gui,tier1/gui}/**/*.py"` bans it in both
  folders at any depth and nowhere else. Moved, `test_fixed_waits.py:_files` reads none and fails `FEWEST_FILES`.
- The gate runs the `records` tests on a prose-only change (`gate.sh`; `.github/scripts/prose-only.sh`).
- VER-79 holds the records to the tree: `tests/tier1/test_written_architecture.py`, whose tests carry `records`.
- pytest 9.2.0 deselects by mark only for a non-empty `-m`, so `--collect-only -q --nightly --slow -m ""` lists every test.
- Ruff 0.17.6, probed: `"!tests/{gui/**/*,tier1/test_gui_*}.py"` bans `time.sleep` in `tests/gui/` at any depth and in
  `tests/tier1/test_gui_*.py`, and nowhere else.

### Implementation details

**Items 2, 14 and 23, the measures.** For items 2 and 23, once the PR's run on the head ends, `gh run rerun <run id>`
(the whole run, never `--failed`), each after the last attempt ends, landing nothing meanwhile, since a push cancels a
rerun; item 14 reruns nothing. Read an attempt with `gh run view <id> --attempt <k> --log | grep '### tests ('`
and the Playwright steps' seconds from `--json jobs`. Item 2 records the three seconds, their median, the Playwright
step's median and attempt 1's 30 slowest tests; item 14 the same of `tests (tier1)` over the three runs D10 names,
read as they ran (RUL-8.30-9); item 23 each test leg's over five passing attempts of one head, the after medians of attempts 1 to 3, and the slowest leg's against 931 s. A
failure is fixed and landed, and item 23 restarts at attempt 1. Its head is the package's last that changes a file
`.github/scripts/prose-only.sh` does not pass. The Outcome's commit, later prose and the rebase merge leave the five
standing, each later push's own run passing; a later change beyond prose, a review's fix at `/np-ship` among them,
restarts the five at its head, and the Outcome takes the new medians.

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

**Item 10, the zombie.** Without `/proc`, `process_alive` runs `ps -o stat= -p <pid>` (5 s bound): empty output with nothing on
stderr, or a leading `Z`, is ended; an `OSError`, a timeout or an error alone keeps `True` (the code review's fix). The test starts `[sys.executable, "-c", "pass"]`,
waits `until` `process_alive` is false (10 s), then reaps it with `wait`.

**Item 12.** `pyproject.toml`: `"TID251"` in `select`, the ban's message naming `gui_server.until`, and the negated
ignore of D5. The guard test reads both globs, is parametrized on the three tokens, asserts the list of `file:line`
hits is empty, and that it read at least 40 files. `ci.yml`: `--dist ${{ matrix.shard == 'tier1' && 'worksteal' ||
'loadfile' }}`; a step writing Playwright's locked version to `$GITHUB_OUTPUT`, `actions/cache@v6` on
`~/.cache/ms-playwright` keyed `playwright-${{ runner.os }}-<version>`, then `playwright install-deps chromium` on a
hit, else `playwright install --with-deps chromium`. `tests.md` names TID251, the guard, `until`, `quiet` and
`reset`, and drops its WP8.30 deferral.

**Items 13 and 14.** Item 13 reads run 50124274109's ubuntu and Windows legs. The cache stays if item 14's three
runs, which hit it, have a median of the steps `playwright`, `browser` and the install that ran, summed, of 33 s or
less (item 2's 38 s less 5 s); otherwise item 14's commit removes those steps and the hit's install.

**Item 15, the plugin.** `uv add --group dev pytest-playwright` takes 0.10.0; the installed `pytest_playwright` must
hold `__init__.py`, `py.typed` and `pytest_playwright.py`, with the entry point `playwright =
pytest_playwright.pytest_playwright`, or the item stops for the author (a vetting stop signal). In
`tests/tier1/conftest.py`, `browser` and the `_launch` import go, and three session fixtures override the plugin's:
`browser_type_launch_args` returns its argument with `args=BROWSER_ARGS` and `executable_path` from
`NANOPNP_CHROMIUM` (`None` when unset); `browser` calls `launch_browser()`, fails under `NANOPNP_REQUIRE_BROWSER=1`
and skips otherwise on an exception, as `_launch` did, sets `expect`'s 30 s and closes at teardown;
`browser_context_args` adds the 1440 × 900 viewport. `gui_server._launch` goes. A test's `browser.new_page(...)`
becomes its `page` parameter; two pages of one context, `context.new_page()`; two contexts, `new_context()`.
`gui_views.opened`, `gui_states.walk`, `test_gui_analysis.py:shown`, `test_gui_frame.py:_three_areas` and the `_open`
of the continuum, meso, molecular, physics and study files take a `Page`; `test_gui_views_others.py:page` overrides
the plugin's `page` by its name, so its 47 tests keep their bodies. The module fixtures `test_gui_plugins.py`'s `loaded` and `noted` and
`test_gui_views_map.py:run_fields` (through `_start_on`) keep `browser.new_page`. The tier1 leg's pytest gains `--tracing retain-on-failure --screenshot only-on-failure --output
test-results`, and a step `actions/upload-artifact@v7` (`if: failure()`, `name: test-results-${{ matrix.shard }}`,
`path: test-results/`, `retention-days: 7`, `if-no-files-found: ignore`); `.gitignore` gains `test-results/`.

**Items 15, 17 and 18, the comparison.** Before and after each, `uv run pytest --collect-only -q --nightly --slow -m
""` into a file; with the item's map applied to the paths and `[chromium]` and `-chromium` dropped from the ids, the
two lists are equal. A planted `assert False` in one browser test, run alone with item 15's flags, leaves
`test-results/<test>/trace.zip` and a `test-failed-*.png`; the plant is removed.

**Item 17, the suite.**
- `git mv` the 17 browser files into `tests/gui/frame/` (the four `test_gui_frame*.py`, `test_gui_plugins.py`),
  `states/` (the three), `suites/` (analysis, continuum, meso, molecular, physics, study) and `views/` (the three),
  and the ten `gui_*.py` into `tests/gui/`. `test_ver102_g_…` goes to `tests/tier1/test_gui_server.py`.
- `__init__.py`, a one-line docstring, in `tests/` and each folder beneath but `data/`; `tests/__init__.py` defines
  `REPOSITORY = Path(__file__).resolve().parents[1]` and `TESTS = REPOSITORY / "tests"`, which replace every
  `Path(__file__)….parents[2]` and `….parents[1]` (D13's 61 places). `tests/conftest.py` loses its `tests.conftest`
  lines.
- By script, then `ruff check --fix`: `from gui_x import` becomes `from tests.gui.gui_x import`, `import gui_server`
  `from tests.gui import gui_server`, `from test_y import` `from tests.<tier>.test_y import`, `import test_y as z`
  `from tests.<tier> import test_y as z`, and `from ver58_sphere import` `from tests.tier2.ver58_sphere import`.
- `tests/gui/conftest.py` marks `gui` by path as `tests/tier2/conftest.py` marks `tier2`, and holds item 15's
  fixtures and `servers`. `tests/tier1/conftest.py` keeps its marking and raises `pytest.UsageError` naming any of
  its items with `browser` in `fixturenames`. `test_gui_plugins.py` drops `pytestmark = pytest.mark.ci`.
- `pyproject.toml`: `addopts = "-m '(tier1 or tier2 or gui)' …"`; a `gui` marker ("a browser end-to-end test in
  tests/gui/, run in CI's browser legs and never by the push gate (SPECIFICATION.md section 7.1)"); `ci`'s text a
  Tier 2 test of 15 s or more; TID251's ignore `"!tests/{gui/**/*,tier1/test_gui_*}.py"`. `test_fixed_waits.py`
  reads `tests/gui/**/*.py` and `tests/tier1/test_gui_*.py`.
- `ci.yml`'s `tests`: `matrix.include` of `shard` `tier1`, `tier2`, `gui-suites`, `gui-frame`, with `marker` (`tier1`,
  `tier2`, `gui`, `gui`) and `paths` (`""`, `""`, `tests/gui/suites tests/gui/states`, `tests/gui/frame
  tests/gui/views`). pytest runs `-m "$MARKER and not slow" $PATHS`; Playwright, its cache (as item 14 rules), the
  tracing flags and the upload on the `gui-*` legs; Node and `just web` on all but `tier2`; `NANOPNP_REQUIRE_BROWSER`
  1 on all but `tier2`; `DIST` worksteal on `gui-*`, loadfile else; the self-test on `tier1`. `tier12/action.yml`
  stands: `addopts` brings the suite in, and it skips where no browser is installed.
- The specification (RUL-8.30-4): a NOTE in §7.1, the browser suite outside the tiers, on every pull request in CI's
  browser legs, never in the push gate, a `VER-` row's server half in Tier 1; §7's index; §7.6's pull-request row,
  per-push NOTE (the selection with the suite is what `uv run pytest` runs; the gate runs it less the suite and the
  `ci` tests) and front-end NOTE (CI's Tier 1 and browser legs); "CI's tier-1 leg" in VER-78 and VER-101 to VER-108
  becomes "CI's browser legs"; §8.4.4's restructuring rule. Then `.claude/rules/tests.md`'s table, *Use the browser
  tests' waits* and *Reset a shared server at entry*, `tests/README.md`, `CLAUDE.md`'s commands, `CONTRIBUTING.md`,
  `helper.md`'s push-gate bullet, `gate.sh`'s comments, and the live records naming a moved file (item 18's script).

**Item 18, the folders.**
- The map, first rule that holds: `test_gui_*` to `gui/`; `test_layering.py`, `test_backend_guard.py`,
  `test_written_architecture.py`, `test_fixed_waits.py` to `architecture/`; Tier 2's `test_examples_*` to
  `examples/`; a stem (less `test_`) that is or begins with `<sub>_` to `<sub>/`; `test_public_api.py` to `api/`; else
  the subpackage that most `nanopnp.<sub>` imports name, `nanopnp.case` counting as `io` and `from nanopnp import` as
  `api`, `core` and `io` only when nothing else is named, ties by §5.1's order. `ver58_sphere.py` goes to `charge/`;
  conftests and `data/` stay.
- `git mv` each; an `__init__.py` per folder; the `tests.<tier>.` imports of moved modules rewritten; TID251's ignore
  `"!tests/{gui,tier1/gui}/**/*.py"`; `test_fixed_waits.py` reads `tests/gui/**/*.py` and `tests/tier1/gui/**/*.py`;
  `test_number_stability_file.py:_asserted_walks` reads `(TESTS / "tier2").rglob("test_*.py")`.
- A scratch script maps every moved path in D14's live records and the `test` fields of `tests/data/ledger.json`;
  dated records are not touched. Nor is a path that follows `<sha>:`, or the `title:` of a source whose `resource:`
  holds one (D14): the file moved after that commit, where `git show` finds it at the old path alone. The live
  records hold the same 24 `<sha>:tests/…` paths before and after, in items 17 and 18.
- VER-79 gains (d), three `records` tests in `test_written_architecture.py`. The first reads each `[tested: …]` of
  `knowledge/**/*.md` but `log.md` and `log.d/`, backticks aside: a text that starts with `tests/` names an existing
  file and, after `::`, a `def` or `class` of it; a bare `test_…` name is a `def` of a file under `tests/`, and a bare
  `test_….py` a file there; a tag holding no `test_` name (the template's `<test>`, `the same test`) is not read. The
  second holds each `tests/…py` of the specification outside `history/` to an existing file; the third, no two
  `test_*.py` under `tests/` of one name.
- The one bare name no file defines (D14) is put right in this commit, as *Durable learnings* says: its claim tagged
  with the test that makes it or, where none does, reworded to what is tested, a review item holding the missing
  test.

**Item 20.** `gh workflow run ci.yml --ref claude/gifted-babbage-hixegd`, its legs read with `gh run view <id> --json
jobs`. If that run holds no `tier 1-2` leg on Windows and macOS, the chore of RUL-8.30-7 having merged first and
narrowed a dispatch, dispatch again with `-f full=true` and read the three `full tier 1-2 (<os>, py3.14)` legs, which
add the `nightly` and `slow` tests and are waited out. If no runner takes the macOS leg by the end of the others,
rerun that job once (`gh run rerun <id> --job <job id>`); if none takes it again, `docs/project/review/REV-8.30-1.md`
holds the check, owed to the next nightly macOS leg (RUL-8.30-7).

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
- [x] 13. Run 50124274109, dispatched on `9f827df` (D7, D10; RUL-8.30-8); done when its ubuntu and Windows `tier 1-2` legs have passed `tests/tier1/test_gui_detach.py` and the land's push gate's selection, read from the run. **Executor:** main

  > **Outcome — ubuntu and Windows pass, the zombie's test among them; macOS waits for item 20.** Both legs run
  > `uv run pytest -rs --durations=30 -n auto --dist loadfile` under `addopts`' `(tier1 or tier2)`, which holds the
  > push gate's selection and the `ci` tests besides. `tier 1-2 (ubuntu-latest, py3.14)`, job 154576630654: 2,513
  > passed and 282 skipped in 623.99 s; `tier 1-2 (windows-latest, py3.14)`, job 154576707640: 2,503 passed and 292
  > skipped in 1,015.66 s. The 282 skips on each are the 17 browser files' tests, "no browser", since `tier12`
  > installs none; Windows' other ten are `test_val06_ring.py`'s, apbs-binary publishing no wheel for win32. No skip
  > and no failure names `test_gui_detach.py`, so its eight tests passed on both, `process_alive`'s
  > `test_a_child_ended_and_not_reaped_reads_as_ended` among them. The macOS leg found no hosted runner on attempts 1
  > and 2 and was cancelled; item 20 retries it (RUL-8.30-8).
- [x] 14. Runs 50140001051, 50147150031 and 50151799294 read (RUL-8.30-9); `ci.yml`'s cache kept or removed (RUL-8.30-2; D1, D10); done when the code and review say so, the cache's median and the converted suite's `tests (tier1)` median in the Outcome. **Executor:** main

  > **Outcome — the cache stays at a median of 21 s; the converted suite's `tests (tier1)` median is 1,083 s.** Three
  > PR runs of `9f827df`'s code, each a hit on `playwright-Linux-1.65.2` (RUL-8.30-9). `tests (tier1)`: run
  > 50140001051 on `74a2a7e` 1,406 s (2,556 passed in 1,404.01 s), run 50147150031 on `3a7432a` 1,083 s (in
  > 1,081.34 s), run 50151799294 on `317d71e` 922 s (in 919.53 s); median 1,083 s, 152 s over item 2's 931 s.
  > `playwright` + `browser` + `install-deps`, summed: 1 + 3 + 15 = 19 s, 0 + 3 + 18 = 21 s and 0 + 4 + 175 = 179 s;
  > median 21 s, within RUL-8.30-2's 33 s, so `ci.yml` keeps the cache unchanged. The third run's `install-deps`
  > fetched 22.7 MB of system packages at 139 kB/s from the runner's mirror, a fetch a miss's
  > `install --with-deps` also makes. `tests (tier2)`: 245, 241 and 227 s.
- [x] 15. `pyproject.toml`, `uv.lock`, `.gitignore`, `tests/tier1/conftest.py`, `gui_server.py`, the browser helpers and the 17 browser files onto pytest-playwright's fixtures; the tier1 leg's flags and upload in `ci.yml` (D12; RUL-8.30-6); done when those 17 files pass under `NANOPNP_REQUIRE_BROWSER=1`, the collection comparison holds and a planted failure leaves its trace and screenshot. **Executor:** main

  > **Outcome — the 283 tests of the 17 files pass on the plugin's pages, and a failure leaves its trace and
  > screenshot.** pytest-playwright 0.10.0 installs `__init__.py`, `py.typed` and `pytest_playwright.py` with the
  > entry point `playwright = pytest_playwright.pytest_playwright`. Under `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist
  > load`: the states, plugins, undo and robust files 59 passed in 55.90 s; the frame, layout and Physics 71 in
  > 69.19 s; Continuum, Meso and Molecular 42 in 119.47 s; Study and Analysis 36 in 86.90 s; the three views 75 in
  > 106.74 s. The 282 browser tests and `test_ver102_g_…`, which takes no browser. The collection lists 2,929 ids
  > before and after, equal once `[chromium]` and `chromium-` are dropped, and 282 carry `ci` as before. A planted
  > `assert False` in `test_ver102_w_about_says_the_licence` left `trace.zip` (323 kB) and `test-failed-1.png`
  > under `test-results/tests-tier1-test-gui-frame-py-test-ver102-w-about-says-the-licence-chromium/`; the plant is
  > removed. A page the plugin opened is never closed by its test, since the plugin screenshots only the pages
  > still open when it closes their context; a test that closes a context early, `test_ver102_i_…` inside its
  > private server and `test_ver103_i_…` between its themes, closes it through the plugin, which keeps its trace
  > and screenshot. `test_ver103_x_a_…` takes its dark theme by the plugin's `browser_context_args` marker. The
  > plugin's `base_url` fallback raises pytest 9.2's `PytestRemovedIn10Warning` once per run. Playwright 1.65.2's
  > own headless shell (build 1255) is absent on this host, so `NANOPNP_CHROMIUM` named build 1243's.
- [x] 16. Compaction checkpoint. **Executor:** main
- [x] 17. `tests/gui/` and its `conftest.py`; `__init__.py` under `tests/`, `REPOSITORY`, `TESTS` and absolute imports; `tests/tier1/conftest.py`, `pyproject.toml`, `tests/tier1/test_fixed_waits.py` and `ci.yml`'s four legs; §7.1, §7's index, §7.6, VER-78, VER-101 to VER-108 and §8.4.4; `.claude/rules/tests.md`, `tests/README.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `helper.md`, `gate.sh`'s comments and the moved files' live records (D11, D13; RUL-8.30-4); done when the collection comparison holds, `tests/tier1/test_fixed_waits.py` and the land's push gate pass, and `tests/gui/` passes under `NANOPNP_REQUIRE_BROWSER=1`. **Executor:** main

  > **Outcome — the browser suite stands in `tests/gui/`, its 282 tests passing, and the collection is unchanged.**
  > The collection lists 2,929 ids before and after, equal under the move's map, `test_ver102_g_…` now in Tier 1's
  > `test_gui_server.py`. `-m gui` selects 282, `-m tier1` 2,274 (2,556 less the 282), `-m ci` 18, Tier 2's alone, and the push
  > gate's selection 2,495, as before. A planted Tier 1 test taking `page` stops the collection with a
  > `UsageError` naming it. Under `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist load`: the states, plugins, undo and robust
  > files with five Tier 1 server and guard files, 95 tests in 61.28 s, one failing; frame, layout and Physics 70 passed in 64.30 s;
  > Continuum, Meso and Molecular 42 in 117.76 s; Study and Analysis 36 in 85.14 s; the views 75 in 110.38 s. The failure,
  > `test_ver101_k_…`, read the job's count, its total and its text in three reads while the job still counted;
  > it now reads them in one evaluation, its assertions unchanged, and the plugins file then passed twice. `ruff check --fix` run
  > while TID251's ignore still named `tests/tier1/` took `gui_server.until`'s `noqa: TID251` for unused (RUF100)
  > and dropped it; the line is restored, and item 18 moves the ignore before it runs the fix. Live records rewritten:
  > 25 lines in eight files, none after a `<sha>:`; `wp.md` and `failures.md` also name the new legs. The 24
  > `<sha>:tests/…` paths are untouched.
- [x] 18. Tier 1's and Tier 2's files into their folders, their imports, TID251's ignore, `test_fixed_waits.py`, `test_number_stability_file.py`'s reader, the live records and `tests/data/ledger.json`; VER-79 (d), its three tests in `test_written_architecture.py` and the one knowledge tag they refuse (D13, D14; RUL-8.30-5); done when the collection comparison holds, the live records' commit-pinned paths are unchanged, and `test_number_stability_file.py`, `uv run pytest -m records` and the land's push gate pass. **Executor:** main

  > **Outcome — 222 files stand in their subpackages' folders, and VER-79 (d) holds the records to them.** The rule
  > placed Tier 1's 152 test files in 20 folders and Tier 2's 69 and `ver58_sphere.py` in 15, as the Grounding
  > counted. The collection lists 2,929 ids before and after, equal under the map; the push gate's selection, run
  > here with four workers, 2,498 passed in 204.33 s (the 2,495 and VER-79 (d)'s three). Rewritten: 1,107 lines in
  > 105 live files, the ledger's 81 tests among them; the 24 commit-pinned paths and their sources' titles are
  > unchanged. Left as written: the `citation=` and `model_file=` strings inside tests, which are fixture data,
  > and five dated links into moved files, which `links.py` now lists as known records. VER-79 (d)'s tests read 579
  > knowledge tags, 73 specification paths and 246 test modules; planted, a second `test_layering.py` and a missing
  > specification path each fail. The one tag they refused, `test_continuum_side_each_region_…`, never a test, is
  > reworded to what `test_gui_assess.py`'s `test_ver55_a_…` tests, and
  > [REV-8.30-2](../../project/review/REV-8.30-2.md) holds the missing test. TID251's ignore moved before
  > `ruff check --fix` ran, and the 38 `noqa` comments under `tests/` stand.
- [x] 19. Compaction checkpoint. **Executor:** main
- [x] 20. A dispatched run of the moved tree (D10; RUL-8.30-8); done when its ubuntu and Windows `tier 1-2` legs pass, or those of `full tier 1-2` on Python 3.14, and its macOS leg passes or `docs/project/review/REV-8.30-1.md` holds the check. **Executor:** main

  > **Outcome — the moved tree passes on the three platforms, macOS's runner taking its leg at the first try.**
  > Run 50167905351, dispatched on `4fbf0cf` with no inputs, held the three `tier 1-2` legs, each `uv run pytest -rs
  > --durations=30 -n auto --dist loadfile`: `tier 1-2 (ubuntu-latest, py3.14)`, job 154708093709, 2,516 passed and
  > 282 skipped in 470.79 s; `tier 1-2 (macos-latest, py3.14)`, job 154708093790, 2,516 passed and 282 skipped in
  > 689.14 s; `tier 1-2 (windows-latest, py3.14)`, job 154708093847, 2,506 passed and 292 skipped in 815.95 s. The 282
  > skips on each are `tests/gui/`'s, "no browser"; Windows' other ten are `test_val06_ring.py`'s, as at item 13. No
  > skip and no failure names `tests/tier1/gui/test_gui_detach.py`, so on macOS too
  > `test_a_child_ended_and_not_reaped_reads_as_ended` passed and the zombie reads as ended (D7). No review item is
  > owed, and REV-8.30-1 is not written. The PR's run 50167763831 on the same head, the four test legs' first: `tests
  > (tier1)` 2,277 passed in 200 s, `tests (tier2)` 239 in 353 s, `tests (gui-suites)` 113 in 539 s, and `tests
  > (gui-frame)` 168 passed and one failed in 527 s. That failure, `test_ver103_b_…`, counted as outside a blob of the
  > page's own origin, which Molecular's orientation view, open in the solved project's workspace, read while the map
  > drew; it and `test_ver102_a_…` now name the page's own origin as the suites' tests do (`9e13f44`).
- [x] 21. `changelog.d/wp8.30.md`; notes in `knowledge/07-software-stack/` on the zombie, the suite's time, pytest-playwright's fit and propka's `tests` package, with a `knowledge/log.d/` entry; the holds of RUL-P8.5-2 to RUL-P8.5-4, RUL-8.30-1, RUL-8.30-2, RUL-8.30-4 to RUL-8.30-6 and RUL-8.30-8; criterion 21's Outcome; done when the land's push gate passes. **Executor:** main

  > **Outcome — the records name what the package built.** `changelog.d/wp8.30.md` holds the zombie's fix and four
  > bullets for contributors. In `knowledge/07-software-stack/`: *A zombie child reads as alive on macOS* gains the
  > `ps` read, tested on the three platforms; *Where the per-push suite's time goes* gains the CI measures of items
  > 2 and 14; *pytest-playwright under the project's server pool* and *propka installs a top-level tests package*
  > are new; `knowledge/log.d/2026-12-17-wp8.30.md` logs them and the claim reworded at item 18. The holds: RUL-P8.5-2,
  > RUL-P8.5-4 and RUL-8.30-1 in *Determinism and speed*, RUL-8.30-2 in the WP8.30 entry and `ci.yml`, RUL-8.30-4 to
  > RUL-8.30-6 in their clauses and files, RUL-8.30-8 spent; RUL-P8.5-3 stays open until item 23. Criterion 21's
  > Outcome points to item 23 for the steady runs.
- [x] 22. Compaction checkpoint. **Executor:** main
- [ ] 23. The five steady runs and the after measure in this plan (D1, D10); done when the code and review say so: five consecutive runs of one head, the last that changes more than prose, passed on every leg, the medians in the Outcome. **Executor:** main

  > **Outcome, restarted by the review.** The review's fixes (`3fff443`, `91e33cd`) change code beyond prose: the
  > `ps` read in `process_alive`, the study tests' run waits and the VER-79 (d) tests' reach. By D10 the five steady runs
  > start again, whole and one after another with nothing landed meanwhile, on the head that carries the review's
  > records commit and the code beyond prose it holds; the run before them, on `530e7b8`, is not counted. The
  > medians below are the first set, from `9b8870d`, and are replaced by the new set when those five runs have
  > passed; this item stays unticked until then.
  >
  > **First set: five runs in a row pass every leg, and the slowest leg's median is 639 s against 931 s before.** The
  > PR's run 50172301117 on `9b8870d`, whose tree beyond prose is `9e13f44`'s, the package's last change beyond prose,
  > ran whole five times, one attempt after another, nothing landed meanwhile and nothing rerun alone. Each attempt
  > passed every leg: `tests (tier1)` 2,277 passed, `tests (tier2)` 239, `tests (gui-suites)` 113 and `tests
  > (gui-frame)` 169, the browser suite's 282, besides `lint`, the documentation build and `CI result`. Seconds per
  > attempt, the `### tests (<leg>)` line over the whole job (its `completedAt` less its `startedAt`):
  >
  > | Attempt | `tier1` | `tier2` | `gui-suites` | `gui-frame` |
  > |---|---|---|---|---|
  > | 1 | 338 / 375 | 248 / 276 | 803 / 858 | 586 / 642 |
  > | 2 | 361 / 400 | 280 / 306 | 639 / 693 | 395 / 462 |
  > | 3 | 259 / 288 | 304 / 328 | 526 / 607 | 397 / 451 |
  > | 4 | 231 / 277 | 244 / 280 | 636 / 697 | 459 / 527 |
  > | 5 | 224 / 261 | 204 / 221 | 556 / 630 | 433 / 479 |
  >
  > The after medians, over attempts 1 to 3: `tier1` 338 s, `tier2` 280 s, `gui-suites` 639 s and `gui-frame` 397 s;
  > over all five, 259, 248, 636 and 433 s. The slowest leg, `gui-suites`, takes a median of 639 s, 292 s (31 %) under
  > item 2's 931 s for the one leg that ran every browser test, and within criterion 21's predicted 10 to 12 min.
  > Attempt 1's `gui-suites` at 803 s is the spread's top, as runners' speed varied by up to twice at item 14.
  > RUL-P8.5-3's hold now points to criterion 21 alone.

### Verification

| Test | Tier | Identifiers | Oracle | Command |
|---|---|---|---|---|
| `test_fixed_waits.py` (Tier 1, `architecture/` from item 18) | 1 | Criterion 21; RUL-P8.5-4 | Per token, no `file:line` in `tests/gui/` or Tier 1's GUI tests at any depth, over at least 40 files read | `uv run pytest -k test_a_fixed_wait_in_the_browser_tests_is_refused` |
| Ruff's TID251 | — | RUL-P8.5-4 | A `time.sleep` in those folders fails the commit hook; elsewhere it does not | `uv run ruff check tests` |
| `test_gui_detach.py::test_a_child_ended_and_not_reaped_reads_as_ended` | 1 | CON-13 | `process_alive` false within 10 s, before the reaping; ubuntu here, ubuntu and Windows in items 13 and 20, macOS where a runner takes it (RUL-8.30-8) | `uv run pytest -k test_a_child_ended_and_not_reaped` |
| The browser files | `gui` | VER-78, VER-101 to VER-113 | Each assertion unchanged, its waits conditions, from the worker's servers, its pages from the plugin's fixtures | `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui` (before item 17, the 17 files) |
| `test_written_architecture.py`'s three VER-79 (d) tests | 1, `records` | VER-79; RUL-8.30-5 | Empty lists of misses: knowledge tags over at least 550 read, by path or by bare name, specification paths over at least 70, test modules of one name over at least 240 files | `uv run pytest -m records` |
| `test_number_stability_file.py::test_ver62_every_golden_walk_is_asserted_by_exactly_one_test` (item 18) | 1 | VER-62 | The golden's walks equal those Tier 2's files assert, read from `tests/tier2/` at any depth; a reader that finds no file fails it | `uv run pytest -k test_ver62_every_golden_walk_is_asserted` |
| The collection comparison (items 15, 17, 18) | — | RUL-8.30-4 to RUL-8.30-6 | Equal id lists before and after, under the move's map, `[chromium]` and `-chromium` aside | `uv run pytest --collect-only -q --nightly --slow -m ""` |
| A planted failure (item 15) | — | RUL-8.30-6 | `trace.zip` and a `test-failed-*.png` under `test-results/<test>/` | The planted test alone, with the browser legs' flags |
| The steady runs | — | Criterion 21; RUL-P8.5-3 | Five consecutive passing runs of one head on every leg, the last that changes more than prose, no failure rerun; five again from a later change beyond prose | The PR's checks (item 23) |

The medians are recorded and gate nothing; tolerances: none.

### Out of scope

- `gui_views.still`'s quiet window, a condition on a view's draws that criterion 21 does not name: that helper's next change.
- Tier 2's `test_gui_geometry_2wcd.py`'s polling, a condition outside criterion 21's files: that file's next change.
- `--dist worksteal` beyond the browser legs, a further split of a browser leg, `-n logical` there, and the push
  gate's selection (RUL-p822-2): a chore if item 23's durations ask.
- The two views' direct fetches, which `pending` does not count: those views' next change.
- Windows and macOS on each push to `main` replaced by the nightly run (RUL-8.30-7): a chore.
- The `test_gui_` prefix inside `tests/gui/`, kept so that names stay unique: the author, if a rename is asked.
- Dated records' test paths, kept as written (`np-plan/rulings.md`): no owner; a moved file keeps its name.

### Open questions

None.
