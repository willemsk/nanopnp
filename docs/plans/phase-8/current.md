# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14 and 15 December; WP8.01 to WP8.11 and WP8.20 delivered and
merged; the audit folded in on 13 December; WP8.21 delivered, reviewed, merged and tagged (the open series' next alpha); WP8.22
delivered, reviewed, merged and tagged (the open series' next alpha).** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its
word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Undo and redo are merged: Ctrl+Z takes back the last edit, Ctrl+Shift+Z puts it back, and a new
Edit menu names the step. Next is the results tree, the place where a project's runs and their comparisons are
browsed, renamed and kept. This step is only its plan: a written account of what the tree shows, how an edit to it
is made, and how the tests will prove it, for you to read before any building starts.

**Cost.** The plan is one session of about two agent hours and one touch of yours, its merge. Building comes after.

**What could go wrong.** A plan that leaves a question open would be settled by the builder, not by you; the plan
therefore lists each choice and its recommendation, and a review reads it before you do. The tree's edits will be
undoable at once, since the history already records every write.

**Your call.** None yet; the plan will put its questions to you. *Recommendation:* read the plan's pull request when
it opens.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.11 and WP8.20 to WP8.22, the last [undo and
  redo](wp8.22-undo-and-redo.md), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.09-1 (WP8.12), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.21's record:** [WP8.21, the shared views' second pass](wp8.21-the-shared-views-second-pass.md)
  ([RUL-8.21-1 to RUL-8.21-3](../../../specification/history/wp8.21-the-shared-views-second-pass.md)): items 1 to 14
  done, REV-8.06-2 and REV-8.07-1 fixed, the digest's marks acted on ([the record](../../design/reviews/2026-12-14-views.md)),
  REV-8.21-1 and REV-8.21-2 deferred to WP8.16.
- **WP8.22's record:** [WP8.22, undo and redo](wp8.22-undo-and-redo.md)
  ([RUL-8.22-1 to RUL-8.22-5](../../../specification/history/wp8.22-undo-and-redo.md)): items 1 to 10 done, VER-111
  new, the ledger's 3-18 and 3-20 fixed, the measures in [the audit's record](../../design/audit/wp8.22.json), the
  digest's nine cards kept ([the record](../../design/reviews/2026-12-15-frame.md)).
- **Next:** `/np-plan wp 8.12`, the results tree, once WP8.22's pull request merges.
- **Waiting on the author:** the merge of WP8.22's pull request, once CI passes.
