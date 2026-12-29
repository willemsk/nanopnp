# WP8.25 — Python beside the workbench

**Status: delivered, 18 December 2026.** Drafted at `64035d7` and finished on 18 December 2026 by Fable 5.2 at high.
Lanes: serial (D8). Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md)'s lines 5-15, 6-6 and
6-7, [WP8.22](wp8.22-undo-and-redo.md), [WP8.23](wp8.23-the-plugin-interface-opened.md) and
[WP8.24](wp8.24-the-results-extended.md).

**Delivered.** Analysis's plot groups alone offer *Copy Python*, a short script that names the group by its id, and
*Open in Marimo*, a notebook of the same calls kept as `notebooks/<group>.py` and served by one loopback `marimo
edit` per project (D1 to D3; RUL-8.25-1, RUL-8.25-2; WB-121, WB-122); both stand as icons in the plot's toolbar and
keep their words under *Export*. A *Console* tab ends the bottom panel: Python in a process of its own per project,
IPython where the new extra `console` installs it and a plain prompt otherwise, within D6's limits, its sources
coloured and their output folding (RUL-8.25-3; WB-123, WB-124). `follow.Follow` shows within about a second what
another process changes in a project's files (D4; criterion 20). The ledger's 5-15, 6-6 and 6-7 are fixed; VER-115
(a) to (m) is new. [The measures](../../design/audit/wp8.25.json) meet K1, K2, K3 and the cut mark; round 2's four
cards are kept ([the record](../../design/reviews/2026-12-18-python-2.md)). Open: REV-8.24-3, *Export*'s rework,
now also holds its buttons as toolbar icons, the author's note. The review ([the report](../../code_reviews/wp8.25-2.md)) fixed eight findings: a message of many empty lines ending the console's reader, output of C's stdio arriving late, states reaching the page out of order, *Interrupt* and *Restart* applying an old state, Up recalling nothing after a remount, an interrupt as a source ends killing the process, the console's `project` going stale, and one test outside the scope. Open: REV-8.25-1, a write waiting behind a slow one, and REV-8.25-2, a Marimo server outliving a killed workbench, both the author's.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.25 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Each plot in Analysis gains Copy Python, which puts a short script on your clipboard: it opens your project and asks the library for that plot's numbers and
figure by the plot's name, as you chose. Open in Marimo saves a notebook of the same steps in your project's
notebooks folder and opens it in a new browser tab. A Console tab joins the bottom panel: Python typed there runs
in a process of its own with your project ready, through IPython where it is installed, as you chose, and a plain
prompt otherwise. And the workbench notices within about a second when a script, a notebook or the console changes
a project's files, and shows the change.

**Cost.** About 3 sessions, 12 to 20 agent hours and 3 more touches: this plan's merge, the digest of the new
screens and the package's merge. IPython becomes a new optional install; Marimo stays optional.

**What could go wrong.** Code you run can change or delete a project's files, as in a terminal; undo does not cover
it, and refuses, with a message, to undo an edit of a file your code changed since. A plot changed after you
copied its script gives a different figure. A release of IPython could break the console; the plain prompt remains.
Two programs writing one file at once are not ordered. Interrupt cannot stop a long solve inside the
solver; Restart can. Marimo's page is its own, outside the workbench's checks.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; the three open choices are ruled.

## Execution brief

