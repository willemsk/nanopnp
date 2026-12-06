# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01, the kit's trial, and WP8.02, the
alternative measured, delivered and merged; the rebuild planned as WP8.03 to WP8.19; WP8.03, the ground, planned
on 6 December, not started.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The first step of the rebuild, the ground, is planned and waits for your merge. It lays what
the new workbench stands on: the build of its browser files, carried inside each release's package; the part
that finds plugins and loads them, refusing a failed one by name; the one channel between the page and the
program; and each browser tab's memory. A flag opens the result, an almost empty window. Others get a guide
page on writing a plugin and a working example in TypeScript, as you ruled; the workbench names each plugin's
panel for a screen reader, and the guide states what a view owes its keyboard users. Nothing a user runs by
default changes before the second step, the frame.

**Cost.** The ground: one carried session, 6 to 10 agent hours and about 6 times you act. The phase: about 20
sessions, 70 to 130 agent hours and about 130 times you act.

**What could go wrong.** A release's package built without the front end: the release refuses it. A first
plugin written from the example needs Node and a build tool, so fewer scientists may try one. The default
workbench will lack suites for about nine steps; a flag opens the complete one.

**Your call.** Will you merge the ground's plan? *Recommendation:* yes; both your answers are in it, and it
changes nothing a user runs by default.

## Position

- **Phase 8 planned and amended twice** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`.
- **The trial is delivered and ruled** (WP8.01, WP8.02; [the report](../../design/trial/report.md);
  [the map's report](../../design/trial/map-report.md)): the kit stands (RUL-P8.2-10); vtk.js draws every
  (r, z) and 3D view and Plotly every plot of y against x (RUL-8.02-3).
- **The rebuild is planned** (RUL-P8.3-4), WP8.03 to WP8.19: the rebuilt workbench is the default from WP8.04,
  today's at `--classic` (RUL-P8.3-1); the front end is built into the release's wheel (RUL-P8.3-3); a moved
  suite ends with a comparison digest (RUL-P8.3-5).
- **WP8.03, the ground, is planned** ([its plan](wp8.03-the-ground.md);
  [RUL-8.03-1 and RUL-8.03-2](../../../specification/history/wp8.03-the-ground.md)): the example plugin is in
  TypeScript, and the workbench names a plugin's panel while the guide states a view's duty. The plugin
  interface's version is 0 until v1.0 (RUL-7.07-3). VER-101 is new.
- **Next:** the plan's pull request is yours to merge; `/np-plan wp 8.03 review` runs its self-check.
  Then `/np-implement wp 8.03` builds, on Opus 5.5 at high, or `/np-carry wp 8.03` goes on.
- **Waiting on the author:** that merge; WP8.04's design round (RUL-P8.3-2).
