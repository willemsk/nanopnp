# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17 and 18 December; WP8.01 to WP8.13,
WP8.20 to WP8.24 and WP8.30 delivered and merged; WP8.25 planned and its plan reviewed, awaiting the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step, Python beside the workbench, is planned; nothing of it is built yet. Each plot in
Analysis will offer Copy Python, a short script that asks the library for that plot's numbers and figure, and Open
in Marimo, a notebook of the same steps kept in your project. A Console tab will join the bottom panel, running
IPython where it is installed and a plain prompt otherwise, as you chose. The workbench will notice within about a
second when your code changes a project's files.

**Cost.** About 3 sessions, 12 to 20 agent hours and 3 more times you act: the plan's merge, the digest of the new
screens and the package's merge.

**What could go wrong.** Code you run can change or delete a project's files, and undo does not cover it. A release
of IPython could break the console; the plain prompt remains. The plan's review may find faults, which are fixed
before you are asked to merge.

**Your call.** Merge the plan's pull request once its review is done, or name the decision to change.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md) and
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13, WP8.20 to WP8.24 and WP8.30, the last
  [the results extended](wp8.24-the-results-extended.md) (PR #904;
  [its review](../../code_reviews/wp8.24-2.md)); Windows and macOS run at night (RUL-8.30-7). Open: REV-8.06-1 and
  REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package),
  REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's
  nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.13-1 (the next change of
  each screen), REV-8.30-2 (Continuum's next change), REV-8.24-1 (a browser-suite problem, cause not found),
  REV-8.24-2 and REV-8.24-3 (the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to WP8.18, then WP8.19; the project
  re-plans after the close (RUL-P8.4-13).
- **WP8.25, planned:** [Python beside the workbench](wp8.25-python-beside-the-workbench.md), with
  [RUL-8.25-1 to RUL-8.25-3](../../../specification/history/wp8.25-python-beside-the-workbench.md), VER-115 and
  WB-121 to WB-123; eleven items, serial, none built. It depends on nothing unmerged and builds on
  [WP8.22](wp8.22-undo-and-redo.md)'s history, [WP8.23](wp8.23-the-plugin-interface-opened.md)'s tabs and stream and
  [WP8.24](wp8.24-the-results-extended.md)'s exports.
- **Next:** the merge of the plan's pull request, its review's six findings fixed
  ([the report](../../code_reviews/wp8.25.md)); then `/np-implement wp 8.25`.
- **Waiting on the author:** the merge of WP8.25's plan.