**Scope.** The entry's four parts, the ledger's 5-15, 6-6 and 6-7, and criterion 20. **Depends on** nothing
unmerged. **Pointers:**
ADR-004's NOTE on the front end rebuilt (*Built in Phase 8*) and on the desktop wrapper; §5.3.5's project NOTE;
§2.6; FR-28, FR-32; QR-13, QR-16; CON-07, CON-09; WB-10, WB-108; RUL-P8.4-1, RUL-P8.4-12, RUL-8.23-3, RUL-8.24-3;
BC11; the phase's decision 11. **Amended with the plan:** VER-115, new, and Appendix A; WB-121 to WB-123; [the
ruling record](../../../specification/history/wp8.25-python-beside-the-workbench.md) (RUL-8.25-1 to RUL-8.25-3).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. *Copy Python* | `ProjectResults.script(group, point=)` returns a script that opens the project by its folder, reads the plot group's numbers by `ProjectResults.data`, new, and saves its figure by `export_figure`. The group's form offers *Copy Python* under *Export*; `analysis:copy-python` copies the active plot's | BC11; ruled by the author (RUL-8.25-1) |
| D2. Which views | Analysis's plot groups alone offer *Copy Python* and *Open in Marimo* | Ruled by the author (RUL-8.25-2) |
| D3. *Open in Marimo* | `ProjectResults.notebook(group, point=)` returns a Marimo notebook of D1's calls in cells: it finds its project from its own place, names the study and the run, reads the run's fields and returns the figure, `ProjectResults.figure`, new. The write `analysis/notebook` saves it as `notebooks/<group>.py`, never over a file there, and starts one `marimo edit` server per project folder: loopback, a token of its own off its command line, no browser, no update check, ended with the workbench. The page opens its address in a new browser tab. Without Marimo, a refusal names the `notebook` extra, whose pin stays `marimo>=0.26.0`. `Project.export` carries `notebooks/*.py` | WB-108; RUL-P8.4-12; ADR-004's NOTE holds the page to its own server; decided by the plan |
| D4. The watcher | `follow.Follow` reads the stamps of the project file, the results file, each item, sweep and input file, and each run's and sweep's folder: before each served write, with each move of the queue, and each second. A change no served call made sets the server's project to the files, forgetting as an undo does, and publishes its topics. What a served write or read wrote itself is taken silently, so no event repeats; what another process wrote meanwhile is still named. The history records none of it, and its undo's refusal stands. `watchfiles` is not used | WB-108; WP8.22's D4; decided by the plan |
| D5. The console | The plugin `console`, a tab of the bottom panel in every suite: a plain fixed-width box for Python, its output above as text, *Interrupt*, *Restart*, and the sources sent recalled by the arrow keys. One process per project folder, spawned at the first source sent, `project` bound to `nanopnp.Project.open` of it. It runs IPython's shell where IPython imports, its colours off and its history in memory, and otherwise a plain prompt that prints a last expression's value; the tab names which. IPython is the new extra `console`, `ipython>=9.19.1`, vetted with what it brings | RUL-8.23-3; CON-09; ruled by the author (RUL-8.25-3) |
| D6. The console's limits | One console per project; a source of at most 64 kB, refused while one runs; text alone, no figure; the last 5,000 lines kept, sent on the stream `console:output` in messages of at most 64 kB; *Interrupt* raises `KeyboardInterrupt` at Python's next step; *Restart* and the server's stop end the process and its children within 5 s | The phase's decision 11; D4; decided by the plan |
| D7. Verification | VER-115, new, Tier 1 with no browser: the script and the notebook, each run in a process of its own; a change from another process, and one from the console, reaching the frame's reads (criterion 20); no event repeated; each prompt; no process outliving its end. The browser suite draws the console and the two actions | Criterion 20; decided by the plan |
| D8. Lanes | Serial, by the author | Ruled by the author (RUL-p722-1) |

### Grounding

Each fact was read at `64035d7`; D5's on IPython were run on 18 December 2026.

**D1, D2 (the script).**

- `api/project/exports.py:_sampled(owner, group, point)` returns every kind of plot group (`MapGroup`, `LineGroup`,
  `SectionGroup`, `PointGroup`, `GlobalGroup`) as a `_Map`, whose `arrays` are the NPZ's, or a `_Plot`, whose
  `table.arrays()` are the CSV's columns; each carries `runs`. `export_data` writes them and `export_figure` draws
  them by `map_figure` or `plot_figure` and saves by `save_figure` with `fingerprint`'s line.
