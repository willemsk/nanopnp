---
type: Numerics
title: The mesh-error estimate and the wall layer Netgen meshes (WP7.13)
description: How a quantity's mesh error is estimated from a ladder of finer meshes, how close the estimate and its bar came to the true error on four problems of known value, the exact current built to prove it, and the trial that showed Netgen meshes the wall at a fifth of the Debye length.
tags:
- numerics
- fem
- mesh
- verification
sources:
- id: wp7.13-plan
  resource: records/plans/phase-7/wp7.13-the-mesh-error-estimate.md
  title: WP7.13 plan, D3, D6, D7 and their Grounding
- id: num-32
  resource: specification/06-numerics.md
  title: SPECIFICATION.md NUM-32, NOTE on the estimate
- id: rul-7.13
  resource: specification/history/wp7.13-the-mesh-error-estimate.md
  title: RUL-7.13-1, one command over four meshes; RUL-7.13-2, an exact current
- id: ledger
  resource: tests/data/ledger.json
  title: The verification ledger, VER-100's measurements
generated:
  by: claude-code/0.8.0-alpha.4
  at: '2026-12-04T00:00:00Z'
verified:
- by: process:tests/tier2/mesh/test_mesh_error.py::test_ver100_a_flow_rate_is_asymptotic_and_its_bar_holds
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/mesh/test_mesh_error.py::test_ver100_b_three_meshes_take_the_factor_three_and_the_floor_reads_none
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/mesh/test_mesh_error.py::test_ver100_c_a_current_converges_at_fourth_order_and_its_bar_holds
  at: '2026-12-04T00:00:00Z'
- by: process:tests/tier2/mesh/test_mesh_error.py::test_ver100_d_a_pores_current_reports_its_own_mesh_and_its_bar_holds
  at: '2026-12-04T00:00:00Z'
---

## The mesh-error estimate and the wall layer Netgen meshes (WP7.13)

FR-46 asks for a quantity's mesh error on request. `nanopnp mesh-error` solves a case on its own mesh and on three
finer ones, `numerics.mesh.size_scale` divided by 1.5 each time, and estimates each reported number's error on the
case's own mesh, whose value it reports unchanged. NUM-32's NOTE states the method; this concept holds what it
measured.[^num32]

### The method in brief

Netgen's meshes are not nested, so the ratio between two meshes is read from their element counts,
`h_k = N_k^(−1/2)`. Each three neighbouring meshes give an observed order `p`, solved for their unequal ratios
([Celik et al. (2008)][celik2008] form of Richardson's; derivation:
[Derivations of numerical methods and analytic benchmarks](derivations-of-numerical-methods.md)). The finest readable three give Richardson's limit `F`, with `p` capped at twice the
element order. The estimate `δ` is the larger of `|f₁ − F|` and the largest change from the case's value `f₁`.
The bar is `1.25 δ` on an *asymptotic* ladder, two orders or more in [0.5, 2 × the element order + 0.5] within 0.5
of each other, and `3 δ` otherwise: the two factors of Roache's grid convergence index ([Roache (1994)][roache1994]). A change under ten times
`numerics.nonlinear.rtol` of the value is Newton's noise and is not read [tested: test_ver100_b_three_meshes_take_the_factor_three_and_the_floor_reads_none].[^num32]

### What it measured

Each ladder against a value known independently: the closed form, or for VER-17's pore the current on a reference
mesh at a wall of 0.0148 nm and `maxh_nm` 1.233, 2.450357 × 10⁻¹⁰ A. On `linux-x86_64`, NGSolve 6.2.2608, one
thread:[^plan][^ledger]

| Ladder | Orders | Verdict | `δ` / true error | True error / bar |
|---|---|---|---|---|
| VER-14's flow rate, `λ_D` 0.2 nm, four meshes from `maxh_nm` 0.2 | 3.68, 3.46 | asymptotic | 0.98 | 0.82 |
| The same, three meshes | 3.68 | not-asymptotic | 0.97 | 0.34 |
| VER-18's `∫ũ_z r dr dz`, 0.4, 0.2 and 0.1 nm, `rtol` 10⁻¹⁰ | 4.15 | not-asymptotic | 1.00 | 0.33 |
| The same with 0.05 nm | 4.15, 4.06 | asymptotic | 1.00 | 0.80 |
| The exact current below, four meshes from `maxh_nm` 0.2, `rtol` 10⁻¹⁰ | 3.74, 3.37 | asymptotic | 1.007 | 0.79 |
| VER-17's pore, current, four meshes from `size_scale` 1 | 2.13, 1.75 | asymptotic | 0.97 | 0.82 |
| The same, three meshes | 2.14 | not-asymptotic | 0.90 | 0.37 |

The rows of VER-14, VER-18, the exact current and the pore at four meshes are VER-100's marks (a) to (d)
[tested: test_ver100_a_flow_rate_is_asymptotic_and_its_bar_holds],
[tested: test_ver100_b_three_meshes_take_the_factor_three_and_the_floor_reads_none],
[tested: test_ver100_c_a_current_converges_at_fourth_order_and_its_bar_holds],
[tested: test_ver100_d_a_pores_current_reports_its_own_mesh_and_its_bar_holds]. On every ladder the bar held the
true error; on an asymptotic one at about 0.8 of it, on one of three meshes at about a third.

