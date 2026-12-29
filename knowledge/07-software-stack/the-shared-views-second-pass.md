---
type: Library Behaviour
title: The workbench's shared views, second pass (WP8.21)
description: What Mol* 5.13.1, Plotly 4.3.1, vtk.js 38.2.13 and Chromium did as WP8.21 gave the shared views a kept camera, zoom and pan, colour scales, copies and pictures, and how the map's value under the pointer and its colour scales are served.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.21-plan
  resource: records/plans/phase-8/wp8.21-the-shared-views-second-pass.md
  title: WP8.21 plan, D1 to D12, its Grounding, and the Outcomes of items 5 to 12
- id: wp8.21-measures
  resource: records/design/audit/wp8.21.json
  title: The record of WP8.21's measures, K1 to K3, K7, K11, C1 to C3 and P1 to P3
- id: wp8.21-walk
  resource: records/design/audit/wp8.21-criteria.md
  title: K4's walk of the shared views' second pass against WCAG 2.2 A and AA
verified:
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_w_a_molecule_keeps_its_camera_through_a_new_look_of_the_same_framing
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_w_a_molecule_fits_again_once_its_framing_changes
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/suites/test_gui_molecular.py::test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_u_shift_and_a_drag_pans_the_plot
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_u_a_double_click_gives_back_the_scenes_range
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_x_a_plots_save_svg_is_white_at_twice_its_pixels
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_map.py::test_ver103_x_a_maps_save_png_downloads_a_white_picture_at_twice_its_pixels
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_map.py::test_ver103_q_the_value_under_the_pointer_is_field_at_the_point_sent_after_r_and_z
  at: '2026-12-14T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_scenes.py::test_scenes_a_log_bar_draws_its_values_levels_and_ticks_in_log10_of_the_value
  at: '2026-12-14T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_scenes.py::test_scenes_a_planes_cells_and_grid_bars_take_the_chosen_colours_and_a_log_falls_back
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/suites/test_gui_meso.py::test_ver107_f_charge_maps_residues_are_the_charges_and_picks_follow_until_unlinked
  at: '2026-12-15T00:00:00Z'
- by: process:tests/gui/views/test_gui_views_others.py::test_ver103_l_a_residue_clicked_in_the_molecule_is_written_with_its_key
  at: '2026-12-15T00:00:00Z'
generated:
  by: claude-code/0.9.0-alpha.9
  at: '2026-12-14T00:00:00Z'
---

## The workbench's shared views, second pass (WP8.21)

