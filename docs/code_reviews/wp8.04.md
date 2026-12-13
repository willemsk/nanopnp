# Code review wp8.04: the frame

2026-12-07 · PR #772, head `a8a0730` on base `4a301f7` · scope: the package's diff, `git diff 4a301f7...a8a0730`
(62 commits, 148 files), against the plan [`docs/plans/phase-8/wp8.04-the-frame.md`](../plans/phase-8/wp8.04-the-frame.md),
VER-102 (a) to (h), VER-78, VER-101, ADR-004's NOTE on the background server, FR-32 and §5.3.5 (the project file
`v0.9`, `workspace`), IF-09, FR-31, FR-34, QR-16, WB-64 to WB-73 and RUL-8.04-1 to RUL-8.04-5 · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (10 findings) as input · status:
completed.

Checks run: `uv run just web` after the fixes (Biome, the host's and the example's `tsc --noEmit` and build);
`uv run pytest` over `test_gui_frame.py`, `test_gui_workbench.py`, `test_gui_plugins.py`, `test_gui_detach.py` and
`test_project.py` (38 passed), and over `test_gui_screens.py`, `test_study_runs.py` and `test_cli.py` (171 passed),
each with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by `NANOPNP_CHROMIUM`; *Quit* posted to a
served `nanopnp gui --state empty`, at the reviewed head and after the fix. No benchmark, sweep, `gate.sh run` or
`--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 10 are the hunt's findings, in its order; 11 to 15 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/frame.py:492` | Axis 2 (ADR-004's NOTE on the background server: *Quit* "SHALL do the same" as `--stop`). `_thread.interrupt_main(SIGTERM)` runs uvicorn 0.55's `handle_exit`, which records the signal and, after a graceful shutdown, restores the default handler and `raise_signal`s it: the process ends by SIGTERM, and `serve()`'s `TemporaryDirectory` is never removed. Confirmed: at the head *Quit* gave exit −15 and left a `nanopnp-gui-*` folder; `/api/stop` sets `should_exit` through `guard.exit` | Fixed (`2d73e4b`): `FrameSide` takes a `stop` callable, which `build_app` binds to `guard.exit`, as `/api/stop` does; a `--dev` worker's `guard.exit` is the SIGTERM its supervisor's stop already uses. After the fix *Quit* exits 0 in 0.5 s and leaves no folder |
| 2 | Important | `web/src/frame/store.ts:192` | Axis 1. `log()` reads from `current.log.length` and appends whatever comes back; the pump's `frame:log` and a write's `frame:log` (or `start()`'s first read) can overlap with the same `after`, and both answers are appended: lines shown twice and duplicate React keys (`BottomPanel.tsx:230`, `key={line.number}`), a console error VER-102 (a) forbids. Confirmed by reading | Fixed (`2d73e4b`): a line is kept only where its `number` is at or past the log's end when the answer arrives; the server's lines are contiguous from `after`, so the kept run stays contiguous |
| 3 | Important | `web/src/frame/Settings.tsx:45` | Axis 2 (VER-102 (f); REV-236). `chordOfEvent` built the chord from `event.key`, while Lumino 2.0.5 matches by `keyCode` on its EN_US layout and reads `Accel` as Cmd on a Mac: Shift+1 recorded `Accel Shift !`, which never fires; Ctrl on a Mac was saved as `Accel`, i.e. ⌘; a comma chord (`Accel ,`) was split by `commands.ts:18` as a sequence. Confirmed against `@lumino/commands`' `keystrokeForKeydownEvent` and `@lumino/keyboard`'s `keyForKeydownEvent` | Fixed (`2d73e4b`): the chord is `CommandRegistry.keystrokeForKeydownEvent(event)`, the modifier Lumino's `normalizeKeystroke("Accel")` names written back as `Accel`, Ctrl on a Mac kept as `Ctrl`, modifiers in the defaults' order; a modifier alone, a bare or Shift-only typing key and the comma record nothing. VER-102 (f) passes, its saved `Accel Alt Y` unchanged |
| 4 | Important | `src/nanopnp/gui/web/background.py:151` | Axis 2 (ADR-004's NOTE: `--stop` SHALL end it). `find()` unlinked the record whenever `/api/health` did not answer within 3 s, the process alive or not, so a server too busy to answer lost its record and `--stop` then said no server runs. Confirmed by reading | Fixed (`2d73e4b`): the record is dropped only where it does not read or its process has ended; a record whose process lives is kept. A reused process id leaves a record that is never answered, which a later `--detach` overwrites and `--stop` reports as no server, so nothing is killed on it. The plan's Outcome and the knowledge note say so. The remainder is 13 |
| 5 | Important | `web/src/main.tsx:98` | Axis 2 (§5.3.5's NOTE: the layout is per project). The server holds one project for every tab, and each write acts on the project held when it arrives; a tab whose debounced workspace save fires after another tab opened project B wrote its project-A dock into B's `nanopnp-project.yaml`. Confirmed by reading | Fixed (`2d73e4b`): the page sends `root`, the folder of the project it laid out, with each workspace save, and `save_workspace` refuses one for another project; a pending save is cleared when the project changes, before the reload. The remainder is 14 |
| 6 | Nit | `src/nanopnp/gui/workbench/app.py:132` | Axis 2 (`docs/guide/plugins.md`, *The refusal*: a plugin whose module is missing is listed as refused). Filtering on `each.module` also hid an installed plugin registered with `module=""`, where `_missing` listed it as refused before. Confirmed | Fixed (`2d73e4b`): only the workbench's own plugins with no module, the frame, are left out; the plan's sentence says so |
| 7 | Nit | `src/nanopnp/io/project.py:105` | Axis 1. `FrameSizes.bottom_px` defaulted to 220 and `FRAME_DEFAULTS.bottom_px` (`store.ts:138`) to 280, so a new project opened at 220 and *Reset the layout* gave 280. Confirmed | Fixed (`2d73e4b`): the file's default is 280, the front end's, which the reset and the separator's default key use. No `v0.9` file is released |
| 8 | Nit | `src/nanopnp/gui/workbench/frame.py:325` | Axis 1. `int(after)` on the query string raised `ValueError`, a 500 logged with its traceback. Confirmed | Fixed (`2d73e4b`): an `after` that is not a decimal count is refused, 422 |
| 9 | Nit | `src/nanopnp/gui/workbench/frame.py:315` | Axis 1. `Queue.last_said` walked the never-trimmed log backwards once per entry on every queue read. Confirmed | Fixed (`2d73e4b`): `Queue.say` sets `Entry.said`, which the read returns; `last_said` is gone |
| 10 | Nit | `src/nanopnp/gui/workbench/frame.py:221` | Axis 1 (§8.4.2: no docstring on private code). Confirmed | Fixed (`2d73e4b`): removed; the name says it |
| 11 | Nit | `src/nanopnp/gui/web/runs.py:118` | Axis 2 (D11; REV-275's point 3: the log filtered by entry). A run's own lines were said with no entry, so the log's filter by entry showed only its queued, done and failed lines, and the queue's time of a run was that of its last status. Confirmed by reading | Fixed (`2d73e4b`): each line a run says names its entry |
| 12 | Nit | `src/nanopnp/gui/workbench/frame.py:442` | Axis 1 (§8.4.2: identifiers live in test names and commits, not prose). `new_project`'s docstring cited FR-32. Confirmed | Fixed (`2d73e4b`) |
| 13 | Doubt | `src/nanopnp/cli/workbench.py:187` | Axis 2 (ADR-004's NOTE: `nanopnp gui` SHALL open the running server rather than start a second). After 4's fix the record survives, but a server that does not answer within 3 s is still not found, so `nanopnp gui` starts a second, foreground server beside it. Waiting longer, or refusing while the record's process lives, costs each start after a crash whose process id was reused, unless the record can tell its own process from another | Left to the author. Recommendation: record the process's start time beside its id (`/proc/<pid>/stat`'s field 22, `GetProcessTimes` on Windows), and where the process is the record's own but silent, refuse, naming its address and `--stop`, rather than start a second server |
| 14 | Doubt | `src/nanopnp/gui/workbench/frame.py:191` | Axis 2 (§5.3.5's NOTE). 5's fix covers the one write the page makes unasked. A reset, a project setting, an import or an open item sent from a tab in the moment before its `frame:project` event arrives, or from a tab whose event stream has dropped, still acts on the project another tab opened | Left to the author. Recommendation: have the page send the root it shows with each write of `frame` that acts on the project, and `_project(context)` refuse a mismatch, leaving `open-project`, `new-project` and a user's setting unchecked; it is a rule on the write channel, which WP8.05's shared views will also use |
| 15 | Doubt | `tests/tier1/test_gui_detach.py:102` | Axis 3 (what a test can pass for). The plan's Verification asks that `--stop` leave no child process; the test checks the server's own process, and in `--classic --state empty` the server has no child, so the assertion holds whatever the stop does to children. The stop runs the same `should_exit` and lifespan path as a closed standard input, whose solves VER-78 (h) stops | Left to the author. Recommendation: cover it when WP8.10 moves the runs into the rebuilt workbench, with a detached server that has a run going; a child check now has no child to find |

The fix commit is `2d73e4b` (findings 1 to 12). No test was outside the test scope: VER-102's eight tests are its
(a) to (h), `test_gui_detach.py` tests ADR-004's background server, a core mechanism the plan names, and
`test_project.py`'s new test reads FR-32's project file across its schema. This report is its own commit. Open:
13, 14 and 15, for the author.

## Checked and found true

- **The physics axis.** No form, flux, boundary condition, gate, tolerance or physical number changes; the code is
  `gui/`, `cli/workbench.py`, `io/project.py` and `api/project/window.py`.
- **The project file.** `read_project` reads a `v0.6` file as `v0.9` with an empty `workspace`, and the next write
  is `v0.9`; `DockTabs` refuses a current tab past its tabs and `DockSplit` a size list of another length or a
  negative share, so a saved tree the page cannot lay out is refused at the write, 422, naming its path.
- **The server's contract.** `/api/stop` sits behind the guard, so it needs the token and a loopback `Host`; the
  guard admits `localhost:<port>`, the `Host` an `ssh -L` forward presents, and nothing listens beyond the
  loopback. The record and the log are created mode 600 and the log is chmodded where it existed; the record is
  written by rename. A detached server reads no standard input, as the NOTE binds only a server not detached.
- **The lifespan.** The pump is a task of the app's lifespan, cancelled before the queue stops and the children
  end; a tick that fails is logged and the next runs; it publishes only when `Queue.moved` moves, so an idle page
  receives nothing (VER-102 (b)).
- **The layering.** `gui/workbench` imports `gui/web`'s NiceGUI-free modules alone (`settings`, `changes`,
  `glossary`, `numbers`, `queue`, `builds.refusals`, `states`); `cli/workbench.py` names `gui.web.background` by
  string, as it does the server.
- **The settings.** A setting's `terms` are checked against `GLOSSARY` at `register`, so a marker naming no term
  fails at import, before VER-102 (h) looks for one; `keys` binds a rebuilt command by its id and `""` unbinds it,
  and `keys.of` drops a default chord a user's binding took, which 3's fix keeps by writing `Accel` as the defaults
  do.
