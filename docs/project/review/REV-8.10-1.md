---
id: REV-8.10-1
title: More values and Values label a value by the words another tool's form gives it under its section
area: interface
severity: medium
status: fixed
ruling: 'found by K4''s walk of WP8.10''s Study (item 7); the author ruled it fixed here, the eleven paths labelled by what they are (RUL-8.10-4, WB-101)'
---

# REV-8.10-1: More values and Values label a value by the words another tool's form gives it under its section

*Area:* interface. *Severity:* medium. *Found:* WP8.10's walk of WCAG 2.2's A and AA criteria, 2.4.6 Headings and
Labels ([the walk](../../design/audit/wp8.10-criteria.md)).

Study setup's *More values* offers the case paths a study may set in one list, 89 on the fixture's study, each by
`fields.label_of`, a label two paths share said with its section (`src/nanopnp/gui/workbench/suites/study.py:879-897`,
D4); a path once set is a row of *Values* under the same label (`study.py:1174`). Some labels are the words Continuum's and Physics' forms give a field under its
section's title, and they read alone in a flat list. Walked at `4c8ddea` through Chromium's accessibility tree, the
listbox "More values" holds the options "Wall" (`numerics.mesh.wall_h_nm`), "Global size" (`numerics.mesh.maxh_nm`),
"Protein", "Electrolyte", "Outer boundary" and "Axis in the pore" (`numerics.mesh.sizes.*`), "Boundary layer"
(`numerics.mesh.boundary_layer`), "Axis" (`structure.symmetry.axis`), "Model" (`physics.model`, beside the form's
*Molecular model*, *Continuum model* and *Physics model*), "Wall boundaries" and "Distance cap"
(`numerics.wall_distance.*`). A screen reader hears "Protein", the 76th of 89 options, with nothing to say it is a
mesh size; a sighted user may guess it from its neighbours. Chosen and set to 0.4, the row of *Values* reads
"Protein", its box "Protein", its lines "Set by the study; the continuum model gives unset." and "from the continuum
model. Range: from 0.". The labels do not describe their purpose (2.4.6, AA).

The fix is a few lines, a label for these paths that names its section, as "Mesh size at the protein", "Mesh size,
global", "Symmetry axis", "Equations" or "Wall distance's cap", in *More values* and in *Values* alike. It moves D4's
"its field's label" and VER-108 (c)'s "its field's label first", which `test_gui_study.py` checks as
`label_of(value.path)`, so the walk leaves it for the author.

*Recommendation:* fix it in WP8.10, before the digest: a map in `suites/study.py` of the paths whose field's label
leans on its section, read by `_more_offered` and `_values`, with D4 and VER-108 (c) reading "its label, which names
its section where the field's alone does not". The alternative, every label of *More values* followed by its section
("Protein, mesh sizes"), is longer for the 85 labels that need none.
