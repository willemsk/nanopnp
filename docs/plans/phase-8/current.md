# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.06 delivered and merged, the
last as `v0.9.0-alpha.4`; the rebuild planned as WP8.03 to WP8.19; WP8.07, Continuum, merged as `v0.9.0-alpha.5`;
WP8.08, Molecular, built and reviewed on 10 December 2026, its pull request #816 waiting for CI and the merge.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its
word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Molecular is the third suite in the new workbench. Select a molecular model in the project tree and
six tools stand under it, each building row saying whether its part is built. The molecule is drawn once and kept
across four of the tools. You pick a residue by clicking it, by typing it, or from the titratable groups, which, as
you ruled, stand in a table beside the molecule with a filter. View sets the 3D background and the charge colours for
one model, as you marked. When one of the structure's seven checks stops a build, the workbench says what is wrong in
plain words, with what to change. You kept all fifteen cards.

**Cost.** One carried session. Nothing new to install.

**What could go wrong.** The groups' table of a whole pore takes about three seconds to draw first without a graphics
card. Cut away the front half still cuts nothing you see, as today; the Meso step fixes it.

**Your call.** The merge, after the review. *Recommendation:* merge once the review's findings are fixed; your
verdicts on the cards are in and every check passes.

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
  Open: REV-8.05-2 (a constraint solver, WP8.09).
- **WP8.06, Physics, is merged as `v0.9.0-alpha.4`** ([its plan](wp8.06-physics.md);
  [RUL-8.06-1 to RUL-8.06-5](../../../specification/history/wp8.06-physics.md)): VER-104 passes; every mark is met
  ([the record](../../design/audit/wp8.06.json)). Open: REV-8.06-1 to REV-8.06-3 (WP8.16).
- **WP8.07, Continuum, is merged as `v0.9.0-alpha.5`** ([its plan](wp8.07-continuum.md);
  [RUL-8.07-1 to RUL-8.07-3](../../../specification/history/wp8.07-continuum.md)): VER-105 passes; every mark is met
  ([the record](../../design/audit/wp8.07.json)); its digest ruled
  ([the record](../../design/reviews/2026-12-10-continuum.md)); reviewed ([the report](../../code_reviews/wp8.07.md)).
  Open: REV-8.07-1 (WP8.16), REV-8.07-2 (a lock over the queue's polls).
- **WP8.08, Molecular, is built and reviewed** ([its plan](wp8.08-molecular.md);
  [RUL-8.08-1 to RUL-8.08-3](../../../specification/history/wp8.08-molecular.md)): VER-106 passes; every mark is met
  ([the record](../../design/audit/wp8.08.json)); its digest ruled
  ([the record](../../design/reviews/2026-12-10-molecular-2.md)); reviewed ([the report](../../code_reviews/wp8.08.md)); to merge as `v0.9.0-alpha.6` if next after WP8.07. Open: REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.08-2 (WP8.09).
- **Next:** CI green on pull request #816, then the merge; then WP8.09.
- **Waiting on the author:** the merge of #816, after the review.
