# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.14,
WP8.20 to WP8.28 and WP8.30 to WP8.32 delivered and merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The sweep's generators and the cluster script are planned. A sweep will say how its values are made:
even, logarithmic or mirrored steps, or a seeded random sample. A table of points will come from a CSV file, linked
or copied in. A sweep will say about how long it takes, and one command will write a script that runs it on a
cluster. The library and the command line come first, Sweep's form in a second pull request.

**Cost.** About 2 sessions, 8 to 11 agent hours and about 6 touches. No new dependency.

**What could go wrong.** A later release of the sampling library could give other points for one seed, which a test
would catch. The estimate can be well off where a study's runs differ much in time.

**Your call.** Did you mean both ways of bringing in a CSV to be offered in the workbench too? *Recommendation:* yes,
as the plan reads your answer.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.28 and WP8.30 to WP8.32, the last
  [Study's runs and setup](wp8.28-studys-runs-and-setup.md) (PRs #1016 and #1018, the open series' next alpha; reviews
  [of part 1](../../code_reviews/wp8.28-2.md) and [of part 2](../../code_reviews/wp8.28-3.md); VER-121, WB-140 to
  WB-143, [RUL-8.28-1 to RUL-8.28-6](../../../specification/history/wp8.28-studys-runs-and-setup.md);
  [the author's marks](../../design/reviews/2026-12-22-study.md)). Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.26-3 (its chore, RUL-p801-5), REV-8.27-1, REV-8.27-2, REV-8.31-1 and
  REV-8.32-1 to REV-8.32-7 (the author's), REV-8.28-2 (the next change of the shared views' states), REV-8.28-3 (WP8.15), REV-8.28-6 (WP8.16), and
  REV-8.28-4, REV-8.28-5 and REV-8.28-7 (the next change of what each names).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to WP8.18, then
  WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Planned:** [WP8.29, the sweep's generators and the cluster script](wp8.29-the-sweeps-generators-and-the-cluster-script.md)
  (VER-123; WB-144, WB-145;
  [RUL-8.29-1 to RUL-8.29-4](../../../specification/history/wp8.29-the-sweeps-generators-and-the-cluster-script.md)),
  a stack of two parts, built serially, on WP8.28's reads of a sweep and of a run to come.
- **Next:** `/np-implement wp 8.29` once the plan's pull request has merged; its review is
  [done](../../code_reviews/wp8.29.md).
- **Waiting on the author:** the plan's merge.
