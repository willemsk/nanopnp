# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18 and 20 December; WP8.01 to WP8.14,
WP8.20 to WP8.25 and WP8.30 delivered and merged; WP8.26 built and reviewed on 21 December, its pull request awaiting CI and your merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Meso's outline editor and charge probe are built. Select vertices with Shift and a click or a
box, then smooth them, snap them onto the density's contour or line them up, by icons on the map's toolbar, as you
chose. A table of vertices beside Residues takes typed and pasted positions. Zoom to finds the narrowest point, and
the map draws the isolevel's contour. On Charge map a probe gives the charge density at a point, and Residues lists
the five residues adding most of it, as you chose. Four faults are fixed; your digest's marks are acted on.

**Cost.** The build took 1 session, about 10 helpers and 4 agent hours; you marked one digest.

**What could go wrong.** A smoothing or a snap can make an outline cross itself, which the editor says, and one
undo restores. Three of your digest's notes wait: a leaner column for the map's colour bar and key, a term's
meaning over a label, and every label kept whole.

**Your call.** Merge the pull request once its checks pass.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md) and
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.25 and WP8.30, the last
  [the structure's layers and Molecular's second pass](wp8.14-the-structures-layers-and-moleculars-second-pass.md)
  (PR #926, `v0.9.0-alpha.19`; [its review](../../code_reviews/wp8.14-2.md)); Windows and macOS run at night (RUL-8.30-7). Open: REV-8.06-1 and
  REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package),
  REV-8.10-5 (WP8.28), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the
  author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.13-1 (the next
  change of each screen), REV-8.30-2 (Continuum's next change), REV-8.24-1 (a browser-suite problem, cause not
  found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the author's), REV-8.14-1 (an
  assembly's chains lost in Prepare; the project's re-plan), REV-8.14-2 (the next change of `Form.tsx`), REV-8.14-3
  (the layer list's space; the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.14, WP8.26 to WP8.29, WP8.15 to WP8.18, then WP8.19; the project re-plans
  after the close (RUL-P8.4-13).
- **WP8.26, reviewed:** [Meso's outline editor and charge probe](wp8.26-mesos-outline-editor-and-charge-probe.md),
  with [RUL-8.26-1 to RUL-8.26-3](../../../specification/history/wp8.26-mesos-outline-editor-and-charge-probe.md),
  VER-117, WB-128 and WB-129; fourteen items built, [the measures](../../design/audit/wp8.26.json) met, the
  digest's round 2 collected ([its record](../../design/reviews/2026-12-21-meso.md)); [the review](../../code_reviews/wp8.26-2.md) fixed nine findings, three of them the hunt's; the ledger's 4.2-1,
  4.2-3 to 4.2-8 and 4.2-10 to 4.2-13 fixed. Open: REV-8.26-1 and REV-8.26-2 (the author's), REV-8.26-3 (its chore,
  RUL-p801-5). Its merge is tagged `v0.9.0-alpha.20` if first.
- **Next:** CI, then the merge (the author's); then REV-8.26-3's chore and WP8.27.
- **Waiting on the author:** nothing.
