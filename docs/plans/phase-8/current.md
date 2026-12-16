# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15 and 16 December; WP8.01 to WP8.12 and WP8.20 to
WP8.22 delivered; the audit folded in on 13 December; WP8.12's pull-ins and their review written on 16 December,
merged with its PR.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Analysis is built as the last suite of the new workbench, and its package is shipped: a tree of
results where the project tree stands, and its plots beside it. The four review items you pulled in at the ship are
built, reviewed and recorded: an exported project's sweep reads the copy's runs, a comparison can no longer take the
shown run's name, each undo step says what it undoes ("Probe p1 placed"), and numbers take a true minus and raised
powers, ions their raised charges. The review found two gaps in them, both fixed.

**Cost.** The next package is WP8.13, where today's workbench leaves: about one session to plan it and a few to
build it, and one choice from you at its start, which items of today's screens stay.

**What could go wrong.** Removing today's screens can drop a feature nobody listed; the plan lists each one first and
you rule on every line. A few small review items of WP8.12 wait for WP8.16 and are harmless meanwhile.

**Your call.** Nothing waits on you before WP8.13's plan. *Recommendation:* start it once WP8.12 has merged, since
WP8.13 removes screens the merged tree replaces.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.11 (WP8.12 with its PR) and WP8.20 to WP8.22, the last [undo and
  redo](wp8.22-undo-and-redo.md), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.22's record:** [WP8.22, undo and redo](wp8.22-undo-and-redo.md)
  ([RUL-8.22-1 to RUL-8.22-5](../../../specification/history/wp8.22-undo-and-redo.md)): VER-111 new, the digest's
  nine cards kept ([the record](../../design/reviews/2026-12-15-frame.md)).
- **WP8.12, shipped:** [WP8.12, the tree of results](wp8.12-the-tree-of-results.md)
  ([RUL-8.12-1 to RUL-8.12-16](../../../specification/history/wp8.12-the-tree-of-results.md)): items 1 to 26 built,
  VER-112 new; its digest's verdicts built (item 19); items 20 to 23 built four review items the author pulled in
  (REV-8.12-3, REV-8.12-5, REV-8.12-6 fixed, REV-8.12-4 in part), item 25 their records and item 26 their review
  ([the report](../../code_reviews/wp8.12-4.md)): two gaps, fixed in `0bdbcd8`.
- **Next:** `/np-plan wp 8.13` once WP8.12 has merged.
- **Waiting on the author:** the merge of WP8.12.
