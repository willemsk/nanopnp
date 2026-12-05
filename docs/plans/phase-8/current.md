# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December; WP8.01, the kit's trial, reviewed and waiting for
the author's verdict.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The trial of the workbench's new foundation is built and measured. The hardest screen the design
asks for, a real solve of the ClyA pore on about 110,000 triangles with five views each loaded as a plugin, met
fourteen of the seventeen pass marks, and K4 by its text misses on one route (REV-8.01-2). The field map pans smoothly but its zoom does not, through the chart
library's own redraw. Accessibility passes on the drawing routes used. The report, its pictures, a private page
where you try the screen and the written plugin interface are ready. Nothing a user runs changes.

**Cost.** One carried session, 5.1 agent hours (the estimate was 7 to 11) and 8 touches. The graphics-card run cost three
hundredths of a Colab compute unit.

**What could go wrong.** The zoom's miss means a second package measures another way to draw the map before you
choose. The page you try replays one session's answers, so a new probe or cut there does nothing; it is a copy
renamed for the publishing host, checked in the container but not yet opened in a browser on the host.

**Your call.** Does the kit limit the design? *Recommendation:* judge on the pictures and the page you try, then
mark each pick on the digest; the trial's screen is removed after your verdict.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01 delivered; WP8.02 on a miss alone; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own. Today's shell stays NiceGUI until rebuilt. It runs beside Phase 7 (RUL-P8.1-2).
- **WP8.01, the kit's trial, is delivered** ([its plan](wp8.01-the-kits-trial.md);
  [the report](../../design/trial/report.md)): fourteen marks pass, C2 misses (RUL-P8.2-12: WP8.02 and WB-57), K4
  misses by its text on `mesh3d` alone (REV-8.01-2), K8 is the author's verdict. The page and the digest are published privately; the
  page is a transformed copy of the static build (REV-8.01-1).
- **Next:** the verdict on the digest, `/np-gui collect`, K4's ruling (REV-8.01-2) and item 12 at the ship; the
  pull request is merged as reviewed and tagged by the repository (the next alpha, `v0.8.0-alpha.17` if first).
- **Waiting on the author:** the verdict on the trial's digest and page (WP8.01's pull request); then the next
  `/np-plan amend 8`, after Phase 7's close.
