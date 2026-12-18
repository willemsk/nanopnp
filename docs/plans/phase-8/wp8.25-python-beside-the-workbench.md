# WP8.25 — Python beside the workbench

**Status: draft, 18 December 2026; three decisions wait for the author.** Drafted at `64035d7` by Fable 5.2 at
high, the author's choice. Lanes: serial (D8). Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md)'s lines 5-15, 6-6 and 6-7, [WP8.22](wp8.22-undo-and-redo.md),
[WP8.23](wp8.23-the-plugin-interface-opened.md) and [WP8.24](wp8.24-the-results-extended.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.25 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry's four parts: *Copy Python*, *Open in Marimo*, a watcher of the project's files and a console
in the bottom panel; the ledger's 5-15, 6-6 and 6-7; criterion 20. **Depends on** nothing unmerged. **Pointers:**
ADR-004's NOTE on the front end rebuilt (*Built in Phase 8*) and on the desktop wrapper; §5.3.5's project NOTE;
FR-28, FR-32; QR-13, QR-16; CON-07, CON-09; WB-10, WB-108; RUL-P8.4-1, RUL-P8.4-12, RUL-8.23-3, RUL-8.24-3;
§8.2.53 BC11; the phase's decision 11.

### Decisions

D1, D2 and D5 are the author's, drafted here as their recommended options and put to the author before the plan is
finished (*Open questions*).

| Decision | Choice | Why/source |
|---|---|---|
| D1. *Copy Python* | **The author's.** Drafted: `ProjectResults.script(group, point=)` returns a script that opens the project by its folder, reads the plot group's numbers by `ProjectResults.data`, new, and saves its figure by `export_figure`; the group's form offers *Copy Python* under *Export*, and `analysis:copy-python` copies the active plot's | WB-108; BC11; to be ruled |
| D2. Which views | **The author's.** Drafted: Analysis's plot groups alone offer *Copy Python* and *Open in Marimo* | WB-108 says "a view"; the ledger's 5-15 is Analysis's; to be ruled |
| D3. *Open in Marimo* | `ProjectResults.notebook(group, point=)` returns a Marimo notebook of D1's calls in cells: it finds its project from its own place, names the study and the run, reads the run's fields and returns the figure, `ProjectResults.figure`, new. The write `analysis/notebook` saves it as `notebooks/<group>.py`, never over a file there, and starts one `marimo edit` server per project folder: loopback, a token of its own, no browser, no update check, ended with the workbench. The page opens its address in a new browser tab. Without Marimo, a refusal names the `notebook` extra, whose pin stays `marimo>=0.26.0`. `Project.export` carries `notebooks/*.py` | WB-108; RUL-P8.4-12; ADR-004's NOTE holds the page to its own server; decided by the plan |
| D4. The watcher | `follow.Follow` reads the stamps of the project file, the results file, each item, sweep and input file, and each run's and sweep's folder: before each served write, with each move of the queue, and each second. A change no served call made sets the server's project to the files (`Project.reload`, a changed model's refusal forgotten, a removed one's builds too, as an undo does) and publishes its topics. What a served write or read wrote itself is taken silently, so no event repeats. The history records none of it, and its undo's refusal stands. `watchfiles` is not used | WB-108; WP8.22's D4; decided by the plan |
| D5. The console | **The author's.** Drafted: the plugin `console`, a tab of the bottom panel in every suite: a plain fixed-width box for Python, its output above as text, *Interrupt*, *Restart*, and the lines sent recalled by the arrow keys. One process per project folder, spawned at the first line sent, its working folder the project's, `project` bound to `nanopnp.Project.open` of it; a last expression's value is printed | WB-108; RUL-8.23-3; to be ruled |
| D6. The console's limits | One console per project; a source sent of at most 64 kB; the last 5,000 lines kept, sent on the stream `console:output` in messages of at most 64 kB; *Interrupt* raises `KeyboardInterrupt` at Python's next step; *Restart* and the server's stop end the process and its children within 5 s; the console's writes are not recorded in the history | The phase's decision 11; D4; decided by the plan |
| D7. Verification | VER-115, new, Tier 1 with no browser: the script and the notebook, each run in a process of its own, give `export_data`'s numbers; a change from another process, and one from the console, reaches the pages' reads (criterion 20); no event repeats; the undo refuses; no process outlives the server. The browser suite draws the console and *Copy Python*; the measures' states and the digest follow | Criterion 20; decided by the plan |
| D8. Lanes | Serial, by the author | Ruled by the author (RUL-p722-1) |

### Grounding

Each fact was read at `64035d7`.

**D1, D2 (the script).**

- `api/project/exports.py:_sampled(owner, group, point)` returns every kind of plot group (`MapGroup`, `LineGroup`,
  `SectionGroup`, `PointGroup`, `GlobalGroup`) as a `_Map`, whose `arrays` are the NPZ's, or a `_Plot`, whose
  `table.arrays()` are the CSV's columns; `export_data` writes them and `export_figure` draws them. `data(owner,
  group, *, point=0)`, new beside them, returns that mapping of arrays, and `ProjectResults.data` calls it as
  `export_data` is called.
- `export_figure` builds a Matplotlib figure by `map_figure` or `plot_figure` and saves it by `save_figure` with
  `fingerprint`'s line. `figure(owner, group, *, width_mm=None, point=0)`, new, returns the figure unsaved;
  `export_figure` calls it.
- `core/public.py:PUBLIC` exports `Project` and `ProjectResults`, so a script imports `from nanopnp import Project`.
  The new methods are public: `changelog.d/wp8.25.md` names them.
- `suites/analysis.py:_export_section` gives each plot group's form its *Export* section, whose `Action`s run the
  page's command `analysis:save` with `{group, kind}`; `AnalysisSide.export` finds the sweep's point by
  `point_of`. *Copy Python* and *Open in Marimo* are two more actions there, running `analysis:copy-python` and
  `analysis:open-notebook` with `{group}`; the read `analysis/python` answers `{script, name}` with that point.
- `web/plugins/analysis/index.ts` registers `analysis:save`, hidden; a view of a group carries `subject.group`
  (`views()`), so a command given no group reads `workbench.views.active()`. The plugins copy by
  `navigator.clipboard.writeText` (`web/plugins/views/chrome.ts`), and `workbench.notify` says it is done.
- The model suites draw their views from the view-models of `gui/web/` (`suites/molecular.py`'s imports); the
  library's `plot.figure(artefact)` draws a stage's artefact as another picture. Only a plot group has one library
  call that gives what its view shows.

**D3 (the notebook).**

- `pyproject.toml`'s `notebook` extra is `marimo>=0.26.0` with `plot`; `uv.lock` holds 0.26.0, Apache-2.0, needing
  Python 3.11 or later. `notebooks/*/notebook.py` are Marimo apps that end in `app.run()`, run headless by
  `tests/tier2/validation/test_notebooks.py` (`nightly`) through `validation.examples.run_tagged`.
- Run here on 0.26.0: `python -m marimo -q edit <folder> --headless --host 127.0.0.1 --port <p> --token-password
  <t> --skip-update-check --no-sandbox` serves every notebook of the folder; `GET /health` answers
  `{"status":"healthy"}` within 3 s on this host; `/?file=<name>.py&access_token=<t>` redirects to the notebook's page, and
  without the token to the login; a file not there answers 404.
- `ProjectResults.runs_of(entry)` gives a group's run folders. A run's study is the one whose `ProjectRuns.of`
  or whose `ProjectRuns.sweeps`' members list its folder, as `AnalysisSide.runs` reads them for the tree.
- `io/project.py` names `inputs/`, `runs/`, `sweeps/`, `store/` and `plugins/`; no `notebooks/`.
  `transfer.py:_write_export` copies the project file, the results file, the planned items and inputs, and the
  runs: `notebooks/*.py` are copied there as they are, and §5.3.5's project NOTE names the folder.
- `gui/web/server.py:build_app`'s `lifespan` stops the queues and `_stop_children()` at the server's end: the
  notebook servers and the consoles are ended there. `_serve_dev` picks a free port by binding port 0.
- The page reaches its server by relative addresses alone (ADR-004's NOTE): Marimo's page is opened as another
  tab, by its loopback address, and the NOTE is amended to say so.

**D4 (the watcher).**

- `frame.py:_stamps` already stats the project file and each item for `FrameSide._once`; `history.py:
  History.tracked` lists the results file, each item, each plugin's item and each sweep file. `Follow` stamps
  those, `inputs/*`, and the folders `runs/*/*` and `sweeps/*/` by name and time.
- `opened.py:pump` ticks each `PUMP_S`, 0.25 s, publishes `QUEUE_TOPICS` when `queue.moved` changed, and runs
  `run_due` in a thread. The poll joins it: with the queue's topics in one event when the queue moved, else each
  `FOLLOW_S`, 1 s.
- `app.py:install`'s `_write` builds the `Context` and the `Recording`; `read` calls `_call` alone. The catch-up
  runs before the recording; the stamps are taken again, silently, once the handler returns. A read's own write is
  the results file's alone (`ProjectResults.read`'s `_forget`, `_reserve_shown`, `_move_comparisons`, and
  `defaults`), so a read takes that one file's stamp before and after.
- `Project` keeps the project file in `ProjectFolder.file`; `Project.reload()` reads it again. No lock is held
  between processes on a project's files: two writes at the same moment are not ordered.
- `History._forget` shows what an undo forgets of a file set back: `builds.move_held(root, kind, name, None)` and
  each queue entry's `again` for a removed model, `builds.dismiss_held` for a changed one. A holder's unsaved
  values stay. `History._check` refuses an undo whose file changed outside and empties the history.
- The topics: the project file gives `frame:project`, `frame:changes`, `frame:problems` and `frame:settings`, with
  `Opened.reload_settings`; a model's or a study's file its suite's `TOPIC` (`molecular:model`, `continuum:model`,
  `physics:model`, `study:study`) and `served.FILE_TOPICS`; a sweep file `study:study`; the results file
  `analysis:results`; a run's or a sweep's folder `study:run` and `analysis:results`; an input or a plugin's item
  `FILE_TOPICS`, an input `molecular:model` too.
- `tests/gui/gui_server.py:reset` puts the project's files back on disk, then posts `frame/open-project`: the
  catch-up before that write takes them, before the test's page opens.
- `watchfiles` 1.3.0 comes only through `uvicorn[standard]`; `watch()` on a path not there raises
  `FileNotFoundError`, and a recursive watch of the project folder would take in `store/`.

**D5, D6 (the console).**

- `workbench.bottom.register({id, title, suite?, view})` lists a view kind as a tab after the frame's four, in
  every suite where it names none (`web/src/platform/bottom.ts`). The frame's `app:show-queue` and its three
  siblings set `bottom_tab`; no command shows a plugin's tab: `app:show-bottom`, new, takes `{tab}`.
- `app.py:register_own` registers each folder of `static/plugins` with a `plugin.json`, with its Python side from
  `suites/__init__.py:SIDES`; a plugin with no entry in `OWN` adds no suite. `web/build.mjs` builds each folder of
  `web/plugins/`.
- `events.py:Events.send(plugin, channel, data)` sends from any thread through the bound loop, refuses data over
  `STREAM_MOST_BYTES`, 1 MB, and drops stream messages for a page with 1,000 unsent; `Context.send` needs a host,
  so the console's reader thread sends through the `Events` that `install` holds.
- `gui/solver.py:SolverProcess` spawns by `multiprocessing.get_context("spawn")`, as ADR-004 asks, with
  `daemon=True`. `api/sweep.py` starts processes of its own, which a daemonic process may not: the console's is
  not daemonic, and ends when its connection closes.
- A library that prints from C++, as NGSolve does, writes to descriptor 1: the console's process redirects
  descriptors 1 and 2 into a pipe it forwards.
- `gui/web/server.py:Guard` refuses a request without a loopback `Host` and the launch token or its `HttpOnly`,
  `SameSite=Strict` cookie: another site's page cannot send the console a line.
- `frame.py:UNRECORDED` lists the writes the history does not record by `(plugin, name)`: the console's and
  `analysis/notebook` join it.

**D7 (the tests).**

- `tests/tier1/gui/test_gui_history.py` builds an `Opened` over `states.boot("charged-tube", …)` with no server;
  `tests/tier1/gui/test_gui_plugin_side.py` reads an `Events`' messages alone; `tests/gui/gui_server.py:
  fixture_project(…, SOLVED)` gives a solved project with its results, and `until` polls a condition.
- `.claude/scripts/gui/frame.states.json` and `analysis.states.json` hold the measures' states; the newest
  requirement is VER-114.

### Open questions

Three, put to the author with this draft; each blocks the plan's finish:

1. What the script of *Copy Python* holds (D1).
2. Which views offer *Copy Python* and *Open in Marimo* (D2).
3. What the console is (D5).
