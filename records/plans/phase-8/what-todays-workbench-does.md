# WP8.13: what today's workbench does, line by line

**Status: written 16 December 2026 at `/np-plan wp 8.13`, at `f8714cb`, by Opus 5.5 at `xhigh` effort, and ruled
by the author the same day (RUL-8.13-1, RUL-8.13-2); each line is present, owned by a later package, restored by
WP8.13, kept by the author's ruling, or leaves with the shell. *Held by* names the rebuilt symbol or test holding
each present line, and the item building the rest; WP8.13's item 1 confirmed every present line at `6844f1c`, none
found absent, before anything was removed. Items 2 to 4 built the restored and kept lines, item 6 line 52 and item
9 removed the shell with lines 49 and 51, so each line's *Held by* now names what holds it. The close reports it (the Phase 8 plan's criterion 3 and its *End-of-phase
report*).** Planning, not requirements: `SPECIFICATION.md` governs.

One line per thing a user does in today's workbench (`nanopnp gui --classic`, `gui/web/*_tools.py`, `gui/web/frame.py`,
`gui/web/settings_page.py`). *Rebuilt* says where the rebuilt workbench does it. *Line* is **present**, **later**
(the package that owns it, by its own entry), **restored** (WP8.13 builds it, D1), **kept** (the author's ruling,
WP8.13 building it, D2 and D3), or **leaves** (it goes with the shell and nothing replaces it, by a ruling named).

> **Outcome — most tests named under *Held by* are component tests now.** WP0.1015 moved them to `web/tests/` under the
> same names, and the table still gives the browser file that held each one. Find a test by its name, in `tests/gui/`
> or `web/tests/`.

## The frame

| # | Today's workbench | Rebuilt | Line | Held by |
|---|---|---|---|---|
| 1 | New, open, import a case, export a project, from *File* and its dialogs | *File* menu, `app:new-project`, `app:open-project`, `app:import-case`, `app:export` | present | `TitleBar.tsx` (*File*); `test_gui_frame.py::test_ver102_h_…` opens import and export |
| 2 | Recent projects on the start page; the last project reopened at start | `Recent.tsx`; `open_last_project` | present | `web/src/frame/Recent.tsx`; `cli/workbench.py:_project_to_open(open_last=…)` |
| 3 | *Quit*, stopping the server and its solves | `app:quit`, the frame's `quit` write | present | `gui/workbench/frame.py:FrameSide.quit_workbench`; VER-78 (g) |
| 4 | A suite bar, each suite by a chord | The 52 px suite bar, each button named with its chord (WB-70, WB-103) | present | `test_gui_frame.py::test_ver102_q_at_1280_the_suite_bar_is_52_px_…` |
| 5 | The project tree, folded and unfolded | The tree, `app:toggle-rail` (WB-103) | present | `test_gui_frame.py::test_ver102_q_the_tree_folded_leaves_no_strip_…` |
| 6 | The command palette, finding every command and each setting | `app:palette` (VER-102 (r)) | present | `test_gui_frame.py::test_ver102_r_the_palette_lists_no_internal_command_and_finds_a_setting_…` |
| 7 | The bottom panel's queue, log, problems and changed values, and a status line | `BottomPanel.tsx`, `np-StatusLine` | present | `web/src/frame/BottomPanel.tsx`; `test_gui_frame.py::test_ver112_k_…` |
| 8 | Changed values as a list or a table, each reset or leading to its field | `ChangeList`, `ChangeTable`, `app:show-field` | present | `BottomPanel.tsx:ChangeList`, `ChangeTable`; `test_gui_frame.py::test_ver102_u_a_changed_values_reset_…`, `test_gui_frame.py::test_ver102_k_show_field_…` |
| 9 | Problems, each leading to its suite and field | VER-102 (d) | present | `test_gui_frame.py::test_ver102_d_the_refused_state_lists_its_refusal_…` |
| 10 | The layout reset; the layout kept per project | `workspace:reset-layout`; the project file's `workspace` | present | `test_gui_frame.py::test_ver102_c_splits_a_moved_tab_…`; `test_gui_frame.py::test_ver102_p_…` (`workspace:reset-layout`) |
| 11 | Help and the glossary | `Help.tsx` (WB-72) | present | `test_gui_frame.py::test_ver102_h_each_glossary_marker_…` |
| 12 | *About*: the version, the model in one line, "Open source under the BSD 3-Clause licence." | Help's *About* without the licence line | restored | `Help.tsx:About`; `test_gui_frame.py::test_ver102_w_about_says_the_licence` |
| 13 | A queue line's *Result* opening Analysis, and its run's convergence | WP8.10, WP8.12 | present | `test_gui_study.py::test_ver112_l_result_on_a_queue_line_…`; `test_ver108_h_…` |
| 14 | Two tabs on one server; a tab showing another project told to reload | REV-8.04-7 (VER-102 (i)) | present | `test_gui_frame.py::test_ver102_i_a_reset_from_a_tab_that_still_shows_the_first_project_…` |
| 15 | A suite not yet moved named, with `nanopnp gui --classic` to copy | `ViewArea.tsx:NotMoved`, shown where a suite has no tool loaded | restored (D1: says its plugin did not load) | `ViewArea.tsx:NoTools`; `test_gui_frame.py::test_ver102_w_a_suite_whose_plugin_did_not_load_…` |

