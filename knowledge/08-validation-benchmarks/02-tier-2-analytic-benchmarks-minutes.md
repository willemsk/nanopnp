---
type: Benchmark
title: Tier 2 — Analytic benchmarks (minutes)
description: Tier 2, analytic benchmarks, with their formulas.
tags:
- validation
- benchmark
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_limiting_current_depletion_debye_and_mobility_ratios
  at: '2026-11-09T00:00:00Z'
- by: process:tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_drop_across_a_generated_shell_obeys_gausss_law
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_potential_is_logarithmic_across_the_shell
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_shell_drop_is_a_tenth_of_the_wall_potential_or_more
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/mesh/test_pnp_benchmarks.py::test_ver16_current_saturates_at_the_limiting_value
  at: '2026-11-09T00:00:00Z'
- by: process:tests/tier2/numerics/test_three_d_benchmarks.py::test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier2/mesh/test_three_d_flow.py::test_ver86_rice_and_whitehead_profile_on_a_3d_tube
  at: '2026-11-30T00:00:00Z'
- by: process:tests/tier2/mesh/test_three_d_flow.py::test_ver87_a_charged_pores_flow_in_3d_matches_its_axisymmetric_twin
  at: '2026-11-30T00:00:00Z'
---

## Tier 2 — Analytic benchmarks (minutes)

### 2.1 Gouy–Chapman, 1:1 electrolyte
VER-12 states the closed form ([Gouy (1910)][gouy1910]; [Chapman (1913)][chapman1913]),
Grahame's relation ([Grahame (1947)][grahame1947]) and the tolerance (`SPECIFICATION.md` §7.2). The
potential and Grahame's relation are mutually consistent to 6 digits by numerical differentiation. **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms]**

### 2.1.1 Gouy–Chapman–Stern through stage 5: Gauss's law across a cylindrical shell **[tested: tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_drop_across_a_generated_shell_obeys_gausss_law]** **[tested: tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_potential_is_logarithmic_across_the_shell]** **[tested: tests/tier2/solve/test_exclusion_stern.py::test_ver59_the_shell_drop_is_a_tenth_of_the_wall_potential_or_more]** {#211-gouychapmanstern-through-stage-5-gausss-law-across-a-cylindrical-shell}

A planar Stern layer (VER-31; [Stern (1924)][stern1924]) cannot be posed through stage 5, whose region is axisymmetric, so
VER-59 poses it on a long tube, `r ∈ [3, 5]` nm, with stage 5's shell of `a` = 0.25 nm on its lumen
side. On a plane where `φ` is flat in `z`, the charge-free shell carries the flux of the mobile
charge it encloses:

```
φ(R − a) − φ(R) = λ_enc ln(R/(R − a)) / (2π ε₀ ε_r,f⁰),   λ_enc = F Σ z_i ∫₀^{R−a} c_i 2πr dr
```

and `φ` takes the mean of its ends at `√(R(R − a))`. The trap: `∂φ/∂z = 0` by symmetry is not
enough, because Gauss's law in the shell needs `∂²φ/∂z² = 0` too. **With the bilayer on the analysis
plane the drop missed the closed form by 6 %**: the membrane (`ε` = 3.2) against the body's outer
side curves `φ` in `z` across the 2 nm body. With the bilayer moved 12 nm away
(`geometry.membrane.centre_z_nm` = −12 on a 30 nm tube) the drop is 6.5365 mV against 6.5357 mV,
1.3e-4 relative, at 0.1 M, `pnp`, zero bias, the default sizes (49,629 triangles, 44 s to stage 10),
and the geometric-mean point is the mean of the ends to 2e-6 of the drop. At `size_scale` 2 the
agreement is 3.6e-3: what moves is `λ_enc`, the lumen's concentration integral, not the drop. The
shell is 17.8 % of the wall potential (−36.8 mV), so a shell holding ions cannot pass.
`tests/tier2/solve/test_exclusion_stern.py`.

### 2.2 Debye–Hückel in a cylinder
VER-13's closed form ([Debye & Hückel (1923)][debye1923]) satisfies `∇²φ = φ/λ_D²` in cylindrical coordinates to 6 digits. **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms]**
**The cleanest single test of the axisymmetric Poisson weak form and the axis BC**: it exercises
the `r`-weighted measure and the natural condition at `r = 0` with an exact answer.

### 2.3 Electro-osmosis in a cylindrical capillary
VER-14: [Rice & Whitehead (1965)][rice1965], coupled Poisson + Stokes.

**On a 3D tube, VER-86.** **[tested: tests/tier2/mesh/test_three_d_flow.py::test_ver86_rice_and_whitehead_profile_on_a_3d_tube]**
VER-14's own builder, which takes the mesh, the measure and the velocity space, solves the linear double layer and
the Stokes flow on a tetrahedral mesh of the whole tube, 2 nm in radius and 0.5 nm long, under the planar 3D
measure, by one direct solve. The closed form does not depend on `z`, so the tube is a slice: on its ends the
transverse velocity is fixed at zero and the axial velocity left natural, which is exact because the closed form
has no pressure. Against VER-14's 10⁻³, on one thread:

