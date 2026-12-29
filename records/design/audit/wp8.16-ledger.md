# The workbench audit's ledger, walked

WP8.16's item 25 (D9; RUL-P8.4-1; the Phase 8 plan's criterion 14), on 24 December 2026. Each of the 125 lines of
[the ledger](../../plans/phase-8/audit-ledger.md) was read against the code: the symbol and the test that its *Package*
cell names exist, and do what the line says. Four workers read a group of sections each, at commit `d240834`, and changed
nothing. Every line that they found not to hold, or to hold in part, was read again in the code before it was fixed. The
line numbers below are that commit's. A test named here was located, and where its body mattered read; the push gate and
CI run them.

| Result | Lines |
|---|---|
| Holds | 114 |
| Holds, by a ruling that takes the place of a fix | 4 |
| Fixed here | 6: 2-9, 3-5, 3-14, 4.1-10, 4.6-1 and 5-15 |
| Ruled here | 1: 3-7 |

Items 29 to 32 of the plan landed after the walk and change none of the seven. No line is left open: 3-7's later work is
REV-8.16-3. In the paths, `suites/`, `gui/web/` and `views/` are short for `src/nanopnp/gui/workbench/suites/`,
`src/nanopnp/gui/web/` and `web/plugins/views/` where no other folder stands before them.

## §2 The rendered screens

| # | Finding | Result | What was read |
|---|---|---|---|
| 2-1 | *Continuum* clips against the suite bar's edge | holds | `.np-Frame` 52 px column, web/src/frame/frame.css:49; `ActivityBar` (icons alone, title in tooltip), web/src/frame/ActivityBar.tsx:64; `test_ver102_q_at_1280_the_suite_bar_is_52_px_and_the_views_keep_760_px`, web/tests/frame/layout.test.ts:62 |
| 2-2 | *From this computer…* overflows the properties pane | holds | `FileControl`, web/src/frame/Form.tsx:151; `.np-File` wraps, frame.css:701; one button a line under 280 px, frame.css:2988. No test measures the overflow; the line names none |
| 2-3 | The palette clips its last group and lists internal commands | holds | hidden commands left out, web/src/frame/Palette.tsx:74 and `hidden: true` in commands.ts; `.np-Palette` scrolls as a whole, frame.css:933, search sticky, frame.css:1008; `test_ver102_r_the_palette_lists_no_internal_command_and_finds_a_setting_by_a_keyword`, web/tests/frame/robust.test.ts:234 |
| 2-4 | Correction switches show on beside *none*, a note repeated under each, a blank chart | holds | `folding`, src/nanopnp/gui/workbench/suites/physics.py:632; `field` draws Bulk and Wall beside `none` off and held (same file, `"The correction is none"`); muted curves, gui/web/plane.py:1750 and web/plugins/views/plot/view.ts:319; a held reason is said once a form, `FormView`, Form.tsx; `test_ver118_i_*` tests/tier1/gui/test_gui_physics_side.py:657-757, `test_ver118_o_*` web/tests/suites/physics.test.ts:549, `test_ver118_p_a_muted_series_*` web/tests/views/plot.test.ts:178 |
| 2-5 | A passed quality gate shows an info icon | holds | `TONES.ok` (check mark, "Passed"), web/src/frame/FormNote.tsx:8; `--ok` colour, frame.css:2351; gate note `tone="ok"`, gui/workbench/suites/continuum.py:781 |
| 2-6 | Every tab title ends with its model's name | holds | `relabel`, web/src/platform/workspace.ts:217; `test_ver102_q_a_tab_names_no_item_while_one_items_views_are_open_and_each_its_own_after`, layout.test.ts:364 |
| 2-7 | A plot stays white after a change to the dark theme | holds | `workbench.state.on("theme", () => draw())`, web/plugins/views/plot/view.ts:990; `test_ver103_u_after_the_dark_theme_the_plot_draws_on_the_dark_canvas`, web/tests/views/plot.test.ts:403 |
| 2-8 | Compact density ends the tables' truncation | holds | compact tokens, docs/design/tokens.css:87; set on the root, web/src/main.tsx:87; table cells pad by `var(--pad)`, web/plugins/views/table/view.ts:72. A finding to keep: the end of truncation itself is a visual claim and was not measured again |
| 2-9 | Nine lint warnings of descending specificity in `frame.css` | fixed here | It held 14 warnings, two of them from `a3e05f9`, and the plugins' style sheets 12 more. The rules are reordered, and `web/biome.json` makes `noDescendingSpecificity` an error over every style sheet, so CI keeps it. |

## §3 The shell, its layout and its fluency

