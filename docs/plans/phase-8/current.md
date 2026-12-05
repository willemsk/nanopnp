# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 December for the author's ruling on the kit; not started. The amended plan waits for its review.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** You chose a new foundation for the rebuilt workbench: a thin platform of our own, in which every
view is a plugin that an installed workbench loads without being rebuilt. Phase 8 is planned as far as its first
step, a trial of that foundation. One package builds the hardest screen the design asks for and measures it
against seventeen pass marks fixed before any run: accessibility, the keyboard alone, a state for each browser
tab, plugins added and refused safely, speed, exact values and the look. The screen is thrown away afterwards;
the report, the measuring scripts and the written plugin interface stay. The rest of the phase is planned only
after you have seen the result and Phase 7 has closed. Today's workbench keeps shipping until it is rebuilt.

**Cost.** For the trial: one session, 5 to 10 agent hours and 6 to 9 times you act, and a few Colab compute units
a run.

**What could go wrong.** A missed mark: the part that missed, the dock, the plugin loader or the chart library, is
swapped for its alternative and measured the same way, and you choose. A graphics-card run that fails: the
software number decides alone. No person with a screen reader tries the screen; the report says so.

**Your call.** Approve the amended plan by merging its pull request, after its review? *Recommendation:* yes; it
changes nothing a user runs today.

## Position

- **Phase 8 planned and amended** ([the plan](phase-8-the-workbench-rebuilt.md); the rulings,
  [RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
  [RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)), `v0.9`:
  WP8.01, the kit's trial, in full; WP8.02 on a miss alone; the rest provisional.
- **The kit is ruled** (RUL-P8.2-10; ADR-004): a React shell, React Aria's controls, Lumino's dock and a plugin
  loader of our own, on [the kit's report](../../design/spike/kit-report.md). Today's shell stays NiceGUI until rebuilt.
- **It runs beside Phase 7** (RUL-P8.1-2): no shipped code and no rebuild package before Phase 7's close.
- **Seventeen marks are registered** (RUL-P8.2-13): K1 to K11, C1 to C3 and P1 to P3, in the plan.
- **Next:** `/np-plan amend 8 review`, on Fable 5.2 at high effort; then the author's merge of the plan's pull
  request; then `/np-plan wp 8.01`, which reads [the round's survey](phase-8-survey.md) first.
- **Waiting on the author, later:** the Google login for the Colab tool and Colab's hosts allowed (WP8.01's
  measures); the verdict on the trial's renders (WP8.01's pull request); then the next `/np-plan amend 8`, after
  Phase 7's close.