## Settings

| # | Today's workbench | Rebuilt | Line | Held by |
|---|---|---|---|---|
| 16 | Sections, search, whose value (the user's or the project's), a reset per setting | `Settings.tsx`, `ScopeChoice` | present | `Settings.tsx:ScopeChoice`; `test_gui_frame.py::test_ver102_e_a_theme_chosen_…`; `test_gui_settings.py` |
| 17 | Theme (system, light, dark), density, spacing, motion, charge colours, 3D background | The same settings, read by `main.tsx` and the suites | present | `gui/web/settings.py:SETTINGS`; `main.tsx:applySettings`; `test_gui_molecular.py::test_ver106_l_…` |
| 18 | Shortcuts rebound, unbound and reset; a chord the browser keeps refused | `KeyList` (VER-102 (f)) | present | `Settings.tsx:KeyList`; `test_gui_frame.py::test_ver102_f_a_rebound_chord_…` |
| 19 | *Modified only*: the settings filtered to those set away from their defaults | None | restored (FR-34) | `Settings.tsx`'s *Modified only*; `test_gui_frame.py::test_ver102_w_modified_only_…` |
| 20 | A theme of the user's own: a shipped theme duplicated, each colour edited, saved per user (§8.2.33 AI1) | None: a user's theme name follows the system | kept (RUL-8.13-1) | `gui/web/theme.py`, `FrameSide`'s `theme`; `test_gui_frame.py::test_ver102_x_a_duplicated_themes_colour_…`, `test_gui_frame_side.py::test_ver102_x_…` |
| 21 | *The store*: its size and what the project keeps, *Remove the unused results…* and *Remove every result…* (§8.2.38 AN5) | None: the size cap alone | kept (RUL-8.13-2) | `FrameSide`'s `store`, `store-clean`; `test_gui_frame.py::test_ver102_y_the_stores_clean_ups_…`, `test_gui_frame_side.py::test_ver102_y_…` |

## Molecular, Meso, Continuum, Physics

| # | Today's workbench | Rebuilt | Line | Held by |
|---|---|---|---|---|
| 22 | Prepare structure: a file from the project's inputs, browsed or uploaded (64 MB), chains, symmetry; *Estimate*, *Flip*, the membrane, *Save prepared structure* | WP8.08 (VER-106) | present | `test_gui_molecular.py::test_ver106_c_…`, `test_ver106_b_…`, `test_ver106_i_…` |
| 23 | Ensemble: the trajectory, its frames and their overlay | WP8.08 | present | `gui/workbench/suites/molecular.py:MolecularSide._ensemble`; `test_ver106_a_…` |
| 24 | Protonation: pH, force field, titration; the groups table; *Find a residue*; a residue picked in 3D | WP8.08 (WB-90) | present | `test_gui_molecular.py::test_ver106_e_…`, `test_ver106_f_…`, `test_ver106_g_…` |
| 25 | Charge edit: edits staged, saved as a linked or a full-copy variant | WP8.08 | present | `test_gui_molecular.py::test_ver106_h_…` |
| 26 | View: representation, colour, the front half cut away, background, the charge bar | WP8.08 (WB-92) | present | `test_gui_molecular.py::test_ver106_l_…`, `test_ver106_m_…` |
| 27 | Exposed values in three suites: expose, label, range, stop | WP8.06 to WP8.08 (WB-48, WB-76, WB-77) | present | `test_ver106_j_…`, `test_ver105_h_…`, `test_ver104_i_…` (`test_gui_molecular.py`, `_continuum.py`, `_physics.py`) |
| 28 | A tool's build, cancel, state and progress; a check's refusal in the workbench's words | `ToolState` (WB-89, WB-91, WB-95) | present | `test_gui_frame.py::test_ver102_l_a_tool_row_shows_its_states_glyph_…`; `test_gui_continuum.py::test_ver105_j_…` |
| 29 | Density: the map, the residues nearest a clicked or typed point | WP8.09 | present | `test_gui_meso.py::test_ver107_e_…` |
| 30 | Outline: vertices chosen, dragged, inserted, deleted; *Seed from the map*; *Measure* and the residues across the outline; *Save edit…*, *Discard edit…*; *Undo*, *Redo* | WP8.09, WP8.22 (VER-107) | present | `test_gui_meso.py::test_ver107_i_…`, `test_ver107_j_…`, `test_ver107_k_…`; `test_gui_views_map.py::test_ver103_n_…` |
| 31 | Charge map: lattice or deployed charge, conservation, range, the charged residues, a residue picked, the 3D overlay, *One subunit* | WP8.09 (WB-94, WB-97) | present | `test_gui_meso.py::test_ver107_d_…`, `test_ver107_f_…`, `test_ver107_g_…`, `test_ver107_h_…` |
| 32 | Region: membrane, reservoir, exclusion offset; grips dragged or keyed; domains | WP8.07 (WB-87) | present | `test_gui_continuum.py::test_ver105_d_…`, `test_ver105_e_…` |
| 33 | Mesh: backend, size scale, part sizes; colour by material, SICN or gamma; histogram and band; element probe; the gate; built alone at a salt | WP8.07 (WB-88, WB-106) | present | `test_gui_continuum.py::test_ver105_f_…`, `test_ver105_g_…`, `test_ver105_c_…` |
| 34 | Equations: the terms rendered, those not in force, the symbols, the composer's note | WP8.06 | present | `test_gui_physics.py::test_ver104_g_…` |
| 35 | Equations: each term marked verified or unverified | None | later: WP8.27 (a term with no verifying case marked unverified) | WP8.27 |
| 36 | Electrolyte: file, species, concentrations, temperature, driver; two correction plots and a table | WP8.06 | present | `test_gui_physics.py::test_ver104_e_…` |
| 37 | Conditions: bias, ground, walls, solid permittivities; the boundary map, a role picked by click or keys, the mesh shown | WP8.06 | present | `test_gui_physics.py::test_ver104_f_…` |
| 38 | Variable names; the model shown in a study; a model's change undone | WP8.06 | present | `suites/physics.py`'s *Variable names* table; `test_gui_physics.py::test_ver104_h_…`, `test_ver104_c_…` |

