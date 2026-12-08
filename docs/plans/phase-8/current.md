# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.05 delivered and merged, the
frame as `v0.9.0-alpha.2` and the shared views as `v0.9.0-alpha.3`; the rebuild planned as WP8.03 to WP8.19;
WP8.06, Physics, planned on 8 December 2026, its plan waiting for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Physics is the first suite in the new workbench. You select a physics model in the project
tree, and its five tools stand as rows under it: Equations, Electrolyte, Conditions, Variable names and Exposed
values. Each has its form and its view: the equations as mathematics, the two plots of the corrections, the
boundaries drawn on the pore's radial plane, and two tables. An exposed value keeps its short name, its label
shown first. A link in the problems list or the changed list
takes you to the field itself. Conditions opens on the whole region, so every boundary is in view. Today's
workbench keeps Physics as it is, one flag away. The step ends with cards that show each new screen beside
today's, for your verdict.

**Cost.** One carried session, 12 to 16 agent hours, and about eight times you act: three questions, this
plan, the cards and the merges. Nothing new to download.

**What could go wrong.** The form built here serves every later suite, so a fault in it shows in each. The study
a model is shown in, the picked boundary and the mesh's switch are shared by two browser tabs, and forgotten
when the workbench restarts. The speed checks on a large mesh run on the trial's pore, not on a project of
yours.

**Your call.** Will you merge the plan, so the step can be built? *Recommendation:* yes: you ruled its three
questions, and its self-check is done.

## Position

- **Phase 8 planned and amended twice** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`.
- **The trial is delivered and ruled** (WP8.01, WP8.02; [the report](../../design/trial/report.md)): the kit
  stands (RUL-P8.2-10).
- **WP8.03, the ground, is merged** ([its plan](wp8.03-the-ground.md)): VER-101 passes.
- **WP8.04, the frame, is merged as `v0.9.0-alpha.2`** ([its plan](wp8.04-the-frame.md);
  [RUL-8.04-1 to RUL-8.04-5](../../../specification/history/wp8.04-the-frame.md)): `nanopnp gui` opens the frame,
  today's workbench at `--classic`; VER-102 passes.
- **WP8.05, the shared views, is merged as `v0.9.0-alpha.3`** ([its plan](wp8.05-the-shared-views.md);
  [RUL-8.05-1 and RUL-8.05-2](../../../specification/history/wp8.05-the-shared-views.md)): VER-103 passes; every
  mark is met ([the record](../../design/audit/wp8.05.json)); reviewed ([the report](../../code_reviews/wp8.05-2.md)).
  Open: REV-8.05-2 (a constraint solver, WP8.07), REV-8.05-3 (WP8.06).
- **WP8.06, Physics, is planned** ([its plan](wp8.06-physics.md);
  [RUL-8.06-1 to RUL-8.06-3](../../../specification/history/wp8.06-physics.md)): a suite's tools as rows under
  its items in the tree, each form served by its plugin's Python side; VER-104, new.
- **Next:** the author merges the plan's pull request, #794; then its build, `/np-implement wp 8.06`, from `main`.
- **Waiting on the author:** the plan's merge.
