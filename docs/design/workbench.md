# Workbench design

The design of the browser workbench, which replaced the Qt desktop shell in v0.6 (Phase 5,
§8.2.17 S1 to S24), written by the WP5.01 design study: today's shell critiqued, a design round with
the author on the organisation and the look and feel, the areas drawn as choice panels and then as two
whole workbenches, and the requirements. Each ruling is a `WB-nn` row of the *Decision log*, in the
author's words. The pictures it rests on are kept beside it and are not part of the site:
the concept boards in `docs/design/concepts/`, the style tile in `docs/design/style/`, the choice
panels in `docs/design/choices/`, the whole-workbench mockups in `docs/design/mockups/` (A, the one
chosen, in `a/`), the scripts that write them in `docs/design/generators/`, and each round's verdicts
and review in `docs/design/reviews/`, and WP5.02's framework spike in `docs/design/spike/` (its report,
`report.md`, and the two windows' pictures). The tokens are `docs/design/tokens.css`.

**Every section is live design.** The four sections of record on the Qt shell are not in this document
(§8.2.53 BC12): its capability list, Q01 to Q41, with the critique and the verdicts; where each Qt tab's
capability went; the restated clauses, which are the clauses' own text in the specification; and the
inherited rows. The tree at `9a2d773` holds them. WP5.27 checked the capability list in the workbench
before Qt was removed ([the record](reviews/2026-11-21-qt-capabilities.md)), and the author's verdicts
on the Qt shell are in `docs/design/reviews/2026-10-25-qt-shell.md`.

## Purpose and users

The workbench is the one graphical program of nanopnp: in the author's words "a fully fledged
workbench", "the perfect merge of PyMol and COMSOL" (S2), in which every part of the work, from the
molecule to the conductance, is built, inspected and changed beside a live picture of it. It is a thin
shell: the physics, the numbers and every check live in the library and reach the shell as
artefacts (QR-13; RSK-15), and no screen is built for a capability Tiers 1 and 2 do not verify.

It serves the three personas of §2 at once, one interface with no separate modes (WB-08):

| Persona | What they come for | What the workbench gives them |
|---|---|---|
| P1, method developers | A scriptable API, sweeps, changing the physics, full introspection | Every stage's artefact opened from the tool that built it; a project folder of plain files their scripts and notebooks read (S11); sweeps over any value (REV-139); the physics composer and a Python console in later phases (S3; WB-10); the compact density (WB-18) |
| P2, collaborating computational scientists | Case files the command line runs, reproducible cases, sensible defaults | Each run writes its resolved case file with its manifest, which `nanopnp run` runs as it is (FR-25; WB-11); every value away from its default marked and counted (WB-28; WB-03) |
| P3, experimental nanopore laboratories | No Python: select a PDB, set salt and voltage, obtain a prediction and a picture | One install command and `nanopnp gui` (S12); the guided route from a structure to a conductance (QR-10; WB-08); plain text, a refusal that says what to type, and a glossary (WB-25) |

## The areas

The author named the workbench's areas, the list left open (S24): "Molecular viewer/editor, geometry
builder, mesh builder, physics assigner, results analyser, ...". The design round placed them in six
suites (WB-01, WB-02, WB-29, WB-34, WB-43). Each area offers at v0.6 what the library verifies; its later parts carry a
later-phase banner and no working control (S7).

| Area | Suite | Its tools | What it draws on at v0.6 | Later |
|---|---|---|---|---|
| Molecular viewer and editor | Molecular | Prepare structure, Ensemble, Protonation, Charge edit, View | The structure, its frames, ensemble and symmetry; stage 7's protonation and PQR; structure preparation, a Phase 5 library capability (WB-14) | The structural mutator (S4) |
| (added by WB-43) | Meso | Density, Outline, Charge map | A continuum model drawn from the molecular model it is built over, beside the molecule cut at its axis: stage 2's density and the atoms nearest a point; stage 3's map, stage 4's outline and its hand edit (`inputs.profile`), the atoms an edit moves; stage 7's charge on the mesh, a residue named once with its copies; the charge in 3D and its mean about the axis over the molecule (AT2; WB-49) | A free list of the structure's layers (WB-49; REV-265) |
| Geometry builder | Meso, Continuum | Outline (Meso), Region | Stages 4 and 5: the outline and its hand edit, the membrane and the reservoir | The sketcher (S5) |
| Mesh builder | Continuum | Mesh | Stage 6 and its quality report; the size scale and the per-part sizes | Refinement regions drawn by hand; boundary layers |
| Physics assigner | Physics | Equations, Electrolyte, Conditions, Variable names, Exposed values | A **physics model**: a registered model and its switches, the electrolyte and its corrections, the boundary conditions and walls, the solid permittivities, the element orders and the stabilisation (WB-34) | The composer (S3), in this suite |
| (added by the round) | Study | Overview, Study setup, Sweep, Runs | A study pairing one molecular, one continuum and one physics model, its overrides and sweep, and its runs; its graph's charge opens Meso's Charge map on its pair (AT3) | |
| Results analyser | Analysis | Results, the tree of results (WB-54) | The run record, the quantities of interest, the fields, the sweeps, two runs compared | Figure, field and case export (FR-28, v0.8) |

## Organisation

**The principle** is "suites in a project" (WB-01): the project folder and its run queue are the frame,
and the six suites sit inside it, shown in two groups (WB-02, WB-29, WB-34, WB-43). Four **build** the project's
models: Molecular a **molecular model** (the prepared structure, its ensemble and protonation), Meso and
Continuum a **continuum model** (Meso its pore and charge drawn from a molecular model, adding no kind of
model; Continuum the region and the mesh), Physics a **physics model** (the
equations, the electrolyte, the boundary conditions and their discretisation). Two **use** them: Study a
**study** that pairs one model of each kind and runs it, Analysis the results and their comparisons (WB-11).
Models are items of the project's library, so one molecular model serves many continuum runs, and one
physics model many pores, without being rebuilt. Each model declares the values it exposes, with their
units, ranges and defaults, which the Study suite lists first (WB-35).

**The frame**, from the mockups (`docs/design/mockups/a/`):

- the *title bar*: the menus, the changed-from-default count and the command palette (WB-09, WB-28);
- the *activity bar* on the left: the six suites in their two groups, *Build* and *Use*, each an icon with
  its name (WB-34, WB-43);
- the *project rail*: the project's name at its head, as the tree's root and in the browser tab's title,
  then the open item, the library of models, the studies and the comparisons, folding to the open item and
  unfolding to the project tree (WB-36);
- in each suite, the *tool list*, then the selected tool's *settings*, docked on the left of its *live view*
  (WB-05, WB-07). Every tool docks its settings the same way: in the author's words, marking the mockups,
  "Consistency is key here!";
- the *bottom panel*: the run queue and the log, folded to one line; a run's line opens its convergence in
  Study › Runs' view (WB-02; RE2; WB-45); in Analysis, the tables *Probes*, *Quantities* and *Cut values* beside
  them (WB-59); the Python console a later phase (WB-10).

**Always on screen** (WB-03): the project rail, at least folded; the changed count, opening a list of one line
per value changed from its default and per study override, or at a toggle one dense table of them grouped by
model and study, each with its value, default, unit and reset and leading to its field, while every tool pane and
the settings filter to the changed values (WB-28, WB-36; FR-34; REV-237); and the queue's status line. The list stays open to additions as the design grows.

**State is never hidden** (WB-32): every setting of a tool is on its pane, none in a sub-menu; a setting
is guarded against being changed by accident, the means left to the shell's package; and every value away
from its default carries its mark.

**The frame is built from components that exist** (WB-33): a part is written by hand only where no component
serves it. Today's shell takes them from NiceGUI through Quasar: the application layout and its drawers, the
tree, the dense table, the searchable select, the icon font and NiceGUI's sub-pages, the tokens fed into
Quasar's colour variables. The rebuilt frame takes its controls from React Aria Components, the tree, the
table, the fields, the select and the dialogs, and its workspace of splits and tabs from Lumino's dock, styled
by the same tokens (RUL-P8.2-10).

**The settings** are one declared list (WB-37): each setting has its section, its scope (the user's, or the
project's, which overrides the user's where both are allowed), its default, its description and search words,
and when it applies, and the settings page, its search and the palette's setting commands follow from it. A
value that can change a result is never a setting; it belongs to a model or a study and its manifest. The one
exception is threads per solve, which can move a result at rounding, so each run's record states it (§8.2.38 AN1).
v0.6's list (AN3): appearance and accessibility holds the theme, the density, the spacing, the 3D view's
background, the user's colours and reduced motion; keyboard and editing guards the key bindings and a guard that
asks before a reset, *Reset layout* or *Quit*; runs and storage the recent projects, opening the last project at
start, the store's size cap and its two clean-up actions, one for what no run uses and one for every result
(AN5); units and numbers the significant figures and the number style, which a project may also set, as it may
the store's cap; and a Compute section, solves at once and threads per solve (AN1). No setting reaches the
network yet. The list is a registry that a later package or a plugin extends, and nothing in it precludes a
remote connection (a WSL instance, a compute server) or a plugin (custom physics) (AN2).

**Several items are open at once** (WB-04); a variant is derived from its parent and shown as its
difference: a molecular model's variant is linked to its parent by default, holding only its residue edits, or a
full copy on request (§8.2.39 AO3); two runs are compared as a Data node of the tree of results (WB-54). **A refusal** shows at its field and in
the problems list, naming the rule, the value, the case path and a remedy (WB-12, WB-25). **The layout** is a designed
default per suite, resized and folded by the user, saved in the project file, with *Reset layout* (WB-13).

## Look and feel

**The direction** borrows each suite's idiom from the tools the author named and harmonises them in one
token set (WB-17): ChimeraX's 3D view in Molecular, COMSOL's and AutoCAD's tree and graphics in
Continuum, COMSOL's plot settings in Analysis, VS Code's palette and quiet chrome for the frame. The tokens
start from the style tile's *molecular* direction, with *instrument*'s dark theme (WB-27).

