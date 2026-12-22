# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.14,
WP8.20 to WP8.27 and WP8.30 to WP8.32 delivered and merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: Study's list of runs and the study's setup. The list gains a filter
and stays quick when long; a sweep folds under one row, is listed after a restart and is cancelled as one, and two
buttons finish it. Two tabs show a run's manifest and what differs between two runs. Study setup gets checkboxes
for its outputs and a summary of the run to come; the project map gets a button that runs every study not yet run.

**Cost.** About 3 sessions and 10 to 16 agent hours, with your merge of this plan, your marks on its screens, and
your merge of two linked pull requests.

**What could go wrong.** A layout saved earlier gains two tabs in Runs. Five small points from the last review are
still open, among them that Back from a cell opened on the map lands on the study's first page, not on the map.

**Your call.** Merge the plan's pull request to approve it, or name a decision to change. *Recommendation:* merge;
your three choices are in.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.27 and WP8.30 to WP8.32, the last
  [the project tree, the map and the Library](wp8.32-the-project-tree-the-map-and-the-library.md) (PR #989, the open
  series' next alpha; [its review](../../code_reviews/wp8.32-2.md); VER-120, WB-132 to WB-139,
  [RUL-8.32-1 to RUL-8.32-6](../../../specification/history/wp8.32-the-project-tree-the-map-and-the-library.md)).
  Before it [the library of models](wp8.31-the-library-of-models.md) (PR #960, `v0.9.0-alpha.22`; FR-50, VER-119,
  [RUL-8.31-1 to RUL-8.31-4](../../../specification/history/wp8.31-the-library-of-models.md)); Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-8.10-5 (WP8.28), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.26-3 (its chore, RUL-p801-5), REV-8.27-1, REV-8.27-2, REV-8.31-1 and
  REV-8.32-1 to REV-8.32-7 (the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to WP8.18, then
  WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Planned:** [WP8.28, Study's runs and setup](wp8.28-studys-runs-and-setup.md) (VER-121, WB-140 to WB-142,
  [RUL-8.28-1 to RUL-8.28-3](../../../specification/history/wp8.28-studys-runs-and-setup.md)), a stack of two
  parts; all it builds on is merged, and WP8.29 builds on it. Reviewed in a fresh context, its twelve findings
  applied ([the report](../../code_reviews/wp8.28.md)).
- **Next:** the author's merge of the plan's pull request, then `/np-carry wp 8.28`.
- **Waiting on the author:** the merge of WP8.28's plan.