Where the estimate stops: the shipped example 02's pore read orders 8.97 and 4.72 for the current and 5.92 and 5.26
for `eof_m3_s`, both `not-asymptotic`, on meshes that grow by only 1.49 to 1.62 in elements per rung, since a
wall-graded mesh grows more slowly than `size_scale⁻²`. Its bar takes the factor 3, and no closed form checks it.
VER-14's centreline velocity, a point value, does not fall monotonically, and VER-18's `∫c̃_Na r dr dz` changes sign
between rungs: an estimate of a point value or of a quantity near zero is `no-order` more often than not.[^plan]

### An exact current

VER-16's thin-film current shows no order: it stands 1.65 × 10⁻² from its closed form, the thin layer's limit, and
moves by under 10⁻⁵ between meshes. VER-100 (c) builds a current that is exact on any mesh refined towards it. On an
annulus `a ≤ r ≤ b`, `0 ≤ z ≤ H`, a Gouy–Chapman layer ([Gouy (1910)][gouy1910]; [Chapman (1913)][chapman1913]) on the charged wall `z = 0`,
`ψ = 2 ln((1 + t e^(−z/λ_D))/(1 − t e^(−z/λ_D)))`, `t = tanh(ζ̃/4)`, with the Boltzmann concentrations
`c̃_i = e^(−z_i ψ)`, plus a radial potential `V ln(r/b)/ln(a/b)` between electrodes at `r = a` and `r = b`, solves
PNP exactly, since the radial field is divergence-free and acts on a layer uniform in `r`. Its current into the
inner electrode is closed: at 1 M (`λ_D` 0.3035 nm), `a` 2, `b` 5, `H` 3 nm, `ζ̃` −2 and `V` 1 it is
−7.085779 × 10⁻⁹ A. On `maxh_nm` 0.2 × 1.5⁻ᵏ, 536 to 5,988 elements, its error falls at order 3.98 from first to
last, the order of a functional at P2 [tested: test_ver100_c_a_current_converges_at_fourth_order_and_its_bar_holds].
On twelve more ladders, from 0.15 to 0.4 nm at ratios 1.5 and 2, `δ` was 0.996 to 1.022 of the true error.[^plan]

### Netgen meshes the wall at a fifth of the Debye length

Whether Netgen meshes a wall layer at NUM-30's `min(0.05 nm, λ_D/5)` was untried (REV-286). It does, by its grading
alone, with every gate passing. VER-17's pore with `wall_h_nm: auto`, `size_scale` 1 to 8/27:[^trial]

| Salt | Wall, nm | Elements | Wall segments / target, mean | max | Smallest SICN | Smallest gamma | Four runs |
|---|---|---|---|---|---|---|---|
| 1 M (`λ_D/5` 0.0607 nm) | 0.0500 to 0.0148 | 6,250 to 26,725 | 1.047 to 1.088 | 1.104 to 1.148 | 0.708 | 0.618 | 28 s |
| 5 M (`λ_D/5` 0.0271 nm) | 0.0271 to 0.0080 | 11,308 to 44,437 | 1.056 to 1.087 | 1.102 to 1.152 | 0.703 | 0.604 | 54 s |

The gates' bounds are 1.15 on the mean segment ratio, 2.0 on the longest and 0.3 on both quality measures. Gmsh's
size fields are not needed for this pore's layer. The estimate on these ladders was `not-asymptotic` at both salts, with
orders 1.22 and 3.27 at 1 M and 0.89 and 2.76 at 5 M, and a bar of 3.5 × 10⁻⁴ and 1.8 × 10⁻⁴ of the current: on a
wall this fine the current moves by under 10⁻⁴ of itself between rungs, and the orders scatter.[^trial]

### The grading

`size_scale` scales the global and the wall size but not Netgen's grading, 0.2. On VER-17's pore a grading of 0.1
moves the current by 4.2 × 10⁻⁴ at a wall of 0.5 nm, a sixth of that mesh's error, and by 5.0 × 10⁻⁶ at 0.0148 nm.
The bar is therefore the error of the sizes at the grading the mesh was built with (NUM-32's NOTE).[^plan]

[^num32]: `SPECIFICATION.md` NUM-32, NOTE on the estimate (`specification/06-numerics.md`); RUL-7.13-1.
[^plan]: WP7.13 plan, D3's, D6's and D7's Grounding (`records/plans/phase-7/wp7.13-the-mesh-error-estimate.md`),
    and the log of `tests/tier2/mesh/test_mesh_error.py`.
[^ledger]: `tests/data/ledger.json`, VER-100's measurements, linux-x86_64.
[^trial]: WP7.13 item 8, run again on `55fc923`, linux-x86_64, NGSolve 6.2.2608, one thread: the mesh artefacts'
    `quality` and `sizing.wall_statistics`.

<!-- bibliography-refs:start -->
[celik2008]: ../../docs/reference/bibliography.md#celik2008
[chapman1913]: ../../docs/reference/bibliography.md#chapman1913
[gouy1910]: ../../docs/reference/bibliography.md#gouy1910
[roache1994]: ../../docs/reference/bibliography.md#roache1994
<!-- bibliography-refs:end -->
