# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14 and 15 December; WP8.01 to WP8.11 and WP8.20 delivered and
merged; the audit folded in on 13 December; WP8.21 delivered, reviewed, merged and tagged (the open series' next alpha); WP8.22
planned on 15 December, its plan waiting for the author's merge.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its
word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The plan for undo and redo is written and waits for your merge. Ctrl+Z will take back the last edit
and Ctrl+Shift+Z put it back, from the keyboard, a new Edit menu and the command palette. As you ruled, it reaches
every edit, the values a tool holds before saving among them, such as Prepare structure's orientation and staged
charge edits; the menu names the step and a notice says what was undone, with a Show link; and Reset, Stop exposing,
Remove variable, Remove axis and Discard edit stop asking first, while deleting a model, Cancel all, Reset the layout
and Quit still ask.

**Cost.** The package is planned at one to two sessions, 6 to 12 agent hours and three more of your touches: the
plan's merge, the digest's cards and the package's merge.

**What could go wrong.** A kind of edit the history missed would not undo; the package's test lists each kind and
compares the files byte for byte. A file changed outside the workbench is never overwritten by an undo: the undo is
refused, and a message says so.

**Your call.** Merge the plan's pull request to approve it, or name the decision to change. *Recommendation:* merge
it once its review's findings are fixed.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md) and
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.11, WP8.20 and WP8.21, the last [the shared views' second
  pass](wp8.21-the-shared-views-second-pass.md), tagged with the open series' next alpha. Open: REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and
  REV-8.08-3 (WP8.17), REV-8.09-1 (WP8.12), REV-8.10-5 (WP8.28), REV-274's points 1, 3 and 5 (WP8.14, WP8.16),
  REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16).
- **The amendment of 13 December** ([RUL-P8.4-1 to RUL-P8.4-17](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md); [the re-plan's note](../sessions/beyond-v1-the-audits-platform-vision.md)): the
  order is WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.21's record:** [WP8.21, the shared views' second pass](wp8.21-the-shared-views-second-pass.md)
  ([RUL-8.21-1 to RUL-8.21-3](../../../specification/history/wp8.21-the-shared-views-second-pass.md)): items 1 to 14
  done, REV-8.06-2 and REV-8.07-1 fixed, the digest's marks acted on ([the record](../../design/reviews/2026-12-14-views.md)),
  REV-8.21-1 and REV-8.21-2 deferred to WP8.16.
- **WP8.22's plan:** [WP8.22, undo and redo](wp8.22-undo-and-redo.md)
  ([RUL-8.22-1 to RUL-8.22-3](../../../specification/history/wp8.22-undo-and-redo.md)); it depends on nothing
  unmerged; VER-111 is new.
- **Next:** the plan's review in a fresh context (`/np-plan wp 8.22 review`), then, once merged,
  `/np-implement wp 8.22`.
- **Waiting on the author:** the merge of the plan's pull request.
