---
type: Background
title: Planck's limit and the reversal potential between Ag/AgCl electrodes
description: "The reversal potential of an uncharged pore between unequal reservoirs: Planck's junction plus the electrodes' term, the double layer's residual measured against it, and how the search, a sweep's crossing and the slope agree."
tags:
- electrokinetics
- background
- reversal-potential
sources:
- id: wp7.10-plan
  resource: records/plans/phase-7/wp7.10-unequal-reservoirs.md
  title: WP7.10 plan, D1, D4 to D6 and item 7's Outcome
generated:
  by: claude-code/0.8.0-alpha.10
  at: '2026-12-04T00:00:00Z'
verified:
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_reversal_potential_is_plancks_junction_plus_the_electrodes_term
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_the_residual_from_planck_shrinks_with_the_double_layer
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_ground_on_trans_moves_no_reversal_potential
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_a_sweeps_crossing_is_the_searched_reversal_potential
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_slope_conductance_is_the_central_difference_of_a_sweep
  at: '2026-12-04T00:00:00Z'
---

## Planck's limit and the reversal potential between Ag/AgCl electrodes

With `electrolyte.trans_concentration_M` set, each reservoir holds its own salt and the bias is applied between two
Ag/AgCl electrodes. The boundary data, the electrodes' term `V_T ln(c_Cl,trans/c_Cl,cis)` and the closed form
`E_rev = −(1 + t) V_T ln(c_trans/c_cis)` are PHY-09's NOTE on unequal reservoirs (`SPECIFICATION.md` §4); the
search, the crossing and the slope are NUM-27's NOTEs. This concept holds what was measured against them. Each
figure is VER-95's case: VER-17's pore (`a` = 2 nm, `L` = 13 nm, `R` = 50 nm, `maxh_nm` 50/12, 0.5 nm on the wall),
classical `pnp`, `continuation: none`, no stabilisation, NaCl at 298.15 K, the membrane at the parameter file's
`ε` 3.2.

### Two shares of very different size

At cis 1 M and trans 3 M, `V_T ln 3` = 28.23 mV. The electrodes' term contributes all of it to `E_rev`, as
−28.23 mV; Planck's junction, `−t V_T ln r` with `t = (D₊⁰ − D₋⁰)/(D₊⁰ + D₋⁰)` from the parameter file's
`diffusivity_0`, gives back +5.853 mV, since Cl⁻ diffuses faster than Na⁺. The closed form is −22.373 mV. A
swapped reservoir or a flipped electrodes' term moves `E_rev` by 45 mV or more, and a ladder that drops trans's
concentration gives a zero junction: the benchmark's tolerance sits on the junction's share alone, the electrodes'
term being exact boundary data. [tested: tests/tier2/api/test_reversal_potential.py::test_ver95_reversal_potential_is_plancks_junction_plus_the_electrodes_term]

### The residual is the double layer's

The program's `E_rev` at 1 and 3 M is −22.3749314 mV, −3.331 × 10⁻⁴ of the junction's share from the closed form.
At 0.3 and 0.9 M the deviation is −1.081 × 10⁻³, and at 0.1 and 0.3 M, measured beside the test, −3.006 × 10⁻³:
each threefold dilution multiplies it by 3.245 and 2.78, where `λ_D²` predicts 3.33 and 3. The closed form assumes a double layer thin
against the pore, and the residual follows `λ_D²` down the salt. [tested: tests/tier2/api/test_reversal_potential.py::test_ver95_the_residual_from_planck_shrinks_with_the_double_layer]

The membrane's permittivity moves the residual: at VER-17's `ε` 2 the deviation at 1 and 3 M is −3.011 × 10⁻⁴, at the parameter file's 3.2 −3.331 × 10⁻⁴, at
`ε` 10⁻³ −2.47 × 10⁻⁴ (planning's prototype, D6). The wall's mesh does not: 0.25 nm on the wall with `R` 100 nm
moves it by 6 × 10⁻⁶ (the same prototype).

### Ground, search, crossing and slope agree

- `boundary_conditions.ground: trans` puts the electrodes' term on cis with the opposite sign; `E_rev` is the same
  to the last bit. [tested: tests/tier2/api/test_reversal_potential.py::test_ver95_ground_on_trans_moves_no_reversal_potential]
- The search from 0 V takes 4 solves to its tolerance, `rtol · V_T` = 2.57 × 10⁻⁸ V: a first step of 10 mV, a
  secant step across the zero, and two steps of regula falsi, the last within the tolerance.
- A sweep of −30, −20 and −10 mV crosses zero at −22.374876 mV, 5.5 × 10⁻⁸ V from the search, against linear
  interpolation's bound `|I₁ − 2I₂ + I₃| / (8|I′|)` of 9.6 × 10⁻⁸ V: the current is nearly ohmic over 20 mV around
  `E_rev`. [tested: tests/tier2/api/test_reversal_potential.py::test_ver95_a_sweeps_crossing_is_the_searched_reversal_potential]
- The slope conductance at −20 mV is 1.789282765 × 10⁻⁸ S under either ground, 6 × 10⁻¹³ relative from the central
  difference of a sweep's members at −21 and −19 mV: two warm solves of one discrete problem agree to Newton's
  remainder. [tested: tests/tier2/api/test_reversal_potential.py::test_ver95_slope_conductance_is_the_central_difference_of_a_sweep]

Concentrations stand for activities in the electrodes' term; a measured reversal potential from which that term
was subtracted is compared with `E_rev + V_T ln r`, not with `E_rev` (PHY-09's NOTE;
[Planck (1890)][planck1890]). How `E_rev` is turned into a selectivity, and why that is not the
simulated transport number, is
[6. Selectivity, transport number, reversal potential](06-selectivity-transport-number-reversal.md);
the comparison between constant-field GHK and Planck's liquid-junction limit is derived in
[derivations-of-electrokinetics.md](derivations-of-electrokinetics.md).

<!-- bibliography-refs:start -->
[planck1890]: ../../docs/reference/bibliography.md#planck1890
<!-- bibliography-refs:end -->

