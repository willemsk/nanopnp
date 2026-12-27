# Phase 8: the workbench audit's ledger

**Status: walked, 27 December 2026, by WP8.19, the close (criterion 14 of
[the plan](phase-8-the-workbench-rebuilt.md#verification)): every one of the 125 lines holds, two of them fixed by the
walk ([the walk](../../design/audit/wp8.19-ledger.md)). WP8.16 walked it first, on 24 December
([its walk](../../design/audit/wp8.16-ledger.md)). Written 13 December 2026 at `/np-plan amend 8` (RUL-P8.4-1 to
RUL-P8.4-13).**
Planning, not requirements: `SPECIFICATION.md` governs.

Every finding of [the audit of 13 December 2026](../../design/reviews/2026-12-13-workbench-audit.md) has one line,
numbered by the audit's section. *At `b4703a0`* is what three survey agents found when they checked the claim against
the code, confirmed by the planning session: **holds**, **partly** (the claim is narrower than written), **refuted**,
or **render** (a visual claim the code alone cannot settle). A refuted or partly holding claim keeps its line with the
work that still follows from it. *Package* is where it is built; a package marks its lines **fixed**, or **ruled** with
the ruling, before its merge. RUL-P8.4-12's corrections bind each line they name.

## §2 The rendered screens

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 2-1 | *Continuum* clips against the suite bar's edge | Render; the bar is 76 px | WP8.20 (WB-103, 52 px icons) | fixed |
| 2-2 | *From this computer…* overflows the properties pane | Partly: the buttons wrap, and the render touches the edge | WP8.20 | fixed |
| 2-3 | The palette clips its last group and lists internal commands | Holds for the commands; render for the clip | WP8.20 | fixed |
| 2-4 | Correction switches show on beside *none*, a note repeated under each, a blank chart | Partly: a held note per field, no muting | WP8.27: a section the model reads none of folds under one sentence, *Bulk* and *Wall* beside `none` are off and held, and the chart draws a correction not applied faded (D8; RUL-8.27-3; VER-118 (i), (o), (p)); REV-249's mark of a new model stays WP8.17's | fixed |
| 2-5 | A passed quality gate shows an info icon | Holds: `FormNote` has no `ok` tone | WP8.20 | fixed |
| 2-6 | Every tab title ends with its model's name | Holds: five plugins append it | WP8.20 | fixed |
| 2-7 | A plot stays white after a change to the dark theme | Refuted: `plot/view.ts` redraws on `theme` | WP8.21: a test pins it (RUL-P8.4-12) | fixed |
| 2-8 | Compact density ends the tables' truncation | A finding to keep, no fault | WP8.20, the tokens | fixed |
| 2-9 | Nine lint warnings of descending specificity in `frame.css` | Holds: nine | WP8.20; again WP8.16, with a lint rule that keeps it | fixed |

## §3 The shell, its layout and its fluency

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 3-1 | Wireframe A: the left chrome cut from 604 px | Holds: 76 + 240 + 4 + 280 + 4 px | WP8.20 (WB-103; criterion 15) | fixed |
| 3-2 | The properties pane folds; *Focus* mode; the view area kept at 420 px | Holds: no fold, no floor | WP8.20 | fixed |
| 3-3 | The 44 px folded strip repeats the suite bar | Partly: it shows four item kinds, not the suites | WP8.20 (WB-103) | fixed |
| 3-4 | One breadcrumb head; a sticky footer with the verdict and the primary action | Holds: three heads stacked | WP8.20 | fixed |
| 3-5 | `frame.css` honours the density and spacing tokens | Holds: five uses of the tokens | WP8.20, the main rows; WP8.16, the menus, the gaps and the paddings; WP8.19, those left in bars, forms and the guided route's card | fixed |
| 3-6 | Close-view, next group and tab-bar actions in the dock | Holds: none | WP8.20 (Ctrl+Alt+W, RUL-P8.4-12) | fixed |
| 3-7 | `dock.ts` patches Lumino's private members | Holds | WP8.20 (RUL-P8.2-9); a trial of Dockview to the re-plan note; the one member left is mended in Lumino's own code by a patch kept as a file, `web/patches/` (WP8.19's item 29; RUL-8.16-15; REV-8.16-3) | ruled |
| 3-8 | A hidden suite's views keep their graphics contexts | Holds | WP8.15 (WB-146; RUL-8.15-2), fixed: past eight graphics views, the hidden one shown longest ago gives up its context and is drawn again when shown (VER-124 (i), (j)) | fixed |
| 3-9 | Below 960 px a drawer rather than the stack | Holds: the stack | WP8.20 (WB-104) | fixed |
| 3-10 | An optional number cannot be cleared | Holds | WP8.20 | fixed |
| 3-11 | Enter then leaving a box writes twice; Escape does not revert | Holds | WP8.20 | fixed |
| 3-12 | A field's label is not tied to its box | Holds | WP8.20 | fixed |
| 3-13 | *Changed only* drops tables; an empty pane's check ignores tables, notes and actions | Holds | WP8.20 | fixed |
| 3-14 | The palette's internal commands, areas, clipping and settings' keywords | Holds; only `app:ask` falls under Help | WP8.20; the areas of two later commands, WP8.16 | fixed |
| 3-15 | A dialog does not submit on Enter | Holds | WP8.20 | fixed |
| 3-16 | No pending state, no upload progress, repeated element ids | Holds | WP8.20 (RUL-P8.4-15) | fixed |
| 3-17 | Reduced motion ignored, settings applied at every change, a stale title bar, unguarded splits, no scope toggle | Holds | WP8.20; a table's chevron, WP8.19 | fixed |
| 3-18 | Undo and redo | Partly: Meso's outline has buttons | WP8.22 (WB-107) | fixed |
| 3-19 | Scientific notation and units typed in a number box | Partly: `1e-6` is blocked while typing; no units | WP8.20, read by the server (RUL-P8.4-12) | fixed |
| 3-20 | A reset needs no dialog once undo exists | Holds | WP8.22 (RUL-8.22-2) | fixed |
| 3-21 | A lost event stream is not said, and nothing is read again on its return | Holds | WP8.20 | fixed |
| 3-22 | Reads have no generation guard; a write is read twice | Holds | WP8.20 | fixed |
| 3-23 | The tree reads each item's states apart at every topic | Holds | WP8.20 | fixed |
| 3-24 | A model's creation, clone, rename and deletion in the tree | Holds: absent | WP8.20 | fixed |
| 3-25 | An edit runs the problems' walk three times and the changes' twice | Holds | WP8.20 | fixed |
| 3-26 | `Opened.switch` unlocked; one queue across projects | Holds | WP8.20 (REV-8.07-2) | fixed |
| 3-27 | The bottom panel's progress bars, several jobs, clearing, cancelling, retrying, a searchable log | Holds: absent | WP8.20 | fixed |

## §4.1 Molecular

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.1-1 | Prepare's view ignores its draft | Holds | WP8.14 (REV-243) | fixed |
| 4.1-2 | A trajectory scrubber with the frames' RMSD in Ensemble | Holds: absent | WP8.14 | fixed |
| 4.1-3 | Charge edit's residue found by typing; the net charge's change across the copies | Holds: a flat choice | WP8.14 | fixed |
| 4.1-4 | A curve of the net charge against pH; the pKa spread over frames | Holds: frame 0 alone | WP8.14 (PHY-16 step 3's NOTE; RUL-P8.4-9) | fixed |
| 4.1-5 | A drop zone on an empty molecule; a fetch by PDB ID | Holds: neither exists | WP8.14 (WB-109) | fixed |
| 4.1-6 | A `.pdb.gz` or `.cif.gz` draws nothing | Holds; any `*.gz` is admitted too | WP8.14 | fixed |
| 4.1-7 | The trajectory has no file picker | Holds | WP8.14 | fixed |
| 4.1-8 | The molecule's text is rebuilt and hashed at every read | Holds | WP8.15, fixed: the text, its format and its stamp are kept by the structure's hash and frame (VER-124 (d)) | fixed |
| 4.1-9 | `pane()` writes state on a read | Holds | WP8.14 | fixed |
| 4.1-10 | Save in the footer; the cut and representation on the strip; the PQR note repeated; the wording | Partly: the PQR wording repeats across notes | WP8.14 (the footer by WP8.20, *Save prepared structure* in it by WP8.16, RUL-8.16-14; the representation the layer list's, D12) | fixed |

## §4.2 Meso

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.2-1 | Ctrl+Z and Ctrl+Shift+Z in the outline editor | Partly: the buttons exist | WP8.26, through WP8.22: Ctrl+Z and Ctrl+Shift+Z on the focused map, and *Undo* and *Redo* on its strip (VER-117 (k)) | fixed |
| 4.2-2 | A click on empty canvas moves the chosen vertex | Refuted as a fault: WCAG 2.2 2.5.7's path | WP8.21, a *Move* mode (WB-105) | fixed |
| 4.2-3 | Box selection, smoothing, a snap, a vertex table, *Zoom to* | Holds: absent | WP8.26: Shift and a click or a drag, *Smooth*, *Snap to isolevel*, *Align r* and *Align z*, *Vertices*, *Zoom to* (D2 to D8; VER-117 (a) to (g), (k) to (m)) | fixed |
| 4.2-4 | Vertex marks of a fixed size | Holds | WP8.26: sized to the loop's edges on screen, 2 to 5 px (D11; VER-117 (m)) | fixed |
| 4.2-5 | The vertex tools mixed with *Save* and *Discard* | Holds | WP8.26: the tools are icons on the map's strip (D6; RUL-8.26-2) | fixed |
| 4.2-6 | Charge map's probe, its local charge density and ranked residues | Holds: no probe | WP8.26: `ResidueCharges.probe`, *Residues at the probe* (D9; RUL-8.26-3; VER-117 (e), (h), (n)) | fixed |
| 4.2-7 | The molecule's camera on a picked residue | Holds: absent | WP8.26: *Focus picked*, WP8.21's, checked in Meso (D1; VER-117 (n)) | fixed |
| 4.2-8 | A live preview of the isolevel's contour | Holds: absent | WP8.26, drawn by the server (RUL-P8.4-12): `isolines` at each written level (D10; VER-117 (i), (o)) | fixed |
| 4.2-9 | A pick or a probe sends the grid again | Partly: the conversion is cached, the transfer is not | WP8.15, fixed: a grid that the page holds is named by its key and not sent (VER-124 (a), (b)) | fixed |
| 4.2-10 | Overlay's Reset never shows | Holds | WP8.26 (D12; VER-117 (j), (o)) | fixed |
| 4.2-11 | A probe at negative r moves to positive r | Holds | WP8.26 (D12; VER-117 (e), (h)) | fixed |
| 4.2-12 | No progress or Cancel for the deployed charge | Holds | WP8.26: four steps said, *Cancel drawing* (D12; VER-117 (j), (o)) | fixed |
| 4.2-13 | *stages 2 to 4*, *Stage 4's checks*, *Picture*, *Legs* | Holds | WP8.26 (D12; VER-117 (j)) | fixed |

## §4.3 Continuum

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.3-1 | *Mesh quality* beside *Mesh*, its histogram always, a bar that picks, the worst elements, a wireframe switch | Partly for the tab; holds for the rest | WP8.27: *Mesh quality* under *Mesh* in every colouring, a bar that picks, *Worst elements* and their *Zoom to*, the strip's *Edges* (D2, D3; VER-118 (a), (c), (n)) | fixed |
| 4.3-2 | A mark on the mesh sends every triangle again | Holds: `mesh_held` unused | WP8.15 (criterion 16), fixed: a probe on 108,052 triangles sends 1,159 bytes and no array twice, and `mesh_held` is gone (VER-124 (a) to (c)) | fixed |
| 4.3-3 | Old vtk.js objects are not deleted | Holds | WP8.15, fixed: a layer read again unchanged keeps its objects, and a replaced one's are deleted (VER-124 (g)) | fixed |
| 4.3-4 | The probe's `clear` write is never called | Holds | WP8.21 | fixed |
| 4.3-5 | A grip for the membrane's centre, *Fit region*, a grip's label and value, a picked domain | Holds; partly for *Fit* | WP8.27: the grip *Membrane centre*, *Zoom to* › *Whole region* and *Pore*, each grip's text naming its place and value, the picked domain's own section (D4; VER-118 (d), (n); VER-105 (e)) | fixed |
| 4.3-6 | *Mesh parts* in one table | Holds: three | WP8.27 (WB-106): one table, its groups folding rows (D5; VER-118 (e), (n)) | fixed |
| 4.3-7 | A passed gate in green | Holds | WP8.20 | fixed |
| 4.3-8 | Whether `gmsh` is installed | Holds: not said | WP8.27: `gmsh` held with "Not installed. Install the gmsh extra.", nothing imported (D5; VER-118 (e)) | fixed |
| 4.3-9 | *Built over* | Holds | WP8.27: it reads *Molecular model*, its help saying a study names its own (D5) | fixed |

## §4.4 Physics

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.4-1 | Equations marks no unverified term, though `kernel.md` asks it | Holds | WP8.27: `EquationBlock.unverified` and *Unverified* beside the block's title, *Terms not verified* for a term with no display record (D14; VER-118 (m), (p)); the chips that switch a term WP8.18, as its round ruled them (WB-156, WB-157; VER-129) | fixed |
| 4.4-2 | The electrolyte's parameter file picked, or cloned and edited | Holds: a choice | WP8.27: the shipped sets and the project's own, *From this computer…*, *Clone*, and the own set's *Text*, each save a step (D6, D7; RUL-8.27-2; VER-118 (g), (o)) | fixed |
| 4.4-3 | Its species' parameters summarised; presets | Holds: absent | WP8.27: the folding table *Parameter set*, *All corrections* and *No corrections* (D9; VER-118 (h)) | fixed |
| 4.4-4 | Controls a model does not read, muted | Partly: held notes, no muting | WP8.27, as 2-4 (D8; RUL-8.27-3; VER-118 (i)); REV-249 stays WP8.17's | fixed |
| 4.4-5 | The wall factor drawn before a concentration | Holds | WP8.27 (PHY-10; RUL-P8.4-12): the lower graph draws f^w alone, with or without a concentration (D10; VER-118 (b), (i)) | fixed |
| 4.4-6 | A click on a boundary or a solid domain of *Conditions* | Partly: cis and trans mark the row, regions send nothing | WP8.27: each part with a value shows its field, a solid its permittivity (D11; VER-118 (j), (o), (p)) | fixed |
| 4.4-7 | *Variable names* emptied by an unrelated error | Partly | WP8.27: the fields read from the model where the study does not resolve, with *Unit* and a vector's components (D12; VER-118 (k)) | fixed |
| 4.4-8 | *The study uses this model.* | Holds | WP8.27: the note is gone (D13) | fixed |
| 4.4-9 | One-sided bounds in *Exposing*; five units | Holds, by design | WP8.27: an end typed alone is written alone, each unit its field's symbol (D13; §5.3.1's NOTE; VER-118 (l)) | fixed |
| 4.4-10 | Picks shared by every tab | Holds | WP8.27: *Shown in*, the pick and *Show mesh* held per browser tab, `Context.tab` (D13; VER-118 (l)) | fixed |

## §4.5 Study

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.5-1 | Each ended point's record read three times a tick | Holds | WP8.28: each `run.json` read once while its file stands, kept by its time, size and inode (D6; VER-121 (e); REV-8.10-5) | fixed |
| 4.5-2 | *Runs* filtered, sorted, virtualised, sweeps grouped | Holds; partly for the grouping | WP8.28: a filter box, a window of rows above 200, and a row per sweep that opens to its points (RUL-P8.4-16; D3, D5; VER-103 (z), VER-121 (d), (i)) | fixed |
| 4.5-3 | Sweeps lost at a restart | Holds | WP8.28: each sweep's folder listed from disk with its points' states and numbers (RUL-P8.4-16; D4; VER-121 (a), (d)) | fixed |
| 4.5-4 | Repaints throttled, the live region quiet | Holds | WP8.28: a live run's views read at most every 500 ms, its progress and the queue's counts not said while it moves (D7; VER-102 (o), VER-103 (z), VER-121 (k)) | fixed |
| 4.5-5 | *Cancel sweep*, *Retry failed*, a manifest's inspector, *Diff two runs* | Holds: absent | WP8.28: *Cancel sweep…*, *Retry failed* and *Run the rest* on a picked sweep, *Manifest* and *Differences* as tabs of Runs (RUL-8.28-1, RUL-8.28-2; WB-140, WB-141; VER-121 (f), (g), (j)) | fixed |
| 4.5-6 | The graph's states, a model swapped, *Clone study*, its routing, *Outputs*, a pre-flight summary | Holds; partly for *Outputs* | WP8.32 for the states, as the map narrowed to one study, the swap, as *Change…*, and *Clone study*; WP8.28 for *Outputs*, a checkbox per output, and the pre-flight summary, *Before the run* (RUL-8.28-3; WB-142; VER-108 (c), VER-121 (h), (l)); the routing ruled away, the map drawing no line (WB-138; RUL-P8.6-4) | fixed |
| 4.5-7 | Generators, Latin hypercube and Sobol samples, a CSV of points | Holds: absent | WP8.29: steps by a recipe, a seeded sample and a CSV of points, in the sweep file, on the command line and in Sweep (RUL-P8.4-12, RUL-8.29-1, RUL-8.29-2; D2 to D5; WB-144; VER-123 (a) to (d), (j)) | fixed |
| 4.5-8 | The axis's origin, the workers, a point's warm start | Partly | WP8.29: *Origin* on each axis, *Plan*'s *Solves at once* and *Points*' *Start*; `sweep plan` prints each axis's origin (D6, D9; VER-108 (g), VER-123 (j), (k)) | fixed |
| 4.5-9 | A wall-time estimate | Holds: absent | WP8.29: one figure with its basis, from recorded stage times, in `sweep plan` and in *Plan* (RUL-8.29-3; D7; WB-145; VER-123 (f), (g)) | fixed |
| 4.5-10 | A Slurm or shell array script | Holds: absent; `sweep run --index` exists | WP8.29: `nanopnp sweep script` for Slurm or the shell, and *Write cluster script* in Sweep (RUL-P8.4-12; D8; VER-123 (h), (l)) | fixed |

## §4.6 The shared views

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 4.6-1 | The value under the pointer on a map | Partly: r and z alone | WP8.21, read from the server; Analysis's maps, WP8.16 (RUL-8.16-13) | fixed |
| 4.6-2 | A ruler | Holds: absent | WP8.21, read from the server | fixed |
| 4.6-3 | Colour controls and a log scale on every layer | Holds: surfaces alone | WP8.21 (REV-8.07-1) | fixed |
| 4.6-4 | A pan by the middle button | Holds | WP8.21 | fixed |
| 4.6-5 | A legend fixed at 120 px | Holds | WP8.21 | fixed |
| 4.6-6 | A grid drawn as quads; arrays made per triangle | Holds | WP8.15, fixed: a grid is an image of one texel a cell, and no loop makes an array for each element (VER-124 (g), (h)) | fixed |
| 4.6-7 | vtk.js objects never deleted | Holds | WP8.15, fixed with 4.3-3, the revolved view's too (VER-124 (g)) | fixed |
| 4.6-8 | The molecule's camera resets at every look change | Holds | WP8.21 (criterion 16) | fixed |
| 4.6-9 | Camera presets, one strip of switches, an empty state | Holds | WP8.21 | fixed |
| 4.6-10 | A plot's zoom, pan and legend toggling | Partly: zoom off, hover on | WP8.21 (WB-85; REV-8.06-2) | fixed |
| 4.6-11 | A table's sorting, tabular figures and kept scroll | Holds; render for the scroll | WP8.21 | fixed |
| 4.6-12 | Empty strips shown | Holds | WP8.21 | fixed |
| 4.6-13 | Cameras linked between two views | Holds: absent | WP8.21 | fixed |
| 4.6-14 | *Copy CSV*, *Copy LaTeX* and *Save PNG* | Holds: absent | WP8.21 | fixed |

## §5 Analysis

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 5-1 | Keep the mirrored comparison, the close-up and the persisted tree | Holds in today's workbench | WP8.12 (WB-50, WB-53, WB-54 to WB-63): *Mirrored* first, each map opening on the pore's close-up (`pore_window`), the tree kept in `results.yaml` | fixed |
| 5-2 | Wireframe B | A board for the round | WP8.12's design round (decision 10): marked prefer; layout B opens, tiles one command away (WB-113; RUL-8.12-4) | ruled |
| 5-3 | *Data* grouped by run, sweep, comparison, revolution and dataset; no current–voltage line across unrelated runs | Holds: today's merges them | WP8.12 (REV-273's point 1; grouped by study, WB-115), fixed: a `global` group joins one sweep's points, a study's runs markers (VER-112 (g)); WP8.24, fixed: a `dataset` entry, a measured CSV mapped by its headers into SI and drawn in a `global` group as markers with error bars, and a `set` of runs (VER-114 (f) to (h), (k)) | fixed |
| 5-4 | A plot group for every registered output | Ruled (WB-62) | WP8.12: the defaults by the model's declared outputs (VER-112 (b)) | fixed |
| 5-5 | Arrows; the revolution with a quarter cut away | Ruled (WB-56) | WP8.12: `field_arrows`, `views:revolved` through 270° (VER-112 (c), (d), (j)) | fixed |
| 5-6 | Streamlines by RK4 | Partly: a matplotlib panel alone | WP8.24 (WB-56 amended; criterion 18), fixed: `post/streamlines.py:trace`, RK4 in arc length with each step checked against two half steps, a map's layer `streamlines` (VER-114 (a), (k)) | fixed |
| 5-7 | A log or symmetric-log colour scale | Partly: a matplotlib panel alone | WP8.21 | fixed |
| 5-8 | Radial cuts; a cut between two points | Holds for radial (`radial_cutline`); absent for two points | WP8.12, fixed: a cut on either axis, its `line` group (VER-112 (f)); WP8.24, fixed: a cut between two points, `Cut.axis` `points` with `ends_nm`, typed in its form or dragged on a map (VER-114 (b), (k)) | fixed |
| 5-9 | Averages and integrals over a cross-section | Refuted: none exist | WP8.24 (criterion 18), fixed: `post/sections.py:section_values`, the `section` group, and the current through sections between the membrane's faces alone (VER-114 (c), (d); RUL-8.24-2) | fixed |
| 5-10 | A sweep scrubber on a locked scale | Holds: absent | WP8.12: the scrubber in the strip and the form, on the group's or the sweep's joint range (VER-112 (g)) | fixed |
| 5-11 | Sets of N runs overlaid; relative differences; a strip of the quantities' differences | Holds: absent | WP8.24, fixed: a `set` entry drawn as a series per run, a map's `relative` view with its floor, and `api.results.quantity_differences` tabled in a comparison's form (VER-114 (e), (k)) | fixed |
| 5-12 | What differs between two runs | Partly: naming by difference is ruled | WP8.12 (WB-63), fixed: `api.results.differences` names a comparison (VER-112 (e)); *Diff two runs* WP8.28, Runs' tab *Differences* (WB-141; VER-121 (g), (j)) | fixed |
| 5-13 | Experimental data from a CSV, units, error bars, residuals | Holds: absent | WP8.24 (criterion 18), fixed: `post/datasets.py` reads a CSV's columns by header in SI, refusing a unit of another dimension; error bars; residuals with RMSE, MAE, the largest and χ² under a `global` group (VER-114 (f), (g), (k)) | fixed |
| 5-14 | A figure's export with its sizes and the manifest's hashes; data as CSV, NPZ or VTU | Partly: the command line writes figures | WP8.24, fixed: `Project.results.export_figure` (PDF, SVG or PNG, 85 or 175 mm, 300 or 600 dpi, each drawn run's hashes in the metadata) and `export_data` (CSV, NPZ or VTU), *Export* in each group's form, `nanopnp project figure` and `data` (VER-114 (i), (j); RUL-8.24-3) | fixed |
| 5-15 | *Copy Python* | Holds: absent | WP8.25, fixed: *Copy Python* in the *Export* of each plot group but a 3D revolution's, which refuses it in plain words (WP8.16), and `analysis:copy-python`, the script of `ProjectResults.script` reading the group by its id through `ProjectResults.data` and `export_figure` (VER-115 (a), (m); RUL-8.25-1, RUL-8.25-2) | fixed |

## §6 The platform

| # | Finding | At `b4703a0` | Package | Status |
|---|---|---|---|---|
| 6-1 | Suites and item kinds registered, not listed | Holds: eight lists | WP8.23 (criterion 19), fixed: `workbench_plugin`'s `suites` and `kinds`, the page drawing the bar, *Go* and the tree's branches from the listing alone; a plugin's items are project files (VER-113 (a) to (f), VER-101 (i) to (m)) | fixed |
| 6-2 | A plugin's queue jobs, stream, uploads, settings and glossary | Holds: four things handed | WP8.23, fixed: `Context.queue`, `Context.send` and `server.stream`, multipart uploads of any size, `settings=` and `terms=`, and `holders=` (VER-113 (d), (g) to (j)) | fixed |
| 6-3 | Bottom-panel tabs, menus, an event bus, tab titles, form fields; `Command.group`'s `view` | Holds | WP8.23, fixed: `bottom.register`, `Command.menu` and `Command.items`, `bus`, `views.retitle`, the five fields; `Command.group` removed (VER-101 (k) to (m)) | fixed |
| 6-4 | Physics models by modality; a typed workflow graph across scales; trajectory datasets | Outside v1 (N2, N3, N6) | [The re-plan note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-1) | ruled |
| 6-5 | *Study › Optimise*, inverse design | Not in v1's plan | [The re-plan note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-1) | ruled |
| 6-6 | Notebooks opened in Marimo, a watcher of files | Holds: absent | WP8.25 (WB-108; criterion 20), fixed: *Open in Marimo* saving `notebooks/<group>.py` by `ProjectResults.notebook` and serving it by one loopback `marimo edit` per project with a token off its command line; `follow.Follow` naming another process's change within `FOLLOW_S`, 1 s, and none twice (VER-115 (b) to (e), (k), (m); WB-121, WB-122) | fixed |
| 6-7 | A console in the bottom panel, in a process of its own | Holds: absent | WP8.25 (WB-108; criterion 20), fixed: the plugin `console`, its tab last in every suite, one process per project spawned at the first source, IPython's shell where the `console` extra installs it and a plain prompt otherwise (VER-115 (f) to (j), (l); WB-123; RUL-8.25-3) | fixed |
| 6-8 | Lumino against Dockview | RSK-20 open | [The re-plan note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-1, RUL-P8.4-12) | ruled |
