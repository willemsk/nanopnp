# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.08 delivered and merged, the
last as `v0.9.0-alpha.6`; the rebuild planned as WP8.03 to WP8.19; WP8.09, Meso, built on 12 December 2026, its pull
request waiting for the review.** Navigation; `SPECIFICATION.md` governs; an unmerged branch is not
shipped. Only Phase 8's packages edit this page (§8.4.4); its word target is in the *Handoff Rules* of [the streams'
page](../current.md).

## In brief

**What changes.** Meso is the fourth suite in the new workbench. Select a continuum model and three tools stand under
it: Density, Outline and Charge map. Each shows the molecule, side on with its near half cut away, with the residues'
table under it and the map at their right, and all three stay drawn as you move between the tools. An outline's
vertices are chosen, moved, added and deleted by the keyboard as by the mouse. One subunit cuts the charge overlay to
that subunit's wedge of the ring. A check that stops a build is said in plain words, its place marked on the map. As
you marked, the charge map now opens on the 90th percentile, where more of the charge shows; you kept the other
twelve cards.

**Cost.** One carried session. Nothing new to install.

**What could go wrong.** The molecule opens small in its wide view, as you kept it; its buttons zoom it. A drag test
of the map fails now and then when the tests run side by side, and passes alone.

**Your call.** The merge, after the review. *Recommendation:* merge once the review's findings are fixed; your
verdicts are in and every check passes.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`. The trial is delivered and
  ruled (WP8.01, WP8.02).
- **Merged:** [WP8.03](wp8.03-the-ground.md), [WP8.04](wp8.04-the-frame.md),
  [WP8.05](wp8.05-the-shared-views.md), [WP8.06](wp8.06-physics.md), [WP8.07](wp8.07-continuum.md) and
  [WP8.08](wp8.08-molecular.md), the last as `v0.9.0-alpha.6`: VER-101 to VER-106 pass. Open: REV-8.06-1 to
  REV-8.06-3 and REV-8.07-1 (WP8.16), REV-8.07-2 (a lock over the queue's polls), REV-8.08-1 and REV-8.08-3
  (WP8.17), REV-8.05-2 (Phase 10).
- **WP8.09, Meso, is built** ([its plan](wp8.09-meso.md);
  [RUL-8.09-1 to RUL-8.09-5](../../../specification/history/wp8.09-meso.md)): VER-107 passes; every mark is met
  ([the record](../../design/audit/wp8.09.json)); its digest ruled
  ([the record](../../design/reviews/2026-12-12-meso.md)). Open: REV-8.09-1 (WP8.12), REV-274's points 1, 3 and 5
  (WP8.14, WP8.16).
- **Next:** the review, `/np-ship wp 8.09`, on the package's pull request.
- **Waiting on the author:** the merge of the package's pull request, after the review.