| # | Finding | Result | What was read |
|---|---|---|---|
| 3-1 | Wireframe A: the left chrome cut from 604 px | holds | grid of frame.css:49 (52 px bar, defaults 188 and 230 px in store.ts:294-296); `drawnWidths`, web/src/frame/App.tsx:49; layout.test.ts:62 |
| 3-2 | The properties pane folds; *Focus* mode; the view area kept at 420 px | holds | `app:toggle-properties`, commands.ts:689; `app:focus`, commands.ts:701; `VIEWS_MIN_PX = 420` and `drawnWidths`, App.tsx:29-58; `test_ver102_q_focus_gives_the_views_1200_px_*`, layout.test.ts:69, and `..._the_properties_fold_and_unfold_and_hold_one_head`, :108. No test drags a pane against the 420 px floor |
| 3-3 | The 44 px folded strip repeats the suite bar | holds | no `FoldedRail` left in web/src; counts and marks on the suite icons, ActivityBar.tsx:64; `test_ver102_q_the_tree_folded_leaves_no_strip_and_four_suites_name_its_counts`, layout.test.ts:88 |
| 3-4 | One breadcrumb head; a sticky footer with the verdict and the primary action | holds | one head `item > tool`, Properties.tsx:415; `Footer`, Properties.tsx:285; `.np-Footer` sticky, frame.css:199; layout.test.ts:108, :132, :156 |
| 3-5 | `frame.css` honours the density and spacing tokens | fixed here | The main rows followed the tokens, and about 140 gaps, paddings and heights were literal. The rows of the menus and of the settings' list, and the gaps and paddings of the bars, forms, lists, tables and dialogs, now follow `--row`, `--gap` and `--pad`, each with its medium value as before. A tab, an option and a palette's line keep 24 px. Kept literal: the start page's margins, the tree's indents, which its guide lines are drawn by, a box's own padding, which its width in figures counts, the gap between radio choices, which keeps their targets apart, and gaps of 1 to 3 px. |
| 3-6 | Close-view, next group and tab-bar actions in the dock | holds | `workspace:close-view` (Ctrl+Alt+W) commands.ts:858, `next-group` (Ctrl+Alt+G), tab bar menu in ViewArea.tsx:105-170; `test_ver102_q_close_view_*`, `next_group_*`, `a_tab_bars_menu_*`, layout.test.ts:304-362 |
| 3-7 | `dock.ts` patches Lumino's private members | ruled here | The author keeps the repair of a drag in a scrolled bar as a named exception (RUL-8.16-15): `PressedTabBar` in `web/src/platform/dock.ts` corrects Lumino's private `_dragData`, held by VER-121 (j). REV-8.16-3 holds what a chore needs to draft the patch file and the pull request to Lumino. The knowledge note says so. |
| 3-8 | A hidden suite's views keep their graphics contexts | holds | `GRAPHICS_KEPT = 8` and `budget`, workspace.ts:37 and :197; `rest`/`wake` in map, revolved and molecule views; `test_ver124_i_of_nine_graphics_views_*`, web/tests/frame/graphics.test.ts:50; `test_ver124_j_*`, web/tests/views/map.test.ts:516, revolved.test.ts:109, molecule.test.ts:129 |
| 3-9 | Below 960 px a drawer rather than the stack | holds | `DRAWER_WIDTHS`, App.tsx:61; `test_ver102_q_at_900_the_drawer_*` and `..._at_700_the_frame_stacks_with_no_drawer`, layout.test.ts:177, :207 |
| 3-10 | An optional number cannot be cleared | holds | `done` in the text control sends null for an emptied number, Form.tsx:722; `test_ver102_r_an_optional_number_emptied_is_removed`, robust.test.ts:198 |
| 3-11 | Enter then leaving a box writes twice; Escape does not revert | holds | `sent` ref and the Escape branch, Form.tsx:722-745; `test_ver102_r_enter_then_leaving_the_box_writes_once_and_escape_restores_it`, robust.test.ts:212 |
| 3-12 | A field's label is not tied to its box | holds | `htmlFor={boxId}`, Form.tsx:888 (grouped kinds named by their group); `test_ver102_r_a_fields_label_focuses_its_box`, robust.test.ts:227 |
| 3-13 | *Changed only* drops tables; an empty pane's check ignores tables, notes and actions | holds | `changedFields` keeps tables with a changed row, web/src/frame/ChangedOnly.tsx:17; the empty check counts fields, tables, notes and actions, Properties.tsx:150-155. No test of the filtered form was found; the line names none |
| 3-14 | The palette's internal commands, areas, clipping and settings' keywords | fixed here | `app:open-library` stands under *Project* and `app:back` under *Go to a suite*. VER-102 (r) holds that none of the frame's commands stands under *Plugins*. |
| 3-15 | A dialog does not submit on Enter | holds | `Ask` is a form with a submit button, web/src/frame/Dialogs.tsx:166; `test_ver102_r_a_dialog_submits_on_enter`, robust.test.ts:249 |
| 3-16 | No pending state, no upload progress, repeated element ids | holds | `Actions` pending (`isPending`) and ids by `useId`, Form.tsx:1021; upload share and *Cancel* in `FileControl`, Form.tsx:151; RUL-P8.4-15's two ways both offered; `test_ver102_m_a_file_from_this_computer_*`, form.test.ts:292 |
| 3-17 | Reduced motion ignored, settings applied at every change, a stale title bar, unguarded splits, no scope toggle | holds | reduced motion, frame.css:2920 and `data-motion` (main.tsx:89), Mol* camera moves `MOVE_MS = 0`; settings applied only on their change, main.tsx:148; `TitleBar` redraws, TitleBar.tsx:97; splits `enabled: canSplit`, commands.ts WORKSPACE; `ScopeChoice`, Settings.tsx:87 |
| 3-18 | Undo and redo | holds | `History.undo`/`redo`, src/nanopnp/gui/workbench/history.py:418; `app:undo`, `app:redo`; web/tests/frame/undo.test.ts `test_ver102_t_*`; tests/tier1/gui/test_gui_history.py `test_ver111_*` |
| 3-19 | Scientific notation and units typed in a number box | holds | text box with `inputMode="decimal"`, Form.tsx:748; server reads it, `number_typed`, gui/workbench/suites/served.py:371; `test_ver102_r_numbers_typed_with_a_power_or_a_unit_*`, robust.test.ts:187; `test_ver110_c_a_number_typed_with_its_unit_*`, tests/tier1/sweep/test_variables.py:360 |
| 3-20 | A reset needs no dialog once undo exists | holds | *Stop exposing*, *Remove variable*, *Remove axis*, *Discard edit* carry no `confirm`; *Reset layout* and *Cancel all* still ask (commands.ts, BottomPanel.tsx); `test_ver102_u_a_forms_reset_writes_at_once_and_ctrl_z_puts_the_value_back`, undo.test.ts:206 |
| 3-21 | A lost event stream is not said, and nothing is read again on its return | holds | `listen`, web/src/platform/server.ts:172: says the loss, reopens a closed source, runs every topic; `test_ver102_r_a_cut_stream_is_said_and_once_it_reopens_each_topic_is_read_again`, tests/gui/frame/test_gui_frame_robust.py:53 |
| 3-22 | Reads have no generation guard; a write is read twice | holds | `latest` generation guard, web/src/frame/store.ts:406; `live` flag and one re-read in `useToolForm`, served.ts:132; `test_ver102_r_a_served_write_reads_its_form_once_*`, robust.test.ts:68 |
| 3-23 | The tree reads each item's states apart at every topic | holds | `readsOf`/`useToolStates`, web/src/frame/RowStates.tsx:42: one `states` read a plugin for every item; robust.test.ts:68 |
| 3-24 | A model's creation, clone, rename and deletion in the tree | holds | *Clone*, *Rename*, *Delete* menu, web/src/frame/Rail.tsx:98-100, and *New*; robust.test.ts:104-180; `test_ver102_r_a_models_writes_answer_the_item_*`, tests/tier1/gui/test_gui_frame_side.py |
| 3-25 | An edit runs the problems' walk three times and the changes' twice | holds | `FrameSide._once`, gui/workbench/frame.py:600; `test_ver110_e_one_write_walks_the_problems_once_and_lists_the_changes_once`, test_gui_frame_side.py:183 |
| 3-26 | `Opened.switch` unlocked; one queue across projects | holds | `Opened.switch` under `_lock`, a queue per project, gui/workbench/opened.py:87; `test_ver110_d_each_project_keeps_its_queue_and_solves_at_once_caps_them_together`, test_gui_frame_side.py:54 |
| 3-27 | The bottom panel's progress bars, several jobs, clearing, cancelling, retrying, a searchable log | holds | `Progress`, web/src/frame/BottomPanel.tsx:141; *Clear finished*, *Cancel all*, per-entry stop or drop, *Retry* (:288), *Find in the log* and copy (:387); `FrameSide.retry`; `test_ver110_f_*`, test_gui_frame_side.py:234 |

