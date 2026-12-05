# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December; WP8.01, the kit's trial, delivered and waiting for
the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The trial of the workbench's new foundation is finished. The hardest screen the design asks for, a
real solve of the ClyA pore on about 110,000 triangles with five views each loaded as a plugin, met fifteen of the
seventeen pass marks, the look among them on your verdict. Two miss, both in the chart library: the field map's zoom
is not smooth, and one of its three drawing routes draws its axis numbers as pixels, which you ruled a miss. The
trial's screen has left the tree; the report, its pictures, the measuring scripts and the written plugin interface
stay. Nothing a user runs changes.

**Cost.** One carried session, 5.1 agent hours (the estimate was 7 to 11) and 8 touches, and a ship of 0.8 agent
hours. The graphics-card run cost three hundredths of a Colab compute unit.

**What could go wrong.** The next package measures another way to draw the map before you choose the chart library
for maps, and settles the route that missed with it. Your question on where a view's settings belong waits for the
design round of the tree of results.

**Your call.** Merge the trial's pull request? *Recommendation:* yes; then plan the next package, the map drawn
another way.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01 delivered; WP8.02 on a miss alone; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own. Today's shell stays NiceGUI until rebuilt. It runs beside Phase 7 (RUL-P8.1-2).
- **WP8.01, the kit's trial, is delivered** ([its plan](wp8.01-the-kits-trial.md);
  [the report](../../design/trial/report.md)): fifteen marks pass, K8 on the author's verdict
  ([the record](../../design/reviews/2026-12-05-trial.md)); C2 misses (RUL-P8.2-12: WP8.02 and WB-57); K4 misses on
  `mesh3d` alone, as the author ruled, its fix with WP8.02 (REV-8.01-2). REV-284 and REV-287 fixed; `spikes/wp8.01/`
  removed, its last commit `2da6e04d`. The verdict's change note is REV-273's points 5 and 6. The published page is a
  transformed copy of the static build (REV-8.01-1).
- **Next:** the author merges WP8.01's pull request, tagged by the repository (the next alpha,
  `v0.8.0-alpha.17` if first); then `/np-plan wp 8.02`, the map drawn by vtk.js or a canvas of the project's own,
  measured by WP8.01's scripts (RUL-P8.2-12).
- **Waiting on the author:** the merge; WB-57's ruling after WP8.02; the next `/np-plan amend 8`, after Phase 7's
  close.
