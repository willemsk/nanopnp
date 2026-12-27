# Python beside the workbench

Every result the workbench shows comes from the `nanopnp` library, so you can carry on in Python
from where a view leaves off. The workbench offers three ways to do so, and it follows the project's
files while you work in any of them.

## Copy Python and Open in Marimo

Each Analysis plot group except a 3D revolution ends its form's *Export* section with two more
actions, each with its icon. The plot's own toolbar holds the same two icons after its *Export*
button, a code sign for *Copy Python* and a notebook with a pen for *Open in Marimo*, and with a
plot in front, the command palette runs them too. With a 3D revolution in front, they explain that
no script draws it; save its picture with *Save PNG* on its view.

- **Copy Python** puts a short script on your clipboard. It opens your project by its folder, reads the
  plot's numbers with `project.results.data(group)`, prints each array's name and shape, and saves the
  figure into the folder you run it from with `project.results.export_figure`. The script names the
  plot group by its id and does not spell out its settings, so it reads the group as `results.yaml`
  holds it when the script runs: a plot you change after copying gives a different figure, and one
  you delete stops the script with a message naming it. For a map
  over a sweep, the script reads the point the scrubber shows. Its `POSITIVE` line holds the colour
  that your *Charge colours* setting gives a positive value; edit it to swap the two colours.
- **Open in Marimo** saves a [marimo](https://marimo.io) notebook of the same steps as
  `notebooks/<group>.py` in your project and opens it in a new browser tab. Its cells open the project
  from the notebook's own place, name the study and the first run the plot draws, read that run's
  fields and the plot's numbers, and end in the plot's figure (`project.results.figure(group)`). A
  notebook already saved under that name is opened as it is and never written over, so your own edits
  stay. The notebook still opens if you move the project folder, and exporting the project copies the
  `notebooks/` folder.

*Open in Marimo* needs the `notebook` extra; without it, the action is greyed out and names the
extra to install. The workbench starts one marimo server for each project, the first time you open a
notebook, and stops it when the workbench stops, even if the workbench is killed or crashes. The new
tab stays blank for the few seconds the server takes to start; if marimo does not start, the tab
closes and a notice says why. If you close the tab yourself while it waits, a notice names the saved
notebook. The server listens only on the loopback interface and asks for a token
of its own, which the address in the new tab carries. If the browser blocks the new tab, a notice
says so; the notebook is saved all the same. Marimo's page is marimo's own, outside the workbench.

## The console

The **Console** tab, the last tab of the bottom panel in every suite (or *Show console* in the
command palette), runs Python beside the workbench with your open project ready as `project` and the
package as `nanopnp`:

```python
project.items("study")
project.results.data("potential")
```

Type in the box and press `Enter` to run what you typed; `Shift+Enter` starts a new line, and `Up`
or `Down` on the box's first or last line recalls the last 100 sources you sent. Your code is
coloured by Python's syntax, in the box as you type and above it once sent. Output appears above the
box as plain text, under the source that printed it; the chevron before a source folds its output
away and shows how many lines it holds. The console keeps its last 5,000 lines.

- **IPython or plain Python:** with the `console` extra installed, the console runs
  [IPython](https://ipython.org)'s prompt, with its `Out[n]` results, magics such as `%timeit`, and
  `?` help. Without it, a plain prompt runs your code and prints the value of a last expression. The
  console's status names which prompt runs.
- **Its own process:** your code runs in a separate process, one for each project, started by the
  first source you send. Code that fails, hangs, or exits cannot stop the workbench. Before each
  source, `project` rereads the project file if another program, the workbench included, has changed
  it, so your code works on the current list of models and studies.
- **Interrupt and Restart:** the two icons at the right end of the box. *Interrupt*, the square, or
  `Escape` in the box, raises `KeyboardInterrupt` at Python's next step, which ends a loop but not a
  long solve inside the solver's compiled code. *Restart*, the circular arrows, asks first, then ends
  the process and everything it started, forgetting every name you set; the next source starts a
  fresh one. Stopping the workbench server ends the console too.
- **Limits:** one source runs at a time, and a source is at most 64 kB; save a longer one as a file and
  run it with `exec(open(path).read())`. The console shows text only, not figures; save a figure to a
  file, or use *Open in Marimo*.

## Changes from outside

The workbench reads the open project's files about once a second. When a script, a notebook, the
console, a text editor, or `nanopnp project` changes the project file, a model, study, or sweep
file, the results file, an input, or a run, the workbench shows the change within about a second:
the tree, the forms, the queue's runs, and Analysis read the files again. Values a tool holds before
you save them stay as they are, but a build waiting for a model that was changed or removed is
dropped, as after an undo.

Code you run can change or delete a project's files, as it could from a terminal, and undo does not
cover it: an undo of an edit to a file your code has changed since is refused with a message, and
the history is cleared.

The workbench and another program can both change a project: each reads it again just before it
saves, so both changes stay. Where both change the same setting, the later one wins. If another
program holds the project for more than ten seconds, a save is refused with a message, and you can
try again.

If the project file `nanopnp-project.yaml` no longer reads, for example after a slip in a text
editor, *Problems* says so and no save replaces it. Repair the file, and the workbench reads it
again.