## Study and Analysis

| # | Today's workbench | Rebuilt | Line | Held by |
|---|---|---|---|---|
| 39 | Overview: the models with *Open*, the physics, the conditions, the case and the whole case | WP8.10 | present | `test_gui_study.py::test_ver108_b_…` (three) |
| 40 | Study setup: models, outputs, continuation, *Values*, *More values*, *New variable* with its unit; the study as a Mermaid graph | WP8.10; the graph drawn by the workbench (WB-99) | present | `test_gui_study.py::test_ver108_c_…`, `test_ver108_d_…`, `test_ver108_e_…`, `test_ver108_f_…` |
| 41 | Sweep: axes, how rows combine, values, the points and their count | WP8.10 | present | `test_gui_study.py::test_ver108_g_…` |
| 42 | Runs: run, cancel, convergence per rung, the rungs, the runs, *Show result* | WP8.10 (WB-98) | present | `test_gui_study.py::test_ver108_h_…`, `test_ver108_i_…`, `test_ver108_j_…` |
| 43 | *New study* | VER-102 (p) | present | `test_gui_frame.py::test_ver102_p_the_plus_and_the_command_open_new_study` |
| 44 | Results explorer: a run's map, quantity, colour map, range, outline; the pore or the whole domain; the field on the mesh (*Mesh*, NGSolve's renderer) | Map plot groups with their layers and mesh, zoom and *Fit* (WP8.12; WB-57) | present | `test_gui_analysis.py::test_ver112_j_a_map_draws_its_surface_…`; `test_gui_views_map.py::test_ver103_b_…` |
| 45 | Probes and an axial cut, placed by a click or typed | *Probes and cuts*; the bottom panel's tables | present | `test_gui_analysis.py::test_ver112_k_a_probe_placed_…`, `test_ver112_k_a_probes_r_and_z_…` |
| 46 | The run's quantities, and the I–V with the run's conductance | *Quantities*; a `global` plot group | present | `test_gui_analysis.py::test_ver112_k_quantities_…`, `test_ver112_l_a_point_clicked_against_the_bias_…` |
| 47 | Comparison: difference, side by side, mirrored, mesh; one colour range; the cut's two series | A comparison entry and its map group (WB-63) | present | `test_gui_analysis.py::test_ver112_j_the_comparison_draws_mirrored_…` |
| 48 | *Solve again* where a run's solution left the store; Study's *Runs* where there is no run | WP8.12 (WP8.12's D12) | present | `gui/workbench/suites/analysis.py:AnalysisSide._solve_again` |
| 49 | A comparison made and changed as a file of its own (`Project.runs.new_comparison`, `set_comparison`) | An entry of `results.yaml` | leaves (RUL-8.11-1) | Gone at item 9; `states.py:legacy_comparison` writes one for VER-109's move |
| 50 | Plots: logarithmic and square-root axes, typed ranges, legend, readout, *Reset axes* | The plot view, *Fit* and a double click (WB-57, WB-85) | present | `test_gui_views_others.py::test_ver103_f_a_square_root_axis_…`, `test_ver103_u_…` |

## The command line

| # | Today's workbench | Rebuilt | Line | Held by |
|---|---|---|---|---|
| 51 | `nanopnp gui --classic`, which needs no built front end | `nanopnp gui`, which a release's wheel carries built | leaves (RUL-P8.3-1, RUL-P8.3-3) | Gone at item 9; `--classic` refused by the parser |
| 52 | `nanopnp gui --selftest` asking a server child for the field renderer | The same, for the rebuilt workbench's renderers (D6) | present | `selftest.py:_exercise_workbench`; `test_gui_selftest.py::test_ver43_…` |
