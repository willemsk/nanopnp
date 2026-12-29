---
type: Library Behaviour
title: The Physics suite served to the rebuilt workbench (WP8.06)
description: How a suite's form reaches the rebuilt workbench as plain data from its plugin's Python side, and what the browser and React Aria Components 1.23.0 did to its fields, its focus and the checks that measured them against WCAG 2.2.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.06-plan
  resource: records/plans/phase-8/wp8.06-physics.md
  title: WP8.06 plan, D1, D2, D6 and D8, and the Outcomes of items 2 to 9
- id: wp8.06-measures
  resource: records/design/audit/wp8.06.json
  title: The record of WP8.06's measures, K1 to K4, K11 and C1 to C3, and the faults fixed
- id: wp8.06-walk
  resource: records/design/audit/wp8.06-criteria.md
  title: K4's walk of Physics against WCAG 2.2 A and AA
- id: wp8.27-plan
  resource: records/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md
  title: WP8.27 plan, D6 to D14, and the Outcome of item 7 on REV-8.14-2
- id: wp8.18-plan
  resource: records/plans/phase-8/wp8.18-the-composers-tool.md
  title: WP8.18 plan, D8, items 7 and 12, and the Outcomes of items 7 and 14
- id: wp8.18-measures
  resource: records/design/audit/wp8.18.json
  title: The record of WP8.18's measures, K1 to K4 and K11, and the faults fixed
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-08T00:00:00Z'
---

## The Physics suite served to the rebuilt workbench (WP8.06)

Physics is the first suite in the rebuilt workbench. Its five tools are served: each names a read and a write of
the plugin's Python side, `physics/pane` and `physics/set`, and the host draws the form the read returns as plain
data (`gui/web/forms.py`), so the suite's front end only registers its tools (ADR-004's *Plugins*; QR-13; the
plan's D1).[^plan] [verified]

### The served form

- **One logic, one place.** What the first shell's pane decided without NiceGUI moved to `gui/web/physics/`,
  which the served side calls, and the labels to `gui/web/fields.py`; the first shell itself left at WP8.13.[^plan]
  [verified]
