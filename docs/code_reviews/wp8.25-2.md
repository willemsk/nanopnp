# Code review wp8.25-2: Python beside the workbench, the package's review

2026-12-18 · PR #911, base `a83e4bd`, head `048f04e` · scope: `git diff a83e4bd...048f04e`, against the plan
[`docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`](../plans/phase-8/wp8.25-python-beside-the-workbench.md),
VER-115 (a) to (m), RUL-8.25-1 to RUL-8.25-3, WB-108, WB-121 to WB-124, FR-28, FR-32, CON-07, CON-09, §2.6's IPython
row and NOTE, §5.3.5's project NOTE, ADR-004's NOTEs and the Phase 8 plan's criterion 20 · reviewer: `np-reviewer`,
Opus 5.5, with the `/code-review` hunt's nine leads · status: completed. The plan's review is [`wp8.25.md`](wp8.25.md).

Checks run: `console.py`, `console_worker.py`, `follow.py`, `notebooks.py`, `app.py`'s `_read` and
`_write_followed`, `opened.py:pump`, `suites/console.py`, `suites/analysis.py`'s `python`, `notebook` and
`_export_section`, `api/project/scripts.py` and `exports.py` read against D1 to D7 and VER-115's oracles;
`events.py:Events.send` read for its bound and its thread safety; `web/plugins/console/index.ts` and
`web/plugins/analysis/index.ts` read; every new test read against the test scope. Each lead was reproduced where a
test could: the batch of 70,000 empty lines raised `InvalidValueError` (2,865,275 bytes of JSON) in the reader on the
reviewed head, and a line printed by C's `puts` arrived as nothing there once `PYTHONUNBUFFERED`, which this host
sets, was unset. Tests run: `tests/tier1/gui/test_gui_console.py`, `test_gui_follow.py`, `test_gui_notebooks.py`,
`test_gui_selftest.py` and `tests/tier1/api/test_project_scripts.py` (67 passed), after `uv run just web`, whose
`tsc` checked the page's change. The browser suite could not run: this host has no Playwright browser. No benchmark,
no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 to 9 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/app.py:409`, `notebooks.py:99`; standards axis (a write's latency), D4 | The hunt's lead. `_write_followed` holds the one `Follow.lock` across every write's handler, as D4 decides, so writes the history never ordered now wait on each other: *Interrupt* waits behind a first *Open in Marimo* (up to `READY_S`, 30 s) or a long export, and Quit behind an export. `Notebooks.address` also holds its `_lock` across another project's start. Confirmed | Fixed in part in `9ed6346`: the console's three writes, which write none of the project's files, take no follower lock, so *Interrupt* and *Restart* wait on no write. Left to the author for the rest: the lock across the handler is D4's decision. Recommendation: start Marimo's server outside the lock (the write saves the file and answers once the server is up in a thread of its own), or count the writes in flight as `reading` counts reads; take it with REV-8.24-3's *Export* rework or a chore |
| 2 | Important | `src/nanopnp/gui/workbench/console.py:285`; specification axis (D6; VER-115 (i)) | The hunt's lead. `_batches` bounded a message by its text alone, so a batch of many short or empty lines passed `STREAM_MOST_BYTES` once framed; `Events.send` raised in the reader thread, which died, and every later source was refused as still running. Confirmed by a test | Fixed in `9ed6346`: each line counts 64 bytes of framing besides its text, and a failed send is logged while the reader goes on. VER-115 (i)'s test writes 70,000 empty lines and runs the next source |
| 3 | Important | `web/plugins/console/index.ts:449, 472`; specification axis (WB-124) | The hunt's lead. *Interrupt* and *Restart* applied the state the write answered, which can be older than the stream's `done`, so the tab could stay *running* with Escape captured. Confirmed by reading | Fixed in `9ed6346`: neither write's answer is taken; the stream's state, sent in order with the lines, alone sets the tab |
| 4 | Important | `src/nanopnp/gui/workbench/console.py:152, 220`; specification axis (D6) | The hunt's lead. `run` and `_listen` took a state under the lock and sent it after releasing it, so an older state (the source's `in` line with `running`, or a stale `started` after `_ended`'s note) could reach the page after a newer one. Confirmed by reading | Fixed in `9ed6346`: every batch is sent under the console's lock (`Events.send` only queues), and a source's own line before the source goes to the process |
| 5 | Important | `src/nanopnp/gui/workbench/console_worker.py:231`; specification axis (ADR-004's NOTE: each source's output arrives before it is said done) | The hunt's lead. C's stdio buffers a pipe whole, and `_marked` flushed Python's streams alone, so a compiled library's output came after the `done` mark or was lost at a restart. The test passed only because the runner's environment sets `PYTHONUNBUFFERED`. Confirmed by a test | Fixed in `9ed6346`: `_flush_c` calls `fflush(NULL)` (libc, or `ucrtbase` on Windows) before each mark; VER-115 (h)'s test prints through `puts`, and the console tests unset `PYTHONUNBUFFERED` for the worker |
| 6 | Important | `web/plugins/console/index.ts:160`; specification axis (D5's recall) | The hunt's lead. `recalled` started at 0, so after a remount or a reload Up recalled nothing and Down showed the second source. Confirmed by reading | Fixed in `9ed6346`: it starts past the last source |
| 7 | Important | `src/nanopnp/gui/workbench/console_worker.py:293`; specification axis (D6, *Interrupt*) | The hunt's lead. `turns.running` stayed set until `_marked`, so an interrupt arriving as a source ended could raise `KeyboardInterrupt` in the `finally` clause, outside any handler, and end the process, or write a second `done` mark. Confirmed by reading | Fixed in `9ed6346`: the worker's SIGINT handler raises once, in the source that runs, clearing `running` as it does, and never once the source has ended; `running` is cleared inside the `try` as `run` returns |
| 8 | Important | `src/nanopnp/gui/workbench/console_worker.py:245`; specification axis (WB-108, criterion 20) | The hunt's lead. The console's `project` was opened once and never read again, so a console write put back an index the workbench had changed since, dropping its item. Confirmed by reading `ProjectFolder.write` | Fixed in `9ed6346`: `project` reads the project file again before a source where its time or size moved; ADR-004's *Built in Phase 8* NOTE and the guide's *The console* say so |
| 9 | Important | `src/nanopnp/gui/workbench/notebooks.py:161`; standards axis (D3: ended with the workbench) | The hunt's lead. A Marimo server runs in a session of its own and is ended only by the lifespan's stop, so a killed or crashed workbench leaves it, and its kernels, running on the loopback. The console's process ends on its pipe's EOF; Marimo has no such tie, and its standard input must close for the token. Confirmed by reading | Left to the author. Recommendation: record each server's process and port in the project's `store/` and end a stale one at the next start, or start Marimo under a small launcher that ends it on its parent's pipe closing; open a REV item. Not small |
| 10 | Minor | `tests/tier1/api/test_project_scripts.py:65`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1) | `test_a_script_of_a_group_the_results_lack_is_refused` tested a refusal that enforces no numerical or physical gate; VER-115 (a) does not name it | Fixed in `5b5f15e`, in its own commit |

## Checked and found true

- **The script and the notebook (D1, D3; RUL-8.25-1; VER-115 (a), (b)).** `data` copies `_sampled`'s arrays, the
  NPZ's; `figure` and `export_figure` share `_drawn`, so the saved figure is the returned one; the script names the
  group by its id and reads it when it runs; the notebook's label is escaped for its docstring, opens the project two
  folders above itself and names the first drawn run and its study. `_write_export` copies `notebooks/*.py`.
- **The two actions (D2; RUL-8.25-2; WB-122).** Only Analysis's plot reads carry the strip's commands, and only a
  plot group's form has the two actions; *Open in Marimo* is held where Marimo does not import, and the write refuses
  before writing. The notebook is written exclusively, never over a file there.
- **The notebook server (D3; VER-115 (k)).** Loopback, a port bound at 0, the token on standard input and closed,
  `--headless` and `--skip-update-check`; `/health` read with no proxy; the group killed whole at the stop.
- **The follower (D4; VER-115 (c) to (e)).** Runs are stamped by `run.json`, so a fields file moves nothing;
  `settle` takes the project file only where it reads back equal and another path only where the write's topics
  cover its kind; `reading` leaves a path another process changed before the read; the poll passes while a write
  holds the lock or a read is in flight.
- **The console (D5, D6; RUL-8.25-3; VER-115 (f) to (j)).** Spawned, not daemonic, in a session of its own; IPython
  with colours off and its history in memory, the plain prompt never importing it; escape sequences stripped; a source
  over 64 kB and one sent while another runs refused; 5,000 lines kept; the group ended within `STOP_S`.
- **Licences (CON-07, CON-09; §2.6).** IPython 9.19.1 is an optional extra, `console`, and §2.6's row and NOTE and
  the licence summary record the fifteen packages it brings under BSD, MIT, ISC or Apache-2.0; Marimo stays the
  `notebook` extra. Neither is on the default install path.
- **The tests kept.** No tolerance moved and no test was skipped. The other new tests test VER-115's mechanisms or
  WB-122's ruled toolbar icons, which item 12 names.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or tolerance.
