# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20, 21, 24 and 26 December; WP8.01 to
WP8.17 and WP8.20 to WP8.32 delivered and merged (WP8.15's measure on the graphics card is left for a chore).**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: the composer's tool. A physics model can be put together from its
terms. On the Equations screen every term becomes a chip that shows whether it is in force and why, and that you press
to switch it. Two terms that could never be switched alone become free: the flow carrying the ions, and the ions
driving the flow. As you ruled, an installed package can register single terms, and you can mix the terms of several
packages in one model. The screens open with your design round: one working cut and two drawn boards.

**Cost.** About 4 sessions, 11 to 19 agent hours and about 7 times you act, in two linked pull requests, the library
first.

**What could go wrong.** A composed model solves in one stage, without the continuation ladder, so on a strongly
charged pore it may not converge; nanopnp then stops and says so. Nobody has verified a model mixed from several
packages' terms as a whole; every run's record names the terms left out and added.

**Your call.** Will you merge the plan's pull request, or name a decision to change?
*Recommendation:* merge: your two rulings settle every open choice.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings, RUL-P8.1 to RUL-P8.6, in
  [the history](../../../specification/history/index.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.17 and WP8.20 to WP8.32, the last
  [the guided route and the full guide](wp8.17-the-guided-route-and-the-full-guide.md) (`v0.9.0-alpha.29`), a stack of
  three pull requests (VER-126, WB-151 to WB-155,
  [RUL-8.17-1 to RUL-8.17-9](../../../specification/history/wp8.17-the-guided-route-and-the-full-guide.md)). Windows
  and macOS run at night (RUL-8.30-7).
- **Open:** REV-8.15-2 (WP8.19); REV-8.16-2 (Phase 8); REV-8.16-3, REV-258, REV-8.17-2 and REV-8.17-3 (chores);
  REV-8.12-7 (its own package); REV-8.05-2 (Phase 10); REV-8.14-1 and REV-8.18-1 (the project's re-plan); REV-8.24-1
  (a browser-suite problem, cause not found); REV-8.28-2, REV-8.28-4, REV-8.28-5, REV-8.28-7 and REV-8.29-2 (the next
  change of what each names); and the author's: REV-8.14-3, REV-8.15-3, REV-8.16-4, REV-8.20-1, REV-8.22-1,
  REV-8.22-2, REV-8.24-3, REV-8.25-1, REV-8.25-2, REV-8.26-1, REV-8.26-2, REV-8.27-1, REV-8.27-2, REV-8.31-1,
  REV-8.32-1 to REV-8.32-7 and REV-8.17-1.
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **Planned:** [WP8.18](wp8.18-the-composers-tool.md), a stack of two (VER-127 to VER-129,
  [RUL-8.18-1 and RUL-8.18-2](../../../specification/history/wp8.18-the-composers-tool.md)). It waits on no other
  package.
- **Next:** `/np-implement 8.18` once the author has merged its plan
  ([reviewed](../../code_reviews/wp8.18.md)).
- **Waiting on the author:** the merge of WP8.18's plan; a positive value's colour in a saved figure, blue as on
  screen or red as exported today ([REV-p973-1](../../project/review/REV-p973-1.md)); and word that their other
  Colab session has ended, before the chore on the card ([REV-258](../../project/review/REV-258.md)).
