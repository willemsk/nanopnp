# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.06 delivered and merged, the last
as `v0.9.0-alpha.4`; the rebuild planned as WP8.03 to WP8.19; WP8.07, Continuum, planned on 9 December 2026, #802
waiting for the merge.** Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's
packages edit this page (§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Continuum is the second suite in the new workbench. Select a continuum model in the project tree
and its three tools stand under it: Region, Mesh and Exposed values. Each row shows whether its part is built,
building or blocked. In Region you drag a grip on the membrane's face, the reservoir's edge or a tube's wall, or
step it with the arrow keys; the value is saved and, as you chose, the region rebuilds itself. The keyboard does
all the mouse does. Mesh lists its parts each with its size box, as you chose, and plots the quality's histogram.
The domains are read from the built region.

**Cost.** One carried session, 8 to 11 agent hours, and about five times you act: this plan, the cards and the
merges.

**What could go wrong.** Each grip's move starts a build of about two seconds, which a further move cancels, so
the picture stays plain lines while you keep moving. A value typed in the form still waits for the build button.
The grips and the rows' states are new and later suites reuse them, so a fault shows in each.

**Your call.** Will you merge the plan, so the step can be built? *Recommendation:* yes: your two answers are
recorded, and its self-check is done.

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
  Open: REV-8.05-2 (a constraint solver, WP8.09).
- **WP8.06, Physics, is merged as `v0.9.0-alpha.4`** ([its plan](wp8.06-physics.md);
  [RUL-8.06-1 to RUL-8.06-5](../../../specification/history/wp8.06-physics.md)): VER-104 passes; every mark is met
  ([the record](../../design/audit/wp8.06.json)). Open: REV-8.06-1 to REV-8.06-3 (WP8.16).
- **WP8.07, Continuum, is planned** ([its plan](wp8.07-continuum.md);
  [RUL-8.07-1 and RUL-8.07-2](../../../specification/history/wp8.07-continuum.md)): the tools' states in the tree,
  Region's grips by pointer and keys with the region rebuilt, the domains read from the region record; VER-105, new.
- **Next:** the plan's review, `/np-plan wp 8.07 review` (under `/np-carry`, its self-check is run); the author
  merges the plan's pull request, #802; then its build, `/np-implement wp 8.07`, from `main`.
- **Waiting on the author:** the plan's merge.