**The tokens** are `docs/design/tokens.css`, CSS custom properties on `:root`, redefined for the dark
theme: surfaces, text, one accent, the semantic colours, the canvases, the colour maps, the type scale, the
density, focus and motion. They are the default theme: a user adjusts it or chooses another (its colours,
density, spacing and the 3D view's background), saved per user, every theme held to the same
accessibility target (WB-30, WB-31). In short, the default:

- medium density by default, 13.5 px type and 30 px rows, and a compact setting of 12.5 px and 26 px, saved
  per user; the gaps and padding tight at both (WB-18, WB-31);
- light and dark, following the operating system, with a switch (WB-19);
- one accent for selection, the primary action and focus; built in green, what blocks a run in red, what
  blocks nothing, as a stale stage or a preview, in amber, and information, as a building stage, in blue,
  each with a glyph and a word (WB-20, WB-40, WB-42); a changed value's own mark, a filled diamond, and a
  study's override an outlined one (WB-28);
- viridis (cividis for colour-vision deficiency) and a diverging map centred on zero by default, charge
  always diverging (VER-60), any Matplotlib map per plot, recorded with it (WB-20);
- Inter, numbers in tabular figures, a narrow no-break space before an SI unit with an engineering prefix
  (WB-21); icons with text, or alone with a tooltip in dense toolbars (WB-22); motion functional only,
  under 200 ms (WB-23);
- the Molecular 3D view near-black by default, a user setting (WB-26, WB-30); (r, z) views and plots on the
  theme, exported on white; every colour bar outlined at 3:1 (WB-26).

**The words** follow six rules (WB-52, WB-78):

1. A title, heading or field label is a plain noun phrase: *Rungs*, *Values*, *Boundary conditions*.
2. No "its" or "their" where the noun alone reads.
3. No clause or question as a heading ("What…", "How…", "As a … lists it").
4. A pointer to another place is a link, and the sentence says what to do there: "Start one in Study › Runs."
5. Sentences stay short and active; messages and refusals follow ASD-STE100 (WB-42).
6. No string a user reads names a requirement identifier (*PHY-03*, *NUM-18*, *VER-18*): no title, label, note,
   message or refusal. Comments, docstrings and the documentation keep them (WB-78).

**The accessibility target** is WCAG 2.2 AA with full keyboard operation (WB-24): text at 4.5:1, controls,
focus rings and colour bars at 3:1, targets of at least 24 × 24 px, a keyboard path for every canvas action
(a residue picked from a list as on the canvas), reduced motion honoured. The render check measures text
contrast and targets; non-text contrast is REV-138.

## Tools

Each tool has its settings and its live view (S6). The mockup screen named is in `docs/design/mockups/a/`.

| Suite | Tool | Settings | Live view | Screen |
|---|---|---|---|---|
| Molecular | Prepare structure | The structure file, the chains, the axis tilt (estimated or typed), the flip, the membrane's centre; the orientation gate; *Save prepared structure* | 3D: the axis and the membrane slab, drawn from the values typed in the pane and stepped by the arrow keys; dragging them by handles comes later (§8.2.39 AO2; REV-238) | `m-prepare` |
| Molecular | Ensemble | The source (a trajectory or the structure alone), the stride, the frames used with their Q<sub>net</sub> | 3D, one frame or the frames overlaid | `m-ensemble` |
| Molecular | Protonation | The pH, the force field, the titration; *Build molecular model*; the residue states | 3D and the residue strip, each residue with its sign | `m-protonation` |
| Molecular | Charge edit | A titratable residue's protonation state, an integer change of its charge on its titratable group, or a scale on a residue's radii, on every chain, saved as a variant with its difference from its parent: linked by default, holding only its edits and following its parent, or a full copy on request (§8.2.19 U6; §8.2.31 AG9 to AG11; §8.2.39 AO3) | 3D, the residue picked or chosen from a list | `m-charge` |
| Molecular | View | The representation, the colouring, the background, the slab, the clip; a residue list | 3D, with the charge's diverging bar | `m-view` |
| Molecular | Exposed values | *Expose* at the list's head; each value the model exposes with its name, unit, range and default (WB-35); the one place a molecular model's list changes (WB-48) | The list as the Study suite shows it | none yet |
| Meso | Density | Stage 2: the grid, the kernel's sharpness, the atoms smeared; the point group (Prepare's); the picture; *Build density*, over the molecular model chosen in the pane, Continuum's *Built over* (§8.2.40 AP2); the residues whose atoms reach a picked point first, each at its distance in its atom's kernel widths (§8.2.44 AT1); the structure's look (WB-49) | Mol*, side on and cut at the axis, by chain, beside (r, z): the density section or a reduced map with its colour bar and the membrane; a residue's atoms marked at (r, z) | `g-geometry` |
| Meso | Outline | Stages 3 and 4: the isolevel, the smoothing, the simplification; stage 4's verdict; *Build outline*; *Edit outline* on the built or supplied outline, and *Save edit…*, a continuum model holding the edited outline, which a study runs with its molecular model's structure and charge (§8.2.40 AP1); the residues the edit moves into the water and into the protein, each with its copies, atoms and charge per copy and frame (AT1); a supplied outline's stage 2 to 4 values read-only (WB-41); the structure's look (WB-49) | Mol*, cut at the axis, by chain, beside (r, z): a reduced map with its colour bar, the outline and the probe radius, a key naming each line; the editor over them; a residue's atoms marked | `g-contour` |
| Meso | Charge map | *Build charge map*: the continuum model walked over its molecular model to stage 7 (`Project.models.charge_case`); the lattice or the deployed charge; the charged residues, each named once with its charge per copy (REV-259); the structure's look and the map's range (WB-49); the overlay, each volume at its level (AT2); the conservation checks | Mol*, side on and cut at the axis with a *One subunit* switch (WB-44), by charge, the overlay's isosurfaces over it, beside (r, z), its scale opening on the 99th percentile of the charge's size, through a dark middle on the dark theme, linked both ways | `st-charge` |
| Continuum | Region | The membrane's thickness and centre, the reservoir's radius, the ion-exclusion offset, or an idealised pore's radius; the continuum model is the one place they are set (WB-40) | (r, z): each domain its own shape, picked in the view to bring its values to the pane's head; each value typed on the drawing as in the pane (WB-41) | `g-region` |
| Continuum | Mesh | The mesher, the size scale, and a tree of the mesh's parts (the domains, the boundaries, the global size), each with the size it gets and its source, a part picked opening its one field, typed as a base the scale multiplies (§8.2.40 AP3, AP4; WB-41); *Build mesh* and its quality gate, its verdict and limits first | (r, z) mesh by material, SICN or gamma, the picked part drawn; by quality, the histogram with its axis, counts and the 0.3 floor, a bar filling its elements | `s-size`, `s-quality` |
| Continuum | Exposed values | As Molecular's, for a continuum model's values, the mesh's size scale among them (WB-48) | The list as the Study suite shows it | none yet |
| Physics | Equations | The registered model and its switches; the element orders and the stabilisation; the composer's place, with its later-phase banner (WB-34). Choosing another model sets each switch it does not honour to the value it does and removes each value it refuses, one note listing every change with *Undo* (§8.2.41 AQ2). A switch the model holds at one value is greyed, saying why, and so are the dielectric-gradient forces while the flow is off (PHY-23's NOTE; §8.2.42 AR1) | The model's equations set as mathematics, each written whole with its corrections; the fields; a table of the symbols (WB-42) | none yet |
| Physics | Electrolyte | The parameter set, the ions, the concentration, the temperature, the driver; a table of the corrections, a row per property with its bulk and wall parts; the steric flux; the wall distance's sources picked from the boundaries | Two plots, one above the other: each correction's factor against the driver on a square-root axis, the fitted range and the operating value marked; then against the distance to the wall (WB-42); in the rebuilt workbench one `views:plot` with a table of their values (WP8.06) | `p-electrolyte` |
| Physics | Conditions | The bias, the ground, the walls, the wall charge beside an idealised pore; one permittivity per solid; each boundary role's condition, set as mathematics | (r, z) of the shown study's region, each role along its named edges, picked in the view or the list; *Show mesh* (WB-42). It opens on the whole region, every boundary in view; a study its model refuses draws its continuum model's region with no role; the view says a pick, and a click inside a region picks nothing (WP8.06; REV-255) | `p-boundaries` |
| Physics | Variable names | A row per field the model solves: what it is with its unit, its library name and a box for the model's name, with a reset; a name of the table that is no field of the model, with a remove control. A change writes `physics.names`, and a clash is the shown study's problem (RUL-7.05-4; RUL-7.18-1) | The name a formula reads each field by in the shown study, beside its library name, a table (`views:table`, WP8.06) | none yet |
| Physics | Exposed values | *Expose* at the list's head; each value the model exposes with its name, unit, range and default (WB-35); the one place a physics model's list changes (WB-42). In the rebuilt workbench one box of rows, a value under its field's label with *Name*, *From*, *To* and *Stop exposing* (WB-76, WB-77) | A table of each value's name, the model's value, unit and range (WB-77) | none yet |
| Study | Overview | The three models, the sweep, the overrides, the changed values, the runs, the physics run | The values the models and the study set, none unset; *Show the whole case* unfolds the resolved case file (WB-46) | `st-overview` |
| Study | Study setup | The models, their exposed values first and *More values* (WB-35), the overrides, the outputs; *Run study* | A form, or the same study as a graph (RE1) | `st-form`, `st-graph` |
| Study | Sweep | The axes, each over a value, a variable or a model, with what it rebuilds; *Every combination* or *Stepped list* (WB-46) | The points as a table: each point's values, its warm start's order and its state (WB-46) | `st-sweep` |
| Study | Runs | *Run study*; the recorded runs; the picked run's rung table; Cancel, the log | The picked run's convergence across the view, a running one updating; a run's queue line opens it here (RE2; WB-45) | `st-runs` |
| Analysis | Results | The tree of results (WB-54): *Data* (a run, a sweep's runs, two runs compared, a revolution), *Definitions* (WB-58), *Probes and cuts*, *Quantities* (WB-59) and *Plot groups*; the selected node's settings under it, one column (WB-55); a new tree from what the run provides (WB-62) | The selected plot group, or two side by side (WB-55), drawn by vtk.js, a 1D group by Plotly (WB-57): a 2D group's surface, contours, arrows, outline and *Show mesh*, two runs mirrored first, side by side or as their difference (WB-63); a 1D group's line along a cut, point graph or global plot; a 3D group's revolution (WB-56). Until Phase 8's tree of results (WP5.22 before §8.2.47 AW1; §8.2.49 AY1; §8.2.53 BC7): WP5.21's results explorer and Comparison | `a-explorer`, `a-compare-side`, `a-compare-diff`; the tree's boards in `concepts/tree/` |

Every Physics tool shows its model inside a study picked in the pane, *Shown in*: that study with this physics model in place of its own and the study's own values of the physics model's keys left out, each marked beside its field with an outlined diamond (WB-28). It opens on the first study that names the model, else the project's first; a project with no study shows the model over its continuum model as that model is built alone. A value the shown study cannot run with is shown at its field, naming the study (§8.2.41 AQ1). In the rebuilt workbench (WP8.06) the server keeps *Shown in*, the picked boundary and *Show mesh* by project and model, in memory: every tab shares them, and a restart forgets them.

## The four live links

S6's four pairs are linked both ways by default and stay linked until unlinked; any other pairing is a
link the user pins (WB-06). A linked view carries a chip naming the link, with *Unlink*.

1. **A residue and the charge map**: a residue picked in the 3D view, the residue strip or a list selects its
   deployed charge in Meso's Charge map, and a point of the charge map selects the residue it came from,
   its copies together.
2. **A geometry and its parameters**: the region's thickness and radius, typed on the drawing or in the pane,
   are one value; the contour's vertices in the table and on the editor are one selection.
3. **A field and its probes and cuts**: a click on the map places the axial cut or a probe, to 0.01 nm, and typed
   values move them; the cut's chart and the probes' rows follow, on both runs' maps in a comparison. Probes and
   cuts are nodes of the tree, shared by every plot group that draws their data (WB-54). In the rebuilt workbench
   the cut's line is dragged, and its plot and its values follow while it moves (WB-74; RUL-8.05-1), from WP8.05,
   Phase 8's shared views (WP5.26 before §8.2.47 AW1; the polish pass's until RUL-P8.3-4; REV-267).
