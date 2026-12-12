# The workbench

The workbench is a local server that you open in the browser. It is the one graphical interface of
nanopnp. It is a thin shell over the library: the library holds every number and every check, and the
workbench shows them.

## Install

Install a release's package, which carries the built workbench, with the `gui` and `structure` extras:
the workbench reads structures, and the self-test exercises the `structure` extra's parts.

```console
$ uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.9.0-alpha.2/nanopnp-0.9.0a2-py3-none-any.whl"
```

Where that release's page lists no wheel, install from the source: in a clone, `uv sync --all-extras`, then
`uv run just web`, which builds the workbench's front end and needs [Node](https://nodejs.org) 22.12 or
later. An install by `pip install "nanopnp[gui,structure] @ git+https://github.com/willemsk/nanopnp"`
builds no front end, and its workbench opens with `nanopnp gui --classic` alone. Then run the self-test:

```console
$ nanopnp gui --selftest
```

The self-test exercises each compiled part once. NGSolve and Netgen mesh a square. A server child
serves the shipped field renderer. MDAnalysis and gemmi read a structure. scikit-image and Shapely
run. Gmsh runs where it is installed. PDB2PQR with PROPKA protonates a fragment. The test prints one
line for each part, or names the part that failed.

An installation that runs a case is used under GPL-2+, because the default solver, UMFPACK, is GPL-2+.
`nanopnp --env` states this and names `THIRD-PARTY-LICENSES.md`.

## Start

```console
$ nanopnp gui [<project folder>]
```

The command starts the server and opens the browser. With no folder, it opens the last project. A
missing or empty folder becomes a new project. Add `--no-browser` to print the address and open
nothing. Closing the browser's tab leaves the server, its queue and its runs going; *Quit* in the File
menu, Ctrl+C or closing the terminal stops it. Every tab shows the one project the server holds: where another tab opens
another project, a tab still on the first says "This tab shows another project; reload it." and changes
nothing until it is reloaded.

To work on an existing case file, turn it into a project:

```console
$ nanopnp project import case.yaml <project folder>
```

`nanopnp gui` opens the rebuilt workbench. Its suites move into it one by one through v0.9, Physics,
Continuum, Molecular, Meso and Study first; until a suite has moved, its view area says so and names the command that opens today's
workbench, which still has all six:

```console
$ nanopnp gui --classic
```

## Leave it running

`--detach` starts the server in the background and returns once it is ready, printing its address.
Closing the terminal leaves it running. `nanopnp gui` then finds it and opens it again, on the project,
the queue and the views as they were left, and `--stop` ends it with its runs:

```console
$ nanopnp gui --detach
$ nanopnp gui
$ nanopnp gui --stop
```

*Quit* in its page stops it as `--stop` does. While it runs, a file in your configuration folder,
readable by you alone, names its address, its launch token, its process and when that process started.
Where that process runs but does not answer, `nanopnp gui` names its address and `nanopnp gui --stop`
rather than start a second server.

The server listens on its own computer's loopback interface alone. To use one that runs on another
computer, a workstation or a cluster's login node, start it there on a port you choose, and forward the
port through a channel of your own:

```console
remote$ nanopnp gui --detach --no-browser --port 8765
local$ ssh -L 8765:localhost:8765 remote
```

Then open the address the server printed, `http://127.0.0.1:8765/?token=…`, in your own browser; `localhost`
in place of `127.0.0.1` serves as well.
VS Code's remote sessions forward the port themselves (the Ports view), and a server in WSL is reached
at `localhost` from Windows. The workbench adds no login, relay or wider listening of its own: the
channel's own authentication and encryption protect it.

## The window

The title bar holds the menus, the project, the count of changed values and the command palette
(Ctrl+K), which lists every command. Under it, from the left:

- the suites' bar: Molecular, Meso, Continuum and Physics build the models, Study and Analysis use them;
- the project tree, its models and studies, and under each item of the shown suite's kind a row per tool
  of that suite; Ctrl+B folds it to one mark per branch;
