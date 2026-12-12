# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.09 delivered and merged, the
last as `v0.9.0-alpha.7`; the rebuild planned as WP8.03 to WP8.19.** Navigation; `SPECIFICATION.md` governs; an unmerged branch is not
shipped. Only Phase 8's packages edit this page (§8.4.4); its word target is in the *Handoff Rules* of [the streams'
page](../current.md).

## In brief

**What changes.** Meso, the fourth suite of the new workbench, is merged: Density, Outline and Charge map under a
continuum model, the molecule cut at the axis, a subunit's wedge of the charge, and a failing check said in plain
words at its place on the map. The next package, Study, gives the runs and their graphs the same frame, and opens
the charge map from a graph.

**Cost.** Planning is one session; the build, a carried session as for Meso. Nothing new to install.

**What could go wrong.** Study reads the runs the solver wrote, so a moved project's solved run, which draws no field
on the mesh yet, shows in its plan as a gap. Each risk shows at the plan's review.

**Your call.** Start WP8.10's plan. *Recommendation:* start it; Meso is merged and its open items belong to later
packages.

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
- **Next:** plan WP8.10, Study and the runs (REV-261 to REV-263; REV-275's points 5 and 6), `/np-plan`.
- **Waiting on the author:** nothing.
