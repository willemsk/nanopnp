# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.14,
WP8.20 to WP8.27 and WP8.30 delivered and merged; WP8.31 planned on 21 December, its plan reviewed, waiting on the author's
ruling on its length and merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Next is the library of models, with no screen yet. For any model nanopnp will say which studies,
sweeps and forks use it and what it is built on; mark a run out of date when a model it used has changed in a way
that would change the run; and say, before an edit, which studies and finished runs it would leave out of date. A
model of any kind can be forked, the fork holding only what it changes and following its source, and unused models
are tidied in one step. As you chose, your own library lives in your nanopnp folder, three physics models and a
starter pore ship ready-made, and an offered update lists only what its source changed, keeping your own edits. The
screens over all of this are the package after.

**Cost.** About 2 sessions, 8 to 16 agent hours, and 2 more times you act: the plan's merge and the package's.
Nothing new is installed.

**What could go wrong.** A model taken from outside holds its values twice in its file, so it is longer to read by
hand; the starter pore is a toy geometry a new user may take for a recommended one; and a molecular variant now
accepts any change of its values, while the screens hold those fields until the next package.

**Your call.** Merge the plan's pull request to approve it, after its review, or name the decision to change.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.27 and WP8.30, the last
  [Continuum and Physics, a second pass](wp8.27-continuum-and-physics-a-second-pass.md) (PR #949,
  `v0.9.0-alpha.21`; [its review](../../code_reviews/wp8.27-2.md)); Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-8.10-5 (WP8.28), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.26-3 (its chore, RUL-p801-5), REV-8.27-1 and REV-8.27-2 (the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to WP8.18, then
  WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.31, planned:** [the library of models](wp8.31-the-library-of-models.md), with
  [RUL-8.31-1 to RUL-8.31-3](../../../specification/history/wp8.31-the-library-of-models.md) and VER-119, for FR-50
  in the library and on the command line; WP8.32, its screens, follows (RUL-P8.6-1 to RUL-P8.6-4; WB-132 to WB-139).
- **Next:** the author's ruling on the plan's length, then the merge of its pull request, then
  `/np-implement wp 8.31`; [its review](../../code_reviews/wp8.31.md)'s fifteen findings are fixed.
- **Waiting on the author:** one package over the plan's word caps or a split, then the plan's merge.
