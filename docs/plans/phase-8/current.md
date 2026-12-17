# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16 and 17 December; WP8.01 to WP8.13 and
WP8.20 to WP8.22 delivered; WP8.23 in progress; WP8.30 added after it on 17 December.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** One step joins the plan, right after the plugins step now being built: the workbench's own tests
become faster and steadier, as you asked. Each test worker opens one browser and one server per kind of project
instead of one per file, tests wait for what they need instead of sleeping a fixed time, work is spread evenly
across workers, and solved example projects and the browser download are reused. The leftover-process bug fixed in
the tests is also fixed in the program itself on macOS. A check refuses any new fixed wait. It starts once the
plugins step merges, as you chose, so the two never edit the same test files.

**Cost.** About 1 to 2 sessions, 8 to 14 agent hours and 3 touches: this amendment's merge, its plan's merge and
its own. Nothing joins the install.

**What could go wrong.** Shared browsers and servers can leak one test's state into the next; each test resets what
it reads, and five clean runs in a row are required. The speed-up is measured, not promised: the test run that holds
the browser tests takes 14 to 17 minutes today, predicted 10 to 12 after.

**Your call.** Merge this amendment; its review's five findings are fixed. *Recommendation:* merge; your four answers are in it.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13 and WP8.20 to WP8.22, the last [today's workbench leaves](wp8.13-todays-workbench-leaves.md)
  ([its review](../../code_reviews/wp8.13-2.md)), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's),
  REV-8.13-1 (the next change of each screen).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.30, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29,
  WP8.15 to WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **The amendment of 17 December** ([RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)):
  WP8.30, the GUI tests made fast and steady, after WP8.23 (criterion 21).
- **WP8.23, in progress:** [the plugin interface opened](wp8.23-the-plugin-interface-opened.md), with
  [RUL-8.23-1 to RUL-8.23-3](../../../specification/history/wp8.23-the-plugin-interface-opened.md); it builds on
  [the ground](wp8.03-the-ground.md) and [undo and redo](wp8.22-undo-and-redo.md), and depends on nothing unmerged; [its review](../../code_reviews/wp8.23.md).
- **Next:** this amendment's merge by the author ([its review](../../code_reviews/pr894.md)); `/np-plan wp 8.30` after WP8.23's merge.
- **Waiting on the author:** the amendment's merge.
