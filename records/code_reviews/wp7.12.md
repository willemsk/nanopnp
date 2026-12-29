# Code review wp7.12: the verification ledger

2026-12-04 · PR #727, head `6710be8` on base `d450fd1d` · scope: the package's diff, `git diff d450fd1d...6710be8`
(28 files), against the plan
[`docs/plans/phase-7/wp7.12-the-verification-ledger.md`](../plans/phase-7/wp7.12-the-verification-ledger.md),
FR-45, VER-18, VER-98, VER-99, PHY-23 and its NOTEs, PHY-10, NUM-04, VER-03 to VER-05, VER-12, VER-13, VER-16,
VER-17, VER-42, VER-56, RUL-7.12-1 to RUL-7.12-3, REV-6.17-2 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at
high effort, with the session's `/code-review` hunt (8 findings) as input · status: completed.

Tests run after the fixes: `tests/tier1/test_ledger.py`, `test_corrections.py`, `test_extensions.py` and
`tests/tier2/test_mms.py`: 74 passed. Probed outside the suite, with a scratch test file deleted before the commit:
the fixture with a measurement past its limit (the test's own assertion reports it), with NaN, and with a
measurement the file lacks (still refused); `_write_recorded_ledger` on a stored file of two tests and a run of one
(not written) and of both (written). The commit hook ran Tier 1 at the commit. No `gate.sh run`, `--nightly`,
`--slow`, benchmark, sweep or `just ledger`. Line numbers are from the reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order; 9 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `tests/conftest.py:1081` | Axis 2 (RUL-7.12-1). A record run on part of the suite (`NANOPNP_RECORD_LEDGER=… uv run pytest <one file>` or `-k`) wrote `ledger.json` whole with that part alone, dropping every other case. Loud, not silent: the next run fails "the ledger holds no such measurement". Confirmed | Fixed (`f9baf1b`). A record run that measured none of a test the stored file holds writes nothing and says which, naming `uv run just ledger`, and to delete the file first where a measuring test was removed. Not a merge: RUL-7.12-1 writes the file whole |
| 2 | Nit | `tests/tier2/test_electrostatic_benchmarks.py:66` and every `ledger(...)` before its `assert` | Axis 3. The fixture's `pytest.fail` ran before the limit's assertion, so a regression past the limit read as a drift whose message says to record the ledger again. Recording could not store it (a failed run writes nothing), but the message pointed the wrong way. Confirmed | Fixed (`f9baf1b`) in the fixture, not by reordering the calls, which the plan's item 2 sets: a measurement past its own limit (an order not above it, an error above it, or NaN) is recorded and not compared, and the test's assertion reports it. Probed |
| 3 | Nit | `src/nanopnp/validation/mms.py:105`, `:391` | Axis 3. `_SympyOps.where_positive` takes the positive branch and records its condition, and `clip` is the identity; `sources()` checks neither, so a caller that forgets `_assert_in_the_fits_range` gets sources on the wrong branch or an unclipped fit and a converging solve against them. Doubt: no caller does today. VER-98 and VER-99 assert both; VER-18's second solution checked the driver alone, closed in finding 9. The plan's D7 and VER-99's NOTE ("which each test asserts on the domain") place the check in the tests | Left to the author. Recommendation: give `ManufacturedSolution` the domain (`radius_nm`, `length_nm`) and check the driver's range and each `branch_conditions()` on a grid inside `sources()`, raising `ComputedValueError`; the NOTE's sentence moves with it. More than a small edit, and it rewrites D7 |
| 4 | Nit | `src/nanopnp/validation/mms.py:225`, `:252` | Axis 1 (`.claude/rules/python.md`: units in the name at the boundary). `ManufacturedSolution.wall_distance` and `polynomial(wall_distance=…)` are in nm. Confirmed | Fixed (`f9baf1b`): `wall_distance_nm`, as `NondimensionalCoefficients` and `CoupledModel.solve` name it. New in this package, so no `CHANGELOG.md` break |
| 5 | Nit | `src/nanopnp/validation/mms.py:83` | Axis 1 (§8.4.2: no docstring on private code). The diff rewrote `_SympyOps`' docstring. Confirmed | Fixed (`f9baf1b`): a comment above the class |
| 6 | Nit | `tests/conftest.py:1084` | Axis 1 (`.claude/rules/python.md`: imports at the top). `_write_recorded_ledger` imported `nanopnp.validation.stability.environment` in the function. Confirmed | Fixed (`f9baf1b`): at the module's top. The two older local imports of the module in `NumberStability` and `pytest_terminal_summary` are outside the diff and bind `compare`, which the ledger's `compare` holds at the top |
| 7 | Nit | `tests/tier2/test_mms.py:90`, `:112`, `:359` | Axis 1 (§8.4.2: identifiers in test names and commits, not prose). Three new comments named PHY-23. Confirmed | Fixed (`f9baf1b`): they say what the terms are and why the order is two |
| 8 | Nit | `knowledge/06-numerics-fem/the-dielectric-decrements-order.md:3` | Axis 1. The title ends "(WP7.12)" against "no number in its name or title" | Refuted. The rule (`knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`) forbids the order number the old concepts carry (`23. …`), not a package's provenance: WP7.01's, WP7.04's, WP7.05's and WP6.17's concepts end their titles the same way |
| 9 | Low | `tests/tier2/test_mms.py:275` | Axis 3 (VER-18; the plan's D7). The diff made `_SympyOps` take a fit's positive branch where it built a `Piecewise`, but VER-18's varying-density test checked the driver's range alone, not the branch conditions that VER-98 and VER-99 check. The density's fit has no branch today, so nothing is wrong now; a branched density form would give it sources on one branch unchecked. Confirmed | Fixed (`f9baf1b`): it calls `_assert_in_the_fits_range`, which asserts the driver's range and every branch condition on the domain; the assertion is stronger, not weaker |

The fix commit is `f9baf1b` (`fix: close the review gaps in the verification ledger`). No test was outside the
test scope, so no drop commit. This report is its own commit.

## Checked and found true

- **PHY-23's sources (VER-98).** `μ̃_ex,i = −|∇φ̃|² s_i/(2S)` with `s_i = ∂ε̃_r/∂c̃_i`, built by differentiating the
  fit on symbols `c_i` and substituting the manufactured fields; the species bracket adds `D̃_i c̃_i ∇μ̃_ex,i`
  inside the negated bracket, as NUM-04's flux takes its other terms, so an ion drifts down its excess potential,
  away from strong fields where `∂ε_r/∂c < 0`. The momentum source adds `+½|∇φ̃|²∇ε̃_r`, the negative of
  `flow.dielectric_force`, as it adds `+S ρ̃ ∇φ̃` for the ionic force. The scaling holds: with Poisson's
  `−∇·(ε̃_r∇φ̃) = S ρ̃`, both `ε_0 k_BT/(e² N_A c_0 L²)` factors are `1/S`, so the decrement carries `1/(2S)` and
  the force none relative to the ionic force's `S`. The sources are written from the clause, apart from the
  solver's `excess_potential_gradient`, so a common sign error cannot pass.
- **The parts' sizes.** VER-98's "each term's part of its row" is read as VER-18's density test reads it, against
  the row's matching term (the ionic force; the migration), off the axis on planar divergences; the plan's D5
  says so, and the stored errors without either term (plan Grounding) are floors 8 and 100 times the finest
  error. A test passing for the wrong reason would need a term under 10⁻³ of its partner, which the test refuses.
- **VER-98's order.** The concentrations at second order (2.61, 2.12 stored; mark 1.8), the potential and flow at
  third (2.94, 3.04; mark 2.8), each finest error under 10⁻⁴: RUL-7.12-2 and PHY-23's NOTE. The concept's
  explanation, a P2 Hessian of first order carried into the flux, matches it.
- **VER-99 and PHY-10.** All five properties vary (`coefficient_names`), with `d = R − r` handed to both the
  SymPy sources and the solve's `wall_distance_nm`; `R − r ≥ 0` on the domain, so the wall clip at 0 is the
  identity there. The ion wall factor runs from 0.06 at the wall to 1, so a solve that ignored `d` would leave a
  floor. Each fit's range with its wall part saturated is held to 10⁻³ of its largest value; marks as VER-18's.
  Stored: rates 2.99 and above, 2.52 for the pressure.
- **The unreduced sources' axis check.** `_assert_bounded_near_axis` fails a source that grows more than ten times
  from `r = 10⁻⁴` to `10⁻⁷`, so a surviving `a/r` fails once `a` exceeds about 10⁻⁶ of the regular part; NaN or
  infinity fails. Quadrature of order 3 or more samples no point on the axis (VER-07).
- **The ledger (FR-45; RUL-7.12-1).** `compare` refuses a missing measurement and a moved case, kind or limit on
  every platform, compares the value on Linux alone within a tenth, and skips a stored value under 10⁻³ of its
  limit. Every `error` kind is asserted as `value < limit` (or `≤`), every `order` as `value > limit`, the
  relations the page's "above"/"below" and the fixture's breach rule read. The marker is added at collection, so
  `just ledger`'s `-m ledger` selects every measuring test and no `slow` one. The record run writes on the
  controller only, refuses under `CI` and off Linux, and writes nothing after a failure. 73 measurements; the
  stored cases equal the cases the terms, `CORRECTION_CASES` and `STERIC_CASES` state, each way.
- **Records.** `Variable density` VER-18, the two PHY-23 terms VER-98, `Corrections` VER-99 in `epnp-ns` and
  `pnp`, `No corrections` VER-17, as RUL-7.12-3 says; REV-6.17-2 `fixed`; FR-45's Appendix A row, VER-98's and
  VER-99's rows and the changelog note agree with the code. The page lists each shipped correction's five
  properties and `borukhov`, guarded in Tier 1 against the shipped files and the steric registry.
- **Test scope (§8.2.13 N1).** The new tests are MMS (VER-98, VER-99), the ledger's comparison and file, a
  number-store mechanism of the kind N1 keeps for the number-stability goldens, and FR-45's three guards that
  Appendix A names. None is outside the scope.
