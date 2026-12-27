# The workbench

The `nanopnp` workbench is a local web application that runs in your browser. It acts as a thin
interactive interface over the `nanopnp` library—every calculation, gate, and provenance record is
handled by the exact same Python engine used by the CLI and API.

This page covers what every suite shares: installing and starting the workbench, its window, the
project, the settings, and undo. If you are new to the workbench, start with
[the guided route](workbench/route.md), which leads you from a structure to a conductance. Each suite
has a page of its own:

| Page | What you do there |
|---|---|
| [Library](workbench/library.md) | Find, reuse, and tidy models across projects |
| [Molecular](workbench/molecular.md) | Load, orient, and protonate a structure |
| [Meso](workbench/meso.md) | Trace the pore's outline and map its fixed charge |
| [Continuum](workbench/continuum.md) | Set the region and mesh it |
| [Physics](workbench/physics.md) | Choose the equations, the electrolyte, and the boundary conditions |
| [Study](workbench/study.md) | Pair models, run them, and sweep over their values |
| [Analysis](workbench/analysis.md) | Plot, compare, and export results |
| [Python beside the workbench](workbench/python.md) | Continue in a script, a notebook, or the console |

## Installation and self-test

Install a release wheel with both the `gui` and `structure` extras (so the workbench can load
protein structures and run its full self-test):

```console
$ uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.9.0/nanopnp-0.9.0-py3-none-any.whl"
```

