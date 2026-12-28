# Python beside the workbench

Because the workbench sits directly on top of the `nanopnp` Python library, you can transition from
interactive exploration to reproducible scripts at any time. The workbench provides three Python
workflows and automatically tracks external changes to project files.

## Copy Python and Open in Marimo

Every **Analysis** plot group (except 3D revolutions, which export via *Save PNG*) offers two code
actions in its *Export* section, on the plot toolbar (code and notebook icons), and in the command
palette:

- **Copy Python** copies a standalone script to your clipboard that opens the project, loads the
  plot's SI arrays via `project.results.data(group)`, prints each array's name and shape, and saves
  the figure with `project.results.export_figure()`. Because the script references the plot group
  by ID rather than hard-coding its settings, subsequent edits in `results.yaml` are reflected on
  re-run (deleting the group stops the script with a clear error). Sweep maps export the currently
  selected scrubber point, and the `POSITIVE` constant matches your *Charge colours* preference so
  you can swap diverging colours in one line.
- **Open in Marimo** generates a [marimo](https://marimo.io) notebook at `notebooks/<group>.py`
  inside the project and opens it in a new browser tab. The notebook locates the project two
  directories up from its own file (so moving or exporting the project keeps it working), loads the
  run's fields and plot arrays, and renders `project.results.figure(group)`. Existing notebooks
  under the same filename are opened as-is without overwriting your edits.

*Open in Marimo* requires the `notebook` extra (otherwise the button is disabled and names the
missing extra). The workbench launches one loopback-only, token-authenticated marimo server per
project on first use and shuts it down automatically when the workbench exits (even after a crash
or kill). The new tab stays blank for a few seconds while marimo starts; if startup fails or you
close the tab early, a toast reports the error or saved notebook path (if the browser blocks the
pop-up, the notebook is still saved on disk).

## The console

The **Console** tab sits at the end of the bottom panel in every suite (or run *Show console* from
the command palette). It launches a Python session with the active project pre-bound as `project`
and the library imported as `nanopnp`:

```python
project.items("study")
project.results.data("potential")
```

Press `Enter` to execute, `Shift+Enter` for a newline, and `Up`/`Down` on the first or last line to
cycle through the last 100 inputs. Code is syntax-highlighted, plain-text output appears beneath
each input with a collapsible chevron showing line counts, and the console retains the last 5,000
lines.

- **IPython or plain Python:** With the `console` extra installed, the console uses
  [IPython](https://ipython.org) (`Out[n]`, `%timeit` magics, `?` introspection); otherwise it runs
  a standard Python prompt that prints the final expression. The console's status line indicates
  which mode is active.
- **Process isolation:** Each project's console runs in a dedicated worker process started on first
  command, so crashes or infinite loops never affect the workbench. Before every command, `project`
  reloads `nanopnp-project.yaml` if modified externally.
- **Interrupt and Restart:** Click *Interrupt* (square icon, or press `Escape` in the input box) to
  raise `KeyboardInterrupt` at the next Python bytecode step (this interrupts Python loops, though
  not compiled solver calls). Click *Restart* (circular arrows) to terminate and reset the worker
  process; it asks first, and every name you set is lost. Stopping the workbench server shuts down
  all consoles.
- **Limits:** Commands run one at a time and are capped at 64 kB (save longer scripts to a file and
  run them with `exec(open(path).read())`). The console displays text output only; save figures to
  disk or use *Open in Marimo* for interactive plots.

## Changes outside the workbench {#changes-from-outside}

The workbench polls open project files roughly once per second. When a script, marimo notebook,
console command, text editor, or `nanopnp project` modifies the project file, models, studies,
sweeps, `results.yaml`, inputs, or runs, the tree, forms, queue, and **Analysis** refresh
automatically. Uncommitted staged edits inside a tool stay intact, while queued builds whose
underlying model changed or was removed are dropped. Code you run, in the console or elsewhere, can
change or delete a project's files, as from a terminal, and undo does not cover it.

- **Undo safety:** External edits are never added to the workbench's undo stack. If you try to undo
  an edit to a file modified externally, the workbench refuses with a diagnostic naming the file
  and clears the undo history rather than overwriting your external changes.
- **Concurrent edits:** Both the workbench and Python scripts re-read project files immediately
  before saving so independent edits combine cleanly (last write wins if both modify the same
  field; if another process holds the project lock for more than 10 seconds, saving fails with a
  retryable error).
- **Syntax errors:** If `nanopnp-project.yaml` becomes unreadable after a manual edit, **Problems**
  flags the error and prevents overwrites until you repair the file.