- the properties: the form of the tool selected in the tree, or of the active view, each changed value
  marked, with its reset;
- the view area: views in tabs, split either way (`Ctrl+\` splits to the right), the active one outlined;
  selecting a row brings its view forward, and making a view active selects its row;
- the bottom panel, under the three: the run queue, the log, the problems and the changed values
  (Ctrl+J shows or hides it).

Settings opens with Ctrl+Alt+S, where each chord can be changed or unbound, and Help with F1, its glossary
searchable. In a window under 960 px wide the regions stand in one column and the page scrolls down.

### Physics

Under each physics model the tree lists Physics' five tools: Equations, Electrolyte, Conditions, Variable
names and Exposed values. Selecting one shows its form and brings its view forward: the model's equations
set as mathematics, the electrolyte's two plots with a table of their values, the boundaries drawn on the
pore's (r, z) plane, or a table. Each form opens with *Shown in*, the study the model is shown in. A value
that study cannot run with is marked at its field, and a field the model holds is greyed with the reason.
In Conditions, pick a boundary in its list or on the map, by a click or by `[`, `]` and Enter; *Show mesh*
draws the stored mesh over the region. Exposed values lists each value under its field's label, with its
name, *From* and *To*. A link in the problems or the changed values selects the tool that holds the field
and puts the cursor in it. The study shown, the boundary picked and *Show mesh* are kept while the server
runs, shared by every tab, and forgotten when it stops.

### Continuum

Under each continuum model the tree lists Continuum's three tools: Region, Mesh and Exposed values. Each row
says whether its part is built, building, not built or blocked, with a bar while it builds; a build names its
stage, "stage k of N". Region draws the region's domains, each named inside it, on the (r, z) plane. Drag a
grip, the membrane's cis or trans face, the reservoir's edge or an idealised pore's wall, or choose one with
`[` or `]` and step it with the arrows, 0.01 nm a press and 0.1 nm with Shift: the value is saved as if typed,
and the region rebuilds itself half a second after the last move, a further move cancelling that build. A
value typed in the form waits for *Build region*; until a build ends, the map draws the outline and the grips
from the values. `[`, `]` and Enter pick a domain too. Mesh draws the elements by material, SICN or gamma; a
click or the keys place a probe that says its element's two qualities. *Mesh parts* is a table per group, the
domains, the boundaries and the global size, each part's size box in its row and its name a toggle that draws
the part. The quality plot is the elements counted by SICN or gamma, the floor of 0.3 ruled; each band is a row
that outlines its elements on the map. Exposed values is as Physics'.

### Molecular

Under each molecular model the tree lists Molecular's six tools: Prepare structure, Ensemble, Protonation,
Charge edit, View and Exposed values; Prepare and Ensemble say whether the ensemble is built, Protonation and
Charge edit the protonation. A model that reads a PQR file builds nothing, and those four rows say so. A structure
file is taken from the workbench's computer by *Browse…* or from yours by *From this computer…*, at most 64 MB,
and copied into the project's inputs. Prepare opens *Orientation*, the structure side on with its axis and the
membrane's leaflets: *Estimate* finds the tilt, *Flip* swaps the cis and trans ends, and *Save prepared
structure* writes the file, names it in the model and builds the ensemble. Where one of the structure's seven
checks stops a build, as a file that lies tilted does, the form says what is wrong with its numbers, what to
change and a link to that value; the library's message stays under *Details*. The other four tools share
*Structure*, one molecule drawn once and kept as you move between them. Click a residue, or type it in *Find a
residue*, as `GLU 57`, `57` or `A:57`: it is drawn picked, on every chain in Charge edit, and the readout under the
molecule names it. Protonation, Charge edit and View open *Titratable groups* beside the molecule, a table with a
filter; a row picked by a click or by Enter picks its residue, and a residue picked marks its rows. Charge edit
stages edits until *Save as variant*, linked or a full copy, which selects the new variant. View's *Background*
and *Charge colours* first follow your settings, *As in the settings*, and change them for this model's views
alone. Exposed values is as Physics'. The look, the picks, a preparation not yet saved and the staged edits are kept
while the server runs.

### Meso

Under each continuum model the tree lists Meso's three tools beside Continuum's: Density, Outline and Charge map,
each row saying whether its part is built. The three share their views: *Structure*, the molecule side on with its
near half cut away; *Map*, the (r, z) map at its right over the full height; and *Residues*, a table under the
molecule. They stay drawn as you move between the tools, and follow the tool shown; in a view area under 640 px
wide they open as tabs of one area. Density draws the density section or a reduced map: a click on the map, or a
probe placed by the keys, lists the five residues nearest the point in *Residues*, each at its distance in kernel
widths. Outline draws a reduced map with the outline and the probe radius. *Edit outline* holds an edit: choose a
vertex by a click or by `[` and `]`, drag it, step it by the arrows or type its r and z; add one by Insert, a double
click on an edge or *Insert vertex*, and delete the chosen one by Delete or *Delete vertex*. *Measure* checks the
edited outline, says each check it fails and marks the place on the map; *Residues* lists the residues the edit moves
into the water and into the protein; *Save edit* writes a continuum model that holds it, and *Discard edit…* asks
first. Charge map builds the charge through the queue. *Conservation* leads its form with each leg and figure of the
charge's record; the map's scale opens on the 90th percentile of the charge's size, which *Map range* changes; and
the overlay draws the charge in 3D over the molecule, its key beside the colour bar. *One subunit* shows one chain
and cuts the overlay to that subunit's wedge of the ring. A residue picked in the molecule, a row of *Residues* or a
point of the map is picked in the other two, on every copy, its atoms ringed on the map; Charge map's *Unlink* stops
it following. Where a check of the outline or of the charge stops a build, the form says what is wrong with its
numbers and what to change, and the map marks the place. The look, the point, the pick and an edit are kept while
the server runs.

### Study

Under each study the tree lists Study's four tools: Overview, Study setup, Sweep and Runs, Runs' row saying the
newest run's state, *no run*, *waiting*, *running*, *solved* or *stopped*. The + at the head of *Studies*, or the
command *New study*, opens a dialog of a name and a model of each kind; *Create study* waits for a name. Overview
names the study's three models, each opened in its suite by *Open*, and the physics a run uses, each value in its
unit with its prefix, as 50 mV, and who sets it; *Boundary conditions* writes each boundary's conditions as
mathematics. Its view *Case* is a table of the values the files set, or of every value with *Show the whole case*.
Study setup chooses the three models, the outputs and the continuation. *Values* lists each value the models expose
and each the study sets itself, under its label, with its name and its range: a value typed there is the study's
own, and its reset removes it. *More values* sets any other value of the case, as a choice where the value takes
one of a list of words. *New variable* takes a name, a value or an expression, and a unit the units library knows;
a variable with no unit has none. Its view *Study* draws the study as boxes joined by lines, the models, the charge
map, the solve and the outputs, each a button that opens its part; where the continuum model is built over another
molecular model, *Charge map* asks before it changes the pairing. Sweep holds a row an axis, its values as text, a
removal asking first, and *Add axis*; the form says the plan's points, waves and forecast, and the view *Points*
lists each point with its wave and its state. Runs runs the study through the queue. *Convergence* draws the picked
run's residual and update at each Newton step, a band a rung; *Rungs* tables the rungs under it; and *Runs*, at
their right, lists every run of the study once, the newest first, its bias, current and conductance each a column.
A running run's plot and rungs follow each step as it solves. A row picked by a click or by Enter draws that run,
and a run's line in the queue opens Runs on it; in a view area under 640 px wide the three views open as tabs of
one area. The whole case shown, the run picked and the boxes typed are kept while the server runs.

## Today's suites

The rest of this page describes today's workbench, which `nanopnp gui --classic` opens. Six suites stand
in the bar on the left. Molecular, Meso, Continuum and Physics build the models.
Study and Analysis use them. Each suite has a list of tools. The selected tool shows its settings
beside its live view.

| Suite | Tools |
|---|---|
| Molecular | Prepare structure, Ensemble, Protonation, Charge edit, View, Exposed values |
| Meso | Density, Outline, Charge map |
| Continuum | Region, Mesh, Exposed values |
| Physics | Equations, Electrolyte, Conditions, Variable names, Exposed values |
| Study | Overview, Study setup, Sweep, Runs |
| Analysis | Results explorer, Comparison |

The project tree stands beside the tool list. The status line at the bottom shows the run queue and the
problem count. *Queue and log* opens the bottom panel. Its Problems tab lists each refusal, with the
rule and the case path. *Settings* is in the File menu. The command palette opens with Ctrl+K.

## Molecular

Molecular prepares the structure and its charge. Open a structure and set its axis in Prepare
structure. Set the pH, the force field and the titration in Protonation, then build the molecular
model. The picture shows Protonation on 2WCD: the net charge per frame, the number of titratable
groups, and the molecule coloured by residue charge.

![Protonation on 2WCD: the molecule coloured by residue charge, beside the pH, force field and titration settings](img/workbench-molecular.png)

## Meso

Meso draws a continuum model from the molecular model beside the molecule. Density and Outline give the
pore's density map and outline, and you can edit the outline. Charge map builds the charge over the
molecular model. The picture shows the Charge map: the cut molecule, the areal charge density in (r, z)
with a colour bar, and the charged residues in a list.

![The Charge map: the cut molecule beside a map of areal charge density in r and z, above a list of charged residues](img/workbench-meso.png)

## Continuum

Continuum sets the region and the mesh. Region sets the membrane and the reservoir. In Mesh, choose the
mesher and the size scale, then build the mesh. The quality gate reports its verdict first. The picture
shows the Mesh tool: the mesh in (r, z) coloured by material, and the list of mesh parts with their sizes.

![The Mesh tool: a mesh in r and z coloured by material, with the quality gate passed and a list of mesh parts](img/workbench-continuum.png)

## Physics

Physics sets the equations, the electrolyte and the conditions of a physics model. Electrolyte holds the
parameter set, the concentration, the temperature and a table of corrections. The picture shows two plots:
each correction factor against the concentration and against the distance to the pore wall.

![The Electrolyte tool: its settings and corrections table beside two plots of correction factors](img/workbench-physics.png)

## Study

A study pairs one molecular, one continuum and one physics model. Set its overrides in Study setup, add
a sweep, and run it in Runs. The picture shows the convergence of a finished run in Runs: the residual
and the relative update at each Newton step, in one band for each continuation rung, with the rung table
and the recorded runs.

![Study, Runs: the convergence plot of a run, the rung table and the recorded runs](img/workbench-study.png)

## Analysis

Analysis reads the results of runs. The results explorer shows a field of a run as a map or on the mesh,
with a quantity, a colour map and an axial cut. A graph shows current against bias. Comparison puts two
runs side by side. The picture shows the results explorer on the potential of a run.

![The results explorer: a map of potential in r and z beside its settings, and a graph of current against bias](img/workbench-analysis.png)

## Known gaps

Today's workbench meets the keyboard requirement (QR-16) in part:

- An outline's vertex is picked only by a click.
- Continuum's handles have no keyboard path.
- A shortcut chord cannot be unbound.

The rebuilt workbench closes all three: Meso's Outline chooses a vertex by `[` and `]`, Continuum's grips move by
the keys, and Settings unbinds a chord.

In today's workbench a vertex is moved by typing its r and z, and not dragged; the rebuilt workbench drags it.

Five display details are carried to the next phase (REV-274). Each number is in the run's record and on
the command line.

- A stage's record in part: the alignment, the density's grid, the region's assembly and the mesh's wall sizes.
- The place that *Measure* marks for a failed outline criterion.
- The dielectric on the mesh in the deployed field.
- The conservation view's solid share, charge per material and boundary ring.
- Protonation's frames after the first.

The rebuilt workbench's Meso shows the second and the fourth: *Measure*'s place is marked on the map, and
*Conservation* holds every figure of the charge's record.
