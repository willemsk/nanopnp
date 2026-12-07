# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.03 delivered and merged, the
ground as `v0.9.0-alpha.1`; the rebuild planned as WP8.03 to WP8.19; WP8.04, the frame, delivered on 7 December,
reviewed and merged as `v0.9.0-alpha.2`.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The frame is built as you ruled it at its round, and is reviewed. From its merge the
workbench command opens the new workbench, with no suite in it yet; today's complete one opens with the classic
flag. The frame stacks in a narrow window, as you ruled, and a server left running in the background is reached from
another computer through your own SSH. The install pages give the release's package first and the source beneath.

**Cost.** The frame took one carried session, about 9 agent hours and 11 times you acted.

**What could go wrong.** No release has published since 3 December, so the package's command fails until one
does; the source route works meanwhile. A project saved by the new workbench is refused by version 0.8.

**Your call.** A verdict on the built frame's pictures, then the merge. *Recommendation:* merge after the review.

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
- **Next:** WP8.05's plan, the shared views (`/np-plan wp 8.05`). Open items from the review: REV-8.04-6 to REV-8.04-9 (the last a chore on `/np-gui`'s digest).
- **Waiting on the author:** the merge. The final digest's verdicts are collected: 20 of 20 `keep`.
