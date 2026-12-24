# Phase 8: where the stream stands

**Status: planned on 4 December 2026, last amended on 24 December; WP8.01 to WP8.15 and WP8.20 to WP8.32 delivered and
merged (WP8.15's measure on the graphics card is left for a chore); WP8.16 delivered, its four pull requests open.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The audit and polish are in. Every text in the workbench follows one plain style, and a message names a
field as the screen does. A new setting shows every number and every box in natural units or in SI, and changes nothing
that is stored. A plot and a table have one Export button, and each building tool lists what it recorded. A comparison
of two runs covers the whole of both, and its colours are always centred on zero, as you marked. Every screen was measured for accessibility, and each fault found was fixed.

**Cost.** Four linked pull requests, which add no dependency.

**What could go wrong.** A number typed under SI could be read in the wrong unit. Tests type into every such box, and
the unit beside it would show a slip. A table copied as LaTeX was never compiled, because no LaTeX was at hand.

**Your call.** Merge the four pull requests once their review is done. Tell a session when your other Colab session has
ended, and it can measure the graphics card.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings, RUL-P8.1 to RUL-P8.6, in
  [the history](../../../specification/history/index.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.15 and WP8.20 to WP8.32, the last
  [the performance package](wp8.15-the-performance-package.md) (`v0.9.0-alpha.27`). Windows and macOS run at night
  (RUL-8.30-7).
- **Delivered, not merged:** [WP8.16](wp8.16-the-audit-and-polish.md), a stack of four (VER-125, WB-148 to WB-150,
  [RUL-8.16-1 to RUL-8.16-16](../../../specification/history/wp8.16-the-audit-and-polish.md)).
- **Open:** REV-8.08-1 and REV-8.08-3 (WP8.17); REV-8.15-2 (WP8.19); REV-8.16-2 (Phase 8); REV-8.16-3 and REV-258
  (chores); REV-8.12-7 (its own package); REV-8.05-2 (Phase 10); REV-8.14-1 (the project's re-plan); REV-8.24-1 (a
  browser-suite problem, cause not found); REV-8.28-2, REV-8.28-4, REV-8.28-5, REV-8.28-7 and REV-8.29-2 (the next
  change of what each names); and the author's: REV-8.14-3, REV-8.15-3, REV-8.16-4, REV-8.20-1, REV-8.22-1, REV-8.22-2,
  REV-8.24-3, REV-8.25-1, REV-8.25-2, REV-8.26-1, REV-8.26-2, REV-8.27-1, REV-8.27-2, REV-8.31-1 and REV-8.32-1 to
  REV-8.32-7.
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.17, WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Next:** `/np-plan wp 8.17`, the guided route and the full guide, once WP8.16 has merged.
- **Waiting on the author:** the merge, and word that their other Colab session has ended
  ([REV-258](../../project/review/REV-258.md)).
