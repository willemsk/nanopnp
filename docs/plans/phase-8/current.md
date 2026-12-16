# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15 and 16 December; WP8.01 to WP8.12 and WP8.20 to
WP8.22 delivered, WP8.13 delivered and reviewed on 16 December; the audit folded in on 13 December; WP8.13's PR
awaits CI and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Today's workbench is gone: the new workbench opens, the only one, and the classic flag
is refused. Every one of the 52 things the old workbench did is in the new one, waits for a later step, or left by
your ruling. Settings now holds colour themes of your own and the store's size with its two clean-up buttons, as you
ruled; the guide has lost its classic chapter and shows the new workbench in six pictures. Your marks on the digest
are acted on: shorter setting descriptions, the colours beside their controls, and a form's number box wide enough
for its value.

**Cost.** The package's review is done: its four findings are fixed and none is left open. CI and the merge remain, and
you act once more, at the merge. The package took 1 session, 5.3 agent hours and 8 touches. After the
merge, a small chore writes two of your marks down as general rules: short setting descriptions, and no box cutting
its value.

**What could go wrong.** A theme you make is not checked for contrast, as you ruled. An install from the source
without Node has no workbench; a release carries it built. A few number boxes outside the forms may still cut a long
value until each screen is next changed.

**Your call.** Nothing until the merge. *Recommendation:* merge once CI is green; the review's findings are fixed.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.12 and WP8.20 to WP8.22, the last [the tree of results](wp8.12-the-tree-of-results.md)
  ([its review](../../code_reviews/wp8.12-4.md)), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.13, delivered and reviewed:** [WP8.13, today's workbench leaves](wp8.13-todays-workbench-leaves.md), with
  [the list of what today's workbench does](what-todays-workbench-does.md) and
  [RUL-8.13-1 and RUL-8.13-2](../../../specification/history/wp8.13-todays-workbench-leaves.md); all 15 items built,
  the measures in [its audit](../../design/audit/wp8.13.json), round 4's marks in
  [the record](../../design/reviews/2026-12-16-frame.md); [its review](../../code_reviews/wp8.13-2.md) fixed four
  findings and left none open. Open: REV-8.13-1 (the next change of each screen).
- **Next:** CI on WP8.13's PR and its merge (`/np-ship`), then the follow-up chore of the two general rules, then WP8.23's plan.
- **Waiting on the author:** the merge of WP8.13's PR.
