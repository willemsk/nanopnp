# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December; WP8.01, the kit's trial, delivered and merged;
WP8.02, the alternative measured, delivered, reviewed and ruled.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The trial's field map is drawn two more ways, with vtk.js, a graphics library made for science,
and with a drawing of the project's own, and measured beside the chart library as the control. On the sessions'
machine, without a graphics card, both new ways meet every pass mark, smoothness included, where the chart library
still misses. On a rented graphics card no way meets the smoothness line: the drag does on both new ways, the zoom
on none. The report, pictures of each way in both themes and a private page to try are ready. Nothing a user runs
changes.

**Cost.** One carried session, 3.9 agent hours against 3.5 to 5.5 estimated, and 6 touches so far; the
graphics-card runs cost three hundredths of a Colab compute unit.

**What could go wrong.** Every way that does not wait on a redraw zooms in the same 47 milliseconds, on both
machines: it may be the floor of a mouse-wheel step in the test browser, and then no way can meet the card's line
by this test. The report says no run here separates the two.

**Your call.** Which way draws the rebuilt workbench's maps, and what becomes of the chart library's 3D way?
*Recommendation:* judge on the report, the pictures and the page after the review; the question comes with it.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01 and WP8.02 delivered; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own. Today's shell stays NiceGUI until rebuilt. It runs beside Phase 7 (RUL-P8.1-2).
- **WP8.01, the kit's trial, is delivered and merged** (`v0.8.0-alpha.18`; [its plan](wp8.01-the-kits-trial.md);
  [the report](../../design/trial/report.md)): fifteen marks pass; C2 misses on the map's zoom (RUL-P8.2-12) and K4
  on `mesh3d` alone (REV-8.01-2); `spikes/wp8.01/` left the tree at `2da6e04d`.
- **WP8.02, the alternative measured, is delivered** ([its plan](wp8.02-the-alternative-measured.md);
  [the report](../../design/trial/map-report.md)): `canvas` and `vtk` meet every mark in the container; on the T4
  no route meets C2, the drag meeting it on both new routes; the walk passes 29 on each, 1.4.5 among them; the
  frozen names fit the host (REV-8.01-1). The page and the digest are published privately.
- **WP8.02 is reviewed** ([the review](../../code_reviews/wp8.02.md)): nine findings, seven fixed, two refuted, none
  left to the author.
- **WB-57 is ruled** (RUL-8.02-3, 6 December 2026): vtk.js draws every (r, z) view and the 3D views, Plotly every
  plot of y against x, and the `mesh3d` route is dropped (REV-8.01-2 fixed); `spikes/wp8.02/` left the tree.
- **Next:** merging WP8.02's pull request is yours, and the repository tags it.
- **Waiting on the author:** the next `/np-plan amend 8`, after Phase 7's close.