4. **A run and its result**: a done run's *Result* in the queue, and a recorded run in Study › Runs, opens it in
   Analysis as *Data › Shown run*, as does a point of its I–V; every plot group following it redraws, and the view
   names the run and opens it in Runs (WP5.21; WB-61).

## The project folder

The workbench's document is a plain folder (S11), readable without the workbench:

```text
<project>/
  nanopnp-project.yaml        the project file: no physics
  models/molecular/<name>.yaml
  models/continuum/<name>.yaml
  models/physics/<name>.yaml
  studies/<name>.yaml
  results.yaml                the tree of results (WB-60)
  inputs/                     the input files copied in; a linked one stays where it lies
  runs/<study>/<run>/         each run's resolved case file, manifest and results
  sweeps/                     each sweep's records
  store/                      the artefact store
```

**The project file** holds the schema identifier, the project's name, the library's index (models and studies
by file), the open items, the layout of each suite (its panels' sizes and folds) and the project's own settings
(WB-37). The density and the theme are the user's, not the project's (WB-18, WB-19). A model or study file names its
components and its values away from the defaults; a run resolves them to one complete case file, written
with its manifest, which the command line runs as it is (FR-25; WB-11). The references are a case-schema
change for a shell package after `v0.5.0` (S1; REV-136).

**Import and inputs.** A case file imports into the project, split into its two models and its study
(`nanopnp project import`); the study computes exactly what the case did. A case that names model files
brings them along under their names. Each input file is copied into `inputs/` or, with `--link`, kept where
it lies, and a linked one is copied in later (`project embed`); a project with links works only where they
resolve, and the problems list says which do not (FR-32; AI9, AI10).

**The export** writes a portable copy of the folder: the project file, the models, studies and the results file,
the inputs (a linked one copied in), and each run's case file, manifest and results, never an opaque archive
(S11). The store's intermediate
artefacts are left out unless asked for, each being rebuilt from its case. Exporting figures and fields
from a run is FR-28, v0.8.

## Install and start

The workbench installs with one documented `uv` command, the package with its `gui` extra, and starts with
`nanopnp gui`, which starts the local server and opens the browser on it (S12). Solves run on the user's
machine, in a spawned process; the browser speaks to the server through a network API, so a remote server
can be added later without a redesign. v0.6 has no login and no multi-user use. The front end ships as
prebuilt files inside the package, so no user builds anything (CON-07; S8). QR-10's observation includes
the install. The PyInstaller bundle and the packaging probe leave with Qt. From Phase 8's rebuild that
command names a release's wheel, into which CI builds the front end, and the repository holds its
sources alone (RUL-P8.3-3); `nanopnp gui` opens the rebuilt workbench from its frame's merge, and
`nanopnp gui --classic` today's until it is removed (RUL-P8.3-1).

## The guided route

QR-10's guided run is a route through the suites (WB-08), a layer over the one interface that dictates none
of its design: in the author's words, marking the concept boards, "perhaps only as a tuturial mode? I don't
want it to dictate the design" (`c4-guided-routes`). It starts from a clean project; at each step it dims the
window, lifts the next control with a card beside it (*Back*, *Next*, *Leave the route*), fills defaults,
and marks any value the user changes. *Next* refuses a step whose value is missing or out of range, naming
the range. The route of the mockups (`docs/design/mockups/a/00-guided-route.html`):

1. Load and prepare 2WCD: Molecular, Prepare structure.
2. Build the molecular model with the defaults, pH 7.5 from PROPKA: Molecular, Protonation.
3. Build the continuum model with the defaults, the mesh at the reference size: Continuum, Mesh.
4. Set the salt, which has no default: Physics, Electrolyte.
5. Set the bias, the study's override: Study, Study setup.
6. Pair the models in a study and run.
7. Follow the run in the queue.
8. Read the conductance in Analysis, in the bottom panel's *Quantities* (WB-59).

## Later tools

Each later tool is a library capability first, before validation: the composer's library is Phase 6's kernel
and its tool is built with the workbench's rebuild, Phase 8; the structural mutator is Phase 9 and the sketcher
Phase 10 (S7; §8.2.49 AY2; §8.2.53 BC1, BC6). The mockups draw where each will sit, with the later-phase banner and no working control.

- **The physics composer** (S3), in the Physics suite (WB-34), composes a model from registered terms: a field set, weak-form
  contributions, boundary conditions and a solve strategy (FR-40), in `physics/` with its own tests. It opens
  from the Equations tool, and the model it composes joins the registry that tool's list reads. Its
  architecture leaves room for equations the user types: the model list stays the registry, a composed
  model is a project item like any other, and the composer's blocks are data. Typed equations would amend
  QR-13 and RSK-15, and no tier could verify them; that amendment is not scheduled.
- **The structural mutator** (S4) replaces a side chain in 3D and re-runs the density, the contour, the mesh
  and the charge, library first with a vetted dependency. It opens from Charge edit, beside the charge-level
  edit v0.6 builds.
- **The sketcher** (S5) draws the (r, z) domain by hand: lines, arcs, booleans and named boundaries, meshed
  by the library. It opens from Meso's Outline and Region. The solve stays 2D axisymmetric.

Smaller later parts, each drawn with its banner: the Python console (WB-10), the ribbon (WB-09), docked and
modal tools (WB-07), refinement regions and boundary layers in Mesh (REV-136), partial protonation, a
fractional charge at the pH (FR-43; §8.2.18 T6), and figure export (FR-28).

## The shell's reading of artefacts

The shell holds no physics and computes no number (QR-13; RSK-15). The server reads each artefact from the
store through the library and sends its data, with names and units, to the browser, which draws it. The
browser shell's pictures come from `plot/data.py` (`density_section`, `contour_polygon_m`, `mesh_of`,
`protonation_charges`, `charge_grids`, `newton_history`, `sweep_curves`, and `post/export.py`'s
`solution_fields`); the duplicates
in `gui/` (`gui/geometry.py`'s `density_section`, `reduced_image` and `ImageModel`) retire with Qt. This
settles Phase 5's open decision 4. Every number shown is read from its stage's artefact, floats decoded as
the command line decodes them (REV-134), and a number no artefact supplies is not shown. Meshes and fields
are drawn by the shipped renderer, unmodified and a separate file (CON-09). The front end is NiceGUI over
FastAPI (ADR-004's NOTE, the front end, v0.6; §8.2.30 AF4) until Phase 8 rebuilds it on the project's own thin
platform, whose views are plugins (ADR-004's NOTE, the front end rebuilt, v0.9; RUL-P8.2-10).

### The renderers

One renderer draws each kind of picture (REV-137). Each ships as a separate file, unmodified where it is a
third party's.

| Picture | Renderer | Where it is | Licence |
|---|---|---|---|
| The molecule in 3D | Mol*, as its standalone bundle (`molstar.js`, `molstar.css`), 5.13.1, the bytes WP8.01's trial measured; in the rebuilt workbench the `views` plugin's `views:molecule` loads the same two files, copied unmodified into its built folder, and draws a MolViewSpec document (WP8.05) | `src/nanopnp/gui/web/assets/molstar/` | MIT (CON-09) |
| Plots and (r, z) views, from WP8.05, Phase 8's shared views (the tree of results' until RUL-P8.3-4; WP5.22 before §8.2.47 AW1) | vtk.js (`@kitware/vtk.js` 38.2.13, BSD-3-Clause) through WebGL, pinned in `web/package.json` by WP8.05, inside the `views` plugin's `views:map`: every (r, z) view (map, mesh, drawing, the solve's mesh as a layer, the field turned about the axis) and the 3D views; Plotly (`plotly.js-dist-min` 4.3.1), likewise pinned, its toolbar and hover label off, inside `views:plot`: every plot of y against x, with a table of its values (WB-57; RUL-8.02-3). Each is a chunk the plugin imports at its view's first mount, and the licence guard reads the packages a build bundled. The map's axes, marks and colour bar are the workbench's own HTML over the canvas, the bar outlined (WB-26). Before 6 December 2026 this row named Plotly for the (r, z) views as well: WP8.01's trial measured its zoom missing C2 and its `mesh3d` route failing K4, and WP8.02's measures chose vtk.js (RUL-P8.2-12 spent) | Prebuilt in the wheel, served from the server's origin | MIT (CON-09) |
| Fields on the mesh, until that package | npm `webgui` 0.2.39, served at `/vendor/webgui`; a host page fetches its scene from `/api/analysis/scene` (WP5.21) | `src/nanopnp/gui/assets/webgui/` | LGPL-2.1-or-later, with three.js (MIT) and dat.gui (Apache-2.0) (CON-09) |
| Maps and the mesh in (r, z), until that package | A canvas the page draws from the data of `plot/data.py`, the Continuum suite's mesh among them (WP5.17); a map's colours from the workbench's five maps or any of Matplotlib's (`gui/geometry.py:lookup_table`, AU2) | `src/nanopnp/gui/web/` | BSD-3-Clause |
| Plots, until that package | uPlot 1.6.32 (`uPlot.iife.min.js`, `uPlot.min.css`), served at `/vendor/uplot`; `gui/web/chart.py`'s chart drawn by `assets/chart.js`: Electrolyte's two plots, Runs' convergence, the I–V and the cuts (AU1; the library is chosen again with REV-268's tree) | `src/nanopnp/gui/web/assets/uplot/` | MIT (CON-09) |
| The study as a graph | Mermaid, as NiceGUI ships it for `ui.mermaid` (WP5.19) | NiceGUI's `nicegui/elements/mermaid/dist`, served from the server's origin | MIT |
| Equations and conditions | KaTeX 0.19.1 (`katex.min.js`, `katex.min.css`, its fonts), from the LaTeX of `physics/terms.py` (WP5.18); in the rebuilt workbench `views:equations` loads the same files, copied unmodified, and renders HTML with MathML (WP8.05) | `src/nanopnp/gui/web/assets/katex/` | MIT (CON-09) |

