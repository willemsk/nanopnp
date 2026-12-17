# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16 and 17 December; WP8.01 to WP8.13 and
WP8.20 to WP8.23 delivered and merged; WP8.30 planned and its plan reviewed on 17 December, its PR awaiting merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step is planned: the workbench's browser tests, which take 14 to 17 minutes of every pull
request's checks and sometimes fail by chance, become faster and steady. Each parallel worker keeps one browser and one
workbench per test state, each test puts back what it reads, tests wait for what they need instead of fixed times,
and the page reports its requests in flight. A lint rule and a guard test keep fixed waits out. Nothing on screen
changes. You chose both recommendations: the page's count of requests, and the browser's download cached only if it
proves faster.

**Cost.** About 2 sessions, 5 to 10 agent hours and 2 more touches, with about 4 hours of CI waited out.

**What could go wrong.** Tests sharing a workbench could see each other's leftovers, which shows as a failed run; the
saving may fall short of the predicted 10 to 12 minutes, which is recorded only.

**Your call.** Do you approve the plan? *Recommendation:* merge it after its fresh review.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13 and WP8.20 to WP8.23, the last [the plugin interface opened](wp8.23-the-plugin-interface-opened.md)
  ([its review](../../code_reviews/wp8.23-2.md)), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's),
  REV-8.13-1 (the next change of each screen).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.30, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29,
  WP8.15 to WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **The amendment of 17 December** ([RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md);
  [its review](../../code_reviews/pr894.md)), merged: WP8.30, the GUI tests made fast and steady, after WP8.23
  (criterion 21).
- **WP8.30, planned:** [the GUI tests made fast and steady](wp8.30-the-gui-tests-made-fast-and-steady.md), with
  [RUL-8.30-1 and RUL-8.30-2](../../../specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md); 17 items,
  serial, on WP8.23's merged tests; [its review](../../code_reviews/wp8.30.md)'s ten findings fixed.
- **Next:** the merge of WP8.30's plan's PR, then `/np-implement wp 8.30` (`/np-carry`).
- **Waiting on the author:** the merge of WP8.30's plan.
