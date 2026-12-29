---
type: Library Behaviour
title: The Continuum suite in the rebuilt workbench (WP8.07)
description: How Continuum's grips save a value and rebuild the region, why its domains are read from the region record's faces, how a mesh element's SICN and gamma are checked, how a blocked build is worded, and what the browser did to the focus and the labels that WCAG 2.2's checks found.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.07-plan
  resource: records/plans/phase-8/wp8.07-continuum.md
  title: WP8.07 plan, D3 to D8, and the Outcomes of items 5, 6, 8, 9 and 11
- id: wp8.07-measures
  resource: records/design/audit/wp8.07.json
  title: The record of WP8.07's measures, K1 to K4, K11, C1 to C3 and P2, and the faults fixed
- id: wp8.07-walk
  resource: records/design/audit/wp8.07-criteria.md
  title: K4's walk of Continuum against WCAG 2.2 A and AA
- id: wp8.27-plan
  resource: records/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md
  title: WP8.27 plan, D2 to D5, and the Outcomes of items 7 and 8
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-10T00:00:00Z'
---

## The Continuum suite in the rebuilt workbench (WP8.07)

Continuum is the second suite in the rebuilt workbench, served as Physics is
([The Physics suite served to the rebuilt workbench](the-physics-suite-served-to-the-rebuilt-workbench.md)): its
three tools' forms are plain data from `suites/continuum/`, and what is shown is kept by the server.[^plan]
[verified]

### Grips and the region

- **A grip is one number the server sets.** The membrane's cis and trans faces, the reservoir's edge and an
  idealised pore's wall are each a segment that moves along one axis. The page sends a position; the server makes
  the value, t = 2·|z| for a face, R = r for the reservoir or the pore, rounded to 0.01 nm, and refuses one of 0 nm
  or less. No outline is edited, so no constraint solver is needed (REV-8.05-2).[^plan] [verified]
- **The rebuild waits for a pause.** Each release, click and 0.5 s pause in a run of arrow steps starts *Build
  region*; a later move cancels the model's build first, so the map shows the outline drawn from the values until
  the last build ends. A region builds in about 0.7 s on the charged tube.[^plan] [verified]
- **The domains are the region's own faces.** `plot.data.region_faces` reads each named face's rings from the
  region record's shape, as the mesher meshes it; the domains cut from the outlines in the shell before overshot
  the reservoir's edge by five per cent. Each face's even-odd area equals the record's `face_areas_nm2` less the
  chord deficit of its curved edges, R²/2·(θ − 32·sin(θ/32)) for an arc of angle θ sampled in 32
  chords.[^plan] [tested: test_region_faces.py]

### A mesh element's quality

A probe on Mesh's map says its element's SICN and gamma. SICN is signed, 4√3·A/Σℓ², and gamma is 2·r_in/R_circ;
both are 1 for an equilateral triangle. VER-105's (g) holds the probe's two values against the element's corners
within 10⁻¹² relative.[^plan] [tested: test_ver105_g_a_probe_placed_by_keys_says_its_elements_sicn_and_gamma_as_the_stored_mesh]

### A blocked build in the workbench's words

A gate's error carries the check that failed and what it measured, `criterion` and `numbers`, and a build's
`Refusal` keeps both across the build's process. The workbench words each check of stage 5 and 6 from them
(`gui/web/checks.py`): a plain title, what is wrong with its numbers as the workbench rounds them, what to change and
a link to that value; the library's message stays folded under *Details* (RUL-8.07-3). Each check a contour
dragged onto the axis fails is worded from the table.[^plan] [tested: tests/tier1/gui/test_gui_assess.py::test_ver55_a_failed_measure_carries_each_checks_numbers_and_place]
Every criterion the gates of stages 5 and 6 raise, read from `geometry/*.py` and `mesh/*.py` by `ast`, the pore
shapes' included, is worded by the table, and each of the table's stage-5 and stage-6 entries names one raised, so a
check renamed in the library cannot fall back to the library's message unseen (REV-8.30-2).[^second] [tested: tests/tier1/gui/test_gui_continuum_side.py::test_ver118_each_stage_five_and_six_criterion_is_worded_and_each_entry_names_one]

### The second pass (WP8.27)

- **An element is as bad as its lesser measure.** The gate checks SICN and gamma apart (QR-12), so *Worst elements*
  ranks by min(SICN, gamma), ties by the lower index, `mesh.quality.worst_elements`.[^second] [tested: tests/tier1/gui/test_gui_continuum_side.py::test_ver118_worst_elements_rows_and_places_are_the_libraries_with_the_plans_windows]
- **A bar is picked at its centre.** A click on a step series reaches its nearest edge, not the bar, so each bar of
  *Mesh quality* is a marker at its centre that picks the band of its own measure, whatever the map's
  colouring.[^second] [tested: tests/tier1/gui/test_gui_continuum_side.py::test_ver118_a_bar_picked_outlines_its_own_measures_elements_under_material]
- **The membrane's centre is a relative grip.** The region is built in its own frame, the membrane at z = 0, so the
  centre's grip stands at z = 0 whatever the centre and a move by δ writes the centre plus δ. Stepped from its last
  step's place, two arrow presses wrote the centre plus 0.03 nm; `HandleMark.relative` has the map step it from its
  drawn place.[^second] [tested: tests/tier1/gui/test_gui_continuum_side.py::test_ver118_the_centre_grip_alone_steps_from_its_drawn_place]
- **A place's window outlives a resize.** *Zoom to* fitted the window to the plot as it stood; the readout's new line
  then shrank the plot under the half-height mesh map and cropped 6 % of the window. The map keeps the place's window
  while the camera is its fit, and a resize fits it again.[^second] [verified]
- **Asking for `gmsh` imports nothing.** `importlib.util.find_spec("gmsh")` finds the extra's module without
  importing it, so Mesh's form says whether `gmsh` is installed and stays off the GPL module (CON-10).[^second] [tested: tests/tier1/gui/test_gui_continuum_side.py::test_ver118_gmsh_is_held_where_its_module_is_not_found_and_the_form_imports_none]

### What the browser did

- **A control disabled by its own press drops the focus.** *Build region* is disabled while its build runs, and the
  browser moved the focus from it to the page (WCAG 2.2 2.4.3). A control held by its own action now gives the
  focus to *Cancel*, and back once the build ends.[^walk] [verified]
- **A label near the plot's edge is cut.** The reservoir's chosen grip wrote its label past the plot's right edge,
  under the legend; a chosen grip's label stands on the side with the more room, and a grip's segment is drawn
  within the plot.[^measures] [verified]
- **Colour alone tells the domains apart.** The fills and the key's swatches were the only cue to a domain or a
  material (1.4.1); each is named inside its area, at its pole of inaccessibility within the view.[^walk]
  [verified]

[^plan]: WP8.07's plan, `records/plans/phase-8/wp8.07-continuum.md`: D3 to D8, *Verification*, and the Outcomes of
    items 5, 6, 8 and 9.
[^measures]: `records/design/audit/wp8.07.json`, `faults_fixed`, the measures of item 9.
[^walk]: `records/design/audit/wp8.07-criteria.md`, K4's walk, its faults fixed at `57afd91`.
[^second]: WP8.27's plan, `records/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md`: D2 to D5, item 2's
    REV-8.30-2 test, and the Outcome of item 8.
