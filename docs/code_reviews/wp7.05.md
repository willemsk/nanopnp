# Code review wp7.05: the definitions

2026-12-02 · PR #696, head `f0d7251` on base `1e35866f` · scope: `git diff 1e35866f...f0d7251` (24 files; code in
`bc8d30b`, `01c9e2d`, `00cb439`, `3354902`), against the plan
[`docs/plans/phase-7/wp7.05-the-definitions.md`](../plans/phase-7/wp7.05-the-definitions.md), VER-92, FR-32, FR-39,
VER-61, NUM-23, QR-13, §3.1's NOTE on a definition over a solved run and RUL-7.05-1 to RUL-7.05-5 · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the `/code-review` hunt's seven findings · status: completed.

Tests run: `tests/tier1/test_definitions.py`, `tests/tier1/test_results.py`, `tests/tier1/test_variables.py`,
`tests/tier1/test_analysis.py`, `tests/tier1/test_field_export.py`, `tests/tier1/test_layering.py` and
`tests/tier1/test_public_api.py`, all passing after the fixes. No `gate.sh run`, `--nightly`, walk, benchmark or sweep.
Line numbers are the reviewed head's. Fixes: `cd54d01`; the test scope: `381fa4f`.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important (hunt 1) | `src/nanopnp/api/results.py:91`; `src/nanopnp/post/qoi.py:133` | Axis 2 (D9). `RunData._written` asked for a density for every `c_*_mol_m3` key, while `fields_of` writes one only where the model declares transport and the species' flux slot has a contribution. An extension model with `transport=False` that keeps a `c_X` field, or a flux slot with no term, gave a file that reads as unwritten right after it is written. The workbench then requests the fields again, rewrites the file and reads `None`, in a loop that restores the solve on every pass. Confirmed by reading `analysis_tools.py:explain` | Fixed (`cd54d01`): the reader uses the writer's rule, a density for each species of `bulk_mol_m3` where the registered model declares transport. A model that is no longer installed reads as written, since nothing could rewrite it. `current_densities` gives a zero density where no term adds to the slot, which is the flux the residual assembles |
| 2 | Important (hunt 2) | `src/nanopnp/io/expressions.py:421` | Axis 3 (§3.1's NOTE: evaluation refuses nothing). A float exponent with no small fraction nearby fell back to `Fraction(float)`, a binary fraction, while the check reads the literal as its decimal. So a constant entry (with the check's unit) plus an array term of the same exponent failed the dimension test at evaluation. Confirmed: `C = 2*L**0.1234`, `s = a**0.1234 + C` passed the check and raised in `evaluate` | Fixed (`cd54d01`): the fallback is `Fraction(repr(x))`, the decimal of the float's shortest text, which is the exact walk's fraction for a literal. No resolved number moves: an exact walk's float exponent of this kind matches no declared unit either way. A residual case remains: row 8 |
| 3 | Nit (hunt 3) | `src/nanopnp/post/definitions.py:133` | Axis 2 (VER-92 (c): a division of constants by zero is refused). `CheckOps.divide` returned `VARIES` before testing the divisor, so `phi/(L - L)` passed the check and read NaN everywhere. Confirmed | Fixed (`cd54d01`): a divisor that is an exact zero is refused whatever the numerator. An exact zero base under a varying exponent cannot be refused, since `0**t` is finite for `t > 0` |
| 4 | Nit (hunt 4) | `src/nanopnp/post/export.py:513` | Axis 3 (D9: "set into a carrier of the concentration's order as every field is"). Each density was sampled on `ELECTROLYTE_DOMAINS`, while its concentration is sampled on its own `Field.domain`, `model.fluid`. They are the same for every shipped model but differ for a model given another fluid | Fixed (`cd54d01`): each density is sampled on its concentration field's domain and order |
| 5 | Nit (hunt 5) | `src/nanopnp/gui/web/analysis.py:297` | Axis 1. The table of four cached `None`, so runs that do not read evicted runs that do | Fixed (`cd54d01`): only fields that were read are kept, as before the package |
| 6 | Nit (hunt 6) | `src/nanopnp/api/results.py:122` | Axis 1 (§8.4.2: the documented raises). A manifest variable with no `value` or `unit`, or with `value: null`, raised a bare `KeyError` or `TypeError`. A missing `case.yaml` or `manifest.json` raised an undocumented `OSError` | Fixed (`cd54d01`): such an entry is an `InvalidValueError` naming the manifest and the variable; a missing file is a `MissingFileError`; `variables`, `valences` and `definitions` document their raises |
| 7 | Nit (hunt 7) | `src/nanopnp/io/variables.py:36` | Axis 1 (`.claude/rules/python.md`: a public name's break goes into `CHANGELOG.md`; D8: nothing breaks). The module-level aliases `Quantity` and `Registry` were removed, and `Number` was left out of the new `__all__`, while the changelog says the module keeps every name it exported | Fixed (`cd54d01`): `io.variables` re-exports `Number`, `Quantity` and `Registry` from `io.expressions` and lists them in `__all__`, so the changelog is true |
| 8 | Minor (doubt) | `src/nanopnp/io/expressions.py:416` | Axis 3 (§3.1's NOTE: evaluation refuses nothing). The check walks constants exactly, and the array walk computes in floats. A unit exponent that is computed, whose denominator is above 1000, and that differs from its exact value by an ulp, gives the two walks different units: `a**(0.1111*3) + a**0.3333` passes the check, since both exponents are 3333/10000, and `evaluate` raises "different dimensions" because `0.1111*3` is `0.33330000000000004`. Confirmed. A wider snap of a float (10⁶ in place of 10³) closes this case but opens another, a decimal literal of large denominator that happens to lie near a smaller fraction. So it is not a small edit | Left to the author. *Recommendation:* the array walk takes each node's unit from the check, not from its own arithmetic. Either carry a constant subexpression's exact value in `ArrayOps` (the hunt's second suggestion) or record the checked unit for each entry and skip the dimension test in `evaluate`. Either way, a test of VER-92 (b)'s kind can pin it: every expression the check passes evaluates without a refusal. An open item for WP7.05's ship or Phase 8's tree |
| 9 | Nit | `tests/tier1/test_results.py:74` | Axis 1 (§8.2.13 N1). `test_ver92_a_fields_file_without_the_current_densities_is_written_again` tests file and workbench wiring. A missing density is an unknown name, refused by name, not a silent wrong answer. VER-92 names no such part, so the identifier in its name is wrong too | Dropped (`381fa4f`); the plan's Outcome says it is verified at review |

## Checked and found true

- **The flux and its sign (D9; QR-13; NUM-23).** `current_densities` takes the `FLUX` slot's contributions from
  `kernel.contributions`, the bracket the residual assembles, written once in `physics/`. It negates them, as the
  slot's closing `_negated_flux` does, and scales them by `z_i F D_0 c_0 / a`. It adds no stabilisation, and the
  context is built by the same `_context` as the indicator route's. No measure enters, so no `1/r` form arises. No
  current, conductance or transport number reads `j_*_A_m2`: `post/qoi.py`'s routes and `RunRecord.currents_A` are
  unchanged. Test (g) cannot pass for the wrong reason: a wrong sign, charge number, scale, `2π` or species, or a
  dropped diffusion or drift part, each moves the sum by order one against the indicator route's current, which
  reads no sampled flux.
- **The names (RUL-7.05-1, RUL-7.05-3).** `symbol` is the one place a name is made. Two keys of one symbol are
  refused, naming both, across fields and record numbers. A user's entry cannot take a field's, a number's, the
  library's, `r`, `z`, `auto` or a function's name. A study variable is hidden by a field, `r`, `z`, a number, a
  library entry or a user's entry, and listed in mapping order; test (f) pins `("r",)` and `("L", "r")`.
- **The arrays and the exact walk (VER-92 (a), (b), (d)).** `ArrayOps.carry` maps non-finite values to NaN after
  each node, and `power` sets NaN where either operand is. This closes `1**nan`, `nan**0` and `1/inf`. The result
  goes to its declared unit by the exact conversions of 0 and 1 root unit, so `degC` takes its offset. The
  tolerances are the plan's: 10⁻¹² relative and an exact NaN pattern.
- **`io/variables.py` on the walk (FR-39; D1; D8).** `resolve` walks with `ExactOps`, which carries the old
  evaluator's fractions, `_carry`, exact powers and refusals. The new test pins `0.1*a + 0.2*a` to 0.3. The other
  `test_variables.py` and `test_models.py` tests still pass, unchanged.
- **Layering (VER-61).** `api → post` is the one new edge and is recorded in `modularity-layering.yaml`. `RunData`
  is no name of `nanopnp.PUBLIC`. `numpy` and `pint` are imported inside functions, and `ngsolve` is imported
  inside `current_densities` only.
- **The records.** §3.1's NOTE, VER-92 and the traceability rows say what the code does. The description of each
  density and its components gives the wall's error with RUL-7.05-5's numbers. The changelog lists what is added.
