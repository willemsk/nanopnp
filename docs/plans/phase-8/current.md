# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15 and 16 December; WP8.01 to WP8.13 and WP8.20 to
WP8.22 delivered; the audit folded in on 13 December; WP8.23's plan written and reviewed on 17 December, its merge to
come.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step opens the workbench to plugins written by others. A plugin can add a suite with its
own icon, its own kind of item kept as files in your project and covered by undo and export, a tab in the bottom
panel, menu entries, jobs in the queue you can cancel, live data, its own settings, glossary terms and unsaved values, which undo reaches, and five new
kinds of field, among them a plain box for code, as you chose. A file sent from your computer travels as raw bytes,
with progress, a Cancel button and no size limit, as you chose. Nothing you see today moves.

**Cost.** About 2 sessions, 12 to 18 agent hours and 3 more touches: this plan's merge, a digest and the package's
merge. One small library joins the install.

**What could go wrong.** An older plugin breaks where it used a removed part, each fix in the changelog. A large file
sent by mistake can fill the disk. A project opened without its plugin hides that plugin's items.

**Your call.** Merge the plan's pull request; its review's five findings are fixed. *Recommendation:* merge; your three answers are
in it.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13 and WP8.20 to WP8.22, the last [today's workbench leaves](wp8.13-todays-workbench-leaves.md)
  ([its review](../../code_reviews/wp8.13-2.md)), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's),
  REV-8.13-1 (the next change of each screen).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.23, planned:** [the plugin interface opened](wp8.23-the-plugin-interface-opened.md), with
  [RUL-8.23-1 to RUL-8.23-3](../../../specification/history/wp8.23-the-plugin-interface-opened.md); it builds on
  [the ground](wp8.03-the-ground.md) and [undo and redo](wp8.22-undo-and-redo.md), and depends on nothing unmerged; [its review](../../code_reviews/wp8.23.md).
- **Next:** the plan's merge by the author, then `/np-implement wp 8.23`.
- **Waiting on the author:** the merge of WP8.23's plan.
