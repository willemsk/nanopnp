# The workbench

The `nanopnp` workbench is a local web application that runs in your browser. It acts as a thin
interactive interface over the `nanopnp` library—every calculation, verification gate, and
provenance record is handled by the exact same Python engine used by the CLI and Python API.

This page covers what every suite shares: verifying your installation, launching the server,
remote SSH forwarding, workspace layout, project management, settings, and undo. If you are new to
the workbench, start with [the step-by-step guide](workbench/route.md), which walks you from a protein
structure to a pore conductance in eight steps.

## The seven suites {#molecular}

| Suite | What you do there |
|---|---|
| [Library](workbench/library.md){#library} | Browse, reuse, copy, and tidy models across projects |
| [Molecular](workbench/molecular.md) | Load, orient, and protonate a structure, and stage charge edits |
| [Meso](workbench/meso.md){#meso} | Compute 3D density, refine the pore outline, and inspect the fixed-charge map |
| [Continuum](workbench/continuum.md){#continuum} | Configure the membrane and reservoirs, and generate or inspect the mesh |
| [Physics](workbench/physics.md){#physics} | Choose the governing equations, electrolyte corrections, and boundary conditions |
| [Study](workbench/study.md){#study} | Pair models into a study, run simulations, [set up sweeps](workbench/study.md#setting-up-a-sweep){#setting-up-a-sweep}, and [follow sweeps and compare runs](workbench/study.md#sweeps-manifests-and-differences-in-runs){#sweeps-manifests-and-differences-in-runs} |
| [Analysis](workbench/analysis.md){#analysis} | Plot fields, cutlines, sections, and I–V curves, compare runs, and export figures |
| [Assistant](workbench/assistant.md){#assistant} | Ask about the project, compare runs, and edit studies with a language model from a service that you choose |
| [Python beside the workbench](workbench/python.md){#python-beside-the-workbench} | Continue in a [script or marimo notebook](workbench/python.md#copy-python-and-open-in-marimo){#copy-python-and-open-in-marimo} or the [console](workbench/python.md#the-console){#the-console}; the workbench also follows [changes from outside](workbench/python.md#changes-from-outside){#changes-from-outside} |

## Installation and self-test

Install `nanopnp` with the `gui` and `structure` extras from a release wheel (or build the front
end from a source checkout)—see [Getting started](../getting-started.md) for full installation
instructions.

Verify that all native dependencies work on your machine:

```console
$ nanopnp gui --selftest
```

This checks every compiled component—NGSolve/Netgen meshing, the built front end, MDAnalysis and
gemmi structure readers, scikit-image and Shapely contouring, PDB2PQR/PROPKA protonation, Gmsh if
installed, and IPython for the [Python console](workbench/python.md) if installed—and reports pass
or fail for each.

*(Note: an installation that solves cases carries GPL-2+ obligations because the NGSolve wheel
bundles SuiteSparse UMFPACK. Run `nanopnp --env` to see the licence notice and the path to
`THIRD-PARTY-LICENSES.md`.)*

## Launching the workbench

```console
$ nanopnp gui [<project-folder>]
```

This starts the local server and opens your browser. If you omit `<project-folder>`, the workbench
reopens your most recent project; a missing or empty directory is initialised as a new project. If
your most recent project was made with version 0.10.0-alpha.1 or earlier, the workbench starts with
no project and logs [the lines to edit](case-files.md#files-from-earlier-versions). Pass
`--no-browser` to print the URL without opening a browser tab.

!!! warning "On a shared computer"

    The launch URL contains a secret authentication token. Passing that URL to a browser exposes it
    in the system process list, allowing other users on the same machine to open your workbench and
    run code under your account. On a shared workstation or cluster login node, always start with
    `--no-browser` and paste the printed URL into your browser manually:

    ```console
    $ nanopnp gui --no-browser
    ```

    On a computer that only you use, starting without `--no-browser` is safe.

Closing the browser tab leaves the server and any queued runs active; use **File → Quit**,
`Ctrl+C`, or close the terminal to stop the server. All open browser tabs share the server's active
project—if another tab switches projects, stale tabs prompt you to reload rather than writing to
the wrong project.

To convert an existing YAML case file into a workbench project:

```console
$ nanopnp project import case.yaml <project-folder>
```

## Background mode and remote workstations

Pass `--detach` to run the workbench server in the background so it persists after you close your
terminal. Running `nanopnp gui` later reconnects to the active server, and `--stop` shuts it down:

```console
$ nanopnp gui --detach
$ nanopnp gui
$ nanopnp gui --stop
```

While running, connection metadata (URL, launch token, and PID) is stored in a user-only file inside
your configuration directory. If the server becomes unresponsive, `nanopnp gui` prints its address
and suggests `nanopnp gui --stop` rather than launching a duplicate instance.

For security, the server binds **only to `127.0.0.1` (loopback)**. To run simulations on a remote
workstation or cluster login node while working in your local browser, bind a fixed port and
forward it over SSH:

```console
remote$ nanopnp gui --detach --no-browser --port 8765
local$ ssh -L 8765:localhost:8765 remote
```

Open the printed URL (`http://127.0.0.1:8765/?token=…` or `http://localhost:8765/?token=…`) in your
local browser. VS Code Remote sessions forward ports automatically, and WSL servers are directly
reachable at `localhost` from Windows.

## Workspace layout

![Layout of the browser workbench: menu bar, suite bar, project tree, properties, view area and bottom panel, with their shortcuts](../assets/figures/workbench-layout-light.svg#only-light)
![Layout of the browser workbench: menu bar, suite bar, project tree, properties, view area and bottom panel, with their shortcuts](../assets/figures/workbench-layout-dark.svg#only-dark)

The five regions stay in place in every suite, so changing suite changes what they show, not where you look.
{ .np-caption }

The top bar provides menus, the active project name, an *N changed* button counting the values
changed from their defaults, the *Assistant* button, and the command palette (`Ctrl+K`). Below it sit five coordinated
regions:

- **Suite bar (far left):** switches between **Library**, the model-building suites (**Molecular**,
  **Meso**, **Continuum**, **Physics**), and the execution/inspection suites (**Study**,
  **Analysis**). Installed [plugins](plugins.md) can append custom suites. `Ctrl+Alt+0` opens
  **Library**, and `Ctrl+Alt+1` through `Ctrl+Alt+9` switch to the subsequent suites.
- **Project tree:** lists the project's studies along with their linked models and tools (`Ctrl+B`
  toggles it); see [The project tree and the map](#the-project-tree-and-the-map). **Library** and
  **Analysis** replace it with their own specialised trees.
- **Properties panel:** displays parameters, validation messages, and per-field reset buttons for the
  selected tool or active view.
- **View area:** tabbed, splittable panels (`Ctrl+\` splits right) synchronised with the project
  tree.
- **Bottom panel (`Ctrl+J`):** the *Queue*, *Requests*, *Log*, *Problems*, and *Changed values*
  tabs, followed by any that a suite or plugin adds and the
  [*Console*](workbench/python.md#the-console) tab. *Requests* lists the solves that an AI assistant
  [asks you to approve](assistants.md#requests-in-the-workbench). While the panel is folded, its
  line shows how many of them wait.

The *Assistant* button (`Ctrl+Alt+A`) opens the [assistant](workbench/assistant.md) at the right of
the view area. It is off until you set it up.

Open **Settings** with `Ctrl+Alt+S` (all keyboard shortcuts can be rebound or unbound) and **Help**
with `F1` (including a searchable glossary). In windows from 768 to 960 px wide, the project tree
and properties move into a drawer, opened by *Project and properties* at the head of the suite bar.
Below 768 px, the regions stack in a single scrollable column, views that you laid side by side stand
one under another, and selecting a tool folds the project tree to its title. Your side-by-side
arrangement returns when you widen the window.

**Tables and number formatting:** Drag the right edge of any table column header (or focus it with
`Tab` and press `←`/`→`) to resize it; double-click or press `Enter` on the edge to fit the column's
longest value, or choose *View → Show full table texts or restore column widths* to expand every
column. Truncated values end in an ellipsis and show their full text on hover; custom widths reset
on page reload. Numbers use a true minus sign (`−`) and scientific notation (`1.02 × 10⁻¹⁶`) where
no SI prefix fits, and ion labels carry superscript charges (*Na⁺ concentration*). Numeric inputs
accept either `−` or `-`.

### The project tree and the map

The project tree organises your project study by study. Expanding a study reveals its three linked
models and their tools, *Charge map*, *Study setup*, *Sweep*, *Runs*, and *Results* (one study
expands at a time). Clicking any row opens its editor regardless of which suite owns it. Press
`Alt+Left` (or *Go → Back*) to return to previous views (including the project map); each tab
remembers the last 50 locations.

- **Status badges:** A link icon with a count marks a model shared by multiple studies; a branch
  icon marks a linked copy; a filled diamond marks modified values; and a check mark indicates a built
  stage (hover to see its artefact hash, or open the folded *Record* section at the bottom of the
  tool's form for build timestamps and summary metrics). Hover over the mark of a blocked tool to
  read why it is blocked.
- **Context menus:** Right-click a model for *Change…*, *Copy for this study*, and *Show in
  Library*. Right-click a study for *Duplicate study…* (copies the study and its sweep over the same
  three models without copying runs) or *Delete…* (deletes the study and its sweep while preserving
  finished runs; see [Settings](#settings)).
- **Unused models:** The bottom row counts models not referenced by any study; click it to review
  them in [Library](workbench/library.md). While you edit an unused model, it appears under *In no
  study*.

Click the project's name at the top of the tree to open the **project map**—a grid with one column
per study and one row per pipeline stage, where shared models span neighbouring columns. Hover or
navigate with arrow keys to highlight everything affected by editing a model. Click a cell or tool
to open it, or press *Change…* to swap a study's model. A project opened for the first time in a
browser tab starts on the project map.

### Shared models, linked copies, and out-of-date runs

Editing a model updates every study that uses it. When multiple studies share the model you are
editing, a banner above the form lists them and counts how many finished runs the edit would mark
out of date (counting each sweep point as a run). Click *Copy for this study* to give the active
study a linked copy of its own instead: it stores only the values you override and inherits every
other field from its source model, displaying source values beside overrides and letting you reset
any field back to the source.

A finished run whose models or electrolyte parameter set have changed since it was solved displays
an `↻` *out of date* badge in the project tree, project map, *Runs*, and **Analysis** (hover to see
the first changed field). The run preserves its original results, and undoing the edit clears the
badge.

### Settings

Use the search box in **Settings** to filter by title, description, or keyword, or toggle *Modified
only* to review settings changed from their defaults. Each entry indicates whether your user
setting or a project override is active, with a button to reset it.

- **Units (*Units and numbers*):** *Natural* (default) displays concentrations in M and charges in
  elementary charges (`e`). *SI* displays concentrations in mol m⁻³, charges in coulombs (`aC` or
  `zC`), and charge densities in C m⁻³ across all forms, maps, plots, tables, and messages. Other
  units (`nm`, `mV`, etc.) stay unchanged. Bare numbers are interpreted in the unit shown beside
  the input, or you can type an explicit unit (such as `0.15 M` or `150 mol/m^3`). Charge-edit
  fields always count elementary charges. Changing display units never alters stored case files,
  run records, manifests, or CLI output.
- **Colour themes (*Theme*):** Choose system light/dark, the read-only light or dark themes, or a
  custom theme marked *(yours)*. Click *Colours* then *Duplicate this theme* to create an editable
  copy (saved in the `themes/` folder of your configuration directory, shown by `nanopnp --env`),
  and enter any `#rrggbb` hex value to update the interface live. Custom themes are not checked
  automatically for contrast, so ensure text remains legible. If a chosen theme file is missing,
  the workbench falls back to system light/dark.
- **Accent colour (*Accent colour*):** Choose *Violet* (the default) or *Amber* for selections,
  buttons and links. Amber looks more like the warning colour than violet does, and each warning
  keeps its symbol and word. A custom theme that sets its own accent decides it: the setting then
  reads *Set by your theme.* A copy of the light or dark theme takes the accent that you see.
- **Stored results (*Runs and storage*):** Displays total disk usage alongside space actively
  referenced by project runs and open views. *Delete unused results…* deletes the stored results
  that no run, sweep, model build, or open window uses; *Delete every result…* deletes them all, and
  a later run computes again what it needs; *Delete the runs of deleted studies…* deletes those runs
  and the results only they used. All three ask first, and undo brings nothing back. Set *Storage
  limit* to automatically evict the least recently used unreferenced artefacts once the stored
  results exceed the limit. If another process deletes stored results (for example,
  `project.storage.clean()`), the workbench updates within a second; enable *Watch storage folder*
  if you manually delete files in the storage folder (polls every 5 seconds, which can be slow on
  network drives).

### Undo and redo

Press `Ctrl+Z` to undo your last project edit and `Ctrl+Shift+Z` to redo it, or use the **Edit**
menu (which names the action) or command palette. While typing inside a text or number input,
`Ctrl+Z` undoes your keystrokes in that field; before typing, or after pressing `Enter` or leaving
the field, it undoes the last project edit.

Undo covers every project edit except user settings: parameter changes, creating/renaming/deleting
models and studies, study variables and sweep axes, outline vertices, molecular layers, duplicated
parameter sets, and uncommitted staged edits (such as orientation in **Prepare structure** or
staged charge edits). Each undo or redo shows a toast stating the change with a *Show* link to
focus the affected field without switching suites automatically. Deleting a study preserves its
runs under *Study x, deleted* in **Analysis** until you delete them in **Settings**, so undoing a
study deletion restores its runs too, unless you have deleted them since. While its runs are kept,
no new study can take the deleted study's name.

Because edits are undoable, the workbench does not prompt before resetting fields, removing
variables or axes, discarding edits, or deleting entries from **Analysis**' results tree. *Cancel
all*, *Reset layout*, and *Quit* prompt unless you disable *Ask before resetting or quitting* in
**Settings**; deleting a model or study always prompts.

Keep these limits in mind:

- **History capacity:** Retains up to 1,000 edits per project (or fewer if tracked file snapshots
  exceed 1 GB of memory, dropping the oldest edits first while always keeping the newest), shared
  across all tabs open on that project until the server stops.
- **External modifications:** Undo never overwrites a file modified outside the workbench (by a
  text editor, script, [console](workbench/python.md), or `nanopnp project`). If a tracked file has
  changed on disk, undo refuses with a diagnostic naming the file and clears the history.
- **Scope:** Undo restores project files only. Of the files in `inputs/`, it tracks only the
  project's own parameter sets, not structures, profiles, or saved outline edits, and a file that an
  import or *Duplicate* copied in stays after an undo. Undo never cancels a build or run or deletes
  stored results. A model that is building, or a study that is running, cannot be deleted or removed
  by an undo until it finishes or you cancel it.
