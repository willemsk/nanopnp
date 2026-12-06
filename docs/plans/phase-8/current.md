# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01, the kit's trial, and WP8.02, the
alternative measured, delivered and merged; the rebuild planned as WP8.03 to WP8.19, none started.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The trial is done and ruled, and the rest of the phase is now planned: the workbench is rebuilt
on the new foundation in sixteen steps and a close. Three lay the foundations, five move the suites one at a
time, and the rest bring the results file and the tree of results, the removal of today's workbench, the
structure's layers, speed, an audit, the guided route with the full guide, and the composer's tool. From the
second step the workbench command opens the new workbench, which grows suite by suite, and today's stays one
flag away. The new workbench installs from a release's ready-made package. Nothing a user runs has changed yet.

**Cost.** About 20 sessions, 70 to 130 agent hours and about 130 times you act, three design rounds and five
short comparisons of old and new screens among them.

**What could go wrong.** The default workbench lacks suites for about nine steps; the flag opens the complete
one. A later ruling on the tree could rework the frame. A user who installs from the source gets no new
workbench without a build tool, and is told so.

**Your call.** Will you merge the amended plan? *Recommendation:* yes; its review is done, and the first step,
the ground, changes nothing a user sees.

## Position

- **Phase 8 planned and amended twice** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`.
- **The trial is delivered and ruled** (WP8.01, `v0.8.0-alpha.18`; WP8.02, `v0.8.0-alpha.19`;
  [the report](../../design/trial/report.md); [the map's report](../../design/trial/map-report.md)): the kit
  stands (RUL-P8.2-10); vtk.js draws every (r, z) and 3D view and Plotly every plot of y against x
  (RUL-8.02-3); [the marks](../../design/trial/marks.md) stay as registered.
- **The rebuild is planned** (RUL-P8.3-4): WP8.03 the ground, WP8.04 the frame, WP8.05 the shared views; WP8.06
  to WP8.10 the suites, Physics, Continuum, Molecular, Meso, Study; WP8.11 the results file, WP8.12 the tree;
  WP8.13 today's workbench leaves; WP8.14 to WP8.18 the layers, performance, the audit, the guided route, the
  composer's tool; WP8.19 the close, `v0.9.0`.
- **Ruled for every package:** the rebuilt workbench is the default from WP8.04, today's at `--classic`
  (RUL-P8.3-1); the front end is built into the release's wheel (RUL-P8.3-3); a moved suite ends with a
  comparison digest (RUL-P8.3-5); the plugin interface is documented and may change (RUL-P8.3-6).
- **Next:** the amendment's pull request, reviewed ([its report](../../code_reviews/pr763.md)), is yours to
  merge; then `/np-carry wp 8.03` plans and builds the ground, in a session on Sonnet 5.5 at medium.
- **Waiting on the author:** that merge; then WP8.04's design round (RUL-P8.3-2).