A release wheel carries the workbench's front end already built. To run the workbench from a source
checkout instead, build the front end once with [Node.js](https://nodejs.org) 22.12 or later:

```console
$ git clone https://github.com/willemsk/nanopnp
$ cd nanopnp
$ uv sync --all-extras
$ uv run just web
```

*(Installing directly from git with `pip` does not build the front end. In that case `nanopnp gui`
stops with a message saying that the front end is not built and naming the command that builds it.)*

Verify that all native dependencies work on your machine:

```console
$ nanopnp gui --selftest
```

This runs a quick check of every compiled component—NGSolve/Netgen meshing, the built workbench,
MDAnalysis and gemmi structure reading, scikit-image and Shapely contouring, PDB2PQR/PROPKA
protonation, Gmsh if installed, and IPython for the [Python console](workbench/python.md)
if installed—and reports pass or fail for each.

*(Note: an installation that solves cases carries GPL-2+ obligations because the NGSolve wheel
bundles SuiteSparse UMFPACK. Run `nanopnp --env` to see the licence notice and the path to
`THIRD-PARTY-LICENSES.md`.)*

## Launching the workbench

```console
$ nanopnp gui [<project-folder>]
```

This starts the local server and opens your browser. If you omit `<project-folder>`, the workbench
reopens your most recent project; a missing or empty directory is initialised as a new project. Pass
`--no-browser` to print the URL without opening a browser tab.

!!! warning "On a computer that other people use"

    The address that opens the workbench holds a secret code. `nanopnp gui` hands this address to your
    browser, and any other user of the same computer can read it from the list of running programs.
    With it they can open your workbench and run code as you. On a shared workstation or a cluster login
    node, start with `--no-browser` and paste the printed address into your browser yourself:

    ```console
    $ nanopnp gui --no-browser
    ```

    On a computer that only you use, this does not matter.

Closing the browser tab leaves the server and any queued runs active; use **File → Quit**,
`Ctrl+C`, or close the terminal to stop the server. All open browser tabs share the server's active
project—if another tab switches projects, stale tabs notify you to reload rather than writing to
the wrong project.

To convert an existing YAML case file into a workbench project:

```console
$ nanopnp project import case.yaml <project-folder>
```

## Background mode and remote workstations

Use `--detach` to start the workbench server in the background so it keeps running after you close
your terminal. Calling `nanopnp gui` later reconnects to the running server, and `--stop` shuts it
down:

```console
$ nanopnp gui --detach
$ nanopnp gui
$ nanopnp gui --stop
```

While running, connection metadata (URL, launch token, and PID) is stored in a user-only file in
your configuration directory. If the process is unresponsive, `nanopnp gui` prints its address and
suggests `nanopnp gui --stop` rather than launching a duplicate server.

For security, the server listens **only on `127.0.0.1` (loopback)**. To run simulations on a remote
workstation or cluster login node while viewing the workbench locally, bind a fixed port and
forward it over SSH:

```console
remote$ nanopnp gui --detach --no-browser --port 8765
local$ ssh -L 8765:localhost:8765 remote
```

Then open the printed URL (`http://127.0.0.1:8765/?token=…` or `http://localhost:8765/?token=…`) in
your local browser. VS Code Remote sessions forward ports automatically, and WSL servers are
directly reachable at `localhost` from Windows.

## Workspace layout

The workbench has seven suites: the **Library**, which lists every model you can use, then
**Molecular**, **Meso**, **Continuum**, **Physics**, **Study**, and **Analysis**. The top bar
provides menus, the active project name, a counter of modified settings, and the command palette
(`Ctrl+K`). Below it sit five coordinated regions:

- **Suite bar (far left):** switches between the **Library**, the model-building suites
  (**Molecular**, **Meso**, **Continuum**, **Physics**), and the execution/inspection suites
  (**Study**, **Analysis**). An installed [plugin](plugins.md) can add suites of its own after
  these. `Ctrl+Alt+0` shows the Library, and `Ctrl+Alt+1` to `Ctrl+Alt+9` show the next nine suites.
- **Project tree:** lists the project's studies, each with the models it uses and their tools
  (`Ctrl+B` collapses or expands it); see
  [The project tree and the map](#the-project-tree-and-the-map). In the **Library** and
  **Analysis**, a tree of their own takes its place.
- **Properties pane:** displays settings, validation messages, and per-field reset buttons for the
  selected tool or active view.
- **View area:** tabbed, splittable panels (`Ctrl+\` splits right) synchronised with the project
  tree.
- **Bottom panel (`Ctrl+J`):** run queue, live log, problems list, and modified values, followed by
  any tabs that a suite or a plugin adds and, last, the [Python console](workbench/python.md).

Open Settings with `Ctrl+Alt+S` (all keyboard shortcuts can be rebound or unbound) and Help with
`F1` (including a searchable glossary). On viewports narrower than 960 px, regions stack vertically
in a single scrollable column.

To change how wide a table's column is, drag the right edge of its head, or move to the edge with
`Tab` and press `←` or `→`. Double-click the edge, or press `Enter` on it, to show the column's
longest text whole, and again to go back; *Show the table's texts whole* in the *View* menu does this
for every column. A text longer than its column ends in an ellipsis: point at it to read it whole. The
widths go back when you reload the page.

Numbers are written with a true minus sign (−) and, where no SI prefix fits, a raised power of ten
(`1.02 × 10⁻¹⁶`), and each ion's concentration carries its charge raised (*Na⁺ concentration*). A
number box shows its minus the same way and accepts either − or `-` as you type.

### The project tree and the map

The project tree shows your project study by study. Unfold a study to see its three models with
their tools, its *Charge map*, *Study setup*, *Sweep*, and *Runs*, and its *Results*; one study is
unfolded at a time. Clicking a row opens the screen that edits it, whichever suite that is. Press
`Alt+Left` (or choose *Back* in the *Go* menu) to return to where you were, with the view that was in
front, such as the project map; the browser tab remembers your last 50 places.

- A link mark with a number shows that several studies share a model, and a branch mark shows a
  fork. The filled diamond marks a model or study with changed values.
- Right-click a model for *Change…*, *Fork for this study*, and *Show in Library*, or a study for
  *Clone study…*, which copies the study and its sweep over the same three models, without its runs,
  and for *Delete…*, which removes the study and its sweep and keeps its runs (see
  [Settings](#settings)).
- A check mark shows that a tool's stage is built; point at it to read the hash the stage is stored
  under. The tool's form then ends with a folded *Record* section, which lists when the stage was
  built and every figure it recorded, such as the grid of the density or the sizes of the mesh.
- The last line counts the models that no study uses; click it to see them in the
  [Library](workbench/library.md). While you edit such a model, it stands above that line under *In no study*.

Click the project's name to open the **project map**: one column for each study and one row for each
stage, from the molecular model to the results. A model shared by neighbouring studies spans their
columns. Point at a model, or move to it with the arrow keys, to highlight everything a change to it
would affect. Click a cell, or a tool in it, to open it; press *Change…* to give the study another
model; a cell that spans several studies has one such button for each, such as *Change in second…*. With many studies, the map scrolls sideways while the stage names stay in view. A project you
open for the first time in a browser tab starts on this map.

### Shared models, forks, and out-of-date runs

Editing a model changes it for every study that uses it. When several studies share the model you
are editing, a note above its form names them and says how many finished runs the edit would leave
out of date, counting each point of a sweep as a run. Press *Fork for this study* to give the
current study a copy of its own instead. A fork holds only the values you change in it and follows
its source for all the others; its form lists its own values and shows what the source gives beside
each, and resetting a value follows the source again.

A finished run whose models, or whose parameter set, have changed since it was solved is marked ↻
*out of date* in the project tree, on the project map, in *Runs*, and in **Analysis**, and its
tooltip names the first change. The run keeps the values it was solved with, and the mark goes when
you undo the change.

### Settings

In Settings, type in the search box to find a setting by its title, description, or keywords, or press *Modified only* to list just the settings you have changed from their
defaults. Each setting shows whether your own value or the project's applies, with a button that
resets it.

**Units.** *Units*, under *Units and numbers*, chooses the units the workbench shows and reads. *Natural*,
the default, shows concentrations in M and charges in elementary charges, e. *SI* shows
concentrations in mol m⁻³, charges in coulombs (as aC or zC), and charge densities in C m⁻³, in every
form, map, plot, table, and message. Every other unit keeps its prefix in both, such as nm and mV. A
number you type without a unit is read in the unit beside its box; you can also type the unit, such
as `0.15 M` or `150 mol/m^3`, whichever setting is on. The box of a charge edit always counts
elementary charges, in **Charge edit** and in **Study**. The setting never changes a stored value:
case files, run records, *Manifest*, and the command line keep their own units.

**Colour themes.** *Theme* offers the system's choice of light or dark, the light and dark themes,
and any themes of your own, each marked *(yours)*. Press *Colours* under *Theme* to list the chosen
theme's colours. The light and dark themes are read-only: *Duplicate this theme* saves a copy under a
new name (such as `light-copy`) and switches to it. In a theme of your own, type a new value into any
colour's box as `#` followed by six hex digits (such as `#5b3fd6`); the page and its views take the
colour at once. Your themes are saved in the `themes` folder of your configuration directory
(`nanopnp --env` prints where it is). The workbench does not check a theme of your own for colour contrast, so make sure its text stays
readable. If a theme you chose no longer loads (for example, because you deleted its file), the
workbench follows the system's choice of light or dark.

**The store.** At the end of the *Runs and storage* section, *The store* shows how much disk space the
project's stored results take, and how much of that the project's runs and the open window still
use. *Remove the unused results…* deletes every stored result that no run, sweep, or open window
uses; *Remove every result…* deletes them all, and a later run computes again whatever it needs.
*Remove the runs of deleted studies…* deletes the runs that the studies you deleted left behind,
with the results that only those runs used. All three buttons always ask first, even if you turned
off *Ask before resetting or quitting*, and an undo does not bring anything back. The *Store size cap* setting in the same section removes
the least recently used results that no run uses once the store grows past it.

If another program or a second window cleans the store, such as a script that calls
`project.storage.clean()`, the open workbench notices within a second, and every screen that says what
is built updates. Files you delete from the store by hand are not noticed unless you turn on *Notice
files deleted from the store by hand* in the same section. The workbench then looks through the
store's folders every 5 seconds, which can be slow on a network drive.

### Undo and redo

Press `Ctrl+Z` to undo your last edit to the project and `Ctrl+Shift+Z` to redo it, or use the
**Edit** menu (which names the edit each command would undo or redo) or the command palette. While
you are typing in a text or number box, `Ctrl+Z` undoes your typing in that box instead; before you
type there, or once you press `Enter` or leave the box, it undoes the last project edit.

The history covers every edit except your settings: values set or reset, models and studies created,
renamed, or deleted, study variables and sweep axes, outline vertices, a molecular model's layers,
the text of a parameter set you cloned into the project, and the values a tool holds before you
save them (such as the orientation in **Prepare structure** and staged charge edits). After an undo
or redo, a notice states what changed, with the value it went from and to where the edit changed one
value, and offers *Show*, which opens the edited model or study and, for a changed value, focuses
its field; the workbench never switches suites on its own. The next undo or redo replaces the
notice, and the log keeps every line.

When you delete a study, its runs stay in the project. Undo brings the study back with its runs, or
without them if you have removed them in Settings since. Until you remove them, **Analysis** lists
the runs under *Study x, deleted*, and no new study can take the name.

Because every edit can be undone, the workbench no longer asks before a field's reset, *Reset* in
the changed values, *Stop exposing*, *Remove variable*, *Remove axis*, *Discard edit*, or *Delete*
in Analysis' tree of results. *Cancel all*, *Reset layout*, and *Quit* still ask first; turn off
*Ask before resetting or quitting* in Settings to skip those questions too. Deleting a model or a
study always asks.

Keep these limits in mind:

- The history holds the last 1,000 edits of each project, or fewer where the files they changed
  take more than 1 GB of memory: the oldest edits go first, and the newest is always kept. It lasts
  until the workbench server stops. All browser tabs open on the project share it.
- Undo never overwrites a file changed outside the workbench (for example, by a text editor, a
  script, the [console](workbench/python.md), or `nanopnp project` on the command line). If
  a file the edit touched has changed since, the undo is refused with a message naming the file, and
  the history is cleared. A change made outside is never an edit the history can undo.
- Undo restores project files only: it never cancels a build or run or deletes stored results, and a
  file copied into the project during an import or a *Clone* stays there after it is undone. Of the
  files in the project's `inputs/`, only its own parameter sets are tracked; a structure, a profile,
  or a saved outline edit is not.
  An undo that would remove a model while it is still building, or a study while it is still
  running, is refused until the build or run finishes or you cancel it. You cannot delete the model
  or the study during that time either.

### Library

Find a model, take one from your library or from the shipped ones, and tidy up those that no study
uses: see [Library](workbench/library.md).

### Molecular

Load a structure or a PQR file, orient it, protonate it, and edit its charges: see
[Molecular](workbench/molecular.md).

### Meso

Compute the density, shape the outline, and check the charge map: see [Meso](workbench/meso.md).

### Continuum

Set the membrane, the reservoir, and the mesh: see [Continuum](workbench/continuum.md).

### Physics

Choose the equations, the electrolyte and its corrections, and the boundary conditions: see
[Physics](workbench/physics.md).

### Study

Pair three models into a study, run it, and follow its convergence: see
[Study](workbench/study.md).

#### Setting up a sweep {#setting-up-a-sweep}

Choose what a study varies, and run the points here or on a cluster: see
[Setting up a sweep](workbench/study.md#setting-up-a-sweep).

#### Sweeps, manifests, and differences in Runs {#sweeps-manifests-and-differences-in-runs}

Follow a sweep's points, and compare two runs line by line: see
[Sweeps, manifests, and differences in Runs](workbench/study.md#sweeps-manifests-and-differences-in-runs).

### Analysis

Draw maps, sections, and current–voltage plots, and export them: see
[Analysis](workbench/analysis.md).

## Python beside the workbench

Carry on in Python from where a view leaves off: see
[Python beside the workbench](workbench/python.md).

### Copy Python and Open in Marimo

Take a plot into a script or a notebook: see
[Copy Python and Open in Marimo](workbench/python.md#copy-python-and-open-in-marimo).

### The console

Run Python on the open project, inside the workbench: see
[The console](workbench/python.md#the-console).

### Changes from outside

Change the project's files with another program while the workbench is open: see
[Changes from outside](workbench/python.md#changes-from-outside).
