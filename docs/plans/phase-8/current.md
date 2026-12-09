# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.05 delivered and merged, the
frame as `v0.9.0-alpha.2` and the shared views as `v0.9.0-alpha.3`; the rebuild planned as WP8.03 to WP8.19;
WP8.06, Physics, built and reviewed on 9 December 2026, its pull request #796 waiting for the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Physics is the first suite in the new workbench. Select a physics model in the project tree and its
five tools stand as rows under it: Equations, Electrolyte, Conditions, Variable names and Exposed values. Each shows
its form alone and brings its views forward: the equations as mathematics, the electrolyte's plot with a table of its
values, the boundaries on the pore's radial plane, where you pick one with a click or the keys, and two tables. A
link in the problems or the changed values takes you to the field itself. As you asked on the cards, a label stands
beside its box, a reset is an icon, and a refused value says what it asks. Today's Physics stays behind one flag.

**Cost.** One carried session. Nothing to install.

**What could go wrong.** The form built here serves every later suite, so a fault in it shows in each. The study a
model is shown in, the picked boundary and the mesh's switch are shared by every browser tab and forgotten when the
workbench restarts. The speed checks ran on the trial's pore, not on a project of yours. Three wishes from the cards
wait for a later step: the library's messages in plain words, a plot's zoom and pan, and a value in SI units beside
its box.

**Your call.** The merge. *Recommendation:* merge; the review's findings are fixed, your verdicts on the cards are
in and every check passes.

## Position

- **Phase 8 planned and amended twice** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`.
- **The trial is delivered and ruled** (WP8.01, WP8.02; [the report](../../design/trial/report.md)): the kit
  stands (RUL-P8.2-10).
- **WP8.03, the ground, is merged** ([its plan](wp8.03-the-ground.md)): VER-101 passes.
- **WP8.04, the frame, is merged as `v0.9.0-alpha.2`** ([its plan](wp8.04-the-frame.md);
  [RUL-8.04-1 to RUL-8.04-5](../../../specification/history/wp8.04-the-frame.md)): `nanopnp gui` opens the frame,
  today's workbench at `--classic`; VER-102 passes.
- **WP8.05, the shared views, is merged as `v0.9.0-alpha.3`** ([its plan](wp8.05-the-shared-views.md);
  [RUL-8.05-1 and RUL-8.05-2](../../../specification/history/wp8.05-the-shared-views.md)): VER-103 passes; every
  mark is met ([the record](../../design/audit/wp8.05.json)); reviewed ([the report](../../code_reviews/wp8.05-2.md)).
  Open: REV-8.05-2 (a constraint solver, WP8.07).
- **WP8.06, Physics, is built and reviewed** ([its plan](wp8.06-physics.md);
  [RUL-8.06-1 to RUL-8.06-5](../../../specification/history/wp8.06-physics.md)): VER-104 passes; every mark is met
  ([the record](../../design/audit/wp8.06.json)); its digest ruled
  ([the record](../../design/reviews/2026-12-09-physics.md)). Open: REV-8.06-1 to REV-8.06-3 (WP8.16).
- **Next:** the merge of #796, which the repository tags `v0.9.0-alpha.4` unless another stream merges first; then the next package of the rebuild.
- **Waiting on the author:** the merge of #796.
