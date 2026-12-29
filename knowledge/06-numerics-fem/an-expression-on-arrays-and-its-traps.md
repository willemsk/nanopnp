---
type: Numerics
title: An expression walked on arrays, and its traps (WP7.05)
description: How a definition over a solved run is checked once and evaluated on NumPy arrays by the walk that resolves a case's variables exactly, and the traps an array walk falls into where the exact one refuses.
tags:
- numerics
- post-processing
sources:
- id: wp7.05-plan
  resource: records/plans/phase-7/wp7.05-the-definitions.md
  title: WP7.05 plan, D1, D3, D7 and their Grounding
- id: spec-3.1
  resource: specification/03-requirements.md
  title: SPECIFICATION.md §3.1, NOTE on a definition over a solved run
generated:
  by: claude-code/0.8.0-alpha.4
  at: '2026-12-02T00:00:00Z'
verified:
- by: process:tests/tier1/post/test_definitions.py::test_ver92_arrays_match_the_exact_walk_point_by_point
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier1/post/test_definitions.py::test_ver92_an_array_is_nan_exactly_where_the_exact_walk_refuses
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier1/post/test_definitions.py::test_ver92_the_check_refuses_with_no_field_value
  at: '2026-12-02T00:00:00Z'
- by: process:tests/tier1/post/test_definitions.py::test_ver92_a_result_is_the_root_value_in_its_declared_unit
  at: '2026-12-02T00:00:00Z'
---

## An expression walked on arrays, and its traps (WP7.05)

`io/expressions.py` holds one walk over an expression's vetted tree (§8.2.31 AG2). The walk checks the units; the
magnitudes' arithmetic is its `ops`'. `ExactOps` resolves a case's variables in fractions and refuses a value with
none; `CheckOps` checks a definition once, exact on constants and *varies* on a field; `ArrayOps`
(`post/definitions.py`) evaluates it on `float64` arrays and refuses nothing. One walk keeps the unit rules in one
place, as QR-13 asks of the forms.

### Checked before any value

The check needs each name's unit alone. It refuses an unknown or reserved name, a cycle, unlike dimensions under
`+`, `-`, `min` and `max`, a unit under `exp` or `log`, a declared unit of another dimension, a base with a unit
under an exponent that varies, and what the exact walk refuses among constants, `1/0` among them
[tested: `tests/tier1/post/test_definitions.py::test_ver92_the_check_refuses_with_no_field_value`]. An exponent that
varies is refused because the result's unit would vary from point to point.

### The traps of an array walk

- **NaN hidden by a power.** `np.power(nan, 0.0)` and `np.power(1.0, nan)` are 1.0, and `1/inf` is 0.0, so a walk
  that maps non-finite values to NaN only at its end reads `1/(1/n)`, `(1/n)**0` and `1**(1/n)` finite at
  `n = 0`, where the exact walk refuses [verified][^wp705-plan]. `ArrayOps` maps a non-finite value to NaN after
  each node and sets a power NaN where either operand is; over 13 expressions on the 64 pairs of
  {0, −0, 1, −1, 2, −8, 0.5, 10³⁰⁸} the array is NaN exactly where the exact walk refuses
  [tested: `tests/tier1/post/test_definitions.py::test_ver92_an_array_is_nan_exactly_where_the_exact_walk_refuses`].
- **A unit's exponent as a float.** An array's `1/3` is a float, and pint parses `mol**(1/3)` with a `Fraction`
  exponent: `(c*a**3)**(1/3)` then has no dimension the declared unit has. The walk takes a float exponent within
  10⁻¹² of a fraction of denominator at most 1000 as that fraction, for every `ops`
  [tested: `tests/tier1/post/test_definitions.py::test_ver92_arrays_match_the_exact_walk_point_by_point`].
- **An offset unit.** A result declared in `degC` is the root value times a scale plus an offset, both taken from
  the exact conversions of 0 and 1 root unit; a scale alone misses 273.15 K, and a prefix read wrong misses 10³
  [tested: `tests/tier1/post/test_definitions.py::test_ver92_a_result_is_the_root_value_in_its_declared_unit`].
- **A subnormal operand.** At 10⁻³²⁰ the array is NaN where the exact walk carries a fraction beyond a double's
  range and returns a number [verified][^wp705-plan]. No solved field reaches it.

### How close

Over fourteen well-conditioned expressions, at most twelve operations each, operands in [0.5, 2] times their unit,
the array equals the exact walk point by point within 10⁻¹²
[tested: `tests/tier1/post/test_definitions.py::test_ver92_arrays_match_the_exact_walk_point_by_point`]; a spike
measured 9.7 × 10⁻¹⁶ at 2,000 points each [verified][^wp705-plan]. The two decades left are a platform's `pow`,
`exp` and `log`. 10⁶ points take 0.18 s; one exact evaluation takes 0.58 ms [verified][^wp705-plan].

[^wp705-plan]: WP7.05's plan, *Grounding* D1: a NumPy walk of the vetted trees against the exact evaluator, point by point, outside the repository, before the plan was written, 2 December 2026.
