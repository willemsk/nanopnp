# WP7.10 hand-off

## Step

Plan, first helper: the draft is committed, written for the recommended answer of the three decisions that are
with the author (D1, D4, D5's conductance). No ruling record, specification edit or pull request exists.

## Done

- `docs: WP7.10 plan draft`: `wp7.10-unequal-reservoirs.md` (D1 to D8, grounded on `d76c20f`, with
  implementation details, items and verification) and this note.

## Measured

- The draft: 2,534 words of 3,850; 701 in Grounding, 425 of 1,100 in Implementation details, 1,408 of 1,650
  outside; 272 of 275 in the In brief.
- The prototypes' numbers are in the draft's Grounding (D3 to D6); their scripts were scratch and are not kept.

## Decided

- The author chose Opus 5.5 at xhigh effort as the planning model (Fable 5.2 at high not taken; §8.2.56 BF9).
- D2's key, `electrolyte.trans_concentration_M`, is the plan's: BC21 rules a switch, off, and `concentration_M`
  stays cis's and the scale, so no reader of it moves.
- D3 is the plan's: NUM-18's NOTE refuses a switch *record* (§5.4.4) off its default; the reservoirs are
  boundary data, which the ladder can ramp, and a refusal would leave a charged pore a cold solve alone.
- D5's route scale applies only where the reservoirs differ, so no stored `route_agreement` moves.
- VER-95 is the next free identifier; the finishing commit claims it.
- Eight decisions, not six: the key, the ladder, the quantity, its record and the mesh each move a seam.

## Open

1. "When the two reservoirs hold different salt concentrations, what should the program hold fixed at their
   outer edges?" Options: "Each its own salt, ideal electrodes (Recommended)"; "Each its own salt,
   silver-chloride electrodes".
2. "How should the program find the reversal potential, the voltage at which no current flows?" Options:
   "Searched on one run (Recommended)"; "Read from a voltage sweep"; "Both".
3. "With unequal reservoirs, what should the record show as the conductance?" Options: "Leave it out
   (Recommended)"; "Current over voltage, as today"; "Current over the voltage beyond the reversal potential".

## Next

Read the draft, `.claude/skills/np-plan/rulings.md` and `review.md`. Record RUL-7.10-1 to RUL-7.10-3 in
`specification/history/wp7.10-unequal-reservoirs.md` with its `.holds.yaml`, and set each *Why/source*. An
answer off the recommendation moves the draft:

- Question 1, "silver-chloride electrodes": D1's potential on the driven side is `V_bias + V_T ln(c_Cl,trans /
  c_Cl,cis)` (sign by NUM-24's convention), refused for an electrolyte without a chloride species; item 2 builds
  it in `_potential` and `single_rung`; VER-95's oracle shifts by the same term; PHY-09's NOTE says activities
  are ignored.
- Question 2, "a voltage sweep": item 4 becomes `sweep/collect.py:_reversal`, beside `_rectification`, the
  zero crossing interpolated linearly between adjacent biases of one line, `reversal_potential` refused on a
  single run as `rectification` is; VER-95 runs a sweep with the oracle's tolerance argued from the spacing.
  "Both": keep item 4 and add that.
- Question 3: write the conductance into item 3 and NUM-27's NOTE.

Then the finishing commit: the amendments the draft's *Pointers* name (PHY-09's table and NOTE, §4.1.2's
`c_i,cis`, `c_i,trans` and `E_rev`, NUM-18's stage 5, NUM-26's and NUM-27's NOTEs, §5.3.1's NOTE on the key, the
Tier 2 row and NOTE of VER-95 with D6's derivation, FR-48's Appendix A row); the phase plan's WP7.10 entry and
open decision 10; `docs/plans/phase-7/current.md`; the self-check; `docs: WP7.10 implementation plan`; the pull
request `docs: plan WP7.10: Unequal reservoirs`.
