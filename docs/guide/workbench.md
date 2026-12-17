# The workbench

The `nanopnp` workbench is a local web application that runs in your browser. It acts as a thin
interactive interface over the `nanopnp` library—every calculation, gate, and provenance record is
handled by the exact same Python engine used by the CLI and API.

## Installation and self-test

Install a release wheel with both the `gui` and `structure` extras (so the workbench can load
protein structures and run its full self-test):

```console
$ uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.8.0/nanopnp-0.8.0-py3-none-any.whl"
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
protonation, and Gmsh if installed—and reports pass or fail for each.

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

The workbench has six suites: **Molecular**, **Meso**, **Continuum**, **Physics**, **Study**, and
**Analysis**. The top bar provides menus, the active project name, a counter of modified settings, and the
command palette (`Ctrl+K`). Below it sit five coordinated regions:

- **Suite bar (far left):** switches between model-building suites (**Molecular**, **Meso**,
  **Continuum**, **Physics**) and execution/inspection suites (**Study**, **Analysis**). An
  installed [plugin](plugins.md) can add suites of its own after these six; `Ctrl+Alt+1` to
  `Ctrl+Alt+9` show the first nine suites.
- **Project tree:** lists the project's models and studies along with each suite's tools (`Ctrl+B`
  collapses or expands it). In **Analysis**, a tree of results takes its place.
- **Properties pane:** displays settings, validation messages, and per-field reset buttons for the
  selected tool or active view.
- **View area:** tabbed, splittable panels (`Ctrl+\` splits right) synchronised with the project
  tree.
- **Bottom panel (`Ctrl+J`):** run queue, live log, problems list, and modified values, followed by
  any tabs that a suite or a plugin adds.

Open Settings with `Ctrl+Alt+S` (all keyboard shortcuts can be rebound or unbound) and Help with
`F1` (including a searchable glossary). On viewports narrower than 960 px, regions stack vertically
in a single scrollable column.

Numbers are written with a true minus sign (−) and, where no SI prefix fits, a raised power of ten
(`1.02 × 10⁻¹⁶`), and each ion's concentration carries its charge raised (*Na⁺ concentration*). A
number box shows its minus the same way and accepts either − or `-` as you type.

### Settings

In Settings, type in the search box to find a setting by its title, description, or keywords, or press *Modified only* to list just the settings you have changed from their
defaults. Each setting shows whether your own value or the project's applies, with a button that
resets it.

**Colour themes.** *Theme* offers the system's choice of light or dark, the light and dark themes,
and any themes of your own, each marked *(yours)*. Press *Colours* under *Theme* to list the chosen
theme's colours. The light and dark themes are read-only: *Duplicate this theme* saves a copy under a
new name (such as `light-copy`) and switches to it. In a theme of your own, type a new value into any
colour's box as `#` followed by six hex digits (such as `#5b3fd6`); the page and its views take the
colour at once. Your themes are saved in the `themes` folder of your configuration directory
(`nanopnp --env` prints where it is). The workbench does not check a theme of your own for colour contrast, so make sure its text stays
readable. If a theme you chose no longer loads (for example, because you deleted its file), the
workbench follows the system's choice of light or dark.

**The store.** At the end of the *Runs* section, *The store* shows how much disk space the
project's stored results take, and how much of that the project's runs and the open window still
use. *Remove the unused results…* deletes every stored result that no run, sweep, or open window
uses; *Remove every result…* deletes them all, and a later run computes again whatever it needs.
Both buttons always ask first, even if you turned off *Ask before resetting or quitting*, and an
undo does not bring the results back. The *Store size cap (GB)* setting in the same section removes
the least recently used results that no run uses once the store grows past it.

### Undo and redo

Press `Ctrl+Z` to undo your last edit to the project and `Ctrl+Shift+Z` to redo it, or use the
**Edit** menu (which names the edit each command would undo or redo) or the command palette. While
you are typing in a text or number box, `Ctrl+Z` undoes your typing in that box instead; before you
type there, or once you leave the box, it undoes the last project edit.

The history covers every edit except your settings: values set or reset, models and studies created,
renamed, or deleted, study variables and sweep axes, outline vertices, and the values a tool holds
before you save them (such as the orientation in **Prepare structure**, staged charge edits, and a
range typed at one end). After an undo or redo, a notice states what changed and offers *Show*,
which opens the edited model or study and, for a changed value, focuses its field; the workbench
never switches suites on its own. Each line is also written to the log.

