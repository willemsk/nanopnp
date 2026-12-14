# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13 and 14 December; WP8.01 to WP8.11 and WP8.20 delivered and
merged; the audit folded in on 13 December; WP8.21 delivered, reviewed, merged and tagged (the open series' next alpha); WP8.22 next.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its
word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Nothing is waiting on you from the shared views. Their second pass is merged: maps read out the value
under the pointer, measure with a ruler, take each colour bar's colours, range and log scale in the settings pane, and
move a chosen point; a range typed from its greater end runs the colours backwards, as you asked. Plots zoom to a
dragged box and pan; tables sort and fold their groups; the molecule keeps its camera; views can be linked, copied and
saved. The review found and fixed three faults, among them a linked map that lost the shared view when reopened.

**Cost.** The package took about 6.8 agent hours and 7 of your touches. The next package, undo and redo, is planned
at the usual size and needs your merge, one touch.

**What could go wrong.** Undo and redo reach every edit the workbench makes, so a missed edit would not undo; the
package's tests restore the files to check this.

**Your call.** None until the next package's pull request asks for its merge. *Recommendation:* merge it once its
review and checks pass.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.11, WP8.20 and WP8.21, the last [the shared views' second
  pass](wp8.21-the-shared-views-second-pass.md), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.09-1 (WP8.12), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.21's record:** [WP8.21, the shared views' second pass](wp8.21-the-shared-views-second-pass.md)
  ([RUL-8.21-1 to RUL-8.21-3](../../../specification/history/wp8.21-the-shared-views-second-pass.md)): items 1 to 14
  done, REV-8.06-2 and REV-8.07-1 fixed, the digest's marks acted on ([the record](../../design/reviews/2026-12-14-views.md)),
  REV-8.21-1 and REV-8.21-2 deferred to WP8.16. VER-106 (m)'s whole-file failure fixed: its probe read the clip's plane before the clipped scene was drawn.
  WP8.22 follows it.
- **Next:** WP8.22, undo and redo: `/np-plan` or `/np-implement` per its plan.
- **Waiting on the author:** nothing until the package's pull request asks for its merge.