WP8.01's trial measured the rebuilt front end on 5 December 2026 ([the report](trial/report.md), *Versions measured*): React 19.3.1, React Aria Components 1.23.0 (Apache-2.0), `@lumino/widgets` 2.11.0 and `@lumino/commands` 2.3.4 (BSD-3-Clause), `plotly.js-dist-min` 4.3.1, Mol* 5.13.1 and, for P3's 3D view, `@kitware/vtk.js` 38.2.2 (BSD-3-Clause), in Chromium 158. The package that first ships each pins it again: WP8.05 pinned vtk.js at 38.2.13 and kept `plotly.js-dist-min` at 4.3.1.

Until that package (WB-57), the results explorer asks four controls of its field view: zoom, a colour scale for each quantity, the mesh
on or off, and a framed opening view (the author's verdicts on the Qt shell). Read from the shipped
`webgui.js`, `webgui` serves two of them whole and the rest in part:

| Control | Served by `webgui` | How |
|---|---|---|
| Zoom | Yes | The mouse wheel and drag of the scene's orbit controls |
| The mesh on or off | Yes | The *Objects* folder has one check box each for *Surface*, *Wireframe* and *Edges* |
| A colour scale for each quantity | In part | One colour map per scene: *Colormap* sets its minimum, maximum and autoscale. A scene holds one quantity, so a scale for each quantity is one scene each; `gui/render.py` writes the range into the scene |
| A framed opening view | Through its settings | No control re-frames the scene, but the scene's `gui_settings.camera` sets the opening camera: the host page writes it from the map's close-up before the scene loads (WP5.21) |

The 200 ms line (WB-23) is not measured for the whole picture. On a container with no GPU, Mol* alone
needs about 800 ms to repaint a selection, and the front end's own share is 14 to 26 ms
(`docs/design/spike/report.md`). WP5.19's `.claude/scripts/gui/redraw.cjs` times a pick on the charge map. Headless
on 2WCD, the markers' paint took 297 ms median and 380 ms p95, of which the server took 167 / 243 ms, and Mol*'s second
frame 745 / 827 ms. The measurement on a GPU and the front end's fix go to a performance package (§8.2.42 AR7;
REV-258).

## Decision log

The design round's rulings, in the author's words where they gave them (§8.2.17 S21). The
organisation round ran on 25 October 2026 over four concept boards, C1 *model builder*, C2
*molecular workspace*, C3 *project and runs* and C4 *guided routes*, kept in
`docs/design/concepts/`; the author ruled for a hybrid in the round, the marks on the boards following later.
Each ruling was played back and confirmed. The look-and-feel round followed the same day over a
style tile of three directions, *instrument*, *notebook* and *molecular*, kept in `docs/design/style/`;
its tokens are `docs/design/tokens.css`. WB-29 came from the author's picks on the choice panels.
WB-30 to WB-32 come from the author's notes on the concept boards and the style tile, collected with
the verdicts on the mockups, where a note contradicting a ruling reopened it; played back, the author
restated them (§8.2.18 T8): "I think many of these should fall under user settings or even a "theme"
approach. The mouse wheel not changing a field was not a literal constraint, just an annoyance that we
should address in one way or another." WB-33 to WB-38 come from the third `/np-plan amend 5`, on 5 November 2026, after
the author's verdicts on WP5.08's frame (`docs/design/reviews/2026-11-05-frame.md`; §8.2.34). WB-39 comes from the
author's verdicts on WP5.16's Molecular drafts, collected on 11 November 2026. WB-54 to WB-63 come from WP5.22's design round on the tree of results, on 21 November 2026, over the
boards in `docs/design/concepts/tree/`, drawn on 2WCD's solved fields; each was played back and confirmed. WB-64 is the author's, given with
`/np-plan wp 8.04` on 6 December 2026, before the frame's design round. WB-65 to WB-72 come from the frame's design
round, WP8.04's, on 7 December 2026 (`docs/design/reviews/2026-12-07-wp8.04-frame.md`); each was played back, and the
author raised nothing on any but WB-69, whose architecture they ruled in the round's fourth call, after a survey of the options. WB-73 comes from K4's walk of the built frame against WCAG 2.2, on the same day (RUL-8.04-5). WB-74 is the author's answer at `/np-plan wp 8.05`, on 7 December 2026 (RUL-8.05-1). WB-75 to WB-77 are the author's answers at `/np-plan wp 8.06`, on 8 December 2026 (RUL-8.06-1 to RUL-8.06-3). WB-78 and WB-79 come from the author's verdicts on WP8.06's digest, collected on 9 December 2026 (`docs/design/reviews/2026-12-09-physics.md`).