Because every edit can be undone, the workbench no longer asks before a field's reset, *Reset* in
the changed values, *Stop exposing*, *Remove variable*, *Remove axis*, or *Discard edit*. Deleting
a model, *Cancel all*, *Reset the layout*, and *Quit* still ask first; turn off *Ask before
resetting or quitting* in Settings to skip those questions too.

Keep these limits in mind:

- The history holds the last 1,000 edits of each project and lasts until the workbench server
  stops. All browser tabs open on the project share it.
- Undo never overwrites a file changed outside the workbench (for example, by a text editor, a
  script, or `nanopnp project` on the command line). If a file the edit touched has changed since,
  the undo is refused with a message naming the file, and the history is cleared.
- Undo restores project files only: it never cancels a build or run or deletes stored results, and a
  structure file copied into the project during an import stays there after the import is undone.
  An undo that would remove a model while it is still building is refused until the build finishes
  or you cancel it.

### Physics

Under each physics model, five tools configure **Equations**, **Electrolyte**, **Conditions**,
**Variable names**, and **Exposed values**. Views render KaTeX equations, bulk and wall correction
curves with data tables, and interactive `(r, z)` boundary maps (select boundaries by clicking or
with `[`, `]`, and `Enter`, and toggle *Show mesh*). Incompatible fields are marked in place, and
clicking an item in Problems or Changed values jumps straight to the corresponding field.

