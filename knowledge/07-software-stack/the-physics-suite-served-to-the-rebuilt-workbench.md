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
  resource: docs/plans/phase-8/wp8.06-physics.md
  title: WP8.06 plan, D1, D2, D6 and D8, and the Outcomes of items 2 to 9
- id: wp8.06-measures
  resource: docs/design/audit/wp8.06.json
  title: The record of WP8.06's measures, K1 to K4, K11 and C1 to C3, and the faults fixed
- id: wp8.06-walk
  resource: docs/design/audit/wp8.06-criteria.md
  title: K4's walk of Physics against WCAG 2.2 A and AA
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-08T00:00:00Z'
---

## The Physics suite served to the rebuilt workbench (WP8.06)

Physics is the first suite in the rebuilt workbench. Its five tools are served: each names a read and a write of
the plugin's Python side, `physics/pane` and `physics/set`, and the host draws the form the read returns as plain
data (`gui/workbench/forms.py`), so the suite's front end only registers its tools (ADR-004's *Plugins*; QR-13; the
plan's D1).[^plan] [verified]

### The served form

- **One logic, one place.** What the first shell's pane decided without NiceGUI moved to `gui/web/physics.py`,
  which the served side calls, and the labels to `gui/web/fields.py`; the first shell itself left at WP8.13.[^plan]
  [verified]
- **What is shown is the server's.** *Shown in*, the picked boundary and *Show mesh* are kept by project and model
  in the server's memory: every tab shares them, and a restart forgets them (D6).[^plan] [verified]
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

[^plan]: WP8.06's plan, `docs/plans/phase-8/wp8.06-physics.md`: *Grounding*, D1, D6 and D8, and the Outcomes of
    items 2 to 9.
[^measures]: `docs/design/audit/wp8.06.json`, `faults_fixed`, the measures of item 9.
[^walk]: `docs/design/audit/wp8.06-criteria.md`, K4's walk, its faults fixed at `159b4e4`.