WP8.21 gave the shared views the tools the workbench audit of 13 December 2026 found missing
([The workbench's shared views, drawn by vtk.js and Plotly](the-shared-views-drawn-by-vtk-and-plotly.md) holds
WP8.05's first pass). The libraries under them did the following, and each view carries what it needs around
them.[^plan] [verified]

### What the libraries do

- **Mol* runs a camera reset only at its next commit.** In Mol* 5.13.1 as vendored
  (`src/nanopnp/gui/web/assets/molstar/molstar.js`, `Canvas3D`'s `commit` and `reset`), a reset asked by
  `requestCameraReset`, or by Mol* itself when a scene is drawn anew, waits for the next `Canvas3D.commit`, and
  `commit(true)` runs it at once. `props.camera.manualReset` stops Mol*'s own resets and its updates of
  `radiusMax`, so each load holds it on, commits at once and sets the reach to `boundingSphere.radius ×
  sceneRadiusFactor` itself. Mol*'s fit keeps the camera's direction. The view keeps its camera while the scene's
  `framing` and the document's own `camera` node are both unchanged: Molecular's clip adds a side-view `camera` node
  with the same `framing`, and a key on `framing` alone left the camera in front of the cut.
  [tested: test_ver103_w_a_molecule_keeps_its_camera_through_a_new_look_of_the_same_framing] and
  [tested: test_ver103_w_a_molecule_fits_again_once_its_framing_changes]
- **Mol* draws the old scene while a new one loads, and its `didDraw` replays the last frame.** In Mol* 5.13.1 as
  vendored, `loadMvsData` builds a scene's objects before it replaces the old ones, and until then the canvas draws,
  and `Canvas3D.identify` picks, the old scene. With six Molecular views open on one page, the 12-chain test pore's
  clipped scene took 2.2 s from the view's `show` to its draw (1.1 s reading its file, 1.1 s in `loadMvsData`), longer
  than the 1 s without a draw that the tests' `still` waits for. `Canvas3D.didDraw` is an RxJS `BehaviorSubject`, so
  a new subscriber hears the last frame at once, and waiting on it for the next frame returns before any is drawn. A
  measure of what the view draws therefore reads the scene last shown, not the one loading: the molecule's `front`
  measure takes its cut from the scene whose `show` has finished. Taking it from the scene being loaded made VER-106 (m)
  read the unclipped drawing against the clip's plane, 7 atoms in front of it, whenever earlier tests had left five
  more molecule views in the restored dock; the pick buffer was never stale.
  [tested: test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut]
- **Mol*'s click is a behaviour subject, and it picks at once.** `plugin.behaviors.interaction.click` is an RxJS
  `BehaviorSubject`, so a new listener hears an empty click as it subscribes, and the molecule's count of clicks
  handled skips it. `Canvas3dInteractionHelper.handleClick` identifies synchronously, rendering the pick pass first
  where it is dirty, so a click that hears an empty or non-structure locus hit no atom: it is no click made too soon
  after a draw. On Meso's side view of the cut test pore the helices are thin ribbons: in a run on 15 December
  2026, of 81 points 12 px apart about the canvas's middle, six hit an atom and none a charged residue, so
  VER-107 (f) clicks points on the drawn ribbons instead.
  [tested: test_ver103_l_a_residue_clicked_in_the_molecule_is_written_with_its_key] and
  [tested: test_ver107_f_charge_maps_residues_are_the_charges_and_picks_follow_until_unlinked]
- **A probe the tests poll must stay small, or a timeout kills Playwright's connection.** On 15 December 2026 the
  map's probe carried every value of each coloured layer, 346,860 numbers on Meso's charge map, about 3.9 MB of JSON
  and about 3 s for each `state()` read, and the molecule's probe ran 289 Mol* picks after each draw. VER-107 (f)
  polled them after each of its clicks and ran past pytest-timeout's 600 s. The timeout's signal was raised inside
  Playwright's `Transport.run` while it read a large reply, which closed the driver's connection, so every later test
  on that worker's shared browser failed with *connection closed*. Those two measures are now found only when a test
  asks for them by name (`window.__nanopnp.measure`), and `window.__nanopnp.probe(id)` reads one view's probe; the
  test then took 33 s on two cores against 217 s before.
  [tested: test_ver107_f_charge_maps_residues_are_the_charges_and_picks_follow_until_unlinked]
- **Plotly pans with Shift under `dragmode: "zoom"`.** In Plotly 4.3.1, a drag with Shift held pans with no code of
  the view's, and `doubleClick: "reset"` with `plotly_doubleclick` gives back every panel's range. Plotly's layout
  holds a log axis's range in log10 and a square-root axis's in roots, so the view keeps each panel's range in the
  axis's own values and converts it at each draw. [tested: test_ver103_u_shift_and_a_drag_pans_the_plot] and
  [tested: test_ver103_u_a_double_click_gives_back_the_scenes_range]
- **Plotly's `toImage` at `scale: 2` doubles an SVG too.** `Plotly.toImage({format: "svg", scale: 2})` gives an SVG
  whose `width` and `height` are twice the plot's, as the PNG's pixels are.
  [tested: test_ver103_x_a_plots_save_svg_is_white_at_twice_its_pixels]
- **vtk.js captures asynchronously.** `renderWindow.captureImages()` returns promises of the canvas alone, with no
  axes, bars or key, which are HTML and SVG over it. *Save PNG* sets `data-theme="light"` on the root, captures, and
  restores the theme in the same task, so a dark map shows its light drawing for about one frame; the furniture is
  painted onto a 2D canvas over the capture. [tested: test_ver103_x_a_maps_save_png_downloads_a_white_picture_at_twice_its_pixels]
- **Chromium leaves a focused button in a sticky table head partly scrolled away.** A column's head is a button in a
  `position: sticky` cell; on Shift+Tab, Chromium 158 scrolled the table so the button stood half outside it, its
  middle under the area's edge (WCAG 2.2 2.4.11), in Molecular's and Study's tables. The table scrolls a focused head's
  or group's button into view along the row itself, its 4 px focus ring inside (`table/view.ts`'s `focusin`).[^walk]
  [verified]
- **A tooltip says nothing to a screen reader.** The views' tooltips are hidden from assistive technology, so a
  copy's *Copied*, or the browser's refusal, is also said by a polite `status` in the view (`chrome.ts`'s
  `sayCopied`), emptied first so that a second copy is said again (WCAG 2.2 4.1.3).[^walk] [verified]

### The value under the pointer and the colour scales

A map whose head names a `values` read asks it at the pointer with the view's parameters and `r_nm`, `z_nm`, one
read in flight and only the newest waiting; a value shows only while it names the point last read, and a probe within
8 px still wins. On the gallery's field the value at each of 20 points equals `post/fields.py:field_at`'s, relative
error 0 (C3).[^measures] [tested: test_ver103_q_the_value_under_the_pointer_is_field_at_the_point_sent_after_r_and_z]

A colour bar's colours are its read's parameters `<bar>.palette`, `.scale`, `.low` with `.high`, and `.width`
(`scenes/scales.py:colours_of`). The server sends the values, the contour levels and the ticks in the bar's coordinate as
WB-111 defines it, the levels evenly spaced in it and each text the value's, so the page draws a log or symmetric log
scale as it draws a linear one. A log scale asked of a bar with no value above zero is drawn linear, and the scene
says so. [tested: test_scenes_a_log_bar_draws_its_values_levels_and_ticks_in_log10_of_the_value] and
[tested: test_scenes_a_planes_cells_and_grid_bars_take_the_chosen_colours_and_a_log_falls_back]

[^plan]: `records/plans/phase-8/wp8.21-the-shared-views-second-pass.md`, the Grounding of D6, D8 and D10 and the
    Outcomes of items 5 to 9.
[^walk]: `records/design/audit/wp8.21-criteria.md`, the two faults fixed at `2cedc60c`.
[^measures]: `records/design/audit/wp8.21.json`, C3's hover at the `RUN` of `07a1eedc`.
