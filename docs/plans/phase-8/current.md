# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17 and 18 December; WP8.01 to WP8.13,
WP8.20 to WP8.24 and WP8.30 delivered and merged; WP8.25 delivered, its review next.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Python beside the workbench is built and its screens are kept. Each plot in Analysis offers Copy
Python, a short script that asks the library for that plot's numbers and figure, and Open in Marimo, a notebook of
the same steps kept in your project; both are icons in the plot's toolbar and words under Export. A Console tab ends
the bottom panel, running IPython where it is installed and a plain prompt otherwise, your code coloured and each
output folding. The workbench shows within about a second what your code changes in a project's files.

**Cost.** The build's review and the package's merge remain: about 1 session and 1 time you act.

**What could go wrong.** The review could find faults to fix before the merge. Code you run can change or delete a
project's files, and undo does not cover it. Export's buttons as toolbar icons wait for Export's rework, as you
noted.

**Your call.** None until the review's report; then merge.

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
- **WP8.25, delivered:** [Python beside the workbench](wp8.25-python-beside-the-workbench.md), with
  [RUL-8.25-1 to RUL-8.25-3](../../../specification/history/wp8.25-python-beside-the-workbench.md), VER-115 and
  WB-121 to WB-124; all thirteen items built, serial; the ledger's 5-15, 6-6 and 6-7 fixed; the digest's two rounds
  collected ([round 2](../../design/reviews/2026-12-18-python-2.md)), its last note added to REV-8.24-3.
- **Next:** `/np-ship wp 8.25` (`/np-carry`), the build's review.
- **Waiting on the author:** nothing until the review's report; then the merge.