![The Electrolyte tool of the Physics suite: the electrolyte's parameter set, ions, concentration, temperature and corrections beside a plot of correction factor against average concentration](img/workbench-physics.png)

### Continuum

**Region**, **Mesh**, and **Exposed values** display build status badges and progress bars. In
**Region**, drag interactive handles—or step them via `[`, `]` and arrow keys (0.01 nm per step,
0.1 nm with `Shift`)—to adjust membrane thickness, reservoir radius, or idealised pore radius, with
automatic debounced rebuilds. **Mesh** colours elements by material, SICN, or gamma, provides
element probes and per-part sizing controls, and plots element-quality histograms with interactive
band highlighting.

![The Mesh tool of the Continuum suite: the mesher, size scale and mesh parts with the quality gate passed, beside a mesh in r and z coloured by protein, membrane and electrolyte](img/workbench-continuum.png)

### Molecular

**Prepare structure**, **Ensemble**, **Protonation**, **Charge edit**, **View**, and **Exposed
values** guide you from raw structure files (browsed on the workbench's computer, or sent from
yours with *From this computer…*, of any size, with its progress and *Cancel*) to
protonated pore variants. **Prepare structure** opens the side-on *Orientation* view with the pore axis and membrane leaflets
(*Estimate*, *Flip*, and *Save prepared structure*). **Ensemble**, **Protonation**, **Charge
edit**, and **View** share a single 3D Mol* *Structure* viewer, with **Protonation**, **Charge
edit**, and **View** opening the filterable *Titratable groups* table beside it—clicking residues or
searching in *Find a residue* (e.g. `GLU 57`, `57`, or `A:57`) synchronises across both views.
**Charge edit** stages per-residue overrides before saving a linked or independent variant.

![The Protonation tool of the Molecular suite: the pH, force field and titration beside the pore seen from above, coloured by residue charge, and the table of titratable groups with each group's pKa and charge](img/workbench-molecular.png)

### Meso

**Density**, **Outline**, and **Charge map** share a synchronised three-view layout: a cutaway 3D
*Structure*, a full-height `(r, z)` *Map*, and a *Residues* table (collapsing into tabs below
640 px). Clicking or probing the density map lists the five nearest residues in kernel widths.
**Outline** lets you select, drag, insert, or delete contour vertices via mouse or keyboard, run
*Measure* to check geometric gates and see which residues cross the pore wall, and save edits as a
new continuum model. Its *Undo* and *Redo* buttons step through the same history as `Ctrl+Z`.
**Charge map** displays full conservation metrics, adjustable colour-bar percentiles, a 3D charge
overlay over the structure, and a *One subunit* wedge toggle.

![The Charge map tool of the Meso suite: the conservation checks and charges beside the cut molecule in 3D, the residues table, and a map of areal charge density in r and z with the two worst planes marked](img/workbench-meso.png)

### Study

Under each study, the tree lists **Overview**, **Study setup**, **Sweep**, and **Runs** (with
*Runs* showing the latest status: *no run*, *waiting*, *running*, *solved*, or *stopped*). Click
`+` beside *Studies* (or run *New study* from the command palette) to pair a molecular, continuum,
and physics model into a new study.

- **Overview** summarises the three linked models (with *Open* links to each suite), effective
  physics parameters with units and sources, rendered boundary-condition equations, and a *Case*
  table (toggle *Show the whole case* to inspect defaults too).
- **Study setup** selects the three models, outputs, and continuation strategy, lets you override
  exposed parameters under *Values* or any other case field under *More values*, and adds
  unit-checked expressions via *New variable*. Its interactive *Study* graph draws the models,
  charge map, solve, and outputs as clickable nodes that jump straight to each component.
- **Sweep** configures sweep axes with live point/wave counts and a *Points* status table.
- **Runs** launches studies through the queue and displays three coordinated panels (stacked into
  tabs below 640 px): live *Convergence* plots per continuation rung, a *Rungs* summary table, and
  a *Runs* list with bias, current, and conductance columns. Clicking a row in *Runs* or the
  bottom queue jumps directly to that run's convergence history. *Show result* on a run, or
  *Result* on an ended run's line in the bottom queue, opens that run in **Analysis**.

![The Runs tool of the Study suite: the picked run's state beside a convergence plot of residual and update against Newton step, the table of continuation rungs, and the list of runs with bias, current and conductance](img/workbench-study.png)

### Analysis

**Analysis** replaces the project tree with a tree of results, saved beside the project file in
`results.yaml`. Its five branches are:

- **Data:** *Shown run* first, then each study with its runs and sweeps (each sweep lists its
  points), then comparisons of two runs and 3D revolutions. *Shown run* follows the project's newest
  run until you choose one with *Show this run*; *Follow newest* sets it back. A run whose solve
  departs from the validated defaults carries a mark, and its form opens with one line counting the
  deviations, with a button (such as *Show the 7*) that lists them. A run whose solve has left the
  store offers *Solve again*.
- **Definitions:** your own constants and expressions, evaluated by the library over a run.
- **Probes and cuts:** points and lines of the `(r, z)` plane. Place them on a map, then drag them
  or type their coordinates.
- **Quantities:** the scalar results shown, checked and ordered.
- **Plot groups:** what the views draw. A *map* shows a field with its layers (surface, contours,
  flow arrows, the outline and the mesh) on a linear, logarithmic, or symmetric-logarithmic colour
  scale. A *line* shows quantities along a cut, a *point* graph shows a field at the probes across a
  sweep, and a *global* plot shows a quantity, such as the current, against a swept value.

When you first open a solved project, Analysis adds default plot groups from what the run's model
solves: maps of the potential, of each ion's concentration and, where flow is solved, of the flow
with its arrows; the potential along the axis; and the current against the bias where a sweep
varies it. Use a node's actions (for example *Plot a map*, *Compare with the shown run*, or *Turn it
in 3D*) to add more.

- **Two runs:** a comparison draws mirrored (the first run at negative r), side by side on one
  colour scale, or as their difference with the fluid's outline. Choose the drawing in the view's
  strip or the group's form; the open views redraw at once.
- **Sweeps:** a map over a sweep keeps one colour scale while you step through the points with the
  scrubber in the view's strip. A plot against the bias joins only the points of one sweep, one line
  per value of its other axes; a study's single runs are shown as unjoined markers. Click a point,
  or choose it with the arrow keys and press `Enter`, to make its run the shown run; the plot's
  readout names the run.
- **3D:** a revolution turns the map about the axis through 270°, its materials parted and each
  given an opacity and colour in the group's form. Drag or use the arrow keys to turn it, `+` and
  `-` to zoom, and `0` to fit.
- **Tables:** while Analysis is shown, the bottom panel adds *Probes*, *Quantities*, and *Cut
  values* tabs. Type a probe's r or z in its row and press `Enter` to move it; `Escape` restores the
  value read.

Analysis opens with the tree, the selected node's form, and its views; *Lay out as tiles* (in the
View menu and the command palette) lays out a map, a line, the plot against the bias, and the
quantities two by two, and *Reset the layout* returns to the default. Every change to the tree,
including a probe moved and the shown run set, is one step that `Ctrl+Z` undoes. The **Edit** menu
and the notice after an undo name each step by what it did to which node, such as *Probe p1 placed*
or *Shown run follows the newest*.

![A map plot group in the Analysis suite: the tree of results and the group's layers and colour settings beside a map of the potential in r and z, with its contours, the fluid's outline and a colour bar](img/workbench-analysis.png)
