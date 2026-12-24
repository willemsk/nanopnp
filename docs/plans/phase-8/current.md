# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.15
and WP8.20 to WP8.32 delivered and merged (WP8.15's measure on the graphics card is left for a chore); WP8.16
planned on 24 December.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The performance package is in. A click on a large mesh moves about a kilobyte where it moved two
megabytes. Past eight maps, 3D views and molecules, the hidden one looked at longest ago gives its graphics memory
up until you return. A cleaned store is noticed within a second. A big project starts within 6 seconds, where it took
two to three minutes. In software every map meets its speed.

**Cost.** Three linked pull requests, which add no dependency.

**What could go wrong.** The speed on a graphics card is not known: Google refused the first attempt before it
started, and a later chore makes the one left.

**Your call.** None. Tell a session when your other Colab session has ended, and it can measure the card. The polish
package, WP8.16, is planned; merging its plan approves it.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.15 and WP8.20 to WP8.32, the last
  [the performance package](wp8.15-the-performance-package.md) (PRs #1049, #1050 and #1052, `v0.9.0-alpha.27`; reviews
  [of part 1](../../code_reviews/wp8.15-2.md), [of part 2](../../code_reviews/wp8.15-3.md) and
  [of part 3](../../code_reviews/wp8.15-4.md); VER-124, WB-146, WB-147,
  [RUL-8.15-1 to RUL-8.15-4](../../../specification/history/wp8.15-the-performance-package.md)); its item 14, the
  card's run, is left for a chore (RUL-8.15-5).
  Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.27-1, REV-8.27-2, REV-8.31-1 and
  REV-8.32-1 to REV-8.32-7 (the author's), REV-8.15-3 (the author's), REV-8.28-2 (the next change of the shared views'
  states), REV-8.28-6 and REV-8.15-2 (WP8.16), REV-258 (the card, a chore's),
  REV-8.28-4, REV-8.28-5 and REV-8.28-7 (the next change of what each names) and REV-8.29-2 (the next change of a
  sweep plan's warnings).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to WP8.18, then
  WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Next:** the author's merge of [WP8.16's plan](wp8.16-the-audit-and-polish.md), reviewed
  ([the report](../../code_reviews/wp8.16.md)): four linked pull requests with a *Units* setting (VER-125, WB-148, WB-149,
  [RUL-8.16-1 to RUL-8.16-8](../../../specification/history/wp8.16-the-audit-and-polish.md)), which depends on
  nothing unmerged; its merge approves it, and `/np-carry wp 8.16` then builds it.
- **Waiting on the author:** word that their other Colab session has ended, before the chore on the card
  ([REV-258](../../project/review/REV-258.md)).
