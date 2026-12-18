# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17 and 18 December; WP8.01 to WP8.13,
WP8.20 to WP8.23 and WP8.30 delivered and merged; WP8.24 planned, its plan awaiting its review and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step extends Analysis with what the audit found missing: streamlines on a map, a cut
between any two points, averages and totals over the pore's cross-section with the current through sections of the
pore, several runs laid over one another, a relative difference with a table of how two runs' numbers differ, a
measured current–voltage file laid over a sweep with its error bars and residuals, and any plot saved as a figure
sized for a journal or as a data file. Its plan is written and your three answers are in it: one package, the
current through a section between the membrane's faces alone, and figures drawn by the plotting library.

**Cost.** About 3 sessions, 10 to 18 agent hours and about 6 more times you act. Nothing new is installed.

**What could go wrong.** Streamlines may be slow on a fine mesh. A saved figure resembles the screen without
matching it exactly. The package is large, and its plan is longer than a plan is allowed, as you ruled.

**Your call.** Merge the plan's pull request once its review is done, or name the decision to change.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md) and
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13, WP8.20 to WP8.23 and WP8.30, the last
  [the GUI tests made fast and steady](wp8.30-the-gui-tests-made-fast-and-steady.md)
  ([its review](../../code_reviews/wp8.30-3.md)); Windows and macOS run at night (RUL-8.30-7). Open: REV-8.06-1 and
  REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package),
  REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's
  nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.13-1 (the next change of
  each screen), REV-8.30-2 (Continuum's next change).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to WP8.18, then WP8.19; the
  project re-plans after the close (RUL-P8.4-13).
- **WP8.24, planned:** [the results extended](wp8.24-the-results-extended.md), with
  [RUL-8.24-1 to RUL-8.24-3](../../../specification/history/wp8.24-the-results-extended.md) and VER-114; sixteen
  items, serial. It builds on [WP8.11](wp8.11-the-results-file.md), [WP8.12](wp8.12-the-tree-of-results.md),
  [WP8.21](wp8.21-the-shared-views-second-pass.md) and [WP8.23](wp8.23-the-plugin-interface-opened.md), all
  merged; no dependency is in another stream.
- **Next:** `/np-plan wp 8.24 review`, the fresh-context review of the plan (RUL-p855-1); then the merge of the
  plan's pull request; then `/np-carry wp 8.24` builds it from `main`.
- **Waiting on the author:** the merge of WP8.24's plan, after its review.
