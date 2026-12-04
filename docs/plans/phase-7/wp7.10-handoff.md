# WP7.10 hand-off

## Step

Implement, first helper: items 1 to 6 done and ticked; the compaction checkpoint (item 6) is ticked. Items 7, 8
and 9 remain, then *Finishing* (`.claude/skills/np-implement/finish.md`) and the package's PR, which is not open.

## Done

- `37018cde feat: the trans reservoir's concentration key (WP7.10 item 1)`
- `2575ff15 feat: each reservoir's salt and the electrodes' term as boundary data (WP7.10 item 2)`
- `26b836b8 feat: the quantities where the reservoirs differ (WP7.10 item 3)`
- `e989ccfb feat: the reversal potential's search and the slope conductance (WP7.10 item 4)`
- `7fdebff8 feat: a sweep's reversal crossing (WP7.10 item 5)`
- The ticks, `94270fd0`, `8d5ca4a6`, `aef6a6b5`, `e07a8918`, `abb31b3b`; this note.

## Measured

- The plan's measures, for the PR's **Measured**: `Measured (plan): 1 session, 3 sub-agents, 0.9 agent hours, 6
  touches; claude-opus-5-5 0.26 M out, 41 M cached`. This step: 1 helper, no sub-agents.
- Item 7's case through `Session.run`, D6's mesh, classical `pnp`, `continuation: none`, measured but not yet in a
  test: `E_rev` at 1 and 3 M −0.0223749314 V in 4 solves, 1.4 s with the run; Planck's −0.0223729818 V, the
  junction's +0.0058532014 V (`V_T` = 0.0256926 V, `t` from `diffusivity_0`); the deviation −3.33 × 10⁻⁴ of the
  junction's. At 0.3 and 0.9 M −0.0223793089 V (−1.081 × 10⁻³); at 0.1 and 0.3 M −0.0223905782 V
  (−3.006 × 10⁻³): the ratios 3.24 and 2.78. `ground: trans` gives the same `E_rev` to the last bit.
- `slope_conductance` at −20 mV, 1 and 3 M: 1.78928276498 × 10⁻⁸ S; at +20 mV under `ground: trans` the same to
  2 × 10⁻¹⁵.

## Decided

- The reservoirs' checks live in a new `src/nanopnp/pipeline/reservoirs.py`, which keeps `pipeline/checks.py`
  within MOD-13's 1,266 lines; it also refuses `reversal_potential` or `reversal_crossing` beside no
  `trans_concentration_M` (item 4's refusal). A sweep's plan refuses `reversal_crossing` where any member holds
  equal reservoirs, since members drop the word and never reach that check.
- `Extraction` gains `indicator` and `solve_at`, a `post/reversal.py:BiasSolver` (solve, `tolerance_V`,
  `thermal_V`, `reservoir_ratio`); `QoIStage.run` now calls `restore_rung` and builds it only where `outputs`
  names `reversal_potential` or `slope_conductance` (`SOLVING_OUTPUTS`).
- `physics/terms.py:CONDITIONS` replaces `c_i = c_bulk` by `c_i = c_i,cis` and `c_i = c_i,trans`.
- The Grounding's D3 prototype current, 1.2815 × 10⁻¹⁰ A, was ideal electrodes; recorded in item 2's Outcome.
- The physics render of item 1's field (`render_shell.py --only physics`) showed the new *Trans concentration*
  row with no page error.

## Open

None.

## Next

Item 7 of `docs/plans/phase-7/wp7.10-unequal-reservoirs.md`: write `tests/tier2/test_reversal_potential.py` from
its *Implementation details* (VER-95; a classical `pnp` cylinder as
`tests/tier1/test_session.py::test_fr24_session_sweep_warm_starts_each_member_from_its_neighbour` edits it, with
`electrolyte.trans_concentration_M` and `boundary_conditions.ground` set through `Case.with_`), run it alone with
`uv run pytest tests/tier2/test_reversal_potential.py -q`, put its numbers in an Outcome under item 7, and commit.
Then item 8 (a Sonnet worker, so hand back `WORKER`) and item 9.
