# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17 and 18 December; WP8.01 to WP8.13,
WP8.20 to WP8.23 and WP8.30 delivered and merged; WP8.24 built and reviewed, its pull request (#904) awaiting its checks and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Analysis is extended with what the audit found missing, and all of it is built:
streamlines on a map, a cut between any two points, averages and totals over the pore's cross-section with the
current through sections between the membrane's faces, sets of runs laid over one another, a relative difference
with a table of how two runs' numbers differ, a measured current–voltage file laid over a sweep with its error bars
and residuals, and any plot saved as a figure sized for a journal or as a data file. The guides describe each.

**Cost.** The review is done; the checks and the merge remain: about 1 time you act.

**What could go wrong.** The checks could fail on a browser test, which goes back to the builder. The review fixed four faults in the saved figures, the map's colour range, the gallery and the measured file. You kept all ten screens of the
digest; plainer table titles and a fuller Export wait for later packages. A map's streamlines take about a second
the first time on the test project.

**Your call.** None until the checks are green; then merge the package's pull request.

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
- **WP8.24, built:** [the results extended](wp8.24-the-results-extended.md), with
  [RUL-8.24-1 to RUL-8.24-3](../../../specification/history/wp8.24-the-results-extended.md) and VER-114; all sixteen
  items built, serial; the ledger's 5-3, 5-6, 5-8, 5-9, 5-11, 5-13 and 5-14 fixed; round 3's ten cards kept
  ([the record](../../design/reviews/2026-12-18-analysis.md)). Reviewed ([the report](../../code_reviews/wp8.24-2.md), four findings fixed). Open: REV-8.24-1 (a browser-suite problem, cause not found), REV-8.24-2 (a
  language polishing package) and REV-8.24-3 (Export's expansion), the last two the author's.
- **Next:** CI on PR #904, then its merge; then `/np-plan wp 8.25`.
- **Waiting on the author:** the merge of WP8.24, once its checks are green.