## §4.1 Molecular

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.1-1 | Prepare's view ignores its draft | holds | suites/molecular.py:423 `placed`, scene():344 reads the draft for `part=orientation`; gui/web/molecular.py:623 `draft_placement`; web/plugins/molecular/index.ts VIEWS.prepare. test_ver116_j (run), web test_ver116_s_a_typed_tilt (run) |
| 4.1-2 | A trajectory scrubber with the frames' RMSD in Ensemble | holds | suites/molecular.py:1702 `_ensemble` (slider `look.frame`), :730 `rmsd` (a point picks its frame, write `frame`); Form.tsx:530 slider. test_ver116_k_frames_rmsd_... |
| 4.1-3 | Charge edit's residue found by typing; the net charge's change across the copies | holds | suites/molecular.py `_edit` (`edit.residue` search=True), :1949 `net_change`; gui/web/molview.py:272 `net_changes`; Form.tsx:622 `SearchControl`. test_ver116_l_charge_edit_..., web test_ver116_s_residue_typed_into_... |
| 4.1-4 | A curve of the net charge against pH; the pKa spread over frames | holds | suites/molecular.py:623 `titration`, :559 `groups` (Lowest and Highest pKa); gui/web/molview.py:347 `titration_states`; RUL-P8.4-9 exists. test_ver116_m_... (two) |
| 4.1-5 | A drop zone on an empty molecule; a fetch by PDB ID | holds | suites/molecular.py:501 `drop`, :1123 `_fetch` (offered only with the setting on); views/molecule/view.ts:1100 drop handler. test_ver116_h_the_first_file_dropped_..., test_ver116_n_the_fetch_... |
| 4.1-6 | A `.pdb.gz` or `.cif.gz` draws nothing | holds | gui/web/molecular.py:65 `STRUCTURE_SUFFIXES`; gui/web/molview.py:531 `_read_source` unzips; `_named` refuses any other .gz. test_ver116_h_a_gz_of_no_structure_suffix_... |
| 4.1-7 | The trajectory has no file picker | holds | suites/molecular.py `_Form.field` gives TRAJECTORY kind "file"; :1056 `_take`; Form.tsx:151 `FileControl`. test_ver116_h_a_trajectory_sent_... |
| 4.1-8 | The molecule's text is rebuilt and hashed at every read | holds | gui/web/molview.py:420 `_kept_text`, keyed by artefact hash and frame, or by file stat. test_ver124_d (run) |
| 4.1-9 | `pane()` writes state on a read | holds | suites/molecular.py:311 `pane` writes no look; the tool is held by `shown`. test_ver116_p_no_read_... (run). `draft()` still fills its own cache from the record on a read; it holds no user value |
| 4.1-10 | Save in the footer; the cut and representation on the strip; the PQR note repeated; the wording | fixed here | The rest of the line held. *Save prepared structure* now stands beside *Build* in the footer (RUL-8.16-14; WB-103; VER-102 (q)): `Action.beside`, `footerOf` in `web/src/frame/Properties.tsx`. |

