# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.14,
WP8.20 to WP8.28 and WP8.30 to WP8.32 delivered and merged; WP8.29 delivered, its pull requests open.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The sweep's generators and the cluster script are built. A sweep says how its values are made: even,
logarithmic or mirrored steps, or a random sample that its seed repeats. A table of points comes from a CSV file,
linked or copied in. A sweep says about how long it takes, and one command or one button writes a script that runs it
on a cluster. Your marks on Sweep are applied: its explanations stand behind (i) symbols, and its names above their
boxes in a narrow pane.

**Cost.** What is left is the review, about a session, then your merge of two linked pull requests.

**What could go wrong.** A later release of the sampling library could give other points for one seed, which a test
would catch. Until the small change after the merge, Sweep looks different from the other screens.

**Your call.** Nothing until the two pull requests are ready. *Recommendation:* merge the top one, which brings in both.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.28 and WP8.30 to WP8.32, the last
  [Study's runs and setup](wp8.28-studys-runs-and-setup.md) (PRs #1016 and #1018).
  Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.26-3 (its chore, RUL-p801-5), REV-8.27-1, REV-8.27-2, REV-8.31-1 and
  REV-8.32-1 to REV-8.32-7 (the author's), REV-8.28-2 (the next change of the shared views' states), REV-8.28-3 (WP8.15), REV-8.28-6 (WP8.16),
  REV-8.28-4, REV-8.28-5 and REV-8.28-7 (the next change of what each names), and REV-8.29-1 (its chore, right after
  WP8.29's merge).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to WP8.18, then
  WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Delivered, not merged:** [WP8.29, the sweep's generators and the cluster script](wp8.29-the-sweeps-generators-and-the-cluster-script.md)
  (VER-123; WB-144, WB-145;
  [RUL-8.29-1 to RUL-8.29-7](../../../specification/history/wp8.29-the-sweeps-generators-and-the-cluster-script.md);
  [the author's marks](../../design/reviews/2026-12-23-sweep.md)), a stack of two parts, part 1 PR #1037.
- **Next:** `/np-ship wp 8.29`, which reviews each part, then the author's merge of the stack; then REV-8.29-1's chore,
  which brings the marks' two rules to every other screen; then `/np-plan wp 8.15`, the performance package.
- **Waiting on the author:** nothing until both parts are ready.
