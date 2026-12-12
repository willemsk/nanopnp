# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.09 delivered and merged, the
last as `v0.9.0-alpha.7`; the rebuild planned as WP8.03 to WP8.19; WP8.10, Study and the runs, planned on 12
December 2026, its plan's pull request waiting for the merge.** Navigation; `SPECIFICATION.md` governs; an unmerged
branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its word target is in the *Handoff Rules* of [the streams'
page](../current.md).

## In brief

**What changes.** Study is the fifth suite planned for the new workbench. Select a study and four tools stand under
it: Overview, Study setup, Sweep and Runs. Overview shows the three models, the physics a run uses, each value in its
unit, and what is set and by whom. As you ruled, Study setup draws the study as a graph in the workbench's own
style, each box a button that opens its part, and a new variable takes its unit in a box beside its value. Runs
shows the convergence plot with the rungs under it and every run of the study once, in a table at its right; a
running run's plot follows each solver step. New study is a plus at the head of Studies in the tree.

**Cost.** One carried session, 12 to 16 agent hours, and about five times you act: the three questions, the plan's
merge, the digest's cards and the package's merge.

**What could go wrong.** A run's link to its result waits for the tree of results; until then its line names the
result's folder. The graph stands in four fixed columns, so many outputs give a tall drawing; a card shows it for
your verdict.

**Your call.** The merge of the plan's pull request. *Recommendation:* merge it; your three answers are in it.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`. The trial is delivered and
  ruled (WP8.01, WP8.02).
- **Merged:** [WP8.03](wp8.03-the-ground.md), [WP8.04](wp8.04-the-frame.md),
  [WP8.05](wp8.05-the-shared-views.md), [WP8.06](wp8.06-physics.md), [WP8.07](wp8.07-continuum.md) and
  [WP8.08](wp8.08-molecular.md) and [WP8.09](wp8.09-meso.md), the last as `v0.9.0-alpha.7`: VER-101 to VER-107 pass. Open: REV-8.06-1 to
  REV-8.06-3 and REV-8.07-1 (WP8.16), REV-8.07-2 (a lock over the queue's polls), REV-8.08-1 and REV-8.08-3
  (WP8.17), REV-8.09-1 (WP8.12), REV-274's points 1, 3 and 5 (WP8.14, WP8.16), REV-8.05-2 (Phase 10).
- **WP8.10, Study and the runs, is planned** ([its plan](wp8.10-study-and-the-runs.md);
  [RUL-8.10-1 to RUL-8.10-3](../../../specification/history/wp8.10-study-and-the-runs.md)): nine items, serial. It
  takes REV-261, REV-263, REV-262's list in Study setup and REV-275's points 1, 5 and 6; VER-108 is its clause.
- **Next:** `/np-plan wp 8.10 review`; then, after the plan's merge, `/np-implement wp 8.10`.
- **Waiting on the author:** the merge of the plan's pull request.
