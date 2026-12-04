# WP7.10 hand-off

## Step

Plan, second helper: D1 and D4 answered and the draft moved to them; D5's conductance put to the author again,
with its alternatives, as the author asked. No ruling record, specification edit or pull request exists yet.

## Done

- `94c2f4b docs: WP7.10 plan draft`.
- `docs: WP7.10 hand-off, plan answers 1 and 2`: the draft moved to answers 1 and 2, a new item 5 (the crossing),
  and this note.

## Measured

- The draft: 3,160 words of 3,850; 1,646 of 1,650 outside Grounding and Implementation details, so D5's text
  needs a trim elsewhere; 261 of 275 in the In brief.
- `E_rev` with Ag/AgCl electrodes, NaCl (`t` = −0.2074), cis 1 M, trans 3 M: −(1 + t) V_T ln 3 = −22.37 mV;
  Planck's junction alone +5.85 mV.

## Decided

- The author's answers, verbatim: 1. "Each its own salt, silver-chloride electrodes". 2. "Both". 3. free text,
  no option taken: "Maybe a derivative could be used? What solid alternatives do we have?"
- The rulings are not recorded yet: each ruling amends its clause in the same commit, so RUL-7.10-1 (answer 1),
  RUL-7.10-2 (answer 2) and RUL-7.10-3 (the conductance) are recorded together at the finishing commit.
- D1's derivation, for PHY-09's NOTE: each electrode has `φ_M − φ_S = E° − V_T ln c_Cl`; with the metals at `0`
  and `V` (cis-referenced), `φ_S,trans − φ_S,cis = V + V_T ln(c_Cl,trans/c_Cl,cis)`, under either ground; the
  gauge is free. So `V_rev = E_junction − V_T ln r`, and VER-95's oracle is `−(1 + t) V_T ln r` with
  its tolerance on the junction's share `|t V_T ln r|`, since the electrodes' term is exact boundary data.
  Activities are ignored (PHY-09's NOTE says so).
- D4's two words are the plan's: `reversal_potential` (the search, any run, a member too) and `reversal_crossing`
  (a sweep's, interpolated per bias line, no extra solve).

## Open

1. "When the two reservoirs hold different salt, what should the record show as the pore's conductance?"
   Options: "The slope at the run's voltage (Recommended)"; "The slope at the reversal potential"; "Current over
   the voltage beyond the reversal potential"; "Leave it out".

## Next

Read the draft and `.claude/skills/np-plan/rulings.md`. Write the conductance answer into D5, item 3, the
Verification table and NUM-27's table or NOTE:

- "The slope at the run's voltage": an output `slope_conductance`, keys `slope_conductance_S` and
  `slope_step_V`, two warm solves at `V ± 1 mV` through item 4's `solve_at`, the central difference; any run;
  `conductance_S` stays `I/V` for equal reservoirs and none where they differ. NUM-27 gains `G_d = dI/dV`. Argue
  its oracle (the truncation `δ² I‴/6` against a sweep's three-point slope, or an ohmic pore's `I/V`).
- "The slope at the reversal potential": `reversal_conductance_S` in `reversal_potential`'s keys, two solves
  at `E_rev ± 1 mV`.
- "Current over the voltage beyond the reversal potential": `conductance_S = I/(V − E_rev)` where the
  reservoirs differ, so `current` runs the search; none within the search's tolerance of `E_rev`.
- "Leave it out": item 3 as drafted.

Then record RUL-7.10-1 to RUL-7.10-3 in `specification/history/wp7.10-unequal-reservoirs.md` with its
`.holds.yaml`, and make the finishing commit: the amendments of the draft's *Pointers* (PHY-09's table and NOTE
with D1's electrodes, §4.1.2's `c_i,cis`, `c_i,trans` and `E_rev`, NUM-18's stage 5, NUM-26's and NUM-27's NOTEs
with the search and the crossing, §5.3.1's NOTE on the key, VER-95's Tier 2 row and NOTE with D6's derivation,
FR-48's Appendix A row); the phase plan's WP7.10 entry and open decision 10; `docs/plans/phase-7/current.md`; the
self-check of `review.md`; `docs: WP7.10 implementation plan`; the pull request `docs: plan WP7.10: Unequal
reservoirs`.
