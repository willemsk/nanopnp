# WP7.10 hand-off, ship, the REV pull-in fixed

## Step

Ship, after the report on PR #718. The author pulled in REV-7.10-1, -2 and -3; this worker fixed all three. The
commits are not yet landed.

## Done

- `a64545cc` fix: draw trans against its own bulk in the field figures (REV-7.10-1)
- `2c1303b9` fix: refuse rectification without current at plan time (REV-7.10-2)
- `6af34e4d` fix: report a null transport number where the total is unresolved (REV-7.10-3)
- this commit: the plan's outcome, `current.md`'s open items and this note.

The PR body's **Deliberately not done** no longer lists the three; its Verification names the three commits.

## Measured

- Tier 1 files run: `test_figures.py` 15 passed; `test_analysis.py` and `test_field_read.py` 25 passed;
  `test_sweep_plan.py` 21 passed; `test_qoi.py` 26 passed.
- The refusal of `rectification` without `current`, probed outside the suite: refused, naming `outputs`.

## Decided

- REV-7.10-1: `SolutionFields.trans_bulk_mol_m3` (cis's bulk times `resolved.reservoir_ratio`, empty where equal,
  in the fields file's header too) and `SolutionFields.bulk_at(key, z_m)`: trans's bulk below the membrane's
  mid-plane `z = 0`, cis's on and above it. V16's wording in
  `specification/history/20-wp54s-notebooks-and-figures-agreed-28-october-2.md` is amended.
- REV-7.10-3: the floor is `TRANSPORT_NUMBER_FLOOR = ROUTE_AGREEMENT_TOLERANCE` (1e-3) in `src/nanopnp/post/qoi.py`,
  applied by `resolved_transport_number` where the reservoirs differ: `t₊` is `null` where
  `|I| ≤ 1e-3 Σ_i |I_i|`. NUM-27's NOTE on unequal reservoirs and RUL-7.10-3's consequence carry the derivation.

## Open

None.

## Next

With the commits landed, hand back `REVIEW`, `agent: np-reviewer`, `effort: medium`, of the diff
`git diff cc64dcc1..HEAD` alone (BF8), then `WAIT` for CI on PR #718.
