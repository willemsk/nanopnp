---
type: Library Behaviour
title: "24. pint with a Fraction registry converts exactly, and formats nothing (WP5.07)"
description: Why the case's units go through pint with Fraction magnitudes, what that registry converts exactly, which version the project takes, and the calls that raise.
tags:
- software
- library-behaviour
- units
sources:
- id: pint-repo
  resource: https://github.com/hgrecco/pint
  title: pint, upstream repository (BSD-3-Clause; `pip install pint`)
- id: wp7.01-plan
  resource: records/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md
  title: WP7.01 plan, D3 (Pint's bound released at the 3.12 floor)
- id: wp5.07-plan
  resource: records/plans/phase-5/wp5.07-variables-and-the-rebuild-forecast.md
  title: WP5.07 plan, Grounding for D2
generated:
  by: claude-code/0.6.0-alpha.7
  at: '2026-11-04T00:00:00Z'
tested_with:
  pint: 0.26.2
verified:
- by: process:tests/tier1/sweep/test_variables.py::test_fr39_a_conversion_of_the_same_dimension_is_exact
  at: '2026-11-04T00:00:00Z'
---

## 24. pint with a `Fraction` registry converts exactly, and formats nothing (WP5.07)

The case's variables and units (FR-39; §8.2.31 AG3) go through one
`pint.UnitRegistry(non_int_type=Fraction)`.

**Version.** pint 0.26 requires Python 3.12, which is the project's floor since WP7.01 (QR-09; §8.2.53 BC22), so
the bound `<0.26` that held it at 0.25.3 under the 3.11 floor is gone, and `uv.lock` holds 0.26.2. 0.26.2 is
BSD-3-Clause, pure Python, and needs `flexcache`, `flexparser`, `platformdirs` and `typing-extensions`; it needs no
NumPy, but imports it when it is installed. Import takes about 0.17 s and a registry about 0.16 s, built at first
use (0.26.2, CPython 3.14, 1 December 2026; 0.26 s and 0.2 s with 0.25.3). So `io/variables.py` imports pint inside the
function that builds the registry (VER-72 lists `pint` with the other costly imports), and a case without
variables never loads either.

**Why `Fraction`.** A float registry gives 20 Å → 1.9999999999999998 nm, a different key from the decimal
`2.0`. With `Fraction` magnitudes entered as `Fraction(repr(value))`, each of these `==` the decimal **[tested: tests/tier1/sweep/test_variables.py::test_fr39_a_conversion_of_the_same_dimension_is_exact]**,
on 0.25.3 and 0.26.2: 20 Å → 2.0 nm, 3.5 Å → 0.35, 0.3 Å → 0.03, 50 mV → 0.05 V, 100 mM → 0.1 M, 25 degC → 298.15 K.

**What raises.**

- `str()` or `format()` of a unit or dimensionality that carries a power raises `ValueError` (`Fraction` has no
  `n` format). So does the text of a `DimensionalityError`. A message names the unit texts the case wrote.
- An unknown unit raises `pint.UndefinedUnitError`.
- pint reads `a` as a year and `M` as molar, so a variable called `a` is fine only because variable names never
  reach the unit parser.
