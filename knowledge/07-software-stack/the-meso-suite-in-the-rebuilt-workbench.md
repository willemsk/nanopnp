---
type: Library Behaviour
title: The Meso suite in the rebuilt workbench (WP8.09)
description: How Meso's three tools share one set of views that follow the tool shown, how work off the queue reaches the views and a screen reader, what a model's reads cost on the whole pore, and what the browser and the map did that the measures and WCAG 2.2's walk found.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.09-plan
  resource: records/plans/phase-8/wp8.09-meso.md
  title: WP8.09 plan, D1 to D14, and the Outcomes of items 6 to 10b
- id: wp8.09-measures
  resource: records/design/audit/wp8.09.json
  title: The record of WP8.09's measures, K1 to K4, K11, C1 to C3, P1, P2, REV-266's points and the faults fixed
- id: wp8.09-walk
  resource: records/design/audit/wp8.09-criteria.md
  title: K4's walk of Meso against WCAG 2.2 A and AA
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-11T00:00:00Z'
---

## The Meso suite in the rebuilt workbench (WP8.09)

Meso is the fourth suite in the rebuilt workbench, served as Molecular is
([The Molecular suite in the rebuilt workbench](the-molecular-suite-in-the-rebuilt-workbench.md)): its three tools'
forms are plain data from `suites/meso/`, which calls the logic the first shell's pane called, `gui/web/meso/`, a
`MesoLook` its input; the server keeps the look, the point, the pick and a held edit by project and model.[^plan]
[verified]

### One set of views, following the tool shown

- **A shared view follows the tool by a write, not by the form's read.** Density, Outline and Charge map open the
  same *Structure*, *Map* and *Residues*; the host sends the tool's `shown` write as its row is selected. A form
  read that also moved the tool, publishing nothing, left the later `shown` write no change to make, and the views
  kept the tool before; the write alone moves it.[^plan]
  [tested: test_ver102_n_a_tools_shown_write_hears_its_row_selected]
- **A read in flight misses a write heard meanwhile.** A view whose scene was being read when a write's topic came
  kept the scene before it. `workbench.server.heard()` counts the writes a page has heard, and a view reads again
  where the count moved over its read.[^measures] [verified]
- **Choosing a vertex is a topic no scene hears.** Choosing said `meso:look`, on which every view read its scene
  again mid-drag, a frame of 110 to 213 ms; `meso:chosen` is heard by the map's marks alone. While a mark is held the
  map keeps its camera and its plot's top left corner, so a readout that grows moves no vertex from under the
  pointer: P2 then missed 0 of 30 steps, 30.8 ms at the 95th percentile.[^measures] [verified]

### Work off the queue, and what a read costs

- **A delayed call names the topics it changed.** *Measure*, *Seed from the map* and the deployed charge's drawing
  are spawned processes that `Opened.later` polls; the call returns its topics and the pump publishes them, so the
  views read again as the work ends. Each says its end in a note, which the properties pane's one polite status
  says (WB-96).[^plan] [tested: test_ver102_o_a_note_a_write_adds_is_said_by_the_panes_status_and_the_first_draw_is_silent]
- **A read keyed to the walk's last stage ingests the mesh.** Every read of a built model keyed the walk to stage
  11, whose key reads the deployed mesh: py-spy put 76 % of the workers' samples in meshio, and a press of Charge
  map's row made five reads at once, 3 to 8 s each, on the whole pore. Keyed to the model's own last stage, a read
  takes 0.03 s, and the pore's Charge map opens in 0.9 to 2.5 s.[^measures] [verified]
- **The whole pore's numbers.** On the twelve chains of 2WCD, Chromium over SwiftShader: *Residues*' first draw
  4,666 ms; a tool opened in 2.5 s at most (C1); the map's frames 63.5 ms at the 95th percentile (C2). On residues
  100 to 130 the fixture builds in 15 s, a form reads in 0.1 to 0.2 s, a map in 0.4 s at most, and the deployed
  charge draws in 1.8 s.[^plan] [verified]

### What the browser and the map did

- **A model file that holds no value of its own still loads.** `BuiltModel.loads()` took a file with no value for
  one that does not load, so a bare continuum model read as *does not load* in every Continuum and Meso
  form.[^plan] [verified]
- **Mol* reads the structure's first frame by its address.** The scene names the structure with `&frame=0`, which
  `meso.Scene.files` lists among the files it reads.[^plan] [verified]
- **Names on points a few pixels apart stand past the plot.** At 320 × 256, three failed checks' names on points 4 px
  apart stood one over another past the plot's bottom edge; a name moves to the nearest free place a pixel at a time,
  and where none is left the names stack down the plot.[^walk] [verified]
- **A dialog's question is its description.** *Discard edit…*'s confirmation, with the focus on Cancel, said
  nothing of the loss to a screen reader until its question described the dialog (WCAG 2.2 4.1.2).[^walk]
  [verified]
- **A colour bar's ends need room of their own.** Under WCAG 2.2's text spacing, and on the deployed charge at any
  spacing, the bar cut its ends' texts; they wrap within their column, or the high end stands under the low under a
  narrow map, breaking between the number and its unit.[^walk]
  [tested: test_ver103_p_a_bars_long_ends_wrap_whole_within_its_row_under_a_narrow_map]
- **A map with no layer kept the last one's bar.** While the deployed charge drew, the map's scene held no layer,
  and its column, hidden by `hidden`, still showed the lattice's bar and worst planes under the note: the column's
  `display: flex` outdoes the attribute, as the Molecular suite's filter box found. The column has its own `[hidden]`
  rule, and the note stands in the plot's frame.[^review] [verified]

[^plan]: WP8.09's plan, `records/plans/phase-8/wp8.09-meso.md`: D1 to D14 and the Outcomes of items 6, 8, 9 and 10b.
[^measures]: `records/design/audit/wp8.09.json`, the marks C1, C2, P1 and P2 and `faults_fixed`, the measures of item 10.
[^review]: `records/design/reviews/2026-12-12-meso.md`, the round's verdicts and the fault fixed at item 12.
[^walk]: `records/design/audit/wp8.09-criteria.md`, K4's walk and its faults fixed, `def65c20` the last.
