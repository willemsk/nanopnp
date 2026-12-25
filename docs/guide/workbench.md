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
protonation, Gmsh if installed, and IPython for the [Python console](#python-beside-the-workbench)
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
  any tabs that a suite or a plugin adds and, last, the [Python console](#python-beside-the-workbench).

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
`Alt+Left` (or choose *Back* in the *Go* menu) to return to where you were; the browser tab
remembers your last 50 places.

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
  [Library](#library). While you edit such a model, it stands above that line under *In no study*.

Click the project's name to open the **project map**: one column for each study and one row for each
stage, from the molecular model to the results. A model shared by neighbouring studies spans their
columns. Point at a model, or move to it with the arrow keys, to highlight everything a change to it
would affect. Click a cell, or a tool in it, to open it; press *Change…* to give the study another
model; a cell that spans several studies has one such button for each, such as *Change in second…*. With many studies, the map scrolls sideways while the stage names stay in view. A project you
open for the first time in a browser tab starts on this map.

### Shared models, forks, and out-of-date runs

Editing a model changes it for every study that uses it. When several studies share the model you
are editing, a note above its form names them and says how many finished runs the edit would leave
out of date. Press *Fork for this study* to give the current study a copy of its own instead. A fork
holds only the values you change in it and follows its source for all the others; its form lists its
own values and shows what the source gives beside each, and resetting a value follows the source
again.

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
type there, or once you leave the box, it undoes the last project edit.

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
the changed values, *Stop exposing*, *Remove variable*, *Remove axis*, or *Discard edit*. *Cancel
all*, *Reset layout*, and *Quit* still ask first; turn off *Ask before resetting or quitting* in
Settings to skip those questions too. Deleting a model or a study always asks.

Keep these limits in mind:

- The history holds the last 1,000 edits of each project and lasts until the workbench server
  stops. All browser tabs open on the project share it.
- Undo never overwrites a file changed outside the workbench (for example, by a text editor, a
  script, the [console](#python-beside-the-workbench), or `nanopnp project` on the command line). If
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

The **Library** lists the models you can use in a study, from three sources: *This project*, *My
library* (your own collection, shared by all your projects), and *Shipped* with nanopnp. Under them,
*In use*, *Unused*, and *Updates* list the project's models that a study uses, that none does, and
whose source has a newer version. The *Models* table describes each model in a line written from its
values, with the studies that use it, its state, and its source. The *Matrix* tab beside it shows
which study uses which model; click an empty place to use that model in that study.

- **Make and manage models.** Select *This project* to make a new molecular, continuum, or physics
  model. Select a model to open it in its suite, use it in a study, clone, rename, or delete it, or
  save it to your library. *Fork* makes a model that follows this one, and *Send back* moves a
  fork's own values into its source, after listing the studies and runs this affects.
- **Take a model.** *Take into the project* copies a model from your library or from the shipped
  ones, together with its input files. The project then works without the source. When the source
  changes, *Updates* lists each value it would change, with the value you took, the value you have
  now, and the source's; tick the ones you want.
- **Tidy up.** *Unused* lists the models no study uses, ticked; *Tidy unused* deletes the ticked
  ones after one question. Runs keep the values they were solved with, and `Ctrl+Z` brings the
  models back.
- **Your library** is a folder of models, `library/` in your configuration directory unless you
  choose another under Settings › *Runs and storage*, *Your library's folder*, or set
  `$NANOPNP_LIBRARY`. *Open my library* opens it as a project so that you can edit its models.
  Undoing *Save to my library* restores your project only: the library keeps its copy.

**Changing a study's model.** *Change…*, in a model's menu in the project tree, on the map, and in
**Study setup**, opens a window with the sources on the left, their models in the middle, and, on
the right, only the values that differ from the model in use. *Use* (or *Copy in and use*, for a
model from outside the project) puts the picked model in the study.

### Physics

Under each physics model, five tools configure **Equations**, **Electrolyte**, **Conditions**,
**Variable names**, and **Exposed values**. Views render KaTeX equations, bulk and wall correction
curves with data tables, and interactive `(r, z)` boundary maps (select boundaries by clicking or
with `[`, `]`, and `Enter`, and toggle *Show mesh*). Incompatible fields are marked in place, and
clicking an item in Problems or Changed values jumps straight to the corresponding field.

If you edited a model's file by hand and it now holds something a field cannot take, such as the
word `wide` for a radius, the field shows that text and names the file. Type a number, with or
without its unit, and it replaces the text in the file; you can undo this like any other edit.

- **Equations** marks *Unverified* beside an equation holding a term that no analytic test case
  verifies, and lists a term in force with no equation of its own under *Terms not verified*.
- In **Electrolyte**, *Parameter set* lists the shipped parameter sets and those in the project's
  `inputs/` folder. Add your own with *From this computer…*, or press *Clone* to copy the chosen set
  into the project; the corrections that used the old set move to the new one. A set of the
  project's own shows its whole text in the *Text* box, comments included: edit it there, and leaving
  the box saves it. A text the parameter file reader refuses is not saved, and its message says why.
  Each save is one step you can undo. The folded *Parameter set* table summarises the set's ions,
  solvent, temperature, fitted range, and solid permittivities. *All corrections* switches on every
  correction the model reads, and *No corrections* switches them off. A new physics model starts
  with the published corrections switched on. A correction that is off counts as a changed value,
  and its *Reset* switches the published one on again.
- A section of a form whose values the chosen model does not read opens folded, with one sentence
  saying so; click its title to see its controls, which stay disabled. A correction's *Bulk* and
  *Wall* switches beside `none` are off and disabled. The Electrolyte plot always shows the set's
  curves: a correction that is not applied is drawn faded and named "not applied", and the lower
  graph shows each wall factor alone, whether or not you have typed a concentration.
- Clicking a part of the **Conditions** map opens the value it sets: cis and trans the bias, the
  grounded side the ground, the pore wall its wall charge or ion flux, the membrane's faces the
  walls' slip, and a solid domain its permittivity.
- **Variable names** lists each field's unit and a vector's components (such as `u_r, u_z`), and
  still lists the model's fields when the shown study is blocked, with a note saying why.
- In **Exposed values**, you can type one end of a range alone; the other end stays open.
- Each browser tab keeps its own pick, shown study, and *Show mesh* setting.

![The Electrolyte tool of the Physics suite: the electrolyte's parameter set, ions, concentration, temperature and corrections beside a plot of correction factor against average concentration](img/workbench-physics.png)

### Continuum

**Region**, **Mesh**, and **Exposed values** display build status badges and progress bars. In
**Region**, drag interactive handles—or step them via `[`, `]` and arrow keys (0.01 nm per step,
0.1 nm with `Shift`)—to adjust membrane thickness, membrane centre, reservoir radius, or idealised
pore radius, with automatic debounced rebuilds. Each handle's label names its place and the value it
sets, such as "Cis face at z = 1.40 nm: thickness 2.80 nm". *Zoom to* on the map's toolbar fits the
whole region or the pore, and picking a domain lists its own values first under its name. Each
domain's name stays in view as you zoom and pan, and the region of an idealised pore names its *Cis*
and *Trans* reservoirs, on the map and in its key.

**Mesh** colours elements by material, SICN, or gamma, and provides element probes and per-part
sizing controls in one *Mesh parts* table whose domain, boundary, and global groups fold. *Mesh
quality* opens under the mesh and plots SICN and gamma histograms whatever the colouring; picking a
bar outlines its elements. *Worst elements* lists the ten elements of lowest quality, and *Zoom to*
fits the map to each of them. The *Edges* switch on the map's toolbar hides or draws the elements'
edges. The mesher `gmsh` is offered only when its optional extra is installed.

![The Mesh tool of the Continuum suite: the mesher, size scale and mesh parts with the quality gate passed, beside a mesh in r and z coloured by protein, membrane and electrolyte](img/workbench-continuum.png)

### Molecular

**Prepare structure**, **Ensemble**, **Protonation**, **Charge edit**, **View**, and **Exposed
values** guide you from raw structure files (browsed on the workbench's computer, or sent from yours
with *From this computer…*, of any size, with its progress and *Cancel*) to protonated pore
variants. A structure file is PDB or mmCIF (`.pdb`, `.ent`, `.cif`, `.mmcif`), plain or gzipped.
**Prepare structure** opens the side-on *Orientation* view with the pore axis and membrane leaflets
(*Estimate* and *Flip*, with *Save prepared structure* always in view beside *Build*). As you type a tilt, an azimuth, a flip, a
centre, or registration residues, *Orientation* turns the structure to where *Save prepared
structure* would place it, before you save; a value the preparation cannot use is explained in place
of the molecule. **Ensemble**, **Protonation**, **Charge edit**, and **View** share a single 3D Mol*
*Structure* viewer, with **Protonation**, **Charge edit**, and **View** opening the filterable
*Titratable groups* table beside it—clicking residues or searching in *Find a residue* (e.g.
`GLU 57`, `57`, or `A:57`) synchronises across both views. **Charge edit** stages per-residue
overrides before saving a linked or independent variant. A linked variant is a fork: set any of its
values, in any tool, to make that value its own.

**Starting from an empty project.** A project that holds no model and no study asks for a structure
in place of its views. Drop a PDB or mmCIF file there, choose one with *Choose a file…* or
*Browse…*, fetch one by its PDB ID, or press *Use the example pore* to start from the ClyA structure
that `nanopnp` ships. The workbench then makes your first study: a molecular model from the file, a
continuum model with the default values, and a copy of the shipped sodium chloride physics model. It
opens on **Prepare structure**.

**Adding another structure.** In the [Library](#library), select *This project*, make a new molecular
model, and give it a name. The new model opens on **Prepare structure** with an empty molecule: drop
a structure file on it, or choose one with *Browse…* or *From this computer…*. Either way, the
workbench copies the file into the project and sets the point group to C*n*, where *n* is the number
of protein chains in the file. If the pore is made of fewer chains than the file holds, correct the
chains and the point group in **Prepare structure**; a build whose chains do not match the point
group stops with a message. Until the model has a structure file, its other values are held.

A new molecular model also takes a PQR file (`.pqr`), which already lists each atom's charge and
radius. Drop it, or choose it, in the same place. The file replaces the preparation, the ensemble,
and the protonation, so the model opens on **View**. A PQR file gives no outline of the pore: run
the model with a continuum model that has an idealised pore or an outline file. A model that has a
structure file does not take a PQR file; make a new model for it.

**Fetching a structure by its PDB ID.** In Settings, under *Network*, switch on *Fetch structures
by PDB ID* (it is off by default, and while it is off the workbench reaches no address outside the
computer it runs on). **Prepare structure** then shows *PDB ID*: type an ID such as `2WCD`
and press *Fetch* to download the entry from the RCSB Protein Data Bank into the project and use
it as the model's structure file. The entry is downloaded as deposited, not as a biological
assembly, so for some pores it holds only part of the ring;
[Structures and trajectories](structures.md#fetching-a-structure-by-its-pdb-id) explains the
choice.

**Frames and charges.**

- **Ensemble:** *Trajectory* is a file field (`.dcd`, `.xtc`, `.trr`, `.nc`, or `.ncdf`), copied
  into the project like the structure file. *Frame shown* is a slider over the frames. Where the
  ensemble keeps only some of the file's frames, or the trajectory records times, the form also
  names the frame's index in the file and its time. *Frames' RMSD*, below the molecule, plots each
  frame's root-mean-square deviation from the first after superposition; click a point to show that
  frame.
- **Protonation:** *Titratable groups* lists the groups of the frame shown, with each group's lowest
  and highest pKa over the frames. *Net charge against pH*, across the bottom of the view area,
  plots each frame's averaged net charge from pH 0 to 14, the frames' mean and range, and a marker
  for each titrated group at its mean pKa. This curve is a display only: a solve uses the whole
  charges that protonation assigned at the case's pH, marked on the curve. Click a marker to pick
  its residue, then *Edit in Charge edit* to edit it.
- **Charge edit:** type into *Residue* to find a residue. Before you save, the form shows how many
  copies each edit changes, its change of the net charge, and the net charge before and after it.

**Layers.** **View** draws the structure as a list of up to eight *Layers*. Each layer draws a part
of the structure (*Everything*, *One chain*, *Charged residues*, *The tool's residues*, or *Residues
named*, such as `GLU 57, 60-64` or `A:57`) in a style (cartoon, backbone, putty, ball and stick,
spheres, or surface), a colour (as the tool colours, by chain, by residue charge, by changed
residues, by variation over the frames, or one colour of your choice), and an opacity from 0.1 to 1.
*Variation over the frames* colours each residue by how far its heavy atoms move about their mean
places across the aligned frames. Use *Add layer*, *Remove layer*, and *Reset layers* to edit the
list. Each molecular model keeps one list, saved in the project, which Molecular's and Meso's
molecule views all draw, and `Ctrl+Z` undoes a change to it. The colours set above the layers
(*Colour by*, *Background*, and *Charge colours*) apply to one model until the workbench closes.
Press *Cut*, the scissors at the end of the molecule's toolbar, to cut away the front half of the
structure.

![The Protonation tool of the Molecular suite: the pH, force field and titration beside the pore seen from above, coloured by residue charge, and the table of titratable groups with each group's pKa and charge](img/workbench-molecular.png)

### Meso

**Density**, **Outline**, and **Charge map** share a synchronised three-view layout: a cutaway 3D
*Structure*, a full-height `(r, z)` *Map*, and a *Residues* table (collapsing into tabs below
640 px). Clicking or probing the density map lists the five nearest residues in kernel widths.
**Outline** lets you choose, drag, insert, or delete contour vertices via mouse or keyboard, run
*Measure* to check geometric gates and see which residues cross the pore wall, and save edits as a
new continuum model. To work on several vertices at once, Shift-click a second vertex to select the
run between them, press `Shift+[` or `Shift+]` to extend the run by one, or Shift-drag a box on
empty canvas; the arrow keys then move every selected vertex together. The map's toolbar holds the
vertex tools as icons, each named when you point at it: *Insert vertex*, *Delete vertex*, *Select
all*, *Smooth*, *Snap to isolevel*, *Align r*, *Align z*, *Paste vertices*, *Undo*, and *Redo*. Each
press is one step of the same history as `Ctrl+Z`. *Zoom to* fits the map to the pore's
constriction or to a failed check, and the map draws the isolevel's contour each time you change the
isolevel. The *Vertices* table, a tab beside *Residues*, lists every vertex's r and z in nm: type a
value into a cell, copy the rows with *Copy CSV* under *Export*, or paste rows of r and z (or of the
vertex's number, r, and z) with `Ctrl+V` to replace the selected run, or the whole outline when
nothing is selected. Rows that all carry the vertex's number are placed in that order, so a copy of
the table sorted by r or z pastes back as the outline it came from.
**Charge map** displays full conservation metrics, adjustable colour-bar percentiles, a 3D charge
overlay over the structure, and a *One subunit* wedge toggle. A probe placed on its map (click, or
press `P` and the arrow keys) shows the deposited charge density at that point in e nm⁻³, and
*Residues at the probe* lists the five residues contributing most to it, each with its density and
its share, until you press *Clear probe*. Its *Layer* choice adds *Dielectric
on the mesh*, each mesh element's mean solid fraction from 0 to 1, with the dielectric's source
and each material's mean. The layer is held until the charge has a solid fraction, for example
once you set the continuum model's *Dielectric transition width* above zero ([Optional interface
switches](charge.md#the-two-fr-15-switches)). Each Meso tool's form holds the molecular model's
*Layers*, the same list that Molecular's **View** sets.

![The Charge map tool of the Meso suite: the conservation checks and charges beside the cut molecule in 3D, the residues table, and a map of areal charge density in r and z with the two worst planes marked](img/workbench-meso.png)

### Study

Under each study, the tree lists **Overview**, **Study setup**, **Sweep**, and **Runs** (with
*Runs* showing the latest status: *no run*, *waiting*, *running*, *solved*, *stopped*, *blocked*
where a check refused the run, *failed* where it broke off, or *out of date* where a model changed
after the newest run was solved; the row's tooltip names the first value that changed). Click
`+` beside the project's name (or run *New study* from the command palette) to pair a molecular,
continuum, and physics model into a new study.

- **Overview** summarises the three linked models (with *Open* links to each suite), effective
  physics parameters with units and sources, rendered boundary-condition equations, and a *Case*
  table (toggle *Show the whole case* to inspect defaults too).
- **Study setup** shows the three models, each with *Change…*, a checkbox for each output, and the
  continuation strategy, lets you override exposed parameters under *Values* or any other case field under *More
  values*, and adds unit-checked expressions via *New variable*. Beside the form stands the study's
  column of the project map. A physics model that is solved in one step (such as PNP or
  Poisson-Boltzmann) needs continuation set to `none`, which the workbench does for you when you
  choose the model. If you later choose a model that can use the default ladder of steps,
  continuation stays off and a note says so; press *Turn the ladder on* to restore it.

    Beside the column, or under it in a narrow window, *Before the run* says what *Run study* will do, without running anything:
    whether the study can run (if not, why, with a link to the value to correct), which stages the
    run builds and which it reuses from the store, how long those stages took the last time a run
    built them all, the outputs, the threads, and the study's physics. The time is a record of an
    earlier run, not a prediction. Each value the study sets itself is a link to its field.
- **Sweep** sets which values the study runs over, says how many points that makes and about how long
  they take, and lists every point in the *Points* table. See [Setting up a sweep](#setting-up-a-sweep).
- **Runs** launches studies through the queue and displays three coordinated panels (stacked into
  tabs below 640 px): live *Convergence* plots per continuation rung, a *Rungs* summary table, and
  a *Runs* list with bias, current, and conductance columns. Two more tabs behind *Convergence*,
  *Manifest* and *Differences*, are described [below](#sweeps-manifests-and-differences-in-runs). Clicking a row in *Runs* or the
  bottom queue jumps directly to that run's convergence history. A run solved before one of its
  models changed reads *solved ↻*, and its tooltip names the first value that changed. Where *Rungs* is wider than its
  panel, *More columns* names the columns out of sight and scrolls to them. *Show result* on a run, or
  *Result* on an ended run's line in the bottom queue, opens that run in **Analysis**.
  Cancelling a run stops it at its next check, which in a solve comes after each Newton step; a
  run still going 5 seconds after you cancel it is ended, and the queue shows it as *Stopped*,
  like any run you cancel. While a check refuses the study, *Run study* is held: the form names the
  value and the reason, and a link opens the field to correct. If the study sets the value itself,
  the link opens it under *Values* in **Study setup**, where you can type a new value or reset it. If
  the study names a model file outside the project, the form names that file so you can correct it
  there. If two values are refused, correct them one after the other. *Run sweep* stays available when
  the sweep sets that value itself.

To run every study that has not run yet, open the project map (click the project's name) and press
*Run all not run* beside *New study*. It skips a study that is already waiting or running, and one
that a check refuses.

![The Runs tool of the Study suite: the picked run's state beside a convergence plot of residual and update against Newton step, the table of continuation rungs, and the list of runs with bias, current and conductance, a sweep as one row under them](img/workbench-study.png)

#### Setting up a sweep {#setting-up-a-sweep}

Under *Add axis*, choose what the sweep varies: an exposed value, a variable, or a whole model. Then
choose under *Combine rows as* how the rows make points. The ⓘ beside a name explains it: point at it,
press it, or reach it with Tab.

- **Every combination** runs each value of one row with each value of the others. Type a row's values,
  or have them made: *Linear* and *Logarithmic* steps between two ends, or *Symmetric* steps on both
  sides of zero. The row lists the values it makes. *Origin* is the value the sweep starts from; choose
  the easiest one to solve, usually the smallest bias.
- **Stepped list** takes the first value of every row for the first point, the second for the second,
  and so on. A row with one value keeps it.
- **Sample** draws points at random between each row's *Minimum* and *Maximum*, by Latin hypercube or
  Sobol sampling. The same seed always draws the same points, and *New seed* draws others. Only values
  that are numbers can be sampled.

A sweep set up in the form holds at most 10,000 points.

To use a table of points you already have, choose *Stepped list*, open *Points from a CSV* and pick a CSV
file under *Import points…*. Its first row names the case fields, as in
[Points from a CSV file](sweeps.md#points-from-a-csv-file). By default the rows are copied into the
sweep, where you can edit them. Turn on *Keep the file linked* first if the sweep should follow the file
instead: it is then planned again whenever the file changes, and *Copy into the sweep* ends the link. If
a linked file is missing or cannot be read, the form says why and *Run sweep* waits until you put the
file back, import another, or remove the axis.

*Points* lists each point's values, its wave, the point it starts from (or *from scratch*), the stages
it builds, and its state. *Plan* counts the points and the waves and estimates the running time from the
study's earlier solves, at the number of *Solves at once* in the settings; run the study once to get a
first estimate. [How long a sweep will take](sweeps.md#how-long-a-sweep-will-take) explains what the
estimate counts.

In a large sweep the rows appear first. While `nanopnp` checks the points, the stages they build read
*not known yet* and *Run sweep* waits. The table and *Plan* then fill in by themselves: a sample of
5,000 points takes about half a minute. You can go on editing meanwhile.

Press *Run sweep* to run the points here. To run them on a cluster, choose *Slurm* or *Shell script*
under *Cluster script* and press *Write cluster script*. The files are written into the sweep's own folder
under `sweeps/`, which the form names. They hold this computer's paths, so write them on the machine that
will run them. A Slurm job's time limit is at least two hours, and longer where your earlier solves suggest
that a point may need it.

#### Sweeps, manifests, and differences in Runs {#sweeps-manifests-and-differences-in-runs}

After the study's own runs, *Runs* lists each sweep as one row, such as *Sweep over bias, 22 Dec
13:40*, whose *State* counts its points: *3 solved, 1 failed, 1 waiting*. Press the arrow at the
start of the row, or `→` while the row has the focus, to show the points, such as *Point 1 of 5*, and
`←` to hide them.
Sweeps are read from the project folder, so they are still listed after you restart the workbench.
Type in *Filter* to keep only the rows that contain a word.

Pick a sweep's row to see its three actions in the form:

- *Cancel sweep…* asks first, then drops the sweep's waiting points and stops its running ones.
  Solved points keep their results.
- *Retry failed* runs again the points that broke off or that a check refused, and no others.
- *Run the rest* runs the points that were stopped, that never ran, or whose record cannot be read.

Both of the last two run each point as the sweep was planned. If you have changed the study since, a
point may be refused, and its row says why. To use the new values, start the sweep again with *Run
sweep*.

Pick a run or a sweep point, then open one of the two tabs behind *Convergence*:

- **Manifest** lists the record that reproduces the run: the files it read, the versions, the mesh,
  the solver settings, and, first, every setting switched away from its validated default.
- **Differences** compares two runs. Choose the second run or point under *Diff with* in the form
  and press *Diff two runs*. The tab lists each case value, manifest entry, and computed number that
  differs, side by side. It leaves out numbers that are equal, and says so when a number is recorded
  by only one of the two runs. To compare the runs' maps, use a comparison in **Analysis**.

### Analysis

**Analysis** replaces the project tree with a tree of results, saved beside the project file in
`results.yaml`. Its five branches are:

- **Data:** *Shown run* first, then each study with its runs and sweeps (each sweep lists its
  points), then the runs of any study you deleted, then comparisons of two runs, sets of runs laid over one another, 3D revolutions, and
  measured files. *Shown run* follows the project's newest
  run until you choose one with *Show*; *Follow newest* sets it back. A run whose solve
  departs from the validated defaults carries a mark, and its form opens with one line counting the
  deviations, with a button, *Show list*, that lists them. A run solved before one of its models
  changed carries ↻, and every map, plot, and table that draws it says *Out of date* with the first
  value that changed. The run stays usable and keeps its own values; undo the change and the mark
  goes, or run the study again. A run whose solve has left the store offers *Solve again*.
- **Definitions:** your own constants and expressions, evaluated by the library over a run.
- **Probes and cuts:** points and lines of the `(r, z)` plane. A cut runs along z at a fixed r,
  along r at a fixed z, or between any two points. Place them on a map, then drag them or type their
  coordinates. A probe's label gives the value that map draws there: a *Mirrored* map marks the probe
  on both halves, each with its own run's value, and a *Difference* map gives the difference. A
  *Mirrored* map also draws a cut along z on both halves; place or drag it on either one, and
  `nanopnp` keeps its radius. For a cut along r, *Cut values* also averages each field over the
  cross-section, and *Averaged over* says what that covers: an ion's concentration exists in the
  electrolyte alone, while the potential's average takes in the membrane and protein the section
  crosses.
- **Quantities:** the scalar results shown, checked and ordered.
- **Plot groups:** what the views draw. A *map* shows a field with its layers (surface, contours,
  flow arrows, streamlines, the outline and the mesh) on a linear, logarithmic, or
  symmetric-logarithmic colour scale. A *line* shows quantities along a cut, a *section* plot shows
  each quantity's average or integral over the pore's cross-section against z, a *point* graph shows
  a field at the probes across a sweep, and a *global* plot shows a quantity, such as the current,
  against a swept value.

When you first open a solved project, Analysis adds default plot groups from what the run's model
solves: maps of the potential, of each ion's concentration and, where flow is solved, of the flow
with its arrows; the potential along the axis; and the current against the bias where a sweep
varies it. Use a node's actions (for example *Plot map*, *Compare with shown*, or *Turn in 3D*)
to add more.

- **Streamlines:** choose a vector field under the map group's *Streamlines*, beside its arrows. The
  library traces the lines across the map's window, each with an arrowhead at its middle, once for
  each run and window; a fine mesh may take a second or more the first time.
- **Colour bar:** the numbers between the bar's ends are round values, zero among them, and the line
  under it gives the lowest and highest value of the whole field, also when you zoom in. The potential's bar is centred on zero, so
  it can reach further than the values drawn.
- **Value under the pointer:** rest the pointer on a map, and the line under it gives r, z and the value
  drawn there with its unit, in the units you chose in the settings. It is the solved field's own value,
  not one read from the colours. On a *Mirrored* map each half gives its own run's value, and on a
  difference you read the difference itself. The line says *no value here* where the map draws nothing,
  as in the membrane on a difference.
- **Zoom to:** in a map's strip, *Zoom to* fits the view to the *Whole region* or to the *Pore* of the
  run the map draws. A run on a supplied mesh that names no pore wall lists the whole region alone.
- **Two runs:** a comparison draws mirrored (the first run at negative r), side by side on one
  colour scale, as their difference with the fluid's outline, or as their relative difference in
  percent. The relative difference divides by the first run's magnitude, or by a floor where that is
  smaller: a thousandth of its largest magnitude unless you type one in the form's *Floor*. A
  difference is drawn as cells, small over the pore and larger in the reservoirs. Its colours are
  centred on zero, so the middle colour means no change, unless you type a range. Choose the
  drawing in the view's strip or the group's form; the open views redraw at once. The comparison's
  form tables *Numbers*: each number both runs record and each ion's current, with
  their difference and its share of the first run's value.
- **Sets of runs:** *Overlay on shown* on a run's node makes a set of the two; check runs
  in or out in the set's form. A line or section plot of a set draws one series per run, and the plot
  against the bias one marker per run.
- **Sections:** *Plot over sections* plots each quantity's average or integral over the pore's
  cross-section against z. For a current density or a velocity, the integral is labelled as a sum of
  the sampled field, which is not the run's current. Turn on *Current* to add the current through
  nine sections between the membrane's two faces, computed by the same method as the run's reported
  current; the plot states how far they depart from it. A section at or beyond a face has no current,
  because there the method no longer separates the two electrodes, and the plot says so.
- **Measured data:** in a plot against the bias, open *Measured data*, name the bias column, the
  measured column and an optional error column with their units, then send a CSV, TSV, or text file.
  `nanopnp` converts each column into SI units, refuses a unit of the wrong kind by its column's
  name, and copies the file into the project's `inputs/` folder. The measured points are drawn as
  markers with error bars. With *Residuals* on, the plot states the simulation less the measurement
  against each line of a sweep (RMSE, MAE, the largest residual and, with error bars, χ²); measured
  points outside the solved biases are counted as left out. The bias must use the same sign
  convention as the run, the trans side less the cis side.
- **Figures and data:** every plot group except a 3D revolution ends its form with *Export*. *Save
  figure* draws the group with Matplotlib as PDF, SVG, or PNG, 85 mm (one journal column) or
  175 mm (a full page) wide, on white, with each drawn run's manifest, case and mesh hashes in the
  file's metadata. *Save data* saves the plotted numbers in SI: a plot as CSV or NPZ, a map as
  NPZ or as VTU on the run's own mesh. The saved figure resembles the view without matching it
  exactly; the *Save PNG* and *Save SVG* of a plot's own *Export* button save what the browser drew,
  and its *Copy CSV* and *Copy LaTeX* copy the plot's table. *Copy LaTeX* gives a `tabular` for
  pdfLaTeX, with symbols written as LaTeX commands, and needs no package. A name in another script
  than Latin or Greek needs LuaLaTeX or XeLaTeX. The same files come
  from `nanopnp project figure` and `nanopnp project data` ([Figures](outputs.md#figures)).
- **Python:** *Export* also offers *Copy Python* and *Open in Marimo*, described in
  [Python beside the workbench](#python-beside-the-workbench).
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
quantities two by two, and *Reset layout* returns to the default. Every change to the tree,
including a probe moved and the shown run set, is one step that `Ctrl+Z` undoes. The **Edit** menu
and the notice after an undo name each step by what it did to which node, such as *Probe p1 placed*
or *Shown run follows the newest*.

![A map plot group in the Analysis suite: the tree of results and the group's layers and colour settings beside a map of the potential in r and z, with its contours, the fluid's outline and a colour bar](img/workbench-analysis.png)

## Python beside the workbench

Every result the workbench shows comes from the `nanopnp` library, so you can carry on in Python from
where a view leaves off. The workbench offers three ways to do so, and it follows the project's files
while you work in any of them.

### Copy Python and Open in Marimo

Each Analysis plot group except a 3D revolution ends its form's *Export* section with two more
actions, each with its icon. The plot's own toolbar holds the same two icons after its *Export*
button, a code sign for *Copy Python* and a notebook with a pen for *Open in Marimo*, and with a plot
in front, the command palette runs them too. With a 3D revolution in front, they explain that no script
draws it; save its picture with *Save PNG* on its view.

- **Copy Python** puts a short script on your clipboard. It opens your project by its folder, reads the
  plot's numbers with `project.results.data(group)`, prints each array's name and shape, and saves the
  figure into the folder you run it from with `project.results.export_figure`. The script names the
  plot group by its id and does not spell out its settings, so it reads the group as `results.yaml`
  holds it when the script runs: a plot you change after copying gives a different figure, and one
  you delete stops the script with a message naming it. For a map
  over a sweep, the script reads the point the scrubber shows.
- **Open in Marimo** saves a [marimo](https://marimo.io) notebook of the same steps as
  `notebooks/<group>.py` in your project and opens it in a new browser tab. Its cells open the project
  from the notebook's own place, name the study and the first run the plot draws, read that run's
  fields and the plot's numbers, and end in the plot's figure (`project.results.figure(group)`). A
  notebook already saved under that name is opened as it is and never written over, so your own edits
  stay. The notebook still opens if you move the project folder, and exporting the project copies the
  `notebooks/` folder.

*Open in Marimo* needs the `notebook` extra; without it, the action is greyed out and names the extra
to install. The workbench starts one marimo server for each project, the first time you open a
notebook, and stops it when the workbench stops. The server listens only on the loopback interface
and asks for a token of its own, which the address in the new tab carries. If the browser blocks the
new tab, a notice says so; the notebook is saved all the same. Marimo's page is marimo's own, outside
the workbench.

### The console

The **Console** tab, the last tab of the bottom panel in every suite (or *Show console* in
the command palette), runs Python beside the workbench with your open project ready as `project` and
the package as `nanopnp`:

```python
project.items("study")
project.results.data("potential")
```

Type in the box and press `Enter` to run what you typed; `Shift+Enter` starts a new line, and `Up` or
`Down` on the box's first or last line recalls the last 100 sources you sent. Your code is coloured
by Python's syntax, in the box as you type and above it once sent. Output appears above the box as
plain text, under the source that printed it; the chevron before a source folds its output away and
shows how many lines it holds. The console keeps its last 5,000 lines.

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

### Changes from outside

The workbench reads the open project's files about once a second. When a script, a notebook, the
console, a text editor, or `nanopnp project` changes the project file, a model, study, or sweep file,
the results file, an input, or a run, the workbench shows the change within about a second: the tree,
the forms, the queue's runs, and Analysis read the files again. Values a tool holds before you save
them stay as they are, but a build waiting for a model that was changed or removed is dropped, as
after an undo.

Code you run can change or delete a project's files, as it could from a terminal, and undo does not
cover it: an undo of an edit to a file your code has changed since is refused with a message, and the
history is cleared.

The workbench and another program can both change a project: each reads it again just before it saves,
so both changes stay. Where both change the same setting, the later one wins. If another program holds
the project for more than ten seconds, a save is refused with a message, and you can try again.

If the project file `nanopnp-project.yaml` no longer reads, for example after a slip in a text editor,
*Problems* says so and no save replaces it. Repair the file, and the workbench reads it again.
