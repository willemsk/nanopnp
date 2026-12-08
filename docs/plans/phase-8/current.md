# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.04 delivered and merged, the
frame as `v0.9.0-alpha.2`; the rebuild planned as WP8.03 to WP8.19; WP8.05, the shared views, delivered on
8 December, reviewed; CI and the merge follow.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The four views every suite will open are built: the map of the pore in the radial plane, the
plot, the molecule and the equations. No suite uses them yet, so the workbench looks the same; Physics, the next
step, first shows them. You drag a cut across a map and its plot follows. As you asked at the digest, an
outline's edges now follow a corner while you drag it, the buttons above each view are icons named on hover,
and the map's four pan buttons are one pan mode, in which a click centres the map.

**Cost.** One carried session. The package to download grows by about 3.5 MB.

**What could go wrong.** On a large solve the plot can trail a dragged cut. An outline that must keep rules
while it is dragged, such as a corner held on the axis, needs a solver, left to the suite that first edits one.

**Your call.** The merge, after the review. *Recommendation:* merge once the review is done.

## Position

- **Phase 8 planned and amended twice** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`.
- **The trial is delivered and ruled** (WP8.01, WP8.02; [the report](../../design/trial/report.md);
  [the map's report](../../design/trial/map-report.md)): the kit stands (RUL-P8.2-10).
- **WP8.03, the ground, is merged** ([its plan](wp8.03-the-ground.md)): `nanopnp gui --next` opens the host;
  VER-101 passes; [the guide's page](../../guide/plugins.md) and `examples/plugin/`.
- **WP8.04, the frame, is merged as `v0.9.0-alpha.2`** ([its plan](wp8.04-the-frame.md);
  [RUL-8.04-1 to RUL-8.04-5](../../../specification/history/wp8.04-the-frame.md)): `nanopnp gui` opens the frame,
  today's workbench at `--classic`; `--detach` and `--stop`; VER-102 passes; K1 to K4 and K11 are met
  ([the record](../../design/audit/wp8.04.json)).
- **WP8.05, the shared views, is delivered** ([its plan](wp8.05-the-shared-views.md);
  [RUL-8.05-1 and RUL-8.05-2](../../../specification/history/wp8.05-the-shared-views.md);
  [the digest's verdicts](../../design/reviews/2026-12-08-views.md)): the plugin `views`, its four kinds over an
  opener's reads; VER-103 passes; every mark is met ([the record](../../design/audit/wp8.05.json)); reviewed
  ([the report](../../code_reviews/wp8.05-2.md)). Open: REV-8.05-2 (a constraint solver, WP8.07), REV-8.05-3
  (the frame's icons), REV-8.05-4 (what `from_plane` drops, WP8.06) and REV-8.05-5 (the plot's import names).
- **Next:** WP8.06's plan, Physics, `/np-plan wp 8.06`. Open items from WP8.04's review:
  REV-8.04-6 to REV-8.04-9 (the last a chore on `/np-gui`'s digest).
- **Waiting on the author:** the merge, after the review.
