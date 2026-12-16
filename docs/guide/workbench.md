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

To try the rebuilt workbench currently under development for `v0.9`, install from a source checkout
and build the front end with [Node.js](https://nodejs.org) 22.12 or later:

```console
$ git clone https://github.com/willemsk/nanopnp
$ cd nanopnp
$ uv sync --all-extras
$ uv run just web
```

*(Installing directly from git with `pip` does not compile the rebuilt front end; in that case, use
`nanopnp gui --classic`.)*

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

### Rebuilt workbench vs classic workbench

`nanopnp gui` launches the rebuilt workbench rolling out through `v0.9`, which now holds all six
suites: **Physics**, **Continuum**, **Molecular**, **Meso**, **Study**, and **Analysis**. The
classic six-suite workbench remains available at any time:

```console
$ nanopnp gui --classic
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

## Workspace layout (rebuilt workbench)

The top bar provides menus, the active project name, a counter of modified settings, and the
command palette (`Ctrl+K`). Below it sit five coordinated regions:

- **Suite bar (far left):** switches between model-building suites (**Molecular**, **Meso**,
  **Continuum**, **Physics**) and execution/inspection suites (**Study**, **Analysis**).
- **Project tree:** lists the project's models and studies along with each suite's tools (`Ctrl+B`
  collapses or expands it). In **Analysis**, a tree of results takes its place.
- **Properties pane:** displays settings, validation messages, and per-field reset buttons for the
  selected tool or active view.
- **View area:** tabbed, splittable panels (`Ctrl+\` splits right) synchronised with the project
  tree.
- **Bottom panel (`Ctrl+J`):** run queue, live log, problems list, and modified values.

Open Settings with `Ctrl+Alt+S` (all keyboard shortcuts can be rebound or unbound) and Help with
`F1` (including a searchable glossary). On viewports narrower than 960 px, regions stack vertically
in a single scrollable column.

Numbers are written with a true minus sign (−) and, where no SI prefix fits, a raised power of ten
(`1.02 × 10⁻¹⁶`), and each ion's concentration carries its charge raised (*Na⁺ concentration*). A
number box shows its minus the same way and accepts either − or `-` as you type.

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

### Continuum

**Region**, **Mesh**, and **Exposed values** display build status badges and progress bars. In
**Region**, drag interactive handles—or step them via `[`, `]` and arrow keys (0.01 nm per step,
0.1 nm with `Shift`)—to adjust membrane thickness, reservoir radius, or idealised pore radius, with
automatic debounced rebuilds. **Mesh** colours elements by material, SICN, or gamma, provides
element probes and per-part sizing controls, and plots element-quality histograms with interactive
band highlighting.

### Molecular

**Prepare structure**, **Ensemble**, **Protonation**, **Charge edit**, **View**, and **Exposed
values** guide you from raw structure files (local browse or browser upload up to 64 MB) to
protonated pore variants. **Prepare structure** opens the side-on *Orientation* view with the pore axis and membrane leaflets
(*Estimate*, *Flip*, and *Save prepared structure*). **Ensemble**, **Protonation**, **Charge
edit**, and **View** share a single 3D Mol* *Structure* viewer, with **Protonation**, **Charge
edit**, and **View** opening the filterable *Titratable groups* table beside it—clicking residues or
searching in *Find a residue* (e.g. `GLU 57`, `57`, or `A:57`) synchronises across both views.
**Charge edit** stages per-residue overrides before saving a linked or independent variant.

### Meso

**Density**, **Outline**, and **Charge map** share a synchronised three-view layout: a cutaway 3D
*Structure*, a full-height `(r, z)` *Map*, and a *Residues* table (collapsing into tabs below
640 px). Clicking or probing the density map lists the five nearest residues in kernel widths.
**Outline** lets you select, drag, insert, or delete contour vertices via mouse or keyboard, run
*Measure* to check geometric gates and see which residues cross the pore wall, and save edits as a
new continuum model. Its *Undo* and *Redo* buttons step through the same history as `Ctrl+Z`.
**Charge map** displays full conservation metrics, adjustable colour-bar percentiles, a 3D charge
overlay over the structure, and a *One subunit* wedge toggle.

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

## Classic workbench suites (`nanopnp gui --classic`)

The classic workbench provides all six suites in one window—**Molecular**, **Meso**, **Continuum**,
**Physics**, **Study**, and **Analysis**—alongside the project tree, bottom *Queue and log* panel,
and `Ctrl+K` command palette.

| Suite | Tools |
|---|---|
| Molecular | Prepare structure, Ensemble, Protonation, Charge edit, View, Exposed values |
| Meso | Density, Outline, Charge map |
| Continuum | Region, Mesh, Exposed values |
| Physics | Equations, Electrolyte, Conditions, Variable names, Exposed values |
| Study | Overview, Study setup, Sweep, Runs |
| Analysis | Results explorer, Comparison |

### Molecular

Prepare a structure, align its pore axis, configure pH, force field, and titration, and inspect
per-residue charges in 3D:

![Protonation on 2WCD: the molecule coloured by residue charge, beside the pH, force field and titration settings](img/workbench-molecular.png)

### Meso

Inspect 2D density sections, edit pore outlines, and build and verify axisymmetric fixed-charge
maps alongside the cutaway 3D protein structure:

![The Charge map: the cut molecule beside a map of areal charge density in r and z, above a list of charged residues](img/workbench-meso.png)

### Continuum

Configure membrane and reservoir geometry, choose Netgen or Gmsh, tune per-part mesh sizes, and
review quality-gate results on the finite-element mesh:

![The Mesh tool: a mesh in r and z coloured by material, with the quality gate passed and a list of mesh parts](img/workbench-continuum.png)

### Physics

Inspect governing equations, boundary conditions, and concentration- and wall-distance electrolyte
correction curves:

![The Electrolyte tool: its settings and corrections table beside two plots of correction factors](img/workbench-physics.png)

### Study

Combine a molecular, continuum, and physics model into a study, configure parameter sweeps, and
monitor live Newton and continuation convergence:

![Study, Runs: the convergence plot of a run, the rung table and the recorded runs](img/workbench-study.png)

### Analysis

Explore 2D spatial fields, cutlines, and I–V curves, and compare runs side by side:

![The results explorer: a map of potential in r and z beside its settings, and a graph of current against bias](img/workbench-analysis.png)

## Known limitations of the classic workbench

Several UX and accessibility limitations of the classic workbench are being addressed in the `v0.9`
rebuild:

- **Keyboard and direct manipulation (fixed in rebuilt workbench):** the classic workbench lacks
  keyboard vertex/handle controls, vertex dragging, and shortcut unbinding—all implemented in the
  rebuilt **Meso**, **Continuum**, and **Settings** views.
- **Additional inspection details (progressively moving into the rebuilt workbench):** detailed
  stage alignment/grid/wall-size summaries, failed outline marker locations (*now shown in rebuilt
  Meso*), deployed dielectric visualisation, extended conservation breakdowns (*now shown in
  rebuilt Meso*), and multi-frame protonation views. Every underlying number is always available in
  the run record and via the CLI.
