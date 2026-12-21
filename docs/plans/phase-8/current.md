# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18, 20 and 21 December; WP8.01 to WP8.14,
WP8.20 to WP8.26 and WP8.30 delivered and merged; WP8.27 planned, built and reviewed on 21 December, waiting on CI and
the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Continuum and Physics get their second pass. Mesh shows its quality under the mesh, a bar picking
its elements, with the ten worst elements one Zoom to away and a switch for the edges; Region gains a grip for the
membrane's centre and Zoom to the whole region. In Physics you choose the electrolyte's parameter file, add your own
or clone one and edit its text in the workbench, as you chose; controls the model does not read fold away, as you
chose; the wall factor is drawn before a concentration; a click on Conditions opens its value; and an untested term
is marked unverified.

**Cost.** About 2 sessions, 6 to 12 agent hours, and once more you act, the merge. Nothing new is installed.

**What could go wrong.** The parameter file is edited by hand in a narrow box; the form's layout changes with the
model; and, as you chose, a form whose label would be cut stands all its labels above their boxes, so many forms in the
usual pane grow taller.

**Your call.** None yet: merge the package's pull request after its review.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md),
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md) and
  [RUL-P8.6](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.14, WP8.20 to WP8.26 and WP8.30, the last
  [Meso's outline editor and charge probe](wp8.26-mesos-outline-editor-and-charge-probe.md) (PR #935,
  `v0.9.0-alpha.20`; [its review](../../code_reviews/wp8.26-2.md)); Windows and macOS run at night (RUL-8.30-7). Open:
  REV-8.06-1 and REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own
  package), REV-8.10-5 (WP8.28), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the author's nit),
  REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.24-1 (a
  browser-suite problem, cause not found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the
  author's), REV-8.14-1 (the project's re-plan), REV-8.14-3 (the author's), REV-8.26-1 and
  REV-8.26-2 (the author's), REV-8.26-3 (its chore, RUL-p801-5), REV-8.27-1 and REV-8.27-2 (the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.27, then WP8.31 and WP8.32 (RUL-P8.6-1), WP8.28, WP8.29, WP8.15 to
  WP8.18, then WP8.19; the project re-plans after the close (RUL-P8.4-13).
- **WP8.31 and WP8.32, added:** the library of models and its screens (RUL-P8.6-1 to RUL-P8.6-4; FR-50; WB-132 to
  WB-139), the amendment merged (PR #946; [its review](../../code_reviews/pr946.md)).
- **WP8.27, reviewed:** [Continuum and Physics, a second pass](wp8.27-continuum-and-physics-a-second-pass.md), with
  [RUL-8.27-1 to RUL-8.27-3](../../../specification/history/wp8.27-continuum-and-physics-a-second-pass.md), VER-118,
  WB-130 and WB-131; the ledger's 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10, now fixed; [its plan's review](../../code_reviews/wp8.27.md) and [the package's](../../code_reviews/wp8.27-2.md).
  Items 1 to 12 are built; REV-8.30-2 and REV-8.14-2 are fixed; the measures stand in
  [`wp8.27.json`](../../design/audit/wp8.27.json), round 1's marks in
  [the record](../../design/reviews/2026-12-21-continuum-physics.md); the labels' rule goes to REV-8.26-3's chore
  (RUL-p801-5).
- **Next:** CI on PR #949, then the author's merge.
- **Waiting on the author:** the package's merge, after CI.