- **What is shown is the server's, by tab.** *Shown in*, the pick and *Show mesh* are kept by project, model and
  browser tab in the server's memory, and a restart forgets them (D6). The page keeps its tab's id in session
  storage and sends it with each read and write as `X-Nanopnp-Tab`, which reaches a handler as `Context.tab`
  (WP8.27's D13).[^second] [tested: tests/tier1/gui/test_gui_physics_side.py::test_ver118_l_two_tabs_hold_two_picks_two_studies_and_two_meshes]
- **One resolution per read.** Each read resolves the shown case once and keys the walk once; before, a build of
  Conditions resolved it three or four times outside the model's cache (REV-255).[^plan] [verified]

### What the browser did to the form

- **A hidden input escapes its label.** A switch's input, hidden and absolutely placed, takes as its containing
  block the nearest placed ancestor; with the switch itself unplaced that was the frame, so focusing a switch low in
  the properties scrolled the page and lifted the frame 440 px over a blank band. The switch is now its input's
  containing block.[^measures] [verified]
- **A field in a table's cell shrinks.** With no least width, the permittivities' number boxes in a table's cell
  shrank to 18 px, their values hidden (WCAG 2.2 2.5.8); a field in a cell keeps 5em, its *Reset* wrapping under
  it.[^measures] [verified]
- **React Aria's hidden select.** React Aria Components 1.23.0's `Select` keeps a native `select` in a box clipped
  to nothing. A contrast check that reads every element measured its edge at 1.45:1 beside each choice; the check
  leaves out what a box clipped to nothing holds.[^measures] [verified]
- **A control that removes itself drops the focus.** *Undo*, *Dismiss*, *Stop exposing* and *Reset* each remove
  their own button, and the focus fell to the page (2.4.3). The pane moves it to the field's control, else to the
  first control of its section; the bottom panel's fold moves it to the redrawn button.[^walk] [verified]
- **A note added above the focus hides it.** A write that adds a note above the focused field pushed the field
  below the pane's edge; the pane keeps its focused control in view as the form is read again, on focus and as it
  is resized.[^measures] [verified]

### The second pass (WP8.27)

- **The wall factor reads no concentration.** PHY-10 writes X = X⁰ f^c f^w, so the lower graph draws f^w alone from
  each correction built with its concentration part off, at any driver; a curve 1 at every sample says nothing and is
  left out.[^second] [tested: tests/tier1/plot/test_figures.py::test_ver118_wall_factor_is_bit_for_bit_the_same_at_two_drivers]
- **A clone moves the corrections with it.** A correction named by a path reads that file's fits, so a clone whose
  corrections stayed on the shipped name would mix two files' values; the write that chooses a set moves each
  correction naming the earlier set in the same step.[^second] [tested: tests/tier1/gui/test_gui_physics_side.py::test_ver118_g_a_clone_copies_the_set_but_its_name_and_moves_its_corrections_in_one_step]
- **A correction's leaf is unread where its model is.** Under `pnp-ns` the declaration leaves `steric_flux.model`
  unread but not the ions' diameters beside it; counting each leaf under a correction unread with its `model` folds
  *Steric flux* whole.[^second] [tested: tests/tier1/gui/test_gui_physics_side.py::test_ver118_i_under_pnp_ns_exactly_the_unread_sections_fold_each_with_one_note]
- **A refusal was reset by the read of the write before it.** VER-104 (b) typed `-2` while the form still showed the
  earlier value, so the read bringing the value just written reset the box and its refusal. A field keeps its refusal
  until its value differs from the one it was refused at, and over the read of its own last write (REV-8.14-2); the
  test passed 24 runs of 24 without waiting for the page to go quiet, against 6 of 8 failing
  before.[^second] [tested: tests/gui/suites/test_gui_physics.py::test_ver104_b_a_typed_value_stands_in_the_file_with_its_marks_and_a_refused_one_at_its_field]

### The composer (WP8.18)

- **A chip finds its term's place through KaTeX's `\htmlData`.** The server writes each part of an equation inside
  `\htmlData{term=<k>}{…}`, which KaTeX sets as the attribute `data-term` only where its option `trust` admits that
  command; the page admits it and no other. *Copy LaTeX* takes the plain equation, which the server sends
  beside.[^composer] [tested: web/tests/views/equations.test.ts::test_ver129_f_the_focus_marks_the_terms_place_and_nothing_else]
- **A grid row of an item with `min-height: 0` shrinks below its content.** The two columns take it to scroll side by
  side; stacked in a narrow view, with their overflow visible, the row of the terms had 349 px for 718 px of them, and
  the equations were drawn over the rest. Stacked, they take `min-height: auto`. The kit's marks do not see one part
  drawn over another; the walk at 320 × 256
  did.[^composed] [tested: web/tests/views/equations.test.ts::test_ver129_f_the_column_stands_beside_the_equations_and_above_them_in_a_narrow_view]
- **A scroll position kept does not keep a control in place.** A redraw that restores `scrollTop` moves what stands
  below a part that grew, as a press on *Flow* does to its own chip. The view measures the pressed chip before and after
  and scrolls by the
  difference.[^composed] [tested: web/tests/views/equations.test.ts::test_ver129_f_a_chip_pressed_below_a_column_that_grows_keeps_its_place]
- **A list written whole takes one press at a time.** A second press on the scene drawn before the first write would send
  the list without it, so the view waits for the scene read after each
  write.[^composer] [tested: web/tests/views/equations.test.ts::test_ver129_f_a_press_sends_the_write_the_scene_names_with_its_context_and_keeps_the_focus]

[^plan]: WP8.06's plan, `records/plans/phase-8/wp8.06-physics.md`: *Grounding*, D1, D6 and D8, and the Outcomes of
    items 2 to 9.
[^measures]: `records/design/audit/wp8.06.json`, `faults_fixed`, the measures of item 9.
[^walk]: `records/design/audit/wp8.06-criteria.md`, K4's walk, its faults fixed at `159b4e4`.
[^second]: WP8.27's plan, `records/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md`: D6 to D13, item 4's
    details, and the Outcome of item 7.
[^composer]: WP8.18's plan, `records/plans/phase-8/wp8.18-the-composers-tool.md`: D8, item 7's details and Outcome.
[^composed]: `records/design/audit/wp8.18.json`, `faults_fixed`, the measures of item 14.