## §4.2 Meso

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.2-1 | Ctrl+Z and Ctrl+Shift+Z in the outline editor | holds | views/map/gestures.ts:164 leaves Ctrl chords to the page's undo; suites/meso.py:150 `OUTLINE_TOOLS` has undo and redo. web test_ver117_k_..._ctrl_z (run) |
| 4.2-2 | A click on empty canvas moves the chosen vertex | holds | views/map/view.ts:1464 Move mode, :1479 a click with no mode moves nothing. web test_ver117_k_move_... |
| 4.2-3 | Box selection, smoothing, a snap, a vertex table, *Zoom to* | holds | views/map/view.ts:1517, :1525 Shift span and box; suites/meso.py:1150 `_reshape` (smooth, snap, align), :609 `vertices`, :879 `paste`; gui/web/meso.py:844 `places` (Zoom to). test_ver117_f_*, _g_*, web test_ver117_k, _l, _m |
| 4.2-4 | Vertex marks of a fixed size | holds | views/map/furniture.ts:68 `vertexHalf`, :116-117 2 to 5 px. web test_ver117_m_..._squares_follow_the_edges |
| 4.2-5 | The vertex tools mixed with *Save* and *Discard* | holds | suites/meso.py:150 tools on the strip; `editing()` keeps Measure, Discard, Save in the form; RUL-8.26-2 exists. web test_ver117_k_each_reshaping_tool_... |
| 4.2-6 | Charge map's probe, its local charge density and ranked residues | holds | src/nanopnp/plot/data.py:718 `ResidueCharges.probe`; gui/web/meso.py:1303 `_probe_rows` ("Residues at the probe"); suites/meso.py marks say the density; RUL-8.26-3 exists. test_ver117_h_*, _n_* |
| 4.2-7 | The molecule's camera on a picked residue | holds | views/molecule/view.ts:972 `focusPicked`, :1050 "Focus picked". web test_ver117_n_focus_picked_... |
| 4.2-8 | A live preview of the isolevel's contour | holds | gui/web/meso.py:1177 `isolevel_lines` (`geometry/contour.py:419 isolines`), drawn under the outline for each written level. test_ver117_i_the_isolevel_line_..., web test_ver117_o_a_typed_isolevel_... |
| 4.2-9 | A pick or a probe sends the grid again | holds | web/src/platform/server.ts:241 `arrays(..., held)` names the keys held. test_ver124_a, _b |
| 4.2-10 | Overlay's Reset never shows | holds | suites/meso.py:1928 `overlay` gives `changed` and `resets`. test_ver117_j_a_typed_overlay_level_reads_changed, web test_ver117_o_reset_shows_... |
| 4.2-11 | A probe at negative r moves to positive r | holds | suites/meso.py:702 `probe` holds r as placed; `ResidueCharges.probe` reads \|r\|. test_ver117_h_densitys_probe_at_negative_x_* |
| 4.2-12 | No progress or Cancel for the deployed charge | holds | gui/render.py:113 `RENDER_STEPS` (four); suites/meso.py:1895 `drawing`, :1870 and :1036 Cancel drawing. test_ver117_j_* (test_meso_charge.py), web test_ver117_o_cancel_drawing_... |
| 4.2-13 | *stages 2 to 4*, *Stage 4's checks*, *Picture*, *Legs* | holds | suites/meso.py:1490 label "Map", :1791 "Conservation checks"; "stages 2 to 4" remains in docstrings only. test_ver117_j_* |

## §4.3 Continuum

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.3-1 | *Mesh quality* beside *Mesh*, its histogram always, a bar that picks, the worst elements, a wireframe switch | holds | web/plugins/continuum/index.ts VIEWS.mesh (plot "down"); gui/web/plane.py:973 `quality_chart` whatever the colouring, :1091 `mesh_worst`; suites/continuum.py:302 `quality` picks `band`, :257 places and Edges chooser, :1048 `worst`. test_ver118_quality_chart_..., web test_ver118_n_* |
| 4.3-2 | A mark on the mesh sends every triangle again | holds | no `mesh_held` in src/ or web/; suites/continuum.py:462 a probe names `MARKS_TOPIC` alone. web test_ver124_c_a_probe_reads_the_marks_alone_... |
| 4.3-3 | Old vtk.js objects are not deleted | holds | views/stage.ts:91 `drop` calls `delete()`; views/map/draw.ts:322. web test_ver124_g_a_scene_read_again_keeps_..._deletes_the_others |
| 4.3-4 | The probe's `clear` write is never called | holds | views/map/view.ts:1066 `clearMarks` writes `clear`; suites/continuum.py:487 `clear` |
| 4.3-5 | A grip for the membrane's centre, *Fit region*, a grip's label and value, a picked domain | holds | gui/web/plane.py:797 grip "Membrane centre"; suites/continuum.py:242 places "Whole region" and "Pore", :1087 `_handle_mark` text, :888 `_region` puts the picked domain's section first. test_ver118_the_centre_grip_*, _each_grips_text_*, web test_ver105_e_* |
| 4.3-6 | *Mesh parts* in one table | holds | suites/continuum.py:934 `parts`, one table; FormTable.tsx:154 `runsOf`, :180 folding group rows. test_ver118_mesh_parts_is_one_table_..., web test_ver118_n_mesh_parts_... |
| 4.3-7 | A passed gate in green | holds | suites/continuum.py:765 `gate` tone "ok"; FormNote.tsx TONES.ok (tick); frame.css:2335, :2351 `--ok` |
| 4.3-8 | Whether `gmsh` is installed | holds | suites/continuum.py:122 `GMSH_HELD`, :1126 `_option_held` uses `find_spec`. test_ver118_gmsh_is_held_... |
| 4.3-9 | *Built over* | holds | suites/continuum.py:683 `head`, label "Molecular model", help says a study names its own |

