# Code review wp7.05-2: the fix of REV-7.05-2, a definition's evaluation takes its units from the check

2026-12-02 · PR #696, head `ab4bfa9` on base `d4bf3c9` · scope: `git diff d4bf3c9 ab4bfa9` (2 files:
`src/nanopnp/post/definitions.py`, `tests/tier1/test_definitions.py`), against
[REV-7.05-2](../project/review/REV-7.05-2.md), VER-92 (a), (b), (d), §3.1's NOTE on a definition over a solved run
and `docs/guide/python.md` · reviewer: `np-reviewer`, Opus 5.5 at medium effort, the builder's diff alone ·
status: completed.

Tests run: `tests/tier1/test_definitions.py`, `tests/tier1/test_results.py` and `tests/tier1/test_variables.py`, 21
passing at the head and after the fix; `mypy` on `post/definitions.py` clean. The new test run against the base's
`post/definitions.py` fails with "different dimensions" on `a**(0.1111*3) + a**0.3333`, as the builder reported.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/io/expressions.py:500` | Axis 3 (VER-92 (c): the check refuses what the exact walk refuses among constants, naming the definition). Before the diff and outside it, but on the path it relies on: a base with a unit under an exact exponent beyond a float's range, `a**(1e200*1e200)` with `a` in nm, passed `CheckOps.power` as `VARIES` and then reached `math.isfinite` on a 1330-bit fraction, which raised a bare `OverflowError` from the check, not a `DefinitionError`. The array walk, which now takes the same exact exponent, would raise the same. Confirmed | Fixed: `_power` refuses it as "The exponent is too large for a float.", and the comment on the non-finite branch no longer says an array's constant exponent reaches it, which the fix made untrue; the case joins VER-92 (c)'s refusal test |
| 2 | Nit | `docs/project/review/REV-7.05-2.md` | The fixing commit `ab4bfa9` left the item `open`; CLAUDE.md has the commit that resolves an item set its `status` to `fixed` | Fixed: `status: fixed`, the ruling naming `ab4bfa9` and this report |

## Checked and found true

- **No refusal the check did not make (VER-92 (a), (b), (d)).** A magnitude is exact in the array walk exactly where
  it is exact in the check. A field is `VARIES` in the check and an array in the evaluation; a number of the run is
  `root(Fraction(repr(float(x))), unit)` in both; a constant entry is its checked `exact` in both. Any operation on an
  array gives an array, and `_held` tests `type(x) is float`, so a NumPy `float64` scalar from a 0-d product is no
  exact number. Where every operand is exact, `ArrayOps` calls `EXACT`, the check's own arithmetic, so each exact
  node's magnitude, and each refusal, is the check's. The unit of a power is taken from `ops.scalar(exponent)`,
  which for an exact exponent returns the check's fraction, so a mixed `a**(0.0001*3)` gets the check's unit while
  its values come from `_floats`. Probed: `sqrt(a**(0.0001*6))`, `min(a**(0.0001*3), a**0.0003)`,
  `abs(-a)**(0.0001*3)`, an exponent through a constant entry and through a run's number, `a**(2**0.5)` and
  `a**log(2)`, each a sum with the written exponent: no refusal. `exp(0)*0.0001*3` is refused by the check itself,
  a float exponent off 3/10000 that no fraction of denominator up to 1000 holds, as REV-7.05-2 says of the snap.
- **Arrays and the NaN rule.** With an array operand the code is the old `float64` path on `_floats` of the exact
  side; an exact fraction beyond a float's range becomes ±inf, then NaN at the next carry, which the NaN rule wants.
  VER-92 (b)'s test is unchanged and passes.
- **A constant definition's unit.** `evaluate` returns `constant(name)`, the exact value converted by `in_unit`, so an
  offset unit holds: a constant 25 °C, and an expression reading it, give 25.0. VER-92 (d)'s test is unchanged.
- **The float-to-fraction snap.** `io/expressions.py`'s `_exponent` is untouched by the diff; the array walk no longer
  feeds it a float where the check fed it a fraction, so it is reached by a float exponent of `EXACT` alone, the same
  in both walks.
- **The test.** `test_ver92_every_expression_the_check_passes_evaluates_without_a_refusal` is red on the base, six of
  eight cases; `0.7*3` and `1/3` are controls that already snapped. It compares values within 10⁻¹², no tolerance
  moved, no kept test changed.
- **Prose and types.** The docstrings are summary lines; the one comment, on `_held`, says why `type(x) is float`.
  `mypy` is clean. §3.1's NOTE ("refuses nothing"), VER-92's row and `docs/guide/python.md` read true: the check
  refuses, the evaluation refuses nothing the check passed and is NaN where no finite value is.

Not checked: a full pass over the package, which [wp7.05](wp7.05.md) holds.