| # | Question | Ruling (author's words) | Consequence |
|---|---|---|---|
| WB-01 | The organising principle | "Suites in a project": C3's project folder and run queue as the frame, the parts as suites inside it, each in C1's pattern of tool list, settings and live view, C4's routes over them | The workbench is neither one tab per pipeline stage nor one canvas; S2's "distinct tabs for each part of the workflow" becomes suites, and §8.1's Phase 5 row says so |
| WB-02 | How many top-level parts | Three parts and a run queue | *Molecular*, *Continuum* (geometry, mesh, physics) and *Analysis* (the results explorer). Running is not a part: a queue present in every suite, from whose entries convergence and the log open. Amended by WB-29: four suites, *Study* the fourth. Amended by WB-34: five suites, Physics the fifth |
| WB-03 | What is always on screen | The project browser, the changed-from-default marks and the run queue with its status; "there will likely be other useful things to keep on the screen, but this should grow naturally as the design gets clearer" | FR-25's switches stay visible as a count that opens their list (agenda point 10); the list of what is always on screen stays open to additions |
| WB-04 | Cases open at once, and comparison | Several open; a comparison is a saved document | A variant is derived from its parent and shown as a difference from it; a comparison is a project item pairing runs on one colour scale |
| WB-05 | Where the live views live | A canvas per suite; "for certain tools a custom view (or maybe overlay or popup) would be more convenient" | Molecular draws in 3D, Continuum in (r, z), Analysis fields and plots; a tool may bring its own view, overlay or popup |
| WB-06 | How a selection travels | "Explicit links", with S6's four pairs linked by default | A residue and the charge map, a geometry and its parameters, a field and its probes and cuts, a run and its result follow each other until unlinked; any other pairing is a link the user pins. S6 stands |
| WB-07 | How tools appear in a suite | A tool list beside the selected tool's settings; "the plumbing should be there for docking and modal editors if the tool calls for it" | v0.6 builds the list; the frame allows docked and modal tools later |
| WB-08 | Expert and guided use | One interface with routes | QR-10's guided run is a route through the suites, highlighting the next tool and filling defaults, left at any step; a value changed from its default is marked |
| WB-09 | How commands are reached | Menus, a command palette and keyboard shortcuts, and a ribbon: "the approach [taken] by AutoCAD is quite comprehensive. Let's focus on getting 1 up and running, while making sure the plumbing for 3 is there" | v0.6 builds the menus, the palette and the shortcuts, every command reachable by keyboard; the ribbon is a later addition the frame allows |
| WB-10 | A Python console for P1 | A later phase | The project folder stays plain files that scripts and notebooks read; the mockups show the console with a later-phase banner |
| WB-11 | Running, reuse and the library | One component per suite; a case references them; each suite builds its own, and the solve runs in a study. The author: "a single molecular suite output can be used for multiple continuum runs without recomputing. This alludes again to building a library of components that can be re-used" | A **molecular model** (the prepared structure, its ensemble and protonation) and a **continuum model** (the protein geometry, the region and the mesh) are named items of the project library, each built by its suite. A **study** (in its own suite, WB-29) pairs one of each, assembles the charge on the mesh and solves; the queue holds builds and studies, and a sweep may range over components. A case names its components and resolves at run time to one complete case file, written with the run's manifest, which the command line still runs (FR-25); the references are a case-schema change for a shell package after `v0.5.0` (S1). Amended by WB-34: a **physics model** is the third kind, and a study pairs one of each |
| WB-12 | Where a refusal shows | At the field, and in a problems list | A field refused at entry turns red with a message naming the rule, the value entered and the case path; a build refused later marks its queue entry and lists the refusal, which jumps to the tool and field |
| WB-13 | Who arranges the layout | A designed default per suite, saved | Panels resize and fold, and later dock (WB-07); the arrangement and the open cases are saved in the project file (S11), never in a case; *Reset layout* restores the default |
| WB-14 | Preparing a structure | "Prepare tool in v0.6"; asked against S4's "structure preparation stays out of the library until its phase", "Amend: in Phase 5" | Structure preparation becomes a Phase 5 library capability first, in `structure/` with its Tier 1 tests: the axis estimated, the chains chosen, and the flip and the membrane's place set by the user in the 3D view, with no rule specific to one pore. The Molecular suite's *Prepare* tool surfaces it in v0.6. §8.1's Phase 5 deliverable says so; the Phase 5 plan's packages follow at `/np-plan amend 5` |
| WB-15 | The author's unfinished notes on the contour and the region | "Region is separate" | Stages 1 to 4 fold into the protein geometry tool; the membrane and the reservoirs, stage 5's region, are a Continuum tool of their own |
| WB-16 | Where the physics and the conditions belong | "a hybrid is in order here, much like in COMSOL. The default BCs should be defined in the continuum model, with potential overrides in the study (e.g., for sweeping or ramping)" | The continuum model holds the physics defaults: the model, the electrolyte and the boundary conditions. A study overrides any of them, for a sweep or a ramp, and marks each override as it marks a switch. A study may also override any other value of the models it names; the Study suite offers the physics defaults first (§8.2.31 AG12). The library keeps each override as the case's `Case.overrides` and in the manifest beside the model's value, and an override moves only the stages that read it (FR-39; WP5.05). Amended by WB-34: the physics defaults are the physics model's, which a study overrides |
| WB-17 | References | COMSOL, ChimeraX and PyMOL, VS Code, AutoCAD and Fusion: "Given that the tool we are building will borrow features from all these tools, it makes sense that we borrow the looks/approach as well for [their] respective suites. The challenge will be to do this in a sleek, modern, and harmonized way" | Each suite borrows its idiom: ChimeraX's 3D view in Molecular, COMSOL's and AutoCAD's tree and graphics in Continuum, COMSOL's plot settings in Analysis, VS Code's palette and quiet chrome for the frame; one token set harmonises them |
| WB-18 | Density | Medium, adjustable | 13.5 px type and 30 px rows by default; a compact setting of 12.5 px and 26 px, saved per user. Amended by WB-31: tighter spacing |
| WB-19 | Theme and default | Both themes, following the system | Light and dark, both held to WCAG 2.2 AA; the default follows the operating system, with a switch |
| WB-20 | Accent and colour maps | One accent and semantic colours each with a glyph; "User-chosen maps" | One accent for selection, the primary action and focus; built, stale and refused in green, amber and red, each with a glyph and a word. viridis (cividis for colour-vision deficiency) and a diverging map centred on zero with its unit are the defaults, charge always opening diverging (VER-60); any Matplotlib map may be chosen per plot, rainbow included, and the plot records which |
| WB-21 | Type, numbers and units | One sans and monospace numbers | Inter, shipped with the application; numbers in tabular figures, a narrow no-break space before the SI unit with an engineering prefix (1.234 nS), scientific notation only where no prefix fits; sizes in rem with a 12 px floor |
| WB-22 | Icons | Icon with text; icon alone with a tooltip in dense toolbars | One open-source icon set across the suites; every icon-only control has an accessible name and names its shortcut |
| WB-23 | Motion | Functional only | Under 200 ms, none under reduced motion; a run shows "rung 7 of N", never a percentage the solver cannot report |
| WB-24 | Accessibility and the keyboard | WCAG 2.2 AA, full keyboard | Non-text contrast of controls, focus rings and colour bars included; a keyboard path for every canvas action, a residue picked from a list as on the canvas; the render check gains a non-text contrast measure. A quality requirement in the specification |
| WB-25 | Tone and glossary | Plain and precise, with a glossary | A refusal states the rule, the value entered, the case path and a remedy; each technical term links to one glossary. Amended by WB-72: each meaning is written once, in the program's list, and each term is marked where the workbench uses it |
| WB-26 | What the pictures are drawn on | Black for the 3D view, the theme for plots | The Molecular suite's 3D view is always near-black; (r, z) views and plots follow the theme and export on white; every colour bar is outlined at 3:1 so its low end never dissolves. Amended by WB-30: the 3D view's background is a user setting |
| WB-27 | The direction the tokens start from | The molecular direction, with instrument's dark theme | `docs/design/tokens.css` |
| WB-28 | The changed-from-default mark | Its own mark, on changed values only | A filled diamond in its own colour, never the accent, showing the default and a per-field reset; a study override (WB-16) an outlined diamond; the frame's count (WB-03) a button opening the list |
| WB-29 | Where studies are made | Its own suite. The author, picking on the choice panels (RE1): "Now that I see the organisation, I think 'Study' should be its own fully fledged suite next to Molecular, Continuum, and Analysis" | Four suites and a run queue: *Molecular*, *Continuum*, *Study* (pairing the models, the overrides, the sweep, the charge on the mesh, a run's progress) and *Analysis* (the results explorer and the comparisons). Amends WB-02 and WB-11; §8.1's Phase 5 row says so. Amended by WB-34: five suites, in two groups |
| WB-30 | The 3D view's background, reopening WB-26 | The author, marking the style tile's *molecular* direction: "Maybe the always black viewer is not needed, better to be user adjustable" | The Molecular suite's 3D view is near-black by default; the View tool sets it to near-black, the theme or white, saved per user, as part of the user's theme (§8.2.18 T8). The colour bars stay outlined at 3:1 on each |
| WB-31 | The spacing, reopening WB-18 | The author, on the same direction: "Spacings can be even tighter" | The default theme's gaps and padding tighten at both densities (`--gap` 6 px and `--pad` 8 px by default, 4 px and 6 px compact); the type and the row heights stay, the targets at least 24 px (WB-24). Spacing is a user setting of the theme (§8.2.18 T8); its tight value is `--gap` 4 px and `--pad` 5.3 px, 2.7 px and 4 px at compact density (`data-spacing="tight"` in `tokens.css`) |
| WB-32 | Hidden state | The author, marking the *model builder* board: "One of my major gripes with COMSOL though, is the sheer amount of "state" a GUI-based run has, and that everything is hidden in menu's or sub-menus, where an accidental click or scroll may invertedly change a settings" | Every setting of a tool is on its pane, never in a sub-menu; a setting is guarded against an accidental change, the means (the mouse wheel among them) left to the shell's package, the wheel rule "not a literal constraint" (§8.2.18 T8); every value away from its default is marked (WB-28) and counted (WB-03), and a study's overrides are listed with it (FR-34) |
| WB-33 | What the frame is built from | The author, asked whether the frame is rebuilt on the components NiceGUI ships through Quasar before the suites, after asking for "only long-term viable solutions and re-use of existing components/templates/frameworks where possible": "Rebuild on Quasar first" | §8.2.34 AJ1, for today's shell. On 4 December 2026 the author chose the rebuilt front end's kit, "Our own thin platform": its frame's controls are React Aria Components and its workspace Lumino's dock (RUL-P8.2-10) |
| WB-34 | Building against using, and where physics lives | The author, marking the suites: "I wonder if we need to make a further distinction in the suites between those that build components (molecular, continuum, physics), those that use components (study, analysis?)". Asked, the author chose physics as a reusable model, then five suites in two groups, and on its contents: "I think the physics suite should allow you to build/edit the actual equations, the effectively build the physics part. It should then allow for exposing certain relevant knobs and parameters to the other suites (like concentrations, bias voltage, etc). Kind of like in COMSOL, but with an extra "interface" layer to the other suites." Put back against S3 and S7: "Suite now, composer next" | §8.2.34 AJ2 to AJ4. Amended by WB-43: six suites, Meso second in the Build group |
| WB-35 | The "interface layer" between the suites | "Knobs first, rest reachable" | §8.2.34 AJ5 |
| WB-36 | Showing what changed, and the project's name | The author, marking the changed list: "Spacing seems very generous. How is this kind of change tracking typically done in programs like `nanopnp`?", and on the name: "looks like a menu item". Shown how VS Code, JetBrains and COMSOL do it: "Mark, filter and dense table" | §8.2.34 AJ7 |
| WB-37 | Which settings, where they are kept, when they apply | The author, marking the settings: "The settings window should have a navigation menu on the left, with search, and a settings panel on the right. Much like how this is done in Claude Code and other IDE editors. Further, we should discuss and brainstorm on which settings we should include, and how they are stored and applied." Asked: "One declared list, two scopes", with appearance and accessibility, keyboard and editing guards, runs and storage, and units and numbers, adding: "Compute settings, network settings, ... I think we need to do some research here." At WP5.15's plan, after a survey of COMSOL, ParaView, ChimeraX, VS Code and JupyterLab: compute settings with threads per solve, no network settings yet, and the larger list with the store's clean-up, as two actions | §8.2.34 AJ9; §8.2.38 AN1 to AN5 |
| WB-38 | How a suite is designed | The author, marking the charge screen: "Looks very rudimentary still. I think we need to discuss a bit on how the design and functionality can go hand in hand." Asked: "Prototype on 2WCD, then build" | §8.2.34 AJ8. A suite moved onto the rebuilt front end opens with no such round: it ends with a comparison digest, the new screen beside today's (RUL-P8.3-5), which asks whether the new screen is good, not whether it matches today's (WB-64) |
| WB-39 | The Molecular round: where a pane stands, the charge colours, the settings, the folded bar | The author, marking the Molecular drafts on 2WCD (`reviews/2026-11-11-molecular.md`): "Pane to the left. Consistency is key."; "in biochemistry, blue is positive and red is negative", and asked how far, "Everywhere, and choosable"; on the settings, "Window over the tool. When working, I don't want to navigate away from the tool to change a setting"; on a tool's two actions, "why not both side-by-side?"; on the folded bar, icons with state | Every tool's pane is on the left of its view. Charge and potential draw positive blue and negative red in the 3D view, on the maps and in the figures, the direction a setting (amends WB-20's diverging default). The settings open as a window over the open tool (amends WB-37's page). A tool's saving action and its build stand side by side. Folded, the activity bar and rail are a strip of the suites' icons, each with its state |
| WB-40 | The Molecular round's second marks: the stages, the word for a stopped build, a suite's icon, the membrane, a file picker | The author, marking the finished tools (`reviews/2026-11-12-molecular.md`): "the step cards should just be merged in with the tool menu items, including the progress bar"; of "refused" and "refusal", "it sounds forced", and asked for a word, "Blocked"; of the suite's page of links, asked what its icon opens, "The last tool"; "Perhaps we can put upper+lower leaflet, and make sure this is synced somehow with the continuum membrane position/thickness?", and asked how, "Draw the study's leaflets"; "I would like to add the browse button still here", and asked which, "Both" | Each tool in a suite's list is a card with the state of the stage it builds, that state's word and, while it builds, a thin moving bar along its foot; the pane has no stage bar. A build a check stops is *blocked*: the state's word, the card's title, "blocked by the axis check", and the problems list; a field it names reads "See the message above." (amends WB-20's and WB-12's word). A suite's icon opens the tool last used in it, its first the first time; a suite whose first tool has no page yet keeps its own page. Prepare draws the membrane's two leaflets, at the centre less and plus half the thickness of the first study that names the model, else the schema's defaults, names that study, and warns where the prepared registration residues sit off its centre; the continuum model stays the one place they are set. *Open structure…* takes a file from the system's own picker, copied into the project's inputs; the workbench's own browser, which returns a path, comes with the project dialogs (REV-235). A model read from a PQR file draws its atoms in View, coloured by their residues' charge |
| WB-41 | The Continuum round: one geometry tool, Region's domains, the mesh's parts, the tool list | The author, marking the Continuum drafts (`reviews/2026-11-12-continuum.md`): of Contour, "Can this not be merged with protein geometry?", and of its name, "Maybe this should be more general "Pore geometry"?", and asked, "Merge as Pore geometry"; of Region, "it should be expanded to allows visualisation and editing of ALL regions, including membrane and reservoirs [...] allow each domain to be selected separately", and asked how far now, "Domains now, CAD later"; of the sizes, "Let's brainstorm further on this", and of three drawn layouts preferred the tree, "I like this because it is also extensible"; of the tool list, "Maybe a more subtle approach with the Just the tool name on the left + status symbols/dots on the right? When selected, it should have a different background shading." | Continuum's tools are Pore geometry, Region and Mesh. Pore geometry builds stages 2 to 4, draws the maps and the outline, and edits the outline in its own pane (WB-15's fold, the contour with it); for a model that supplies its outline it draws and edits that one, its stage 2 to 4 values read-only. Region draws each domain as its own shape, the membrane stopping at the protein, and a domain picked brings its values to the pane; the CAD tooling comes with the sketcher (FR-42; REV-244). Mesh lists its parts as a tree, the domains and the boundaries, then the global size, each with the size it gets and its source; a part picked is drawn and opens its one field. A suite's tool list is a list of rows, not cards: the tool's name on the left, its state's glyph on the right with the word in its name and tooltip, the selected tool shaded, a building stage's bar along its row's foot (amends WB-40's card). Amended by WB-43: Pore geometry's maps and outline are Meso's Density and Outline, and Continuum's tools are Region and Mesh |
| WB-42 | The Physics round: the equations set as mathematics, the geometry under the boundaries, two plots, the status colours, plain words | The author, marking the Physics drafts (`reviews/2026-11-16-physics.md`): of Equations, "Can we write and render the equation with LaTeX (or a better equivalent)? Consistency is very important."; of Conditions, "I would not use the mesh for the BCs, but just the final geometry." and "Perhaps we can have a checkbox "Show mesh""; of Electrolyte, "Add second plot for wall distance (2 rows likely fits best)", and of four drawn axes, "B. is fine"; of a refusal, "Can we enforce simple sentences in ASD-STE100 language? For the colors: - if it is blocking --> red (=error), - if it is not blocking --> orange (=warning), - if it is informational --> blue (=info)", and asked, "Rewrite library texts now"; of *Expose*, asked, "Physics only, discuss the rest" | Every equation and boundary condition the workbench shows is LaTeX drawn by KaTeX, written whole with its corrections, and a table under it defines each symbol with its unit. Conditions draws stage 5's region with each boundary role along its named edges; *Show mesh* draws the stored mesh over it. Electrolyte draws two plots, one above the other: the factors against the concentration driver on a square-root axis, then against the distance to the wall. Status takes three colours, each with a glyph: red and ✕ for what blocks a run, the warning colour and ● for what does not, blue for information, a building stage's ● among it (amends WB-20). Messages, the library's refusals among them, follow ASD-STE100's writing rules (FR-35's NOTE). A physics model's exposed values are edited in Exposed values alone (REV-252) |
| WB-43 | The Study round: a bridge suite between Molecular and Continuum | The author, marking Charge on the mesh (`reviews/2026-11-18-study.md`): "Should this tool be part of the Study suite, or of the meso-scale suite? I'm not sure what it would be used for in the study... Let's discuss what the purpose and goals of this tool are, and take it from there."; asked, "With meso, I really meant a new suite that forms a (potentially bidirectional) bridge between the molecular and continuum suites. Another tool that could fit there is the contour creation tool. I want you to take a holistic look at the suites and their tools, and give me your opinion."; shown the view, "Yes, in its own package" | A bridge suite, in the Build group between Molecular and Continuum, holds *Density*, *Outline* (the outline's creation and edit, from Pore geometry) and *Charge map* (from Study's Charge on the mesh). Each pairs Mol* with the (r, z) view, linked both ways: a residue finds its patch, a point its residue, an edited outline the atoms it cuts. It adds no kind of model. It is built in a package of its own, with its own round; until then Charge on the mesh stays in Study (§8.2.42 AR8; REV-259). Amends WB-34 and WB-41 when it lands |
| WB-44 | Mol* beside an (r, z) view | "Mol* should definitely look at the side view, and likely even better a cross-section or a single sub-unit."; asked, "Both, a toolbar switch" | Mol* beside an (r, z) view opens side on, the near half of the pore cut away at the axis, so it shows the map's cut. A *One subunit* button in its toolbar shows chain A alone, and back |
| WB-45 | Where a run's convergence is drawn | Of the run unfolded in the queue: "I think the rungs plots need to move to a main window somehow. To be discussed how best to implement."; asked, "Runs tool's main view" | A run picked in Study › Runs, or opened from its queue line, draws its convergence across the main view, a running one updating; its rung table stands in the pane. The queue's line no longer unfolds to the plot (amends RE2) |
| WB-46 | Overview's case, the sweep's two modes, *New study* | Of Overview: "I would show only what is set, with the option to unfold to full."; of Sweep: "Can we implement two ways to run the sweep in case of multiple variables: 1) every combination possible 2) as a stepped list, where each variable must have a list of the same length (or a single value, and then it is kept constant)", and asked of its view, "A table in both modes"; of *New study*: "+ icon is sufficient." | Overview shows the values the models and the study set, with *Show the whole case* unfolding the resolved case. A sweep runs *Every combination* of its axes, or a *Stepped list* whose values step together, each a list of one length or one value held constant; its view is a table of points in both modes. *New study* is the + beside the study's select |
| WB-47 | A field's message, its text and a field of several boxes | Of REV-256's mockups: "Keep the "Today" variant for the Error, the Proposed for the box." | A field's message stays under its box (WB-12). The box's text is drawn at its label's size. A field of several boxes is one box with shaded rows, each row keeping its own changed mark, reset and default, the box a 3:1 edge (REV-256) |
| WB-48 | Where a molecular or continuum model's exposed values are chosen | Asked at the Study round (REV-252), "A list tool per suite" | Molecular and Continuum each have an Exposed values tool, as Physics has, with *Expose* at its head; no field carries an *Expose* checkbox |
| WB-49 | The Meso round: the charge map's range and dark middle, the structure's look, the overlay | The author, marking the Meso drafts (`reviews/2026-11-19-meso.md`): of Charge map, "Charges are barely visible on the map. Maybe needs adjustable ranges? On the structure: having some display options like molecular surface, sticks, spheres, etc. would be good. In cartoon mode, selecting a residue could change the style of the side-chain to sticks or spheres for example. Think about this yourself, and then give me options."; asked, "Clip, and let me change it" and "On all three Meso screens"; of a picked residue, "Solve this in a holistic way, offering the ability to change/configure the representations in a flexible way", then "A free list of layers"; of the dark theme, "middle on dark"; the other picks kept | Meso's charge map, the lattice and the deployed charge, opens its colour scale on the 99th percentile of the charge's size; a *Map range* field sets it, and the bar's ends read ≤ and ≥ where values pass them. On the dark theme the map's diverging scale runs through a dark middle. Each Meso tool sets how Mol* draws the structure (*Structure*: Cartoon, Ball and stick, Spheres, Surface), kept per tool for the window; a free list of the structure's layers, each with what it draws, its style, its colour and its opacity, comes in a package of its own (REV-265). The suite keeps its name, *Meso*, and the pair its width; the charge in 3D and its mean about the axis are kept (AT2); the residues stay a strip of buttons; the mesh's edges stay on; Outline gains no radius against z and no vertex list |
| WB-50 | The Analysis round: the 3D view, the map's outline, *Side by side*, the rebuild and the rungs | The author, marking the Analysis drafts (`reviews/2026-11-20-analysis.md`): of the 3D view, "1) map's scale 2) on 3) not sure I understand what you mean 4) background follows theme 5) Switch is fine, but it is a very large button now. I think for these kind of switches we need a more subtle, space-efficient solution.", and asked, "Open on the pore"; of the map, "No global percentile for now", asked, "Keep as built", and "Showing the outline can be an toggled option"; of *Side by side*, "Maybe this could also be made in a \"mirrored\" configuration, with one solution on the left (mirrored), and the other one on the right, all in the same plot."; of the rebuild, "Not sure what the value of this is", and asked, "Keep, as 'Solve again'"; of Runs' rungs, "The rung descriptions look like pieces of text, while it seems it may be better shown as a table?" | The explorer's field tile switches *Map* and *3D* with a small switch in its title bar, as Comparison's views do in its pane: the frame's switch at the heading's height. The 3D view opens on the map's colour range (a component's vector on the renderer's own; a comparison's pair on the side-by-side scale), handed to the renderer high to low where positive is blue, so its signs read as the map's (WB-39), with its wireframe, on the pore's close-up, *Whole domain* on request, its background the theme's. A map's scale keeps the 99th percentile of what the close-up draws (WB-49). An *Outline* option draws the fluid's boundary off the axis over a map. Comparison gains *Mirrored*: the two runs as one map, the first reflected about the axis, on one scale, the cut and the probes on both sides. A cleaned run offers *Solve again*, which says it takes as long as the first solve; its check speaks only when a number moved (QR-08). Runs' rungs are a table, *Rungs* (WB-52); a click places the cut or a probe to 0.01 nm |
| WB-51 | Analysis as an editable tree of results, and the charts' library | Of the explorer: "a lot of screen real-estate is being given to the \"Results\" explorer tool settings. This should be more efficiently organized. Perhaps a good way would be to organize the different views into an customizable editable tree, like it is done in COMSOL. Plots and graphs would be generated using different plotting tools (surface, scatters, etc) based on existing/newly defined variables/constants. This will likely need a new grilling and a dedicated WP."; of the probes, "Pane of their own, like in COMSOL."; of the quantities, "Make the QoIs which are shown customizable."; of uPlot, "Let's revisit the uplot choice, it seem to be rather limiting in capabilities. Given the scope of the kind of plots that we need create here, we should explore alternatives."; asked where, "New package, before speed", and which library, "Decide with the tree" | A design round puts the tree to the author, then a package of its own builds it after WP5.21 and before the performance package (WP5.24; both moved by §8.2.47 AW1, and Phase 8's since §8.2.53 BC7), which times the tree: groups of plots over a run's existing and newly defined variables and constants, probes in a pane of their own, the quantities shown chosen. The round chooses the chart library from the plot types the tree needs (AU1 restated there; NiceGUI ships Plotly and ECharts); WP5.21 ships its tiles and uPlot as they are (REV-268) |
| WB-52 | The workbench's wording | Of Runs: "\"Its rungs\" --> \"The rungs\": I would like to remove these kind of \"way-of-wording\" throughout the package (other example: \"What the model shows.\", \"Study's Runs starts one\"). Let's discuss how."; asked how, "Examples first"; marking the examples and the draft rule, "take" on each | The words follow five rules (*Look and feel*): plain noun phrases for titles, headings and labels; no "its" where the noun reads; no clause as a heading; a pointer is a link saying what to do there; short active sentences, ASD-STE100 for messages. The sixteen strings taken are applied in WP5.21 (*Rungs*, *Physics model*, *Boundary conditions*, …); the polish package (WP5.26, moved by §8.2.47 AW1, and Phase 8's since §8.2.53 BC7) sweeps every other screen's text by the rules, with a check (REV-269) |
| WB-53 | The Analysis round 2: the mesh view, the map drawn whole, the outline, charts above numbers | The author, marking the Analysis suite as it went to merge (`reviews/2026-11-20-analysis-2.md`): of the field tile, "The field should not be cut off within a small rectangle, but shown fully."; of the outline, "Outline line width is too thick. It should show the full outline."; of the cut, "Put graph at the top, values below."; of the 3D view, "This seems to be mesh and mesh Quality colouring, not 3D?" and "This is mesh view, not 3D?"; asked what the view should be, "Mesh now, 3D in tree" | A map is drawn over the whole domain, or a comparison's over the fluids' overlap, on the close-up's scale beneath the close-up, so the field fills the view past the pore; the view still opens on the pore. The outline is drawn 1 px wide with a 1 px halo, whole, to the domain's edge. The explorer's charts stand above its numbers: the field, the I–V, the axial cut, then the quantities. The view of the field on the solve's (r, z) mesh, drawn face-on by the renderer, is named *Mesh*, not *3D* (*Map · Mesh*; Comparison's *Mesh*). A true 3D view, the (r, z) field turned about the axis and cut open, is one of the plot types REV-268's design round puts to the author |
| WB-54 | The tree's branches | Asked how the Analysis suite's tree of results is organised, over boards T1 to T3 (`concepts/tree/`; `reviews/2026-11-21-tree.md`): "COMSOL's branches (T1)" | Analysis is one tool, the tree of results: *Data* (a run, a sweep's runs, a comparison of two runs, a revolution about the axis), *Definitions*, *Probes and cuts*, *Quantities* and *Plot groups*, each plot group naming its data. A comparison is a Data node, not a tool or a project item of its own (amends WB-04; FR-32), and the tree takes the tool list's place in Analysis (WB-07) Data's single run is reopened by the verdicts (REV-273). |
| WB-55 | Where the tree and its settings stand, and how many plot groups show | "One, or two side by side"; "Under the tree" | The selected plot group fills the view; *Split* pins a second beside it, such as a map and the line along its cut, so link 3 redraws in sight; the split is saved in the layout (WB-13). The tree and the selected node's settings stack in one 300 px column on the left of the view (WB-39) Reopened by the verdicts: an editor-like view area and a properties pane of its own (REV-273). Amended by WB-65: the view area's splits and tabs, the properties a pane of their own |
| WB-56 | The plot types | Over board P1: "Every type on P1" | A 2D group layers a surface, contours, arrows and the outline, and draws two runs mirrored, side by side or as their difference; a 1D group draws a line along a cut, a probe's value against a swept value (a point graph), or a quantity against a swept value as lines or markers; a 3D group turns the (r, z) field about the axis, a quarter cut away (WB-53). Each reads what the library samples, with its Tier 1 test (RSK-15). Streamlines come later |
| WB-57 | The chart library, its reach and the mesh view | Over boards L1 and L2: "Plotly"; of its reach, "Every plot and every map" (*against the recommendation*, every plot with the canvas kept for the editors), then asked which maps, "Every (r, z) view", and where, "All in WP5.22" (*against the recommendation*, each with the package that reworks it); of the mesh view, "A layer; webgui leaves" | Plotly (plotly.js 3.1.1, MIT, as NiceGUI ships it, unmodified; CON-09) draws every chart and every (r, z) view (until 6 December 2026; RUL-8.02-3 gives the (r, z) views to vtk.js, below): Analysis's tree, Electrolyte's two plots, Runs' convergence, Meso's Density, Outline with its editor and Charge map, Continuum's Region and Mesh, and Physics' Conditions. uPlot (restating AU1), the shell's canvas and NGSolve's `webgui` leave, so each kind of picture has one renderer (REV-137). Plotly's own toolbar is hidden for the workbench's (WB-24); a square-root axis is drawn as its root with ticks in its own units. *Show mesh* draws the solve's mesh over a 2D group, as WB-42's does. WP5.22 moves every view, with a round of verdicts on Meso, Continuum and Physics; WP5.24 times the 200 ms line on Plotly (WB-23). In the rebuilt front end Plotly comes from its own pinned release, inside a plugin, and no longer as NiceGUI ships it (RUL-P8.2-10). *Amended 6 December 2026 (RUL-8.02-3):* in the rebuilt front end vtk.js (`@kitware/vtk.js` 38.2.2, BSD-3-Clause, WebGL) draws every (r, z) view, the maps, meshes, drawings and the field turned about the axis, and the 3D views; Plotly keeps every plot of y against x; the `mesh3d` route and the project's own canvas are not adopted |
| WB-58 | Variables and constants | "A library list and expressions" | *Definitions* holds constants (a number with its unit) and variables, picked from a list the library registers (space charge, flow speed, each ion's current density) or typed as an expression of the fields, the constants, r, z and the run's quantities, parsed by the study variables' whitelist with units checked (AG2). The library evaluates a variable at each sampled point, each field read by its cell's P2 basis (REV-270); the shell computes nothing (QR-13; RSK-15) |
| WB-59 | The tables and the quantities shown | "Bottom panel tabs"; "Checked and ordered in the node" | *Probes*, *Quantities* and *Cut values* are tabs of the bottom panel beside the queue and the log (amends WB-02's panel); a probe's r or z typed in its row moves it on the map. The Quantities node lists every quantity a run records, each checked and ordered by drag or by keyboard, saved with the tree; a new tree shows the current, the conductance, the transport number, each ion's current and the bias |
| WB-60 | How the tree is saved | Asked of one file per plot group, "I option 2 more scalable?"; shown that the tree holds settings only, so either form loads at once, and that a file per group merges and copies better at the cost of a check across files, then asked again: "One results file per project" (*against the recommendation*, a results folder with a file per plot group) | One tree per project, in `results.yaml` (`nanopnp/results/v0.9`, the release that ships it: G6; §8.2.47 AW1; §8.2.49 AY1; §8.2.53 BC7) beside the project file: its Data, Definitions, Probes and cuts, Quantities and Plot groups. A project's `comparisons/` files are read once into its Data, and the folder goes (FR-32; F4) |
| WB-61 | The run a link opens, and the run shown | "Shown run becomes it"; "Newest, until a run is picked" | Link 4 opens a run as *Data › Shown run*: a done run's *Result*, a recorded run in Study › Runs and a point of the I–V each retarget it, and every plot group following it redraws. Shown run follows its study's newest run until a run is picked; *Follow newest* restores that Reopened by the verdicts: Data holds every run (REV-273). |
| WB-62 | The tree before the user builds one | "Defaults from what the run provides" | On first opening, `results.yaml` is written with *Shown run*, the study's sweep if any, and a plot group for each thing the run provides: the potential, each ion's concentration, the flow if solved, the line along the axis, and the I–V when the bias is swept; then the six quantities. The defaults follow what the model declares (AH1), never its name, so QR-10's route opens on a result |
| WB-63 | Two runs in one view, and a run's name | "Mirrored first, all three kept"; "A label, else by what differs" (*against the recommendation*, by what differs alone) | A 2D group over a comparison opens *Mirrored*: the first run reflected to r < 0, one scale, the cut and the probes on both halves; *Side by side* and *Difference* stay its other views. A Data node may carry a label the user types; otherwise a run is named by its study and the values it sets away from the study's own ("2wcd-charged, −50 mV"), told apart by its time where two are alike, the folder's digits in its tooltip and in *Open in Runs* |
| WB-64 | The reference for the rebuilt workbench's look | "today's workbench is not the reference for the rebuild's look. Where the move or the frame would reproduce a poorly designed part of it, do not copy it; the trials' screens (WP8.01, WP8.02) came much closer to the author's taste and are the better starting point. Neither binds the design: the frame's design round, and those of WP8.12 and WP8.18, stay free to explore new designs." | RUL-8.04-1. A row of this log binds a screen until a design round amends it, and the frame's round, the tree of results' and the composer's tool's may amend any row; a screen as today's shell draws it binds nothing. The frame's boards start from the trial's screens (`docs/design/trial/`). A moved suite's comparison digest (WB-38) asks whether the new screen is good: a difference from today's is no fault of the move for that alone |
| WB-65 | The frame's layout | The author, marking the frame's round (`reviews/2026-12-07-wp8.04-frame.md`): layout A "prefer" at 1440 and at 2560 wide; layouts B and C "reject" at both | The tree, the properties and the views side by side, the properties a pane of their own, as COMSOL's Model Builder, Settings and Graphics (REV-273's point 3). The view area is an editor's: splits resized either way, tabs in each, the active one outlined, in every suite (point 2; amends WB-55's one or two plot groups and its stack under the tree, and gives WB-13's docking). At 2560 the tree and the form keep their width and the views take the gain (point 4). A view keeps a strip of its own tools and a readout line, which read or act on the picture in place; what is saved with it stands in the form (point 5). Each tree row carries its kind's icon (point 6). B and C are removed before the frame is built |
| WB-66 | The frame's secondary screens | The same round: every board "prefer" as drawn, but the folded tree's "borrow" (WB-68) | The problems in one line per fault, with its cross and a linked label; the changed values as a list, a table beside it; the settings window with its nav, search and a keys list whose rows change, unbind or reset a chord (WB-37); the dialogs' recent projects, copy or link on import and the store's switch on export; the menus with their chords; the queue's states by glyph, word and colour; the palette's groups and recents; the help page in sections, its glossary searched; the start page and a suite not moved yet drawn in the view area (REV-235; REV-237) |
| WB-67 | Which form the properties pane shows | Asked what decides the form beside the tree in layout A: "The tree's selection, linked to the views (Recommended)" | The pane shows the form of the item selected in the tree. The selection and the views are linked both ways (S6): selecting a row brings its view forward where one is open, and a view made active selects its row. Settles REV-8.04-1's point 8 |
| WB-68 | What the folded tree keeps | Of the folded tree's board: "Not sure how scalable the folding would be though, once the proper tree is in place."; then asked which part to keep: "One mark per branch, named on hover (Recommended)" | Folded, the tree is a strip with one mark per branch, never per item, each with its count and a mark of its state, and the branch's name on hover: four marks for the models' tree, five or six for the tree of results (WB-54), however many items a project holds. A count is drawn unlike a state's mark. Settles REV-8.04-1's point 10 |
| WB-69 | Leaving the workbench without stopping it | Of the quit's board: "Maybe we can quit fully, but also temporarily \"disconnect\"? But then I suppose the state and store would need to live in another process that continuously runs (local or remote)."; then asked what to add: "A background server now" (*against the recommendation*); then, held at the round's third call for a survey of the options (VS Code Remote, Claude Code on WSL and in the cloud), asked which design it takes: "Local server, your SSH for others (Recommended)", and where: "In this package (Recommended)" | RUL-8.04-4. `nanopnp gui --detach` starts a server that outlives its terminal; `nanopnp gui` finds it by its file and opens it again as it was left, and `nanopnp gui --stop` ends it with its runs, as *Quit* in its page does, while closing the tab leaves it. It listens on its computer's loopback alone. Another computer reaches it through the user's own SSH, `ssh -L <port>:localhost:<port>`, or VS Code's port forwarding or WSL's `localhost`, which the workbench's guide names; no login, relay or wider listening is the workbench's own (ADR-004) |
| WB-70 | The suites' keys | Asked whether Ctrl+Alt with 1 to 6 and Ctrl+Alt+S, which are AltGr on many European keyboards, stay: "Keep them, never while typing (Recommended)" | The six suite keys and the one for Settings stay the defaults, and none fires while the focus is in a text field, so a character typed there with AltGr reaches the field. Each can be changed or unbound in Settings › Keys. Settles REV-8.04-1's point 5 and REV-236's chords |
| WB-71 | The first view of a project with none saved | Asked what the view area shows first when a project has no saved arrangement of views: "The suite's own default (Recommended)" | The suite opens on its own default views, those *Reset the layout* lays out for it (WB-13); with no project open, the start page. The plugins' table is a view opened from the menus or the palette, never the first. Settles REV-8.04-1's point 6 |
| WB-72 | Where the glossary's meanings are written | Asked whether the glossary can be generated from markers in the prose, as LaTeX's `\gls` does, and where each meaning is written once: "One list, terms marked on screen (Recommended)" | Each meaning is written once, in the program's list (`gui/web/glossary.py`), which the workbench serves and from which the documentation build renders this document's *Glossary*, the mesh sizes read from the code. Each technical term in the workbench's own words carries a marker, as `\gls` marks a use: it shows the term and links to its entry, and a marker naming no listed term fails the frame's test. The frame marks its own words; a suite marks its words when it moves (WP8.06 to WP8.10), through the plugin interface's marker. Settles REV-8.04-1's point 7 and REV-236's glossary |
| WB-73 | The frame in a narrow window | Asked, after the frame failed WCAG 2.2's 1.4.10 Reflow at 320 px (REV-8.04-4), how the workbench lays out in a narrow window: "Stack the frame below 960 px (Recommended)" | RUL-8.04-5. Under 960 CSS px the frame is one column: the title bar, wrapping; the suites' bar as a row; the project tree, folded or not; the properties; the view area at a height of its own; the bottom panel. The page scrolls down and nothing lies past its right edge; the side-by-side columns' separators are hidden there, the bottom panel's stays. At 960 px and over, WB-65's layout A holds |
| WB-74 | The cut's line dragged | Asked when a dragged cut's plot and its table of values redraw, during the drag or after it: "Follow while dragging (Recommended)" | RUL-8.05-1. In the rebuilt workbench a cut's line follows the pointer, and each plot and table that draws the cut redraws as it moves, one read of the server in flight at a time, about ten times a second without a graphics card; the position is saved when the pointer is released. The arrow keys and a typed value move the cut the same way, each step saved. Amends live link 3 (REV-267) |
| WB-75 | Where a suite's tools stand | Asked where a suite's tools stand in the rebuilt workbench: "Rows under the model in the tree (Recommended)" | RUL-8.06-1. Under each item of the shown suite's kind the tree has a row per tool of that suite; selecting one shows that tool's form alone and brings its views forward, and the item's own row stands for its first tool. A link to a field selects its tool's row. Refines WB-67: the pane shows the selected row's form |
| WB-76 | An exposed value's first name | Asked what an exposed value is first called: "Short name kept, label shown first (Recommended)" | RUL-8.06-2. The name stays its leaf, an identifier (§5.3.1); each list of exposed values shows the field's label first and the name beside it. Settles REV-262's first question |
| WB-77 | Exposed values' list and view | Asked how Exposed values shows its list: "Table in the view, list as one box (Recommended)" | RUL-8.06-3. The form lists the values as one box of shaded rows (WB-47), a row a value under its field's label with its name, *From*, *To* and *Stop exposing*; the view is a table of name, the model's value, unit and range. Settles REV-262's second question and WB-48's "the list as the Study suite shows it" |
| WB-78 | No identifier in what a user reads | Of the Physics screen: "The PHY and VER don't mean anything to the user. They can be used internally for development and can be present in comments, docstrings, and docs, they should never be included in direct user-facing strings!"; of the equations, a change of model and a problem's link, the same of *NUM* | The words' sixth rule. The equations name no clause and no verifying case; a message the workbench shows has its bracketed identifiers left out (`fields.plain`); a value the schema refuses is said as what it asks, as *Value > 0.* The library's messages in plain words, a case path as its label, are WP8.16's sweep (REV-8.06-1) |
| WB-79 | A form's layout | Of the Physics form: "Fill in fields, button etc should go next to their label (if possible)"; "Units should ideally move to the right hand side of the fill-in box."; "\"Reset\" should be a button (like a open circle with arrow symbol) in the same horizontal line as the text box."; "\"Stop exposing\" can be a symbol"; "The explanatory text should use the entire horizontal width, not just that of the label"; of the corrections, "The wrapping of the model name … makes the table use a lot of vertical whitespace."; of the tree's tool rows, "a shift to the right and/or the tree lines like before? Use your best judgement." | A field's label stands beside its control where the form is 220 px wide or more, its unit right of the box, its reset an icon (Lucide's RotateCcw) on the box's line, named in a tooltip; the words under them take the form's width. A table whose rows hold two fields or more lays each row out as a small form: its label beside its first field and its actions, its other fields after their columns' heads on a line that wraps; a row's sentences and its held reason, said once, take the table's width. A row's action may be an icon, a cross or a bin, named in a tooltip. A tool's row in the tree stands under its item's name, with a guide line from the item's icon |

## Glossary

The one glossary every technical term in the workbench links to (WB-25). Physics terms are the knowledge
base's and the specification's; these are the workbench's own. Each meaning is written once, in the program's
list, `gui/web/glossary.py` (WB-72), which the workbench serves and from which the documentation build renders
the table below; this source holds its pointer.

<!-- glossary: nanopnp.gui.web.glossary -->
