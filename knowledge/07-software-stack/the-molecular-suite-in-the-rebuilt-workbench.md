---
type: Library Behaviour
title: The Molecular suite in the rebuilt workbench (WP8.08)
description: How Molecular keeps one molecule drawn across its tools, how a residue is keyed and picked from the molecule, a text box or a table, how a stopped structure check is worded, and what the browser, Mol* and the queue did that the measures and WCAG 2.2's walk found.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.09-plan
  resource: records/plans/phase-8/wp8.09-meso.md
  title: WP8.09 plan, item 4's Outcome, the cut repaired
- id: wp8.08-plan
  resource: records/plans/phase-8/wp8.08-molecular.md
  title: WP8.08 plan, D3 to D10, and the Outcomes of items 7 and 8
- id: wp8.08-measures
  resource: records/design/audit/wp8.08.json
  title: The record of WP8.08's measures, K1 to K4, K11, P1 and C3, REV-241's points and the faults fixed
- id: wp8.08-walk
  resource: records/design/audit/wp8.08-criteria.md
  title: K4's walk of Molecular against WCAG 2.2 A and AA
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-10T00:00:00Z'
---

## The Molecular suite in the rebuilt workbench (WP8.08)

Molecular is the third suite in the rebuilt workbench, served as Physics and Continuum are
([The Continuum suite in the rebuilt workbench](the-continuum-suite-in-the-rebuilt-workbench.md)): its six tools'
forms are plain data from `suites/molecular/`, which calls the logic the first shell's pane called,
`gui/web/molecular.py`, and the look, the picks, Prepare's draft and Charge edit's staged edits are kept by the
server by project and model.[^plan] [verified]

### One molecule, read once

- **A pick or a look reads no file.** The molecule's scene names its structure and its colours by read addresses
  that carry a stamp of their text, so a scene that changes only its picks or its background keeps its document,
  and the view loads a document only where it or its files' names changed. Ensemble, Protonation, Charge edit and
  View share the one view *Structure*, built once through the four; Prepare's *Orientation* is a view of its
  own.[^plan] [tested: test_ver106_e_a_residue_found_by_keys_and_one_clicked_are_drawn_selected_with_no_file_read]
- **A residue's key is `<chain>:<number><insertion code>`**, as `A:57`. A click in Mol* writes that key; *Find a
  residue* takes `GLU 57`, `57` or `A:57`; a row of *Titratable groups* carries its group's key. Charge edit picks
  the residue's copy on every chain.[^plan] [verified]
- **The groups' table of a whole pore is slow to draw on a software renderer.** 1,092 titratable groups of the
  twelve chains of 2WCD drew first in 3.2 s from the row's click, on Chromium over SwiftShader.[^measures]
  [verified]

### A stopped structure check in the workbench's words

Each of the structure's seven checks raises `SymmetryGateError` with its `criterion` and `numbers`, as the region's
checks do, and `gui/web/checks.py` words each: a title, what is wrong with its numbers as the workbench shows them,
what to change and a link to the value. The channel's drift, no named check, keeps the library's message; the
deposited 2WCD file is stopped by the orientation check, its tilt against its limit.[^plan]
[tested: test_ver48_each_structure_check_carries_its_criterion_and_numbers_and_is_worded]

### What the browser, Mol* and the queue did

- **A class's `display` outdoes the `hidden` attribute.** The table's filter box, hidden by `hidden` where the table
  has no row, still showed: the strip's `display: flex` is an author rule, and beats the browser's own `[hidden]`
  rule. A hidden filter is `display: none` by its own rule.[^measures] [verified]
- **A number field with a step showed the value snapped to it.** An estimated tilt of 22.978° showed as 23.0
  while the field kept a step; the angles, the centre and the radius scale have none.[^plan] [verified]
- **Mol*'s hover label is not accessible.** Its label of the residue under the pointer stood over the canvas at
  3.3:1, a second line at 1.6:1, could be neither dismissed nor hovered, and named the file by its blob's address
  (WCAG 2.2 1.4.3, 1.4.13). It is hidden, `.msp-highlight-toast-wrapper`, and the view's readout names the residue
  instead.[^walk] [verified]
- **Mol* 5.13.1 takes a clip plane's normal along −y for +y.** MolViewSpec's loader turns the viewer's own plane,
  normal +y, onto the normal given about their cross product, and a normal along −y gives none: the plane keeps its
  +y normal. A clip plane drops the half its normal points into, so *Cut away the front half*, its normal −y where
  the view looks along +y, cut the far half and left every atom in front of the axis drawn: a 9 by 9 grid over the
  canvas picked 5 atoms over 1 Å on the camera's side. `molview/drawing.py:_cut` gives such a plane its normal +y with
  `invert`, and the grid picks none (REV-8.08-2).[^wp809]
  [tested: test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut]
- **A text box left holding a residue picked elsewhere picks nothing when it is typed again.** After a pick in the
  molecule or the table, *Find a residue* kept its old text, so the same text typed again was no change and wrote
  nothing (2.1.1); a pick from the molecule, the table or Charge edit's *Residue* empties it.[^walk] [verified]
- **A build is not ended before its child exists.** The queue marks an entry running before it spawns the child,
  and a poll in that window took the build for one that stopped with no word, failing it and removing its case
  folder; `SolverProcess.ended` is true only once the child has an exit code. A cancelled build drops at its
  stage's end: Protonation's, cancelled on the whole pore, 78 s after the build started.[^walk] [verified]

[^plan]: WP8.08's plan, `records/plans/phase-8/wp8.08-molecular.md`: D3 to D10, *Verification*, and the Outcomes of
    items 7 and 8; `225afb8`'s commit for the queue.
[^measures]: `records/design/audit/wp8.08.json`, P1 and `faults_fixed`, the measures of item 8.
[^wp809]: WP8.09's plan, `records/plans/phase-8/wp8.09-meso.md`, item 4's Outcome; the bundle's `EOt`, which builds a
    clip object from a MolViewSpec `clip` node.
[^walk]: `records/design/audit/wp8.08-criteria.md`, K4's walk and REV-241's points, its faults fixed at `e553fe4` and
    `377f75e`.