- `core/public.py:PUBLIC` exports `Project` and `ProjectResults`, so a script imports `from nanopnp import Project`.
- `suites/analysis.py:_export_section` gives each plot group's form its *Export* section, whose `Action`s run the
  page's command `analysis:save` with `{group, kind}`; `AnalysisSide.export` finds a sweep's point by `point_of`.
- `web/plugins/analysis/index.ts` registers `analysis:save`, hidden; a group's view carries `subject.group`
  (`views()`), which `workbench.views.active()` gives. The plugins copy by `navigator.clipboard.writeText`
  (`web/plugins/views/chrome.ts`).
- The model suites draw their views from the view-models of `gui/web/` (`suites/molecular.py`'s imports); the
  library's `plot.figure(artefact)` draws a stage's artefact as another picture. Only a plot group has one library
  call that gives what its view shows.

**D3 (the notebook).**

- `pyproject.toml`'s `notebook` extra is `marimo>=0.26.0` with `plot`; `uv.lock` holds 0.26.0, Apache-2.0.
  `notebooks/*/notebook.py` are Marimo apps that end in `app.run()` and run headless as `python <file>`.
- Run here on 0.26.0: `python -m marimo -q edit <folder> --headless --host 127.0.0.1 --port <p>
  --token-password-file - --skip-update-check --no-sandbox`, the token `<t>` written to its standard input and
  that closed, serves every notebook of the folder, and `/proc/<pid>/cmdline` does not hold `<t>`; `GET /health`
  answers `{"status":"healthy"}` within 3 s on this host; `/?file=<name>.py&access_token=<t>` redirects to the
  notebook's page, and without the token or with another to the login; a file not there answers 404.
- A run's study is the one whose `ProjectRuns.of` or whose `ProjectRuns.sweeps`' members list its folder, as
  `AnalysisSide.runs` reads them.
- `io/project.py` names `inputs/`, `runs/`, `sweeps/`, `store/` and `plugins/`; no `notebooks/`.
  `transfer.py:_write_export` copies the project file, the results file, the planned items and inputs, and the runs.
- `gui/web/server.py:build_app`'s `lifespan` stops the queues and `_stop_children()` at the server's end;
  `_serve_dev` picks a free port by binding port 0.
- The page reaches its server by relative addresses alone (ADR-004's NOTE): Marimo's page is another program's.

**D4 (the watcher).**

- `frame.py:_stamps` stats the project file and each item for `FrameSide._once`; `history.py:History.tracked` lists
  the results file, each item, each plugin's item and each sweep file.
- `opened.py:pump` ticks each `PUMP_S`, 0.25 s, publishes `QUEUE_TOPICS` when `queue.moved` changed, and runs
  `run_due` in a thread.
- `app.py:install`'s `_write` builds the `Context` and the `Recording`; `read` calls `_call` alone. A read
  writes the results file (`ProjectResults.read`'s `_move_comparisons` and `_reserve_shown`; `defaults`), the
  project file (`_forget`, once a comparison file is read in), removes each comparison file read in and their
  folder once empty, and writes a run's `fields.npz` into its folder (`ProjectResults.fields`, which each map
  and export reaches through `_sampled`); a run's record is `run.json` (`io/runs.py`). `_write` keeps the
  write's topics in `context.topics`.
- `Project` keeps the project file in `ProjectFolder.file`; `Project.reload()` reads it again. No lock is held
  between processes on a project's files; the history's lock orders the server's own writes alone.
- `History._forget` shows what an undo forgets of a file set back: `builds.move_held(root, kind, name, None)` and
  each queue entry's `again` for a removed model, `builds.dismiss_held` for a changed one. A holder's unsaved
  values stay. `History._check` refuses an undo whose file changed outside and empties the history.
- The topics: the project file gives `frame:project`, `frame:changes`, `frame:problems` and `frame:settings`; a
  model's or a study's file its suite's `TOPIC` (`molecular:model`, `continuum:model`, `physics:model`,
  `study:study`) and `served.FILE_TOPICS`; a sweep file `study:study`; the results file `analysis:results`; a run's
  or a sweep's folder `study:run` and `analysis:results`; an input or a plugin's item `FILE_TOPICS`, an input
  `molecular:model` too.
- `tests/gui/gui_server.py:reset` puts the project's files back on disk, then posts `frame/open-project`: the
  catch-up before that write takes them, before the test's page opens.
- `watchfiles` 1.3.0 comes only through `uvicorn[standard]`; `watch()` on a path not there raises
  `FileNotFoundError`, and a recursive watch of the project folder would take in `store/`.

**D5, D6 (the console).**

- IPython is not in `uv.lock`. 9.19.1 is BSD-3-Clause and needs Python 3.11 or later; it brings fifteen packages
  (`prompt_toolkit`, `jedi`, `parso`, `pexpect`, `ptyprocess`, `stack_data`, `asttokens`, `executing`, `pure_eval`,
  `traitlets`, `matplotlib-inline`, `pygments`, `psutil`, `ipython-pygments-lexers`, `wcwidth`), each under a BSD,
  MIT, ISC or Apache-2.0 licence.
- Run here on Python 3.14 with no terminal: `InteractiveShell.instance(config=c, colors="nocolor")`, `c` a
  `traitlets.config.Config` with `HistoryManager.hist_file = ":memory:"`; `run_cell(source, store_history=True)`
  writes `Out[1]: 2`, a traceback, `%timeit`'s line and `len?`'s help to `sys.stdout` with no escape code, and
  answers an `ExecutionResult`; `_thread.interrupt_main()` during a loop ends the cell with `KeyboardInterrupt`
  printed, and the shell runs the next.
- `workbench.bottom.register({id, title, suite?, view})` lists a view kind as a tab after the frame's four, in
  every suite where it names none (`web/src/platform/bottom.ts`). `web/src/frame/commands.ts`'s `app:show-queue` and
  its three siblings set `bottom_tab`; no command shows a plugin's tab.
- `app.py:register_own` registers each folder of `static/plugins` with a `plugin.json`, its Python side from
  `suites/__init__.py:SIDES`; a plugin with no entry in `OWN` adds no suite. `web/build.mjs` builds each folder of
  `web/plugins/`.
- `events.py:Events.send(plugin, channel, data)` sends from any thread, refuses data over 1 MB and drops stream
  messages for a page with 1,000 unsent; `Context.send` needs a host, which a reader thread has none of.
- `gui/solver.py:SolverProcess` spawns by `multiprocessing.get_context("spawn")`, as ADR-004 asks, with
  `daemon=True`. `api/sweep.py` starts processes of its own, which a daemonic process may not.
- A library that prints from C++, as NGSolve does, writes to descriptor 1, past `sys.stdout`.
- `gui/web/server.py:Guard` refuses a request without a loopback `Host` and the launch token or its `HttpOnly`,
  `SameSite=Strict` cookie: another site's page cannot send the console a source.
- `frame.py:UNRECORDED` lists the writes the history does not record, by `(plugin, name)`.
- `gui/web/selftest.py:exercise_payloads` exercises each extra's library once, Gmsh's where it is installed.

**D7 (the tests).**

- `tests/tier1/gui/test_gui_history.py`'s `Bench` builds an `Opened` over `states.boot("charged-tube", …)` with no
  server; `test_gui_workbench.py`'s `_get` and `_post` call a server that `gui_server._start` started and read
  `/api/events`; `gui_server.fixture_project(…, SOLVED)` gives a solved project, and `until` polls a condition.
- `tests/tier1/architecture/test_written_architecture.py` fails where the specification names a test file the tree
  lacks: VER-115's row names none until its item writes it.

### Implementation details

**Item 1.** In `exports.py`, `_group` becomes `group_of`; `data(owner, group, *, point=0)` returns a copy of
`_sampled`'s arrays; `_drawn(owner, group, width_mm, point)` returns the figure and `fingerprint`'s line,
`figure(...)` its figure, and `export_figure` saves it. `ProjectResults.data`, `.figure`, `.script` and `.notebook`
call them as `export_data` is called. `api/project/scripts.py`, new, holds `script` and `notebook`; each refuses an
unknown group as `group_of` does. The script, `<label>` the group's `label` or its id and `<suffix>` its
`export.figure`:

```python
"""<label>: the plot group <id> of the project <name>, by nanopnp <version>."""

from pathlib import Path

from nanopnp import Project

PROJECT = Path(<repr of the folder>)
GROUP = <repr of the id>
POINT = <point>

project = Project.open(PROJECT)
data = project.results.data(GROUP, point=POINT)
for name, values in data.items():
    print(name, values.shape)
print(project.results.export_figure(GROUP, Path(f"{GROUP}.<suffix>"), point=POINT))
```

The notebook is `import marimo`, `app = marimo.App(width="medium")`, four `@app.cell` functions and the
`app.run()` guard. The first cell imports `Path` and `Project`, sets `GROUP`, `POINT`, `STUDY` and `RUN`, and opens
`Project.open(Path(__file__).resolve().parent.parent)`; the second reads `fields = project.results.fields(RUN) if
RUN else None`; the third `data`; the fourth ends in `project.results.figure(GROUP, point=POINT)`. `RUN` is the
first of the sampled group's `runs`, relative to the project, and `""` where it has none; `STUDY` its study.
`_write_export` copies `notebooks/*.py`; `io/project.py` gains `NOTEBOOKS_FOLDER`.

**Item 2.** `gui/workbench/follow.py`: `FOLLOW_S = 1.0`; `Follow` keeps, by project folder, each path's `(st_mtime_ns,
st_size)`: the project file, the results file, `History.tracked`'s globs, `inputs/*`, each run `runs/*/*` by its
`run.json`, so a fields file written beside it moves nothing, and the folders `sweeps/*/` by name and time.
`catch_up(opened)` returns the topics of what differs, in the grounding's table, and first reloads the project, with
`Opened.reload_settings`, where the project file changed (a file `Project.reload` refuses is logged, and the topics
still go), and forgets as `History._forget` does; it writes no file. A folder first seen is taken silently. Of the
stamps moved since the catch-up, `settle(root, topics)` takes silently the project file's where it reads back equal to
the server's `ProjectFolder.file`, and another path's where the write's `topics` hold every topic of its kind, since
each page reads those again; any other stays for the next catch-up. `reading(root)` is a context that, of the stamps
moved between entry and exit, takes silently the results file's, the project file's as `settle` does, and a comparison
file's removal where the server's project no longer indexes it. `Follow.lock` is held by a write from its catch-up to
its settle; the poll skips a tick while it is held or a read is in flight, and a write's catch-up leaves the results
file to a read in flight. Another process's write to the results file during a served read is taken with the read's: the
unordered case the In brief names. `Opened` gains `events`, `follow`, `consoles` and `notebooks`; `app.install` sets
`events`. `_write` publishes the catch-up's topics before the recording and settles the open project after the handler
with `context.topics`; `read` wraps `_call` in `reading`. `pump` publishes the catch-up's topics with `QUEUE_TOPICS`
when the queue moved, else polls each `FOLLOW_S`, in a thread.

> **Outcome — the frame's item writes name their kind's topics.** VER-115 (d) found that making, cloning,
> renaming or deleting an item, a new study and an import named the frame's topics alone, so `settle` left their
> item files to the next catch-up, which named them again. They now name `follow.TOPICS_OF` of each kind they write
> (a rename the study's too). `settle` takes `opened`, not `root`, to compare the project file with the server's by
> `Project.reads_back`, new; `history.forget` holds what `History._forget` and the catch-up both forget.

**Item 4.** `AnalysisSide.python(context, group)` answers `{script, name}` with `export`'s point;
`AnalysisSide.notebook(context, root, group)` writes the file where none is there and answers `{address, file}`.
`gui/workbench/notebooks.py:Notebooks.address(root, name)` refuses where `importlib.util.find_spec("marimo")` is None;
else it starts the grounding's command once per folder, in a session of its own, on a port found by binding port 0, with
a `secrets.token_urlsafe(16)` token written to its standard input and that closed, never on its command line, and its
output and errors closed; waits at most 30 s for `/health`, read with no proxy; starts an ended server again; and
answers `http://127.0.0.1:<port>/?file=<name>&access_token=<token>`. `_export_section` gains the actions `copy-python`
and `open-notebook`, which run `analysis:copy-python` and `analysis:open-notebook` with `{group}`; given none, each
takes the active view's. The first reads, copies and notifies; the second opens a blank tab at the click, writes, sets
the tab's address and clears its `opener`, closes it on a refusal, and where the browser blocks the tab says so in a
notice. `("analysis", "notebook")` joins `UNRECORDED`.

> **Outcome — the clipboard is asked at the click, and Marimo's absence holds the action.** `analysis:copy-python`
> hands the clipboard a `ClipboardItem` whose text is the read still in flight, so that a browser allowing a copy
> only during the click allows it, and falls back to `writeText` once read. *Open in Marimo* is drawn held, naming
> the `notebook` extra, where Marimo does not import; the write still refuses before writing. The map's saved point
> is `AnalysisSide._saved_point`, which `export`, `python` and `notebook` share. Playwright's `wait_for_function`
> does not await a promise, so VER-115 (m), and VER-103 (x)'s copy, poll the clipboard by `until`
> ([the note](../../../knowledge/07-software-stack/pytest-playwright-under-a-server-pool.md)).

**Item 5.** `gui/workbench/console_worker.py:main(root, connection, prompt)` changes to the folder, calls `os.setsid()`
on POSIX, redirects descriptors 1 and 2 into one pipe and reconfigures `sys.stdout` and `sys.stderr` with
`line_buffering=True`; a thread decodes the pipe as UTF-8, strips it of escape sequences and sends it as `("out",
text)`; a second thread reads the connection: `("run", source)` goes to a queue, `("interrupt",)` calls
`_thread.interrupt_main()`, and a closed connection ends the process by `os._exit(0)`; sends from both threads take one
lock. The main thread sends `("ready", "ipython" | "python")`, then runs each source, flushes both streams and writes a
marker line of a token drawn at start to descriptor 1 by `os.write`; the reader passes on the text before the marker and
then sends `("done",)`, so all a source wrote precedes it. `prompt` is `"auto"`, IPython where it imports, or
`"python"`, which never imports it: `Console(root, events, prompt=)` passes it, and the tests ask for the plain prompt
so. The namespace is `project` and `nanopnp`. With IPython, the grounding's shell with `user_ns`; without, `ast.parse`,
the body by `exec`, a last `ast.Expr` by `eval` and its `repr` printed unless None, an exception by
`traceback.print_exc()`. `console.py:Console` spawns it, not daemonic, over a duplex `Pipe`; keeps a `deque` of 5,000
lines `{n, kind, text}`, kinds `in`, `out` and `note`; sends each batch as `{root, lines, state}` on `console:output`
through `opened.events`; `end()` closes the connection, signals the child's group (`os.killpg`, `SIGTERM`; on Windows
`taskkill /PID <pid> /T /F`), joins for 5 s, then kills. `suites/console.py:ConsoleSide` has the read `lines(after)` and
the writes `run`, `interrupt` and `restart`, each taking `root` as the frame's writes do; the three join `UNRECORDED`
and `SIDES`. `lifespan` stops the consoles and the notebook servers. `pyproject.toml` gains `console =
["ipython>=9.19.1"]` and `uv lock`; `selftest._exercise_console` runs `1 + 1` in the worker's shell where IPython
imports. Tests set `IPYTHONDIR` to a temporary folder.

> **Outcome — the worker speaks through its pipe, an interrupt names its source, and the plugin stands before its
> tab.** The main thread's `ready` and `done` are marks written into the pipe, so the reader sends each after the
> text before it. `("interrupt", k)` names the `k`-th source sent: one that reaches the process before its source
> begins ends it unrun, and one sent as a source ends reaches no later source. `nanopnp` is bound by a first
> source run in the namespace, as VER-61 refuses `gui` importing the package's root; `project` is
> `nanopnp.api.project.Project.open`. A line is kept once it ends, or at the source's end, and cut at 16,384
> characters so that one fits a message. The self-test's line is `IPython`, outside `PAYLOADS` (RSK-13's binary
> payloads), run in a process of its own. `web/plugins/console/` holds a plugin that registers nothing yet, so that
> the server registers the console's reads and writes (VER-115 (j)); item 7 draws its tab. `lifespan` ends the
> consoles first, before the queues.

**Item 7.** `web/plugins/console/`: `plugin.json` (`api` 0, `console.css`) and `index.ts`, which registers the view
kind `console:prompt` (a `role="log"` list, a labelled `textarea` where Enter sends and Shift+Enter breaks the line,
the arrows at its first and last line recalling the last 100 sources kept in `workbench.state`, *Interrupt*,
*Restart* asked through `app:ask`, and the state with the prompt's name), the tab `console:console`, *Console*, and
`console:show`. `web/src/frame/commands.ts` gains `app:show-bottom`, hidden, taking `{tab}`.

> **Outcome — the box empties as it sends, and the tab follows the plugins' tabs.** Enter empties the box at once and
> a refused source goes back into it, before what was typed since, so that text typed while the write is in flight
> never joins the source. The view reads `lines` at its mount and on `frame:project`, and reads again where a stream
> message's first line skips a number. `console:show` focuses the box once the palette that ran it has closed and the
> first read has named the project. *Console* stands after Analysis's three tables, so VER-112 (k)'s and VER-101's
> lists of the bottom panel's tabs name it. The browser test is `test_gui_frame_console.py`, as VER-79 refuses two
> test modules of one name and Tier 1 holds `test_gui_console.py`.

> **Outcome — the digest's round 1 sets *Interrupt* and *Restart* in the box.** At the author's mark (WB-124), the
> two are icons inside the box's edge, drawn by `views/chrome.ts`'s `svgOf` with its tooltip by `tipped`, both
> exported for the purpose; `Escape` in the box interrupts a source that runs.

### Work items

- [x] 1. The library (D1, D3; item 1's files), §5.3.5's project NOTE amended; done when
  `tests/tier1/api/test_project_scripts.py` and `tests/tier1/api/test_project.py` pass. **Executor:** main
- [x] 2. The watcher (D4; item 2's files), ADR-004's *Built in Phase 8* amended; done when
  `tests/tier1/gui/test_gui_follow.py` and the land's push gate pass, and the browser suite, `tests/gui/`, by a
  `RUN`. **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. The two actions and the notebook's server (D1 to D3; item 4's files), ADR-004's desktop-wrapper NOTE
  amended; done when `tests/tier1/gui/test_gui_notebooks.py` and, `ci`, `tests/gui/suites/test_gui_analysis.py`
  pass. **Executor:** main
- [x] 5. The console's process and the extra (D5, D6; item 5's files), §2.6's NOTE, ADR-004's *Built in Phase 8*
  and `knowledge/07-software-stack/06-licence-summary.md` amended; done when
  `tests/tier1/gui/test_gui_console.py`, `tests/tier1/gui/test_gui_selftest.py` and the land's push gate pass.
  **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. The console's tab (D5; item 7's files), `workbench-api.d.ts`'s `BottomTab` naming `app:show-bottom`; done
  when, `ci`, `tests/gui/frame/test_gui_frame_console.py` passes. **Executor:** main
- [x] 8. The measures: the states `console` and `console-output` in `frame.states.json` and `copy-python` in
  `analysis.states.json`; a `RUN`, a miss fixed or put to the author (RUL-P7.1-8); done when
  `docs/design/audit/wp8.25.json` holds them and the land's push gate passes. **Executor:** main
- [x] 9. Compaction checkpoint. **Executor:** main
- [x] 10. Records: the ledger's 5-15, 6-6 and 6-7, `changelog.d/wp8.25.md`, `docs/guide/python.md`,
  `docs/guide/notebooks.md`, `docs/guide/workbench.md`, `docs/guide/plugins.md`, the install pages' `console` extra,
  `current.md`; done when the code and review say so. **Executor:** main
- [x] 11. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main
- [x] 12. The digest's changes (WB-124; [the record](../../design/reviews/2026-12-18-python.md)): the console's
  sources coloured by Python's syntax, above the box and in it, and each source with its output one block whose output
  folds; *Copy Python* and *Open in Marimo* icons alone in the plot's toolbar, their words kept in the
  form with the same icons, as the author answered the card `copy-python` (WB-122); done when,
  `ci`, `tests/gui/frame/test_gui_frame_console.py` and `tests/gui/suites/test_gui_analysis.py` pass and the
  states `console`, `console-output` and `copy-python` meet their measures. **Executor:** main
- [x] 13. The digest's round 2 (`/np-gui publish`; [the record](../../design/reviews/2026-12-18-python-2.md)), the
  changed cards alone; done when its marks are collected.
  **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/api/test_project_scripts.py` | 1 | VER-115 (a), (b) | A copy of `test_project_exports.py`'s `grouped`, a group of each kind; each group's `data` against `export_data`'s NPZ; the script by `python -c` and the notebook by `python <file>`, each in a process of its own, the notebook again after the folder is moved | Exact; exit 0 |
| `tests/tier1/gui/test_gui_follow.py` | 1 | VER-115 (c) to (e) | `test_gui_history.py`'s `Bench` on a copy, (d)'s reads on a copy of `SOLVED` given a comparison file, less a run's `fields.npz`; another process writes through `nanopnp.Project`, also between `_write`'s catch-up and settle, and rewrites or adds a path of each kind D4 lists; `Follow` called as `_write`, `read` and `pump` call it; `FrameSide`'s reads | Exact: topics, reads |
| `tests/tier1/gui/test_gui_console.py` | 1 | VER-115 (f) to (j); criterion 20 | `Console` over an `Events` alone, once with IPython and once with `prompt="python"`; (j) on `_start("--state", "charged-tube")` with `_post` and `/api/events` | Exact; 5 s to end |
| `tests/tier1/gui/test_gui_notebooks.py` | 1 | VER-115 (k) | `Notebooks.address` on a temporary folder; `/health` and the file's page by `http.client`; a notebook there kept by the write; `_start("--project", …)` on a copy of `SOLVED`, its server gone after the stop | Exact: bytes |
| `tests/gui/frame/test_gui_frame_console.py` | `gui` | VER-115 (l) | `charged-tube`, a server of its own: the tab in each suite, a source sent and its output, *Interrupt*, *Restart*, by keyboard alone | Exact |
| `tests/gui/suites/test_gui_analysis.py` | `gui` | VER-115 (m) | `solved`: *Copy Python* fills the clipboard with the read's script; *Open in Marimo* opens a page at the notebook's address | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`.

### Out of scope

- A script that spells out every setting, scripts on the other suites' views, and figures and completion in the
  console: the author, when asked for (RUL-8.25-1 to RUL-8.25-3). Coloured code in the console, asked for at the
  digest, is item 12's (WB-124).
- A lock between processes on a project's files, a notebook docked in the workbench and a command that prints the
  script: the project re-plan (RUL-P8.4-13).
- A change from the console recorded in the history: not built (WP8.22's D4).

### Open questions

None (RUL-8.25-1 to RUL-8.25-3).
