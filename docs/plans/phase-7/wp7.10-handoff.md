# WP7.10 hand-off

## Step

Plan, third helper: finished. The rulings are recorded, the specification amended, the self-check run and the
plan's pull request opened; the plan waits on the author's merge.

## Done

- `94c2f4b docs: WP7.10 plan draft`.
- `039b63a docs: WP7.10 hand-off, plan answers 1 and 2`.
- `docs: WP7.10 implementation plan`: D5 and the plan finished on the third answer; RUL-7.10-1 to RUL-7.10-3 in
  `specification/history/wp7.10-unequal-reservoirs.md`; §4.1.2, PHY-09, NUM-18, NUM-26, NUM-27, §5.3.1, VER-95
  and FR-48's Appendix A row amended; the phase plan, its record and `current.md`; this note.

## Measured

- The plan: 3,238 words of 3,850; 1,648 of 1,650 outside Grounding and Implementation details; 740 of 1,100 in
  Implementation details; the In brief 260 of 275.

## Decided

- The author's third answer, verbatim: "The slope at the run's voltage (Recommended)".
- The slope's step `δ` = 1 mV, the plan's, argued in NUM-27's NOTE on unequal reservoirs: truncation about
  2.5 × 10⁻⁴ of `G_d` where the current bends on `V_T`; the Newton remainder below 10⁻⁹ of `G_d`, an estimate from
  VER-17's closed form at 2 M (`G_d δ` about a tenth of the species current). VER-95 (e)'s 10⁻⁶ rests on it; the
  build records the measured value in the plan's Outcome.
- `slope_conductance` runs on any transport run, equal reservoirs too; `solve_at` is built only where `outputs`
  names it or `reversal_potential`.

## Open

None.

## Next

The author merges the plan's pull request, `docs: plan WP7.10: Unequal reservoirs`. Then `/np-implement wp 7.10`
from `main` (the core's *The package's PR and branch*, a new branch from `origin/main`), starting at item 1 of
`docs/plans/phase-7/wp7.10-unequal-reservoirs.md`.
