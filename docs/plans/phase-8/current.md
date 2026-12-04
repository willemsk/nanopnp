# Phase 8: where the stream stands

**Status: planned on 4 December 2026, not started; the plan is reviewed, and its pull request waits for the round that records the author's ruling on the kit and amends the plan.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Phase 8, the workbench's rebuild, is planned as far as its first step: a trial of the kit the
workbench is built with. One package builds the hardest screen the design asks for, with a tree of results, views
that split and hold tabs, and a map of a hundred thousand cells, and measures it against thirteen pass marks fixed
before any run: accessibility, the keyboard alone, a state for each browser tab, speed, exact values and the look.
The screen is thrown away afterwards; the report and the measuring scripts stay. The rest of the phase is planned
only after you have seen the result and Phase 7 has closed. Phase 7 goes on beside it, untouched.

**Cost.** For the trial: one session, 5 to 10 agent hours and 6 to 9 times you act, and a few Colab compute units
for each run on a graphics card.

**What could go wrong.** A missed mark: a second package then measures the alternative the same way, and you
choose. A graphics-card run that fails on login or drivers: the software number decides alone, and the report
says so.

**Your call.** You chose the kit on 4 December: the project's own thin platform, in place of the kit the plan
names. Start the round that records it and amends the plan? *Recommendation:* yes, after a compaction.

## Position

- **Phase 8 planned** ([the plan](phase-8-the-workbench-rebuilt.md);
  [the rulings](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md), RUL-P8.1-1 to
  RUL-P8.1-9), `v0.9`: WP8.01, the kit's trial, in full; WP8.02 on a miss alone; the rest provisional.
- **It runs beside Phase 7** (RUL-P8.1-2): no shipped code and no rebuild package before Phase 7's close. Each
  command names its package, `/np-carry wp 8.01`.
- **The marks are registered**: K1 to K8, C1 to C3, P1 and P2, in the plan's *The pass marks*; WP8.01's plan
  fixes each protocol and changes no number (RUL-P8.1-8).
- **The kit is chosen** (4 December 2026): the project's own thin platform, on
  [the author's answers and ruling](phase-8-kit-question.md), not yet recorded as rulings.
- **Next:** `/np-plan amend 8`, on Fable 5.2 at high effort, which records the rulings (`RUL-P8.2-<k>`) and amends
  the plan, its marks and the clauses that name NiceGUI, on this branch. Only then the merge and `/np-plan wp 8.01`,
  which reads [the round's survey](phase-8-survey.md) first.
- **Waiting on the author, later:** the Google login for the Colab tool and Colab's hosts allowed (WP8.01's
  measures); the verdict on the trial's renders (WP8.01's pull request); then `/np-plan amend 8`, after Phase 7's
  close.
