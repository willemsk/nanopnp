# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16 and 17 December; WP8.01 to WP8.13 and
WP8.20 to WP8.22 delivered, WP8.23 delivered on its branch on 17 December; WP8.30 added after it on 17 December;
WP8.23's PR awaits its review.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Plugins written by others can now do what the workbench's own parts do: add a suite to the bar on
the left with its own icon, their own kind of item kept as files in your project, a tab in the bottom panel, entries
in the menus and in an item's menu, jobs in the queue you can stop, their own settings and glossary terms, and five
new kinds of field. A file sent from your computer has no size limit, as you chose. You kept all ten cards of the
digest as built.

**Cost.** A review of the package, its findings fixed, then CI and the merge; you act once more, at the merge. Then
the step making the tests faster and steadier is planned.

**What could go wrong.** An older plugin breaks where it used a removed part; the changelog gives each fix. With no
limit, a large file sent by mistake can fill the disk of the workbench's computer. A project opened without its
plugin keeps that plugin's items on disk but shows none of them.

**Your call.** Nothing until the merge. *Recommendation:* merge once the review's findings are fixed and CI is green.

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
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.30, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29,
  WP8.15 to WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **The amendment of 17 December** ([RUL-P8.5-1 to RUL-P8.5-4](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md);
  [its review](../../code_reviews/pr894.md)), merged: WP8.30, the GUI tests made fast and steady, after WP8.23
  (criterion 21).
- **WP8.23, delivered on its branch:** [the plugin interface opened](wp8.23-the-plugin-interface-opened.md), with
  [RUL-8.23-1 to RUL-8.23-3](../../../specification/history/wp8.23-the-plugin-interface-opened.md); all 14 items
  built, the measures in [its audit](../../design/audit/wp8.23.json), round 1's marks in
  [the record](../../design/reviews/2026-12-17-plugins.md), the ledger's 6-1 to 6-3 fixed.
- **Next:** WP8.23's review (`/np-ship`), then `/np-plan wp 8.30` after its merge.
- **Waiting on the author:** the merge of WP8.23's PR.
