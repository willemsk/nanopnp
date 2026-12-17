# Code review wp8.30: the GUI tests made fast and steady, the plan's review

2026-12-17 · PR #897, head `7752cde` · scope: the plan
[`docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md`](../plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md)
and its ruling record, against `SPECIFICATION.md`, RUL-P8.5-1 to RUL-P8.5-4, RUL-8.30-1 and RUL-8.30-2, criterion 21
of the Phase 8 plan, and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the
landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the author's choice ·
status: completed.

Checks run by the fixer: each finding read against the code at `7752cde` (`api/project/__init__.py:Project.open` and
`reload`; `api/project/window.py:ProjectWindow`; `gui/workbench/opened.py:Opened.switch`, `later` and `run_due`;
`gui/web/states.py:Workbench`, `boot_project` and `cap_store`; `gui/workbench/frame.py`'s `_project`, `_problems`,
`store`, `clean_store`, `clear_finished`, `cancel_all`, `open_project` and `QueueView`; `gui/workbench/app.py:_unbound`;
the `later` calls of `suites/continuum.py`, `suites/meso.py` and `suites/study.py`; `gui/workbench/jobs.py:Job.cancelled`;
`web/src/platform/server.ts:server`; `tests/tier1/test_gui_frame.py`'s server fixtures and tests `d` and `y`;
`test_gui_detach.py`'s `SILENT` and `RUN`; `test_gui_plugin_side.py`'s `wait` job; `test_gui_plugins.py`'s
`_launch` calls). One probe under Playwright 1.65.2: after `sync_playwright().start()`, `asyncio.run` raised
`RuntimeError`, a second `sync_playwright().start()` raised, and `asyncio.run` in a new thread ran. No tests and no
gate.

## Findings

All ten are the review's, in its order; line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | D2; item 5's `reset` | The reset restores the project file on disk only; `ProjectWindow`'s `workspace`, `current` and `settings` read the file held in memory, which only `Project.reload` or a switch reads again, so the next test sees the last one's layout. Confirmed | Fixed: `reset` sends `frame/open-project` with the root once the files are back. `Opened.switch` keeps the folder's queue and history but drops the boot's `refusal` and `held`, read only by the problems list and the store; the tests reading them, `d` and `y`, take a private server. Grounded in D2 |
| 2 | Important | D2; item 5 | With the session's Playwright running, its loop is the thread's running loop, so `asyncio.run` in `test_gui_frame_side.py` and `test_gui_plugin_side.py` raises. Confirmed by the probe | Fixed: `gui_server.run_apart` runs each in a new thread, in item 5; grounded in D2 |
| 3 | Important | D2's grounding; item 5's `reset` | `Frame.clear_finished` takes no `root`, and `app._unbound` answers 422. Confirmed | Fixed: `clear-finished` and `cancel-all` are sent with no value; the bullet now says only writes calling `frame._project` name the root |
| 4 | Important | D2; items 7 to 10 | `undoing`, `tight` and `robust` would merge into `charged` by `(state, site)`, losing the server their tests write and walk the history on alone; the reset leaves the history. Confirmed | Fixed: `Servers.get` takes `own`, keyed `(state, site, own)` and never reset; the three become servers of their own. Other files undo only their own step (grounded) |
| 5 | Important | D2; item 5's `reset` | The reset neither stops the queue nor waits for delayed calls. Confirmed | Fixed: `reset` sends `frame/cancel-all`, waits until `frame/queue` lists nothing waiting or running, then restores. No read shows `Opened.later`, so the two files whose actions leave delayed calls, `test_gui_continuum.py` (a grip's `_rebuild`) and `test_gui_meso.py` (polls of its own processes), keep servers of their own; study's `_follow` only reads and ends with the queue |
| 6 | Important | Item 5 | Removing `browser` and moving `Served` breaks eleven files' imports, which item 5's check did not see. Confirmed | Fixed: item 5 changes the test files' imports too, and is done when a collection of `tests/tier1` passes and the states tests pass in one run with the files whose Playwright or `asyncio` use the session's Playwright would break |
| 7 | Important | D2; items 5 and 10 | `test_gui_plugins.py`'s two `_launch` calls start a second Playwright, which raises while the session's runs. Confirmed by the probe | Fixed: both take the session `browser`, in item 5; grounded in D2 |
| 8 | Important | Items 7 to 10's table | A `threading.Event` the test sets cannot reach `SILENT`'s child or `RUN`'s spawned process. Confirmed | Fixed: one row per hold: `SILENT`'s `do_GET` waits on an event its `do_POST` sets, `RUN` waits on `cancel.wait()`, and the plugin's `wait` job keeps its poll of `job.cancelled` under a `noqa: TID251` reason, since jobs offer no wait; grounded in D4 |
| 9 | Important | Items 13 and 14 | RUL-8.30-2's measure did not say which steps count once the cache splits the install. Confirmed | Fixed: the measure is the version, cache-restore and install steps' summed seconds per run, against item 2's median. The ruling's threshold and runs stand |
| 10 | Important | Item 4 | `upload` is not `async`, so a `finally` in its body runs before the request ends. Confirmed | Fixed: `upload` lowers the count in its promise's `.finally(...)`; grounded in D4 |

The fixes are one commit; this report is part of it. Open: none.

## Checked and found true

- **The rulings.** No fix changes RUL-8.30-1 or RUL-8.30-2: the count still covers the page's requests and the save's
  timer, and the cache's keep-or-remove test keeps its 5 s and its three runs, now naming its steps.
- **The caps.** After the fixes the plan holds 3,758 words, 1,637 outside its Grounding and Implementation details,
  whose Implementation details hold 971; the In brief 270. Eight decisions.
