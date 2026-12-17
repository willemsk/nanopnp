# WP8.30 — The GUI tests made fast and steady

**Status: draft, 17 December 2026; the author's two decisions pending.** Drafted by Opus 5.5 at `xhigh`, the
author's choice, as `/np-carry`'s planner. Lanes: the author chose "Lanes where they pay" (D8). Inherits the Phase 8
plan's entry and criterion 21, [RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)
(open decision 13 is this plan's), chore PR #893's research and *Determinism and speed* in `.claude/rules/tests.md`,
and [WP8.23](wp8.23-the-plugin-interface-opened.md)'s merged tests.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.30 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

Scope: the GUI tests under `tests/tier1/` (`test_gui_*.py`, the helpers `gui_*.py`, `conftest.py`), CI's test jobs
(`.github/workflows/ci.yml`, `.github/actions/tier12/action.yml`), ruff's configuration in `pyproject.toml`,
`.claude/rules/tests.md`, and `src/nanopnp/gui/web/background.py:process_alive` (CON-13; VER-78; §7.6; criterion 21).
No screen changes, so no digest.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Measures and the steady runs | Before: three runs of the pull request's first head, which adds only `--durations=30` and the summary line in the log; after: the first three of the five steady runs, each the `tests (tier1)` seconds, the Playwright step's beside it. The five are one head's push and four `gh run rerun <id>` of the whole run. A failed run is a flake fixed in the package wherever its cause lies, and the count restarts; a cause outside `tests/` needing more than a small fix goes to the author as a `REV` item | Criterion 21 (RUL-P8.5-3) settles what gates; the reading decided by the plan |
| D2. One Chromium and one server per state per worker | A session `browser` in `tests/tier1/conftest.py` replaces the three module fixtures; each test opens its own context. A session `servers` starts one server per state and fixture plugin (none, the gallery, the panes) on first use in a worker. At its entry a test resets what it reads: the project's files from the snapshot taken at the ready line, added files outside `store/` deleted; the user's folder from its snapshot, reloaded by a `setting` write with `null`; the queue by `clear-finished`; its suite's held values by today's teardown writes. It asserts only on what it adds to a log that only grows. A test that adds, removes, renames or re-opens an item or a project keeps a private server | RUL-P8.5-2; the reset (open decision 13) decided by the plan: a switch of project drops the booted refusal and walk |
| D3. The fixture projects shared under a lock | `solved` and the pore are built once per run for every worker under `FileLock` in `shared_directory`, staged and renamed; the key is the name and its build arguments, nothing kept between runs. Each server serves its own copy, `solved` through the server module's `--project` (which walks, as `--state` does), the pore as today | RUL-P8.5-2; the key and lock (open decision 13) decided by the plan: a cache between runs would have to key its builder's code |
| D4. Waits on conditions | `gui_server.until` holds the one `time.sleep`, with `# noqa: TID251` and its reason; every Python-side poll calls it. A page condition is an `expect(...)` or `wait_for_function`; a save waits on its write's response; "nothing more happens" waits for the action's end, then **the page's in-flight count at nought (Q1)**; the idle test runs on `context.clock` | RUL-P8.5-2, RUL-P8.5-4; the `noqa`'s helper (open decision 13) decided by the plan; Q1 the author's |
| D5. A fixed wait refused | Ruff's TID251 bans `time.sleep`, a negated per-file ignore confining it to `tests/tier1/{test_gui_*,gui_*}.py`; `tests/tier1/test_fixed_waits.py` refuses there `wait_for_timeout`, `networkidle` and a `time.sleep` off a `# noqa: TID251` line, with no other exception; *Determinism and speed* names both and D2's reset | Ruled by the author (RUL-P8.5-4) |
| D6. CI | `--durations=30` on every pytest call of `ci.yml` and the composite action; `--dist worksteal` on the pull request's Tier 1 shard alone; `test_gui_frame.py` split by its servers into four files over `gui_frame.py`; **the browser download cached or not (Q2)** | RUL-P8.5-2; worksteal's reach decided by the plan: Tier 2's module fixtures would be set up again in each worker that steals a test; Q2 the author's |
| D7. A macOS zombie read as ended | Without `/proc`, `process_alive` reads `ps -o stat= -p <pid>`: a leading `Z` has ended. A Tier 1 test of an ended, unreaped child; a dispatched CI run on the branch passes the three platforms' legs before the merge | RUL-P8.5-2; `ps` over libproc decided by the plan: no structure to misread where no pull-request leg checks |
| D8. Lanes | Serial: about 390 min; lanes A (the frame's and views' files) and B (the suites', servers' and zombie's) about 297 min; 93 min saved is under a quarter of serial | Ruled by the author (RUL-p722-1) and decided by the plan: *Does it pay* fails |

### Grounding

**D1.**
- `.github/workflows/ci.yml:tests` runs `uv run pytest -rs -n auto --dist loadfile -m "$SHARD and not slow"` and
  appends `### tests ($SHARD): N s, pytest exit S` to `$GITHUB_STEP_SUMMARY` only; the change pipes it through
  `tee -a` so `gh run view <id> --log` carries it, and no API reads a step summary.
- The pytest step of `tests (tier1)` took 888, 846, 1,037, 1,034 and 878 s, and `playwright install --with-deps
  chromium` 23 to 30 s, in the pull-request runs 50054819726, 50049498789, 50014561370, 49951714340 and 49913630706
  (GitHub's jobs API, 16 and 17 December 2026).
- The PR's legs run on ubuntu alone; a `workflow_dispatch` without `full` runs `platforms`, the three platforms'
  per-push legs (`changes`' `mode` `main`).

**D2.**
- `tests/tier1/gui_views.py:browser`, `gui_states.py:browser` and `test_gui_frame.py:browser` are module fixtures,
  each a Playwright and a Chromium; test files import them. A session fixture imported into two modules runs once
  per module (checked with pytest 9.2 on 17 December), so a fixture once per worker must live in a `conftest.py`.
- `tests/tier1/conftest.py:pytest_collection_modifyitems` marks `ci` by the fixture name `browser` in
  `item.fixturenames`, the closure included, so the name is kept.
- Servers today: a module fixture per file and state through `gui_views.serve`, `gui_physics.served` or
  `gui_molecular.served`, and per test in 19 `with _serve(...)` blocks of `test_gui_frame.py` and in
  `test_gui_physics.py:test_ver104_a_…`. The frame's four (`charged`, `tight`, `robust`, `undoing`) are all
  `charged-tube` with the panes plugin on `PYTHONPATH` (`site`), kept apart because their tests write to them.
- Each file's `shown` fixture restores its files at teardown and sends its suite's resets
  (`test_gui_continuum.py:shown`: `set … action=cancel`, `pick … id=None`, `clear`; `test_gui_study.py:shown`;
  `test_gui_molecular.py:shown`; `test_gui_physics.py:shown`: `equations action=dismiss`).
- `src/nanopnp/gui/workbench/opened.py:Opened` keeps a queue, log and history per project folder for the server's
  life; `Opened.switch` builds a `Workbench` with no `refusal` or `held`, which `frame.py` reads for the problems
  list and the store's usage and clean-up.
- `frame.py:Frame.setting` with `scope="user"` loads the user's file, saves it and calls `reload_settings`;
  `value=None` takes a setting back. `clear-finished` is one of `Frame.writes`.
- The panes plugin (`PANES_SOURCE`) holds `VALUES`, `WRITES` and `SHOWN` in the server's memory.
- Tests that change the project's index or open another project: `test_gui_physics.py`'s study `other` (re-opens
  through `open-project`), `test_gui_frame.py`'s `i` (opens a copy), `p` (creates a study), `q` at 700 (a
  `new-model`), `r` (clone, rename, delete) and `v` (deletes a node).
- Writes name the project's root; a page reads the token cookie from `/?token=`, as `gui_server._status` and
  `test_gui_workbench.py` send it.

**D3.**
- `src/nanopnp/gui/web/states.py:boot` took 12.2 s for `solved` (a solve, two sweep points, a comparison), 0.5 to
  0.8 s for `charged-tube`, 0.3 s for `uncharged` and none for `refused`, after imports, on this 4-core host.
  `.claude/scripts/gui/pore.py:build` took 15.8 s; `gui_molecular.served`, `test_gui_meso.py` and
  `test_gui_history.py:pored` each build it.
- `solved` boots in `test_gui_analysis.py`, `test_gui_study.py` and through `gui_views.served` in the three
  `test_gui_views_*.py`; `--state solved` builds it anew each time.
- `src/nanopnp/gui/web/server.py:main`'s `--project` sets `walk=True`, so `_boot` calls `boot_project`, as `boot`
  does for a state; `nanopnp gui <folder>` (`cli/workbench.py:_gui`) opens without a walk, as the pore is served.
- A copied project (13 MB `solved`, 36 MB pore) copies in about 10 ms. Its run records name the old folder and
  store; `gui/web/runs.py` and `api/project/runs.py` read the project's own store first. Walked again, a copy's
  `case` artefact hash differs and its protonation, region, mesh and charge hashes are equal (measured).
- `tests/conftest.py:shared_directory` with `FileLock` and a staged rename (`cylindrical_pore_case`) is the
  pattern for once per run.

**D4.**
- `time.sleep` is called 33 times in eleven `test_gui_*.py` and two helpers, 17 in `test_gui_frame.py`; one more
  is a child's program in `test_gui_detach.py` (`-c "import time; time.sleep(120)"`). `wait_for_timeout` stands
  21 times in six test files and once in `gui_states.py:_choose`; `networkidle` nowhere. `asyncio.sleep` in
  `test_gui_frame_side.py` is not a fixed wait of criterion 21.
- `until` is written five times (`test_gui_analysis.py`, `test_gui_study.py`, `test_gui_physics.py`,
  `gui_continuum.py`, `gui_molecular.py`) with `time.sleep(0.1)`.
- Fixed waits by kind: polls of a file, a read or a process (`_becomes`, `_writes`, `test_gui_detach.py`); a save
  before a reload (`SAVED_WAIT_S` = 2 s, four times); "nothing more happens" (`SETTLE_S` = 1 s six times, 300 to
  1,000 ms windows); a fake server's or job's hold (`test_gui_detach.py:Handler.do_GET`, `sleep_until_cancelled`,
  `test_gui_plugin_side.py`'s `wait` job); and the idle test, `test_ver102_b_…_idle_send_nothing`, `IDLE_S` = 10 s.
- `web/src/main.tsx`'s `nanopnp.state()` holds no count of requests in flight; `save` arms a 300 ms timer
  (`SAVE_AFTER_MS`); `web/src/platform/server.ts:server.read` and `server.write` wrap `fetch`.
- Playwright 1.65.2: `clock.install` fakes `setTimeout`, `requestAnimationFrame` and `performance`;
  `pause_at` then `run_for` fires the timers due; `expect` waits 5 s unless `expect.set_options`; `page.expect_response`
  waits for a response matching a predicate.

**D5.**
- `pyproject.toml` selects neither `TID` nor `TID251`; `RUF` (with RUF100) is selected. Ruff 0.17.6, checked on
  17 December: `[tool.ruff.lint.flake8-tidy-imports.banned-api] "time.sleep"` with
  `"!tests/tier1/{test_gui_*,gui_*}.py" = ["TID251"]` flags `time.sleep` and `from time import sleep` in those files
  alone, and `# noqa: TID251 - <reason>` passes RUF100.

**D6.**
- `.github/actions/tier12/action.yml` passes `--durations=20`; `ci.yml`'s `nightly` and `tier3` jobs pass none.
- 48 Tier 2 files and 77 Tier 1 files hold module fixtures; pytest-xdist 3.8.0's `worksteal` splits the
  collection evenly, then moves half a queue, so a module's fixture is set up in each worker that runs one of its
  tests. `gate.sh run` and `justfile` keep `--dist loadfile`.
- `test_gui_frame.py` holds 77 tests in groups by server: `charged` or a server of the test's own (`a` to `p`,
  `s`, `v`, `w` to `y`), `tight` (`q`), `robust` (`r`), `undoing` (`t`, `u`).
- Playwright's CI guide: caching the browser is not recommended, its restore taking about as long as the download,
  and the system packages are installed each run whatever is cached.

**D7.**
- `src/nanopnp/gui/web/background.py:process_alive` reads `/proc/<pid>/stat` after `os.kill(pid, 0)` and returns
  true without `/proc`; `same_process`, which `find` and `stop` call, calls it. `test_gui_detach.py:_reap` reaps the server its test
  parents (chore PR #893).
