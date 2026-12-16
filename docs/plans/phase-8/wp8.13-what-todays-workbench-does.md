# WP8.13: what today's workbench does, line by line

**Status: written 16 December 2026 at `/np-plan wp 8.13`, at `f8714cb`, by Opus 5.5 at `xhigh` effort, and ruled
by the author the same day (RUL-8.13-1, RUL-8.13-2); each line is present, owned by a later package, restored by
WP8.13, kept by the author's ruling, or leaves with the shell. WP8.13's first item confirms it again before anything
is removed, and the close reports it (the Phase 8 plan's criterion 3 and its *End-of-phase report*).** Planning, not requirements: `SPECIFICATION.md` governs.

One line per thing a user does in today's workbench (`nanopnp gui --classic`, `gui/web/*_tools.py`, `gui/web/frame.py`,
`gui/web/settings_page.py`). *Rebuilt* says where the rebuilt workbench does it. *Line* is **present**, **later**
(the package that owns it, by its own entry), **restored** (WP8.13 builds it, D1), **kept** (the author's ruling,
WP8.13 building it, D2 and D3), or **leaves** (it goes with the shell and nothing replaces it, by a ruling named).

## The frame

| # | Today's workbench | Rebuilt | Line |
|---|---|---|---|
| 1 | New, open, import a case, export a project, from *File* and its dialogs | *File* menu, `app:new-project`, `app:open-project`, `app:import-case`, `app:export` | present |
| 2 | Recent projects on the start page; the last project reopened at start | `Recent.tsx`; `open_last_project` | present |
| 3 | *Quit*, stopping the server and its solves | `app:quit`, the frame's `quit` write | present |
| 4 | A suite bar, each suite by a chord | The 52 px suite bar, each button named with its chord (WB-70, WB-103) | present |
| 5 | The project tree, folded and unfolded | The tree, `app:toggle-rail` (WB-103) | present |
| 6 | The command palette, finding every command and each setting | `app:palette` (VER-102 (r)) | present |
| 7 | The bottom panel's queue, log, problems and changed values, and a status line | `BottomPanel.tsx`, `np-StatusLine` | present |
| 8 | Changed values as a list or a table, each reset or leading to its field | `ChangeList`, `ChangeTable`, `app:show-field` | present |
| 9 | Problems, each leading to its suite and field | VER-102 (d) | present |
| 10 | The layout reset; the layout kept per project | `workspace:reset-layout`; the project file's `workspace` | present |
| 11 | Help and the glossary | `Help.tsx` (WB-72) | present |
| 12 | *About*: the version, the model in one line, "Open source under the BSD 3-Clause licence." | Help's *About* without the licence line | restored |
| 13 | A queue line's *Result* opening Analysis, and its run's convergence | WP8.10, WP8.12 | present |
| 14 | Two tabs on one server; a tab showing another project told to reload | REV-8.04-7 (VER-102 (i)) | present |
| 15 | A suite not yet moved named, with `nanopnp gui --classic` to copy | `ViewArea.tsx:NotMoved`, shown where a suite has no tool loaded | restored (D1: says its plugin did not load) |

## Settings

| # | Today's workbench | Rebuilt | Line |
|---|---|---|---|
| 16 | Sections, search, whose value (the user's or the project's), a reset per setting | `Settings.tsx`, `ScopeChoice` | present |
| 17 | Theme (system, light, dark), density, spacing, motion, charge colours, 3D background | The same settings, read by `main.tsx` and the suites | present |
| 18 | Shortcuts rebound, unbound and reset; a chord the browser keeps refused | `KeyList` (VER-102 (f)) | present |
| 19 | *Modified only*: the settings filtered to those set away from their defaults | None | restored (FR-34) |
| 20 | A theme of the user's own: a shipped theme duplicated, each colour edited, saved per user (§8.2.33 AI1) | None: a user's theme name follows the system | kept (RUL-8.13-1) |
| 21 | *The store*: its size and what the project keeps, *Remove the unused results…* and *Remove every result…* (§8.2.38 AN5) | None: the size cap alone | kept (RUL-8.13-2) |

## Molecular, Meso, Continuum, Physics

