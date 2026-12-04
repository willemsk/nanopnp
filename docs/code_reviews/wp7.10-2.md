# Code review wp7.10-2: the fixes of REV-7.10-1 to REV-7.10-3

2026-12-04 · PR #718, head `349e079f` on base `cc64dcc1` · scope: the three fixes and the records commit alone,
`git diff cc64dcc1..349e079f` (21 files), against [REV-7.10-1](../project/review/REV-7.10-1.md),
[REV-7.10-2](../project/review/REV-7.10-2.md), [REV-7.10-3](../project/review/REV-7.10-3.md), V16, §5.3.1's NOTE on
`outputs:`, NUM-27's NOTE on unequal reservoirs, RUL-7.10-3 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at
high effort, with no hunt as input · status: completed.

Tests run after the fix: `tests/tier1/test_qoi.py`, 26 passed. The commit hook ran Tier 1 at the commit. No
`gate.sh run`, `--nightly`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Low | `tests/tier1/test_qoi.py:56` | Axis 3. NUM-27's NOTE sets the floor on `Σ_i |I_i|`, the summed species currents. The test checks a total of 5 × 10⁻²⁶ A and of zero, which any floor above round-off nulls, and a total just above `2 × 10⁻³` of one species current, which is reported whether the floor reads the sum or the largest current. A floor on the largest species current, half as strict on a 1:1 salt, passed it. Confirmed | Fixed (this report's commit): a total of `1.98 × 10⁻³` of one species current, below the summed floor and above the largest-current one, must read `null` |
| 2 | Nit | `tests/tier1/test_qoi.py:57` | Axis 1 (§8.4.2). The test's comment names `VER-95` in prose. Confirmed | Fixed (this report's commit): it names the reversal search's pore |

## Checked and found true

- **REV-7.10-1 and V16.** Trans is the `z < 0` boundary (`geometry/region.py`, `geometry/pore.py`), and the
  membrane is centred on `z = 0`, so `bulk_at`'s split, trans below and cis on and above, is the one V16 states.
  The trans bulk is cis's times `resolved.reservoir_ratio`, `c_trans / c_cis`, for every species, as
  `solve/continuation.py:reservoir_values` imposes it (`BoundaryCF({"cis": 1, "trans": ratio})`). Only a model that
  solves transport receives it, as the rungs give it. The panels pass heights whose sign is all the split reads:
  the map's node heights, the axial cutline's `z`, the radial cutline's fixed `z_nm`. A cutline's gap (NaN) takes
  cis's bulk and stays a gap. `fields_of` has one caller in `src/`, which passes the ratio; the fields file
  carries `trans_bulk_mol_m3` with an empty default, so a file written before reads as equal reservoirs. The
  cache of restored fields is keyed by the solve artefact, whose hash holds the trans concentration.
- **The figure test fails on the old reading.** Against cis's bulk, the trans nodes of
  `test_fr48_concentration_panel_draws_trans_against_its_own_bulk` read `log₁₀ 3`, not 0. A node lies on `z = 0`
  (the square's midsides after the shift), so a `<=` split, or trans drawn above, fails too.
- **REV-7.10-2 and §5.3.1's NOTE.** `build_plan` refuses `rectification` where any member asks for no `current`,
  naming `outputs`, through the check the crossing uses. Every rectification sweep in `tests/` and `examples/`
  asks for `current`. The refusal is a plan check, not a numerical or physical gate, so it has no test (§8.2.13 N1).
- **REV-7.10-3, NUM-27's NOTE and RUL-7.10-3.** `resolved_transport_number` returns `null` where
  `|I| ≤ 10⁻³ Σ_i |I_i|`, and only where the reservoirs differ; equal reservoirs keep `transport_number` and its
  refusal at a zero total. Above the floor `|t₊| < 10³`, as the NOTE says, since `|I₊| ≤ Σ_i |I_i|`. The floor is
  no tighter than NUM-26's unequal-reservoir check, which is relative to the largest species current, at most the
  sum. The currents and `E_rev` are still recorded. No stale "exactly zero" wording is left in the specification,
  the guides or `extract`'s docstring.
- **Records.** The three REV rows are `fixed` with the commits' content; V16, §5.3.1, NUM-27, RUL-7.10-3, the
  FR-30 row of Appendix A, the guides and the changelog fragment agree with the code.
