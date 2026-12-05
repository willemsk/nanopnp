# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December; WP8.01's plan waits for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The trial of the workbench's new foundation is planned. One package builds the hardest screen
the design asks for, from a real solve of the ClyA pore on a mesh of about 110,000 triangles, and measures it
against the seventeen pass marks, each by a fixed protocol. You get a report with pictures, a private page where
you try the screen yourself, the measuring scripts and the written plugin interface. The screen is thrown away
after your verdict. Nothing a user runs changes.

**Cost.** The plan's merge, then one carried session of 7 to 11 agent hours and 7 to 9 times you act; about 40
minutes of machine time for the solve, and under one Colab compute unit a graphics-card run.

**What could go wrong.** A missed mark: a second package measures that part's alternative before you choose. A
graphics-card run that fails at the login, the drivers or the network: the software number decides alone.

**Your call.** Merge the trial's plan? *Recommendation:* yes; it changes nothing a user runs. Then store the
Google login file you chose before the graphics-card run.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01, the kit's trial, in full; WP8.02 on a miss alone; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own, on [the kit's report](../../design/spike/kit-report.md). Today's shell stays NiceGUI until rebuilt.
- **It runs beside Phase 7** (RUL-P8.1-2): no shipped code and no rebuild package before Phase 7's close.
- **WP8.01, the kit's trial, is planned** ([its plan](wp8.01-the-kits-trial.md);
  [the rulings](../../../specification/history/wp8.01-the-kits-trial.md), RUL-8.01-1, RUL-8.01-2): the seventeen
  marks' protocols, example 07's 2WCD at size scale 0.6, the Colab T4 signed in by a login file stored as
  `NANOPNP_COLAB_ADC`, and a private page to try beside the renders.
- **Next:** the author merges WP8.01's plan; then `/np-carry wp 8.01` builds it.
- **Waiting on the author, later:** the secret `NANOPNP_COLAB_ADC` (WP8.01's Colab run); the verdict on the
  trial's renders and page (WP8.01's pull request); then the next `/np-plan amend 8`, after Phase 7's close.