| `λ_D` | Tetrahedra | Unknowns | Profile, worst of 8 | Transverse | Pressure | Test s |
|---|---|---|---|---|---|---|
| 2 nm | 3,107 | 18,900 | 4.09 × 10⁻⁵ | 4.94 × 10⁻⁶ | 8.16 × 10⁻⁶ | 1.1 |
| 0.2 nm | 31,366 | 164,150 | 1.72 × 10⁻⁴ | 5.12 × 10⁻⁵ | 4.10 × 10⁻⁴ | 16.3 |

- **Tetrahedra have no axis condition, so the transverse velocity does not fall with the wall's size.** It stays
  near 5 × 10⁻⁵ at 0.05 and 0.035 nm on the wall, where VER-14's 2D solve holds its radial velocity under 10⁻⁴
  through the axis condition; the 3D check holds it to the profile's 10⁻³ (VER-86's NOTE; measured at the plan,
  not tested).
- **Length is memory, not accuracy.** At 1 nm long the thin regime's direct solve peaks at 7.1 GiB against
  2.2 GiB at 0.5 nm, with the same profile error; a tube shorter than 0.5 nm fails the mesh's gate at these sizes
  (measured at the plan, not tested). `SplitGmres` takes no `VectorH1 × H1` space, so the Stokes system alone has
  no iterative route.

**A charged pore's flow in 3D, VER-87.** **[tested: tests/tier2/mesh/test_three_d_flow.py::test_ver87_a_charged_pores_flow_in_3d_matches_its_axisymmetric_twin]**
`pnp-ns` at 1 M and 25 mV on a pore 2 nm in radius and 6 nm long, its wall at −8.9 mC m⁻², is solved on §5.2.2's
tetrahedral mesh asked for at 2.5 nm, under the planar 3D measure with NUM-22's iterative solver and NUM-17's
gates, and held to the same problem under the axisymmetric measure, on a mesh at 0.3 nm with 0.0625 nm on the
wall, the membrane at a permittivity of 10⁻⁶. Relative to the twin, six Newton iterations each:

| Wall | Unknowns | Total `I` | Na⁺ | Cl⁻ | Flow rate | Routes | Solve s |
|---|---|---|---|---|---|---|---|
| 0.5 nm, every push | 82,093 | +0.331 % | +0.304 % | +0.350 % | −0.711 % | 2.3 × 10⁻¹⁶ | 55 |
| 0.25 nm, `slow` | 255,246 | +0.115 % | +0.109 % | +0.119 % | −0.140 % | 2.4 × 10⁻¹⁵ | 213 |

- **The total current is blind to the flow; each ion's current is not.** On the twin's mesh the same problem
  without the flow moves the total current by −0.05 %, Na⁺'s by −3.2 % and Cl⁻'s by +2.3 %: the flow runs with
  the counter-ions' migration and against the co-ions', and the two shifts nearly cancel in the sum. A 3D check held by the
  total alone would pass a solve whose ions ignore the flow, so VER-87 holds each ion's current (measured at the
  plan, not tested).
- **The wall's mesh sets the error, not the bulk's.** Halving `maxh` from 2.5 to 1.25 nm moves the current by
  0.01 % at 0.5 nm on the wall; walls of 1, 0.5 and 0.25 nm converge at observed orders of 1.4 in the current
  and 3.0 in the flow rate, to limits 0.006 % and 0.07 % from the twin's own (measured at the plan, not tested).

### 2.4 Helmholtz–Smoluchowski limit
VER-15 ([Helmholtz (1879)][helmholtz1879]; [Smoluchowski (1903)][smoluchowski1903]): the asymptotic correctness of the coupled solve.

### 2.5 1D steady PNP with limiting current
[Bazant, Chu & Bayly (2005)][bazant2005]. Tests the full PNP system. At the
largest bias the current reaches the electroneutral limiting value to 3 %. **[tested: tests/tier2/mesh/test_pnp_benchmarks.py::test_ver16_current_saturates_at_the_limiting_value]**

- **Two errors can cancel and hide both.** The benchmark passed for a while at the wrong film
  length *because* of a second bug, an electrolyte whose correction switches said off while its
  resolved models stayed on (`knowledge/01-physics-epnpns/07-implementation-notes-carried-forward.md`).
  A 100 nm film is space-charge-limited and reads 14 % high against the electroneutral closed form
  (not tested). The silently-active corrections broke the Einstein relation, `mu/mu0` = 0.63
  against `D/D0` = 0.92 at 1 M, **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_limiting_current_depletion_debye_and_mobility_ratios]**
  and pulled the current down by about as much. Fixing either alone turns a passing benchmark red.
- **The screening length that matters at a depleted electrode is not the bulk one.** `lambda_D` goes
  as `c^(-1/2)`, so at 1e-3 of bulk it is thirty-two times larger — 9.6 nm at 1 M. **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_limiting_current_depletion_debye_and_mobility_ratios]**
  A benchmark that justifies its geometry with the bulk value can be an order of magnitude out. The
  signature of a space-charge-limited film is that the plateau current stops depending on the
  electrode concentration at all (not tested).

