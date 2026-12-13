# Code review wp7.15: the continuation trial

2026-12-05 · PR #739, head `0c49407e` on base `c5ad0541` · scope: the package's diff, `git diff c5ad0541...0c49407e`
(16 files), against the plan
[`docs/plans/phase-7/wp7.15-the-continuation-trial.md`](../plans/phase-7/wp7.15-the-continuation-trial.md), NUM-18 and
its NOTE on the trial, FR-17, VER-62, PHY-05, PHY-06, GU-22, GU-23, RUL-7.15-1, RUL-7.15-2, REV-283 and REV-7.15-1 to
REV-7.15-3 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (7 findings) as
input · status: completed.

Tests run after the fixes: `test_stability_golden.py`, `test_error_base.py` and `test_number_stability_file.py`: 29
passed; `test_envelope.py`'s kept test collected under `--slow` with its new ids, not run. The commit hook ran Tier 1.
No `gate.sh run`, `--nightly`, `--slow` run, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 7 are the hunt's findings, in its order; 8 to 10 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/validation/stability.py:322`, `:383` | Axis 2 (VER-62). A bounded fold keeps the record's mesh alone and drops every other mesh of the walk, another platform's within the ceiling among them, and the merge script does not log it | Refuted. VER-62's WP7.15 ruling and RUL-7.15-2 say "each record becomes its walk's one mesh", `fold`'s docstring says "the walk then keeps the record's mesh alone", and the plan's *Out of scope* leaves macOS's and Windows's records to the chore that reads their first run on `main`: the next darwin leg failing as `missing` is the ruled outcome. The merge script already logs each dropped mesh, `"%s: mesh %s removed"` after every fold (`merge_number_stability.py:68`), so the pull request can list them. |
| 2 | Nit | `src/nanopnp/validation/stability.py:322` | Axis 1 (FR-35's plain refusal). One message served two refusals: a bound of 0, negative, NaN or above the ceiling, given with an update, was told it "is taken by an update alone". Confirmed | Fixed (`9074832`): two checks, the second `a bound of X is refused. A bound lies above zero and within the ceiling C.` NaN and infinity still fall to it. |
| 3 | Nit | `src/nanopnp/validation/stability.py:235` | Axis 1 (§8.4.2). `FoldError`'s summary named only an overwrite and the ceiling; it already missed the environment, schema and zero-value refusals before this package. Confirmed | Fixed (`9074832`): `A record or a bound that fold or pin_drift refuses, as each lists`, whose Raises sections hold the list. |
| 4 | Nit | `docs/plans/phase-7/phase-7-library-foundations.md:244` | Axis 2 (the phase plan, not a ruling). The phase plan has WP7.15 run every VER-62 walk with `--nightly` before it merges; they were not run. Confirmed; no walk can move, since `git diff c5ad0541..0c49407e -- src` changes `validation/stability.py:fold` alone, which only the merge script calls | Fixed (`9074832`): "WP7.15, on its first mark's pass", matching D6, which runs the walks only then. No ruling names the run. |
| 5 | Nit | `specification/06-numerics.md:400` | Axis 2 (NUM-18's NOTE). "At every other corner where both return" took in example 07's 0.005 M, +200 mV corner, where both paths returned with their quantities refused and nothing was compared; and the 2.0 × 10⁻¹² compares quantities, not states. Confirmed | Fixed (`9074832`): "where both return quantities, the path's lie within 2.0 × 10⁻¹² relative of the ladder's". The plan's Status, REV-283, the knowledge concept's description and heading and the log note say the same; the concept's "therefore" is scoped to "at these corners". |
| 6 | Nit | `specification/06-numerics.md:400` | Axis 2. "z = ±5.725 nm": the records give −5.72473 and +5.72621 nm. Confirmed | Fixed (`9074832`): "z = −5.725 and +5.726 nm" in the NOTE, the plan's Outcome and the knowledge concept. See 8 for the place. |
| 7 | Nit | `tests/tier2/test_envelope.py:354` | Axis 1. The parametrize ids were tuple reprs, `(0.005, -0.2)`. Confirmed | Fixed (`9074832`): `0.005M-200mV`, `0.005M+200mV`, `5M-200mV`, `5M+200mV`. |
| 8 | Nit | `specification/06-numerics.md:400`; the plan's Outcome; `knowledge/06-numerics-fem/the-continuation-trial.md:39`; REV-283; the log note | Axis 3. The packing limit was said to pass "at the pore's mouths". `CylinderPore` centres the 13 nm membrane, so the mouths are at z = ±6.5 nm and the gate's points lie on the wall 0.78 nm inside them, about six Debye lengths at 5 M. Confirmed | Fixed (`9074832`): "on the pore wall near its mouths", the concept naming the mouths at ±6.5 nm. |
| 9 | Nit | The plan's Status and item 4's Outcome; the phase plan's WP7.15 row; REV-283; the knowledge concept, *The protein pore* | Axis 2 (D3: a climb converges when it returns). "NUM-18's ladder fails three of example 07's corners": at 0.005 M, +200 mV the ladder returned, 25 rungs and 148 iterations, and the quantities' route gate refused the run (REV-7.15-3 says so). Confirmed | Fixed (`9074832`): "example 07 fails at three of its corners on NUM-18's ladder". REV-7.15-3 also records that the −200 mV current, −3.0925 × 10⁻¹¹ A, is 29 times the refused corner's in magnitude, a rectification its finer-mesh runs must confirm or remove. |
| 10 | Nit | `tests/tier1/test_stability_golden.py:208` | Axis 1 (§8.2.13 N1). The bounded-fold test's last assertion refused a bound passed without an update: an argument check, not a numerical gate | Dropped (`1a653c4`, `test: drop tests outside the test scope`). The drift-above-bound refusal, the gate on the re-pin, and the one-mesh fold stay. |

The fix commit is `9074832` (`fix: close the review gaps in the continuation trial's records and the fold's bound`);
the test drop is `1a653c4`. This report is its own commit. Open: none from this review; REV-7.15-1 to REV-7.15-3 stay
open as the package filed them.

## Checked and found true

- **The miss leaves no code behind.** Net of the branch, `src/` changes `validation/stability.py` alone: item 1's
  `corrections_at` keyword, its path and its tests are gone (D6), `solve/` is untouched, `SOLVE_ALGORITHM_REVISION`
  stays 2, and `number_stability.json` and `SOLVE_HASHES` do not move. NUM-18's list and Rationale are unchanged.
- **The bound.** `0.0 < bound <= ceiling` refuses NaN and infinity; a drift equal to the bound folds, "within 10⁻⁶" as
  RUL-7.15-2 reads; the ceiling check runs before the bound's, so a drift above both names the ceiling. Under `update`
  the record is the reference environment's, so `reference` is the record's mesh and the filter keeps it alone, with
  no mesh-moved tolerance, as VER-62's WP7.15 sentence asks. The merge script refuses `--bound` without `--update`.
- **The kept test** (`test_fr17_the_four_corners_converge_at_the_hard_wall_charge`, FR-17, NUM-18, in scope). It climbs
  the shipped ladder (`start_concentration_M` defaults to 0.05 M, so each corner takes the salt sweep down to 0.005 M
  or up to 5 M) at −0.05 C/m² with the wall at `min(0.035 nm, λ_D/5)`, as RUL-7.15-1 sets it. `run_ladder` raises on
  a refused rung, so a return is D3's convergence; the assertions add NUM-16's flag on the last rung and the steric
  model, so a ladder that stopped short of the corrections cannot pass. The corners are those item 3's records show
  converged on the ladder.
- **The numbers.** The NOTE, the concept, REV-283, REV-7.15-1 to REV-7.15-3 and the changelog agree with item 4's
  table: the largest `target`/`build` difference 2.00 × 10⁻¹², the log branch's 2.52 × 10⁻⁴ and 8.96 × 10⁻⁷, damping
  0.2 against 0.08 in 132 iterations against 142, Φ = 1.2042 and 1.27722 at r = 2.366 nm, z = −1.734 nm, the salt
  rungs 0.1581, 0.5 and 1.581 M of a four-step sweep from 0.05 to 5 M, the 0.109 nm wall four times λ_D/5 = 0.027 nm.
- **Physics.** The trial's miss is PHY-06's gate doing its work: the classical rung, which carries no β_i (PHY-05),
  is refused at Φ > 1 rather than returned. No form, flux, boundary condition or tolerance changed.
- **Records.** REV-283 is `fixed` with its resolution; the three open items each carry a recommendation and say why
  they are more than a small edit; RUL-7.15-1 and RUL-7.15-2's `holds.yaml` keep `open: WP7.15`, as WP7.09's and
  WP7.14's do after their merges; VER-62's WP7.15 sentence stays a conditional ruling whose miss branch NUM-18's NOTE
  records.
