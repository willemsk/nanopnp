WP8.10: Study and the runs, the fifth suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-33; QR-13,
QR-16; VER-44, VER-60; VER-102 (p); VER-108; WB-98 to WB-102; RUL-8.10-1 to RUL-8.10-7; REV-261, REV-262, REV-263,
REV-275, REV-8.10-1). The [plan](../docs/plans/phase-8/wp8.10-study-and-the-runs.md) records the work, [the record of
the measures](../docs/design/audit/wp8.10.json) each mark, and [the audit](../docs/design/audit/wp8.10-criteria.md)
Study against WCAG 2.2.

- **Added**: Study in `nanopnp gui`. Under each study the project tree lists its four tools, Overview, Study setup,
  Sweep and Runs, Runs' row saying the newest run's state. Overview names the three models, each opened in its suite,
  the physics a run uses, each value in its unit with its prefix and who sets it, and each boundary's conditions; its
  view *Case* tables the values set, or the whole case. Study setup lists every value the models expose and the study
  sets in one box of rows, *More values* setting any other path of the case by its label, and draws the study as a
  graph in the workbench's own face, each box a button that opens its part (RUL-8.10-2). Sweep holds an axis a row,
  its removal asked first, and the view *Points*. Runs shows *Convergence*, *Rungs* under it and *Runs*, every run of
  the study once, at their right; a running run's plot follows each Newton step, and a row picked by a click or by
  Enter draws an older run (RUL-8.10-1). A run is named by its place in the study and when it ran, as "Run 2, 12 Dec
  14:03", and its line in the queue by the same place, "Run 2 of charged-tube", a sweep's points and a rebuild not
  counted (RUL-8.10-5, RUL-8.10-6). A run's line in the queue opens Runs on it; a run that ended with no record
  stands there as its own row, failed with its cause or stopped (RUL-8.10-6). A sweep's points stand in Runs under a
  header of their own, each by its label, and a point's line in the queue opens its row (RUL-8.10-7). *Case* stands each value under a header of its
  top-level key. `nanopnp gui --classic` keeps
  today's Study.
- **Added**: *New study*, a + at the head of *Studies* in the tree and a command, opens a dialog of a name and a
  model of each kind, *Create study* held until a name is typed.
- **Added**: a new variable of a study takes its unit in a box beside its value, refused there where the units
  library does not know it (RUL-8.10-3).
- **Added**: continuation, sweep, variable and wave in the glossary, each marked on Study's fields.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md)): a served write's answer may name
  a `tool`, which the host shows with its suite; the commands `app:show-tool`, which carries a queue entry's number to
  the tool's next `shown` write, and `app:ask`, true once confirmed and false where cancelled; a queue entry's `tool`,
  the tool its line opens; a `TableScene`'s `groups`, a small header over each group's rows, and `tips`, a tooltip on
  each row's head. No part of version 0 breaks.
- **Changed**: the convergence plot steps its x ticks by 1, 2 or 5 times a power of ten and its decades evenly, and
  draws a narrow rung's number only clear of the last one drawn; its y title reads "Residual, update". *Stop
  exposing* asks first in every suite. An unset end of a range reads *no limit set*. A study's value says who sets it
  and what it is unset.
- **Changed**: Study shares its logic between both workbenches (`gui/web/study.py`); the sweep's plan and its
  forecast are built once in the rebuilt workbench while the files and the queue's ended runs stand.
  `ResidueCharges.at` calls the kernel once over its near atoms.
- **Changed** (development): `render_workbench.py --kit` measures Study over `study.states.json`.
- **Fixed**: a choice's long list spilled past its popover over its own button, where a release chose a path nobody
  chose; a table wrapped a short cell over three lines; a value refused at its box named a staged file and a case
  path; an axis's value Sweep cannot take was written to the file; a refusal stayed under a box typed back to its
  value; a taken study name was refused with no remedy.