### 2.6 Maxwell–Hall access conductance
VER-17 ([Hall (1975)][hall1975]), with its NOTE on Hall's factor of two: the frequently copied access term is wrong by 2×, so
a correct solver would fail a gate set on it.

**On a 3D mesh, VER-84.** **[tested: tests/tier2/numerics/test_three_d_benchmarks.py::test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall]**
VER-17's pore is solved on §5.2.2's tetrahedral mesh with 0.5 nm on the wall: `pnp`, classical, 1 M and 25 mV
under the planar 3D measure, with NUM-22's iterative solver and NUM-17's gates. Against the closed form
9.840818 × 10⁻⁹ S, on one thread:

| Mesh | Unknowns | Newton | `G` S | Error | `t₊` | Routes | Test s |
|---|---|---|---|---|---|---|---|
| `R/6`, every push | 85,317 | 5 | 9.821775 × 10⁻⁹ | 0.194 % | 0.3963 | 6.3 × 10⁻¹⁵ | 19.0 |
| `R/12`, `slow` | 212,466 | 5 | 9.821721 × 10⁻⁹ | 0.194 % | 0.3963 | 9.5 × 10⁻¹⁵ | 60.6 |

The 3D conductance at `R/12` is 0.040 % from VER-17's 2D solve at the same 50 nm reservoir, so the 0.19 %
is the finite reservoir's and not the dimension's.

### 2.7 Method of manufactured solutions
VER-18, on the full coupled axisymmetric system with `r`-weighted forms: **the only way to verify
the `u_r/r²` hoop term and the axis treatment.**

### 2.8 Analyte force benchmarks
The thesis's trapping work ([Willems et al. (2019)][willems2019]) used equilibrium APBS on a bead model with a 1D analytic rate model,
with no stress-tensor integrals and no force profile (see `knowledge/05-analyte-and-forces/01-read-this-first-the-acs-nano-2019-work.md`–§9). The
only published force profile is [Huang et al. (2022)][huang2022] (`knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md`), which gives main-text targets
(`knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md#106-validation-targets-plyab-hb`) but no code or field data. Verify against analytics first, then those targets:

- Stokes drag on a sphere in the exact Stokes far field, with no confinement correction (VER-19; [Happel & Brenner (1983)][happel1983]).
- Maxwell stress on a dielectric sphere in a uniform field, the zero test with its `qE₀` anchor (VER-20; [Landau, Lifshitz & Pitaevskii (1984)][landau1984]).
- Electrophoretic mobility against Henry's function ([Henry (1931)][henry1931]; [Ohshima (1994)][ohshima1994]), Hückel ([Hückel (1924)][huckel1924]) at small `κa` and the Smoluchowski ([Smoluchowski (1903)][smoluchowski1903]) gap under 15 % (VER-21).
- Domain-form vs surface-form force must agree (VER-22; `knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md`; derivations in [Derivations of numerical methods and analytic benchmarks](../06-numerics-fem/derivations-of-numerical-methods.md)).

### Measured values

The measured values and why each tolerance is set: `knowledge/07-software-stack/21-tier-2-test-evidence-budgets-timings.md`
and `22-tier-2-test-evidence-analytic.md` (Tier 2), `knowledge/05-analyte-and-forces/13-tier-2-test-evidence-electro-osmosis.md`
(the force routes and electrophoresis), and `knowledge/08-validation-benchmarks/07-tier-3-test-evidence-run-times-of-the.md` (Tier 3).

---

<!-- bibliography-refs:start -->
[bazant2005]: ../../docs/reference/bibliography.md#bazant2005
[chapman1913]: ../../docs/reference/bibliography.md#chapman1913
[debye1923]: ../../docs/reference/bibliography.md#debye1923
[gouy1910]: ../../docs/reference/bibliography.md#gouy1910
[grahame1947]: ../../docs/reference/bibliography.md#grahame1947
[hall1975]: ../../docs/reference/bibliography.md#hall1975
[happel1983]: ../../docs/reference/bibliography.md#happel1983
[helmholtz1879]: ../../docs/reference/bibliography.md#helmholtz1879
[henry1931]: ../../docs/reference/bibliography.md#henry1931
[huang2022]: ../../docs/reference/bibliography.md#huang2022
[huckel1924]: ../../docs/reference/bibliography.md#huckel1924
[landau1984]: ../../docs/reference/bibliography.md#landau1984
[ohshima1994]: ../../docs/reference/bibliography.md#ohshima1994
[rice1965]: ../../docs/reference/bibliography.md#rice1965
[smoluchowski1903]: ../../docs/reference/bibliography.md#smoluchowski1903
[stern1924]: ../../docs/reference/bibliography.md#stern1924
[willems2019]: ../../docs/reference/bibliography.md#willems2019
<!-- bibliography-refs:end -->
