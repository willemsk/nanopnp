# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December; WP8.01, the kit's trial, delivered and merged;
WP8.02, the alternative measured, planned and waiting for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned. The trial's field map zoomed unsmoothly in the chart library, so the
trial's screen comes back and draws the same map two more ways, with vtk.js, a graphics library made for science,
and with a drawing of the project's own, measured by the trial's scripts here and on a rented graphics card, beside
the chart library as the control. You get a report, pictures of each way in both themes and a private page to try;
then you choose what draws the rebuilt workbench's maps. Nothing a user runs changes, and the screen is deleted
after.

**Cost.** One carried session, 3.5 to 5.5 agent hours and 4 to 6 touches; about two hours of machine time and three
hundredths of a Colab compute unit.

**What could go wrong.** The graphics library may stutter without a graphics card, and our own drawing blurs for a
moment after each zoom: the report shows both. The page may outgrow its host: you then judge from numbers and
pictures.

**Your call.** Merge the plan's pull request? *Recommendation:* yes; it follows both of your answers.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01 delivered; WP8.02 planned; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own. Today's shell stays NiceGUI until rebuilt. It runs beside Phase 7 (RUL-P8.1-2).
- **WP8.01, the kit's trial, is delivered and merged** (`v0.8.0-alpha.18`; [its plan](wp8.01-the-kits-trial.md);
  [the report](../../design/trial/report.md)): fifteen marks pass; C2 misses on the map's zoom (RUL-P8.2-12) and K4
  on `mesh3d` alone (REV-8.01-2); `spikes/wp8.01/` left the tree at `2da6e04d`.
- **WP8.02, the alternative measured, is planned** ([its plan](wp8.02-the-alternative-measured.md); the rulings,
  [RUL-8.02-1 and RUL-8.02-2](../../../specification/history/wp8.02-the-alternative-measured.md)): the map by vtk.js
  and by a canvas of the project's own beside Plotly's three; numbers, renders and a page to try; then the author
  rules WB-57 and K4's route, and REV-8.01-1 is fixed. It needs nothing unmerged.
- **Next:** the author merges the plan's pull request; then `/np-carry` goes on to the build,
  `/np-implement wp 8.02`.
- **Waiting on the author:** the plan's merge; WB-57's ruling at WP8.02's ship; the next `/np-plan amend 8`, after
  Phase 7's close.
