# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6 and 13 December; WP8.01 to WP8.11 delivered and merged; the
audit folded in on 13 December; WP8.20 built, reviewed and shipped to CI.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its
word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The frame tightened and made robust is built, measured, judged and reviewed. The suite bar is a slim column
of icons, both side panes fold, Focus mode clears the screen, and at 1280 pixels the views get 802 pixels. On a wide
screen the tree and settings now grow with the window, and the tree's sub-items sit closer to their parents, as you
marked. Each tool's main button and its checks' result stay in view. The tree makes, clones, renames and deletes
models; a lost connection is said and recovered; the bottom panel has progress bars, Retry and a searchable log.

**Cost.** What remains is the merge, one touch for you.

**What could go wrong.** CI may find a fault in a part this large; the fix would then take another short session.

**Your call.** The review left one nit open, REV-8.20-1 (the digest names a test the review dropped).
*Recommendation:* leave the record as of its date, and merge once the checks pass.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.11, the last [the results file](wp8.11-the-results-file.md). Open: REV-8.06-1 and
  REV-8.06-3 (WP8.16), REV-8.06-2 and REV-8.07-1 (WP8.21), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.09-1 (WP8.12), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Shipped, awaiting merge:** [WP8.20, the frame tightened and made robust](wp8.20-the-frame-tightened-and-made-robust.md)
  ([RUL-8.20-1 to RUL-8.20-3](../../../specification/history/wp8.20-the-frame-tightened-and-made-robust.md)), its plan
  merged; all 15 items done, REV-8.07-2 and REV-8.10-2 fixed, the digest's marks applied
  ([the review](../../design/reviews/2026-12-14-frame.md)).
- **Next:** WP8.20's CI and merge; then WP8.21.
- **Waiting on the author:** the merge of WP8.20's pull request.