## §4.4 Physics

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.4-1 | Equations marks no unverified term, though `kernel.md` asks it | holds | `EquationBlock.unverified` scenes.py:681; marks and *Terms not verified* suites/physics.py:1139-1186; `unverified()` views/equations/view.ts:48; test_gui_physics_side.py `test_ver118_m_*`, web/tests/views/equations.test.ts:29 |
| 4.4-2 | The electrolyte's parameter file picked, or cloned and edited | holds | `parameter_set` suites/physics.py:870, `_clone` suites/physics.py:467, `_save_text` suites/physics.py:486, *From this computer…* web/src/frame/Form.tsx:207; history tracks own sets, gui/workbench/history.py:294; test_gui_physics_side.py:421 and the `ver118_g` tests |
| 4.4-3 | Its species' parameters summarised; presets | holds | `summary`/`_summary` (folds, folded) suites/physics.py:903, :1324; presets suites/physics.py:124, `_preset` suites/physics.py:503; fold drawn web/src/frame/FormTable.tsx:224-234; test_gui_physics_side.py `ver118_h` |
| 4.4-4 | Controls a model does not read, muted | holds | `folding` suites/physics.py:632, `unread_section` gui/web/physics.py:462, part beside `none` off and held in `field` suites/physics.py:708; muted curves gui/web/plane.py:1729; test_gui_physics_side.py:657, `ver118_i` |
| 4.4-5 | The wall factor drawn before a concentration | holds | `electrolyte_chart` gui/web/plane.py:1729 (lower panel is f^w alone, stand-in salt without a concentration); tests/tier1/plot/test_figures.py:95-137, test_gui_physics_side.py `ver118_i_the_wall_graph` |
| 4.4-6 | A click on a boundary or a solid domain of *Conditions* | holds | `_picked_field` suites/physics.py:1221, `pick` suites/physics.py:314, answer to `app:show-field` views/map/view.ts:755-762, command web/src/frame/commands.ts:502; test_gui_physics_side.py:798-832, web/tests/views/linked.test.ts:209 |
| 4.4-7 | *Variable names* emptied by an unrelated error | holds | `names` suites/physics.py:238 (Unit column, components), `named_fields` gui/web/physics.py:682 (falls back to the model's own block); test_gui_physics_side.py `ver118_k` |
| 4.4-8 | *The study uses this model.* | holds | `status` gui/web/physics.py:548 returns None for a study that names the model. The same words remain as the held reason of Library's *Use in study* choice (suites/library.py:355), a different control |
| 4.4-9 | One-sided bounds in *Exposing*; five units | holds | `Exposing.write` suites/served.py:525 (a lone end kept), `section` :530 (`unit_symbol`); test_gui_physics_side.py `ver118_l` |
| 4.4-10 | Picks shared by every tab | holds | keys by `context.tab` suites/physics.py:164, :167; `TAB_HEADER` and session storage web/src/platform/server.ts:22-51; app.py `_tab`; test_gui_physics_side.py:986 |

## §4.5 Study

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.5-1 | Each ended point's record read three times a tick | holds | `_RECORDS`/`record_of` gui/web/study.py:184-189, `Stamped` io/stamps.py:21, `record_stamp` io/runs.py:191 (time, size, inode); test_gui_study_side.py:1916 (`ver121_e`) |
| 4.5-2 | *Runs* filtered, sorted, virtualised, sweeps grouped | holds | `filter=True` suites/study.py:746, `fold` suites/study.py:952, `WINDOW_ROWS = 200` views/table/view.ts:38; test_gui_study_side.py `ver121_d`, study.test.ts:1339, table.test.ts `ver103_z` |
| 4.5-3 | Sweeps lost at a restart | holds | `_read_sweep`/`_listed_sweep` gui/web/study.py:1687-1720, `ProjectRuns.sweep_points`; test_gui_study_side.py:1238, api/test_project_sweep_points.py:52 |
| 4.5-4 | Repaints throttled, the live region quiet | holds | `PACE_MS = 500` suites/study.py:237, pace honoured views/source.ts:70; quiet notes left out web/src/frame/Properties.tsx:192; counts said as "Queue running" BottomPanel.tsx:744-752; test_gui_study_side.py:3275, study.test.ts:1550 |
| 4.5-5 | *Cancel sweep*, *Retry failed*, a manifest's inspector, *Diff two runs* | holds | `_sweep_actions` suites/study.py:3023 (the three labels), `_diff` suites/study.py:2901, *Manifest* and *Differences* tabs web/plugins/study/index.ts:39-40; test_gui_study_side.py:1399-1600 |
| 4.5-6 | The graph's states, a model swapped, *Clone study*, its routing, *Outputs*, a pre-flight summary | holds | map's *Change…* and *Clone study…* web/plugins/study/map.ts:280, :321; `app:clone-study` commands.ts:645; `_outputs` (kind `multi`, drawn as checkboxes) suites/study.py:2341; *Before the run* suites/study.py:278; RUL-P8.6-4 read, map draws no line; test_gui_study_side.py:2987, study.test.ts:359, :1626 |
| 4.5-7 | Generators, Latin hypercube and Sobol samples, a CSV of points | holds | sweep/generate.py: `Linear`/`Log`/`Symmetric`, `Sample` (seed), `steps` :140, `sampled` :181, `points_from_csv` :247; CLI `sweep import` cli/sweeping.py:516; tests/tier1/sweep/test_sweep_generate.py, test_gui_study_side.py `ver123_j` |
| 4.5-8 | The axis's origin, the workers, a point's warm start | holds | *Origin* suites/study.py:2709, *Solves at once* suites/study.py:2827, Points' *Start* column gui/web/study.py:1446, `sweep plan` origin cli/sweeping.py:122-156; test_gui_study_side.py:731, :1105 |
| 4.5-9 | A wall-time estimate | holds | `estimate` sweep/estimate.py:172, `words` :238; used cli/sweeping.py:56-60 and suites/study.py *Plan* (~:2828); tests/tier1/sweep/test_sweep_estimate.py, test_gui_study_side.py:1062 |
| 4.5-10 | A Slurm or shell array script | holds | sweep/cluster.py, CLI `sweep script` cli/sweeping.py:447, *Write cluster script* suites/study.py:2636-2649; test_sweep_script.py, test_gui_study_side.py:1121 |

## §4.6 The shared views

| # | Finding | Result | What was read |
|---|---|---|---|
| 4.6-1 | The value under the pointer on a map | fixed here | Meso's maps and Continuum's *Mesh* said the value, Analysis's maps r and z alone. They now say it too (RUL-8.16-13; WB-150; VER-112 (f)): `AnalysisSide.value`, on one run, a pair and a difference. |
| 4.6-2 | A ruler | holds | *Ruler* on every map views/map/view.ts:587, `ViewsSide.ruler` suites/views.py:28; web/tests/views/map.test.ts:1117, :1131 |
| 4.6-3 | Colour controls and a log scale on every layer | holds | a *Scale* section per bar views/map/view.ts:1748-1825; surfaces, meshes and grids build bars in scenes.py:1703-1800; every `from_plane` passes `colours_of`; web/tests/views/map.test.ts:1351 |
| 4.6-4 | A pan by the middle button | holds | `MIDDLE` views/map/gestures.ts:64-121; web/tests/views/map.test.ts:1227 |
| 4.6-5 | A legend fixed at 120 px | holds | `layout` views/map/furniture.ts:139 (column fits content, 96 px to a third); 120 is only the pre-measure default; web/tests/views/map.test.ts:1024 |
| 4.6-6 | A grid drawn as quads; arrays made per triangle | holds | grid as tiles with a nearest-sampled texel per cell, `tileOf` views/map/draw.ts:657-690; typed arrays preallocated (:145-185); web/tests/views/map.test.ts:475 (`ver124_h`), :289 |
| 4.6-7 | vtk.js objects never deleted | holds | `drop` and `release` views/stage.ts:91-107, revolved view.ts:115, :157; web/tests/views/map.test.ts:213, revolved.test.ts:65 |
| 4.6-8 | The molecule's camera resets at every look change | holds | camera kept by `framing` views/molecule/view.ts:721-727; `framing=` suites/molecular.py:419; web/tests/views/molecule.test.ts:398, :408 |
| 4.6-9 | Camera presets, one strip of switches, an empty state | holds | *Front*, *Top (cis)*, *Bottom (trans)* :1020-1040, one strip :1068-1074, empty sentence :1079 of views/molecule/view.ts; web/tests/views/molecule.test.ts:419, :459, :470 |
| 4.6-10 | A plot's zoom, pan and legend toggling | holds | views/plot/view.ts: zoom box, Pan, Zoom in/out, Fit :775-793, wheel :676, legend hide in `over.hidden` :911; web/tests/views/plot.test.ts:289-396 |
| 4.6-11 | A table's sorting, tabular figures and kept scroll | holds | views/table/view.ts: `aria-sort` :85, tabular figures :77, `ver103_v` table.test.ts:149, :175 (sort, fold and scroll through a read) |
| 4.6-12 | Empty strips shown | holds | each view's strip holds a tool: equations view.ts:139-149, table :623-650, plot :831, map :654, molecule :1069, revolved :460 |
| 4.6-13 | Cameras linked between two views | holds | views/cameras.ts `pin`/`moved`; *Link* map view.ts:639, :954, molecule view.ts:406; web/tests/views/molecule.test.ts:481 |
| 4.6-14 | *Copy CSV*, *Copy LaTeX* and *Save PNG* | holds | plot's *Export*: Copy CSV, Copy LaTeX, Save PNG, Save SVG (plot/view.ts:801-824); table's *Export* (table/view.ts:624); *Copy LaTeX* equations; *Save PNG* map :646, molecule :1062, revolved :453 |

## §5 Analysis

| # | Finding | Result | What was read |
|---|---|---|---|
| 5-1 | Keep the mirrored comparison, the close-up and the persisted tree | holds | `TWO_RUNS` with *Mirrored* first suites/analysis.py:195, default `group.view or "mirrored"` suites/analysis.py:1120; `AnalysisSide.pair` suites/analysis.py:854; `pore_window` `src/nanopnp/plot/data.py`:2063, used by `scenes.field` and the pair; `RESULTS_FILENAME` `src/nanopnp/io/results.py`:58. Tests: test_gui_analysis_side.py:737 (side by side), analysis.test.ts:360 (mirrored, side by side, difference), `tests/tier1/api/test_project_results.py` `test_ver112_a_*` (name read) |
| 5-2 | Wireframe B | holds, by a ruling | RUL-8.12-4 in `specification/history/wp8.12-the-tree-of-results.md`:53 and WB-113 exist. Layout B: `web/plugins/analysis/index.ts` registers no default layout; `layOutTiles` :121, registered as layout `tiles` :316, command `Lay out as tiles` by `web/src/frame/commands.ts`:346. Test analysis.test.ts:230 |
| 5-3 | *Data* grouped by run, sweep, comparison, revolution and dataset; no current–voltage line across unrelated runs | holds | `_data_nodes` (by study) suites/analysis.py:572; `global_` suites/analysis.py:1195; `global_chart` `src/nanopnp/gui/web/analysis.py`:928 (sweep lines joined, runs one marker each, measured `joined=False` with errors); `DatasetNode` `io/results.py`:161, `SetNode` :120; `dataset` suites/analysis.py:2296. Tests test_gui_analysis_side.py:651, test_gui_analysis_side.py:1720, test_gui_analysis_side.py:1767 |
| 5-4 | A plot group for every registered output | holds | `ProjectResults.defaults` `src/nanopnp/api/project/results.py`:502, `_default_groups` :1085 (potential, each ion, flow with arrows, axial line, current against bias, by the model's declared outputs). Test test_gui_analysis_side.py:170 |
| 5-5 | Arrows; the revolution with a quarter cut away | holds | `field_arrows` `plot/data.py`:1772, laid by `_layered` suites/analysis.py:4100; `scenes.revolved` `gui/workbench/scenes.py`:1443, `sweep_deg = 270.0` :1451; view `web/plugins/views/revolved`. Tests `tests/tier1/physics/test_analysis.py`:429, test_gui_analysis_side.py:1101, analysis.test.ts:274, `web/tests/views/revolved.test.ts`:42 |
| 5-6 | Streamlines by RK4 | holds | `trace` `src/nanopnp/post/streamlines.py`:44, `_advance` :100 (RK4 on the unit direction, so arc length; one step checked against two halves); layer `streamlines` in `_layered` suites/analysis.py:4100; WB-56 carries the amendment. Tests `tests/tier1/post/test_streamlines.py`:31, test_gui_analysis_side.py:1493 |
| 5-7 | A log or symmetric-log colour scale | holds | `SCALE_KINDS` `plot/data.py`:1043, `coordinate` and `value_of` below it; form field `scale` suites/analysis.py:2928; strip choice `web/plugins/views/map/view.ts`:68. Tests `tests/tier1/gui/test_gui_scenes.py`:341-447 (matching lines read) Aside, not the line's claim: the form says "Symlog" (`v.capitalize()`), the strip "Symmetric log". |
| 5-8 | Radial cuts; a cut between two points | holds | `line` suites/analysis.py:1170 and `cut_chart` `gui/web/analysis.py`:673 (cut along r, along z, between two points); `Cut` `io/results.py`:221; `cut` suites/analysis.py:2397, `ends` suites/analysis.py:2432, grips in `marks` suites/analysis.py:1458; form `_marks_form` suites/analysis.py:4319. Tests test_gui_analysis_side.py:1584, `tests/tier1/post/test_sections.py`:92, analysis.test.ts:291 By design (the form's note): only the last two-point cut has grips on a map; an earlier one is typed. |
| 5-9 | Averages and integrals over a cross-section | holds | `section_values` `src/nanopnp/post/sections.py`:68; `section` suites/analysis.py:1413, `_section_currents` suites/analysis.py:1442; `ProjectResults.section_currents` `api/project/results.py`:415; RUL-8.24-2 exists and is followed. Tests `test_sections.py`:114 and :133, `tests/tier1/post/test_results.py`:132, test_gui_analysis_side.py:1694 |
| 5-10 | A sweep scrubber on a locked scale | holds | `scrub` suites/analysis.py:2528, `_scrubber` (form) suites/analysis.py:3061, `choosers` (strip) suites/analysis.py:1033, `_colours` suites/analysis.py:1139 (group's range, else `scale_of`, `api/project/results.py`:458). Test test_gui_analysis_side.py:1166 The control is a list of the points, not a slider. |
| 5-11 | Sets of N runs overlaid; relative differences; a strip of the quantities' differences | holds | `SetNode` `io/results.py`:120; a series per run in `line` and `section`; relative view and floor in `difference` suites/analysis.py:914 and `_floor_field`; `quantity_differences` `src/nanopnp/api/results.py`:463, tabled suites/analysis.py:2643. Tests test_gui_analysis_side.py:1636, test_gui_analysis_side.py:1720, `test_analysis.py`:505 |
| 5-12 | What differs between two runs | holds | `differences` `api/results.py`:366, names a comparison by `_compared` suites/analysis.py:3618; Runs' *Differences* `gui/workbench/suites/study.py`:829, *Diff two runs* :2927; WB-141. Tests `tests/tier1/gui/test_gui_study_side.py`:1552, `web/tests/suites/study.test.ts`:1411 |
| 5-13 | Experimental data from a CSV, units, error bars, residuals | holds | `read_dataset` `src/nanopnp/post/datasets.py`:174, `_column` :136 (refuses another dimension, names the column), `residuals` :208 (RMSE, MAE, largest, χ²); `_residual_notes` suites/analysis.py:1377. Tests `tests/tier1/post/test_datasets.py`:31 and :129, test_gui_analysis_side.py:1767, test_gui_analysis_side.py:1812 |
| 5-14 | A figure's export with its sizes and the manifest's hashes; data as CSV, NPZ or VTU | holds | `export_figure` `api/project/exports.py`:780, `export_data` :813, `fingerprint` :151, `save_figure` `plot/groups.py`:306; `_export_section` suites/analysis.py:3301; `export` suites/analysis.py:1303; CLI `project figure` and `data` `cli/workbench.py`:555-590. Tests `tests/tier1/api/test_project_exports.py`:212, :276, :285 A 3D revolution's group has no *Export* (`_group_form` suites/analysis.py:2833 returns early), as RUL-8.24-3 and the guide say. |
| 5-15 | *Copy Python* | fixed here | A 3D revolution's group offers no script, but the palette's command gave one of the flat map. `AnalysisSide.python` and `notebook` now refuse it in plain words (WB-122; VER-115 (n)). |

## §6 The platform

| # | Finding | Result | What was read |
|---|---|---|---|
| 6-1 | Suites and item kinds registered, not listed | holds | `Registrar.workbench_plugin(suites=, kinds=)` `pipeline/registrar.py`:357; `listing` `gui/workbench/app.py`:257; `suitebox.set` `web/src/platform/suites.ts`:41, read by the bar, *Go* and the tree (`Rail.tsx`:532 for a plugin's kind branch). Tests `test_gui_plugin_side.py`:182-215, `tests/tier1/gui/test_plugin_items.py`:92, `tests/gui/frame/test_gui_plugins.py`:461 The library's own three model kinds are still a constant of the study's pairing (`Rail.tsx`:49 `MODELS`), not a registration. |
| 6-2 | A plugin's queue jobs, stream, uploads, settings and glossary | holds | `Context.queue` `gui/workbench/interface.py`:248, `send` :289, `Upload` :50; `server.stream` `web/src/platform/server.ts`:335; multipart `_body` `app.py`:330; `settings=`, `terms=`, `holders=` on the registrar, `hold_plugins` `app.py`:215. Tests `test_gui_plugin_side.py`:269, :301, :353, `test_plugin_items.py`:205 |
| 6-3 | Bottom-panel tabs, menus, an event bus, tab titles, form fields; `Command.group`'s `view` | holds | `bottombox.register` `web/src/platform/bottom.ts`:21; `Command.menu` and `items` `web/src/workbench-api.d.ts`:445, `ofMenu`, `ofKind` `platform/commands.ts`:144-149; `bus` `platform/bus.ts`:10; `retitle` `platform/workspace.ts`:546; five field kinds `workbench-api.d.ts`:69, drawn `frame/Form.tsx`:530-537; `Command` has no `group`. Tests `test_gui_plugins.py`:486, :515 |
| 6-4 | Physics models by modality; a typed workflow graph across scales; trajectory datasets | holds, by a ruling | RUL-P8.4-1; `docs/plans/sessions/beyond-v1-the-audits-platform-vision.md`:15-17 holds modality, the typed workflow and trajectory datasets |
| 6-5 | *Study › Optimise*, inverse design | holds, by a ruling | RUL-P8.4-1; the same note :18 holds inverse design |
| 6-6 | Notebooks opened in Marimo, a watcher of files | holds | `Notebooks.address` `gui/workbench/notebooks.py`:86, `_start` :121 (loopback, token on standard input); `notebook` suites/analysis.py:1352; `FOLLOW_S = 1.0` `follow.py`:46, `Follow.catch_up` :249, polled by `opened.pump`. Tests `test_project_scripts.py`:65, `test_gui_notebooks.py`:64, `test_gui_follow.py`:95 and :219, analysis.test.ts:791 |
| 6-7 | A console in the bottom panel, in a process of its own | holds | `Console` `gui/workbench/console.py`:71, spawned at the first source in `run` :120; IPython where it imports, `console_worker.main` :303; `bottom.register` `web/plugins/console/index.ts`:503. Tests `test_gui_console.py`:188 and :268, `tests/gui/frame/test_gui_frame_console.py`:56 "Last in every suite" is so for the shipped plugins; an installed plugin's tab follows it (`test_gui_plugins.py`:486). |
| 6-8 | Lumino against Dockview | holds, by a ruling | RSK-20 open `specification/09-risks.md`:30; RUL-P8.4-1 and RUL-P8.4-12; the note :19; `web/package.json` still pins Lumino and names no Dockview |
