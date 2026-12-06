# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01, the kit's trial, and WP8.02, the
alternative measured, delivered and merged; the rebuild planned as WP8.03 to WP8.19; WP8.03, the ground, built on
6 December, its review next.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The ground of the new workbench is built and waits for its review. A flag on the workbench
command opens an almost empty window that lists its plugins, and refuses by name one that fails while the rest
carry on. The browser files are built inside each release's package, and the release refuses a package without
them. Others get a guide page on writing a plugin, which states what a view owes its keyboard users, and a
working example in TypeScript that our checks build and load at every change. Nothing a user runs by default
changes before the second step, the frame.

**Cost.** The ground took one carried session so far, about 2 agent hours; its review and checks remain. The
checks before a push now need Node.

**What could go wrong.** A plugin written for this first interface may need changes before version one; each
break is listed with what to change. The default workbench will lack suites for about nine steps.

**Your call.** None until the review's report. *Recommendation:* let the review run.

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
- **WP8.03, the ground, is built** ([its plan](wp8.03-the-ground.md);
  [RUL-8.03-1 and RUL-8.03-2](../../../specification/history/wp8.03-the-ground.md)): `nanopnp gui --next`
  opens the host; the plugin interface is version 0 until v1.0 (RUL-7.07-3); VER-101 passes;
  [the guide's page](../../guide/plugins.md) and `examples/plugin/`.
- **Next:** `/np-ship wp 8.03` reviews the package and drives CI to green, on Sonnet 5.5 at medium, or
  `/np-carry wp 8.03` goes on.
- **Waiting on the author:** the merge after the review; WP8.04's design round (RUL-P8.3-2).
