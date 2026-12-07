# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.04 delivered and merged, the
frame as `v0.9.0-alpha.2`; the rebuild planned as WP8.03 to WP8.19; WP8.05, the shared views, planned and reviewed on
7 December 2026, its plan waiting for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step is planned: the four views every suite will open, which are the map of the
pore in the radial plane, the plot, the molecule and the equations. No suite uses them yet, so the workbench
looks the same after it; Physics, the step after, is the first to show them. You drag a cut's line across a
map and its plot follows as you drag, as you ruled. The colour bar is drawn by the workbench itself, with
nothing over its ends. Every number shown comes from the library. Other people's plugins can open the same
views.

**Cost.** One carried session, 11 to 15 agent hours and about seven times you act. The package to download
grows by about 3.5 MB.

**What could go wrong.** On a large solve the plot can trail a dragged cut; the speed checks report it. A
field map's opening colour range can differ a little from today's map. The digest's moving pictures show
one scripted gesture, not your own hand.

**Your call.** Will you merge the plan, so the step can be built? *Recommendation:* yes; its review is done.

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
- **WP8.05, the shared views, is planned and reviewed** ([its plan](wp8.05-the-shared-views.md);
  [RUL-8.05-1 and RUL-8.05-2](../../../specification/history/wp8.05-the-shared-views.md);
  [the review](../../code_reviews/wp8.05.md)): the plugin `views`, its four kinds over an opener's reads,
  VER-103, a build in two lanes. It depends on nothing unmerged.
- **Next:** the author merges the plan's pull request; then `/np-carry wp 8.05` builds it, its main session on
  Sonnet 5.5 at medium effort. Open items from WP8.04's review: REV-8.04-6 to REV-8.04-9 (the
  last a chore on `/np-gui`'s digest).
- **Waiting on the author:** the plan's merge.
