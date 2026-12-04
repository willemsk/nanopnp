# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.09 and WP7.18 merged, WP7.10 built, its review
next.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is built: each reservoir can hold its own salt, as a setting that is off
unless chosen, with the voltage applied between silver-chloride electrodes as in the laboratory. The program
reports the reversal potential, searched on one run in about four solves or read from a voltage sweep, and the
pore's conductance as the slope of current against voltage. On an uncharged pore at 1 and 3 molar it sits three
parts in ten thousand of the junction's share from the textbook value, a gap that shrinks with salt. No stored
number moves.

**Cost.** The review and the merge.

**What could go wrong.** The review could find a fault in the search or the electrodes' term: the ship fixes it,
and the check against the textbook value catches a wrong sign or a swapped reservoir.

**Your call.** The pull request's merge, after its review.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.09 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.06](wp7.06-the-shells-numbers-into-the-library.md), [WP7.07](wp7.07-the-librarys-shape.md),
  [WP7.08](wp7.08-the-entry-points.md), [WP7.09](wp7.09-the-models-open-terms.md),
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and REV-7.05-1 stay open for WP7.11,
  REV-7.08-1 and REV-7.18-1 for Phase 8, REV-7.09-1 for Phase 12, and REV-7.18-3 is open.
- **WP7.10, unequal reservoirs, is built** ([its plan](wp7.10-unequal-reservoirs.md);
  [the rulings](../../../specification/history/wp7.10-unequal-reservoirs.md), RUL-7.10-1 to RUL-7.10-3):
  `electrolyte.trans_concentration_M`, a deviation, off; Ag/AgCl electrodes (PHY-09's NOTE); the ladder's trans ramp
  (NUM-18's NOTE); `reversal_potential`, `reversal_crossing` and `slope_conductance` (NUM-27's NOTEs); VER-95.
- **Next:** `/np-ship wp 7.10`; the author merges its pull request; then WP7.11's plan.
- **Waiting on the author, later:** the paper's figure data (the close).