| # | Today's workbench | Rebuilt | Line |
|---|---|---|---|
| 22 | Prepare structure: a file from the project's inputs, browsed or uploaded (64 MB), chains, symmetry; *Estimate*, *Flip*, the membrane, *Save prepared structure* | WP8.08 (VER-106) | present |
| 23 | Ensemble: the trajectory, its frames and their overlay | WP8.08 | present |
| 24 | Protonation: pH, force field, titration; the groups table; *Find a residue*; a residue picked in 3D | WP8.08 (WB-90) | present |
| 25 | Charge edit: edits staged, saved as a linked or a full-copy variant | WP8.08 | present |
| 26 | View: representation, colour, the front half cut away, background, the charge bar | WP8.08 (WB-92) | present |
| 27 | Exposed values in three suites: expose, label, range, stop | WP8.06 to WP8.08 (WB-48, WB-76, WB-77) | present |
| 28 | A tool's build, cancel, state and progress; a check's refusal in the workbench's words | `ToolState` (WB-89, WB-91, WB-95) | present |
| 29 | Density: the map, the residues nearest a clicked or typed point | WP8.09 | present |
| 30 | Outline: vertices chosen, dragged, inserted, deleted; *Seed from the map*; *Measure* and the residues across the outline; *Save edit…*, *Discard edit…*; *Undo*, *Redo* | WP8.09, WP8.22 (VER-107) | present |
| 31 | Charge map: lattice or deployed charge, conservation, range, the charged residues, a residue picked, the 3D overlay, *One subunit* | WP8.09 (WB-94, WB-97) | present |
| 32 | Region: membrane, reservoir, exclusion offset; grips dragged or keyed; domains | WP8.07 (WB-87) | present |
| 33 | Mesh: backend, size scale, part sizes; colour by material, SICN or gamma; histogram and band; element probe; the gate; built alone at a salt | WP8.07 (WB-88, WB-106) | present |
| 34 | Equations: the terms rendered, those not in force, the symbols, the composer's note | WP8.06 | present |
| 35 | Equations: each term marked verified or unverified | None | later: WP8.27 (a term with no verifying case marked unverified) |
| 36 | Electrolyte: file, species, concentrations, temperature, driver; two correction plots and a table | WP8.06 | present |
| 37 | Conditions: bias, ground, walls, solid permittivities; the boundary map, a role picked by click or keys, the mesh shown | WP8.06 | present |
| 38 | Variable names; the model shown in a study; a model's change undone | WP8.06 | present |

## Study and Analysis

| # | Today's workbench | Rebuilt | Line |
|---|---|---|---|
| 39 | Overview: the models with *Open*, the physics, the conditions, the case and the whole case | WP8.10 | present |
| 40 | Study setup: models, outputs, continuation, *Values*, *More values*, *New variable* with its unit; the study as a Mermaid graph | WP8.10; the graph drawn by the workbench (WB-99) | present |
| 41 | Sweep: axes, how rows combine, values, the points and their count | WP8.10 | present |
| 42 | Runs: run, cancel, convergence per rung, the rungs, the runs, *Show result* | WP8.10 (WB-98) | present |
| 43 | *New study* | VER-102 (p) | present |
| 44 | Results explorer: a run's map, quantity, colour map, range, outline; the pore or the whole domain; the field on the mesh (*Mesh*, NGSolve's renderer) | Map plot groups with their layers and mesh, zoom and *Fit* (WP8.12; WB-57) | present |
| 45 | Probes and an axial cut, placed by a click or typed | *Probes and cuts*; the bottom panel's tables | present |
| 46 | The run's quantities, and the I–V with the run's conductance | *Quantities*; a `global` plot group | present |
| 47 | Comparison: difference, side by side, mirrored, mesh; one colour range; the cut's two series | A comparison entry and its map group (WB-63) | present |
| 48 | *Solve again* where a run's solution left the store; Study's *Runs* where there is no run | WP8.12 (WP8.12's D12) | present |
| 49 | A comparison made and changed as a file of its own (`Project.runs.new_comparison`, `set_comparison`) | An entry of `results.yaml` | leaves (RUL-8.11-1) |
| 50 | Plots: logarithmic and square-root axes, typed ranges, legend, readout, *Reset axes* | The plot view, *Fit* and a double click (WB-57, WB-85) | present |

## The command line

| # | Today's workbench | Rebuilt | Line |
|---|---|---|---|
| 51 | `nanopnp gui --classic`, which needs no built front end | `nanopnp gui`, which a release's wheel carries built | leaves (RUL-P8.3-1, RUL-P8.3-3) |
| 52 | `nanopnp gui --selftest` asking a server child for the field renderer | The same, for the rebuilt workbench's renderers (D6) | present |
