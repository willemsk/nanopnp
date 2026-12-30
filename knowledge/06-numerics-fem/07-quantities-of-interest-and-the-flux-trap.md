---
type: Numerics
title: 7. Quantities of interest — and the flux trap
description: The quantities of interest, the flux trap and the routes that extract
  them.
tags:
- numerics
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
- id: specification
  resource: SPECIFICATION.md
  title: Nanopnp Technical Specification (§4.2, PHY-06, NUM-24, NUM-28, NUM-29)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:arithmetic
  at: '2026-10-14T00:00:00Z'
- by: process:tests/tier1/post/test_forces.py::test_num27_the_azimuthal_factor_is_defined_in_one_place
  at: '2026-10-18T00:00:00Z'
- by: process:tests/tier1/post/test_forces.py::test_num28_force_scale_is_eps_vt_squared_and_carries_no_length
  at: '2026-10-18T00:00:00Z'
- by: process:tests/tier1/post/test_forces.py::test_num29_the_route_tolerance_is_a_fifth_of_a_force_unit
  at: '2026-10-18T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_axisymmetric_strain_rate_omits_hoop_component_and_stress_contraction_is_2x2
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/solve/test_solution_state.py::test_ver34_the_restored_operator_gives_the_same_reaction_flux
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/mesh/test_wall_distance.py::test_num34_the_coarse_mesh_is_refused_naming_everything_it_measured
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/mesh/test_wall_distance.py::test_ver06_distance_matches_the_exact_field_near_the_wall
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/mesh/test_wall_distance.py::test_ver40_both_wall_forms_return_their_wall_value_for_every_non_positive_sample
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/post/test_access_conductance.py::test_ver17_access_conductance_matches_maxwell_hall
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_num24_the_indicator_current_does_not_depend_on_the_band
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_num26_the_routes_agree_in_willems2020_only_because_psi_carries_the_term
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_ver11_the_two_current_routes_agree_at_the_lowest_envelope_bias
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_ver40_the_admissible_mesh_passes_the_gate_and_both_routes
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_ver40_the_plausible_mesh_passes_num26_and_is_still_refused
  at: '2026-11-09T00:00:00Z'
- by: process:tests/tier2/physics/test_force_convergence.py::test_num29_the_reaction_route_converges_to_the_domain_route
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/physics/test_force_convergence.py::test_rsk04_the_omitted_korteweg_helmholtz_term_is_measured_not_assumed
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/physics/test_force_routes.py::test_ver22_both_halves_of_the_force_are_large_and_opposed
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/physics/test_force_routes.py::test_ver22_the_domain_and_surface_routes_agree_to_better_than_a_tenth_of_a_piconewton
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/physics/test_force_routes.py::test_ver22_the_korteweg_helmholtz_residual_vanishes_in_the_classical_model
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/physics/test_force_routes.py::test_ver22_the_reaction_route_confirms_the_hydrodynamic_split
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_is_built_on_the_fluid_and_that_is_load_bearing
  at: '2026-10-18T00:00:00Z'
- by: process:tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_steps_along_a_3d_meshs_axis
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier1/physics/test_measures.py::test_num27_the_restored_factor_is_the_measures
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier1/physics/test_qoi.py::test_num27_a_3d_flow_rate_and_current_carry_no_two_pi
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier2/numerics/test_three_d_benchmarks.py::test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall
  at: '2026-11-29T00:00:00Z'
---

## 7. Quantities of interest — and the flux trap

NUM-23 forbids the ionic current from a cross-section integral of the CG flux; NUM-24 states the
domain-indicator form `I = F Σ_i z_i ∫_Ω J_i·∇ψ r dr dz`, `Q_EOF = ∫_Ω u·∇ψ r dr dz`, with `ψ = 1`
in cis and 0 in trans, and its NOTE the sign that references the current to the grounded cis
electrode; NUM-25 the variational reaction flux; NUM-26 that both are checked against each other.
What follows is what building them measured.

**ψ must be built on the fluid domain alone. [tested: tests/tier2/numerics/test_current_routes.py::test_num26_the_routes_agree_in_willems2020_only_because_psi_carries_the_term]** **[tested: tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_is_built_on_the_fluid_and_that_is_load_bearing]** The two routes agree because `ψ` differs
from the reaction flux's boundary indicator by a function vanishing on both electrodes, hence by a legitimate
test function of the converged residual — an identity that needs `ψ` to be *exactly* 1 and 0 there.
Interpolated over the whole mesh it is not: the membrane spans the transition band, and an element
straddling the band shares its corner vertex with a reservoir cap. Measured on a charged pore at
0.5 M, ±50 mV: `ψ` reaches 7.7 × 10⁻³ at the trans cap, and the route agreement degrades from
3.8 × 10⁻⁶ to 6.5 × 10⁻⁴ — a factor of 170, and still inside a 10⁻³ tolerance while being a real
error. Restricting the interpolation to the fluid removes the membrane, and with it the only path
from the band to a cap; the leak is then identically zero.

**Use a C¹ transition, not a linear ramp.** `S(t) = t²(3 − 2t)` has `S'(0) = S'(1) = 0`, so `∇ψ` is
continuous at both ends of the band and the integrand has no jump inside an element.

The reaction flux rests on [Hughes et al. (2000)][hughes2000]: "the continuous Galerkin method is
locally conservative" (derivation:
[Derivations of numerical methods and analytic benchmarks](derivations-of-numerical-methods.md)). NUM-27 states the derived quantities.

### 7.1 Measured: the two routes agree, and the band does not matter **[tested: tests/tier2/numerics/test_current_routes.py::test_ver11_the_two_current_routes_agree_at_the_lowest_envelope_bias]** **[tested: tests/tier2/numerics/test_current_routes.py::test_num24_the_indicator_current_does_not_depend_on_the_band]** {#71-measured-the-two-routes-agree-and-the-band-does-not-matter}

Charged pore (`a` = 2 nm, `L` = 13 nm, σ_s = −0.05 C/m²), 0.5 M, classical PNP, ±50 mV, reached
through the continuation ladder.

| quantity | measured |
|---|---|
| route agreement, total current | 3.8 × 10⁻⁶ at +50 mV, 4.0 × 10⁻⁶ at −50 mV |
| ... at 3 400 to 7 300 DOF | 3.8 × 10⁻⁶ throughout — set by the Newton residual, not the mesh |
| route agreement on VER-17's uncharged pore | 5 × 10⁻⁷ |
| current across five `ψ` bands (moved ±2 nm, widths 0.3–0.98 of the lumen) | spread 9 × 10⁻⁶ |
| spurious rectification on a pore symmetric in `z` | `RR` = 1.000021 |

The last row is the one that matters for RSK-03. `CylinderPore` cannot rectify — it is
symmetric about `z = 0` — so any `RR ≠ 1` it reports is manufactured by the extraction. A
cross-section integral of a non-conservative CG flux is exactly an extraction whose error depends on
the direction of the flux, which is how a percent-level flux error becomes a fabricated
rectification signal.

**Maxwell–Hall, measured. [tested: tests/tier2/post/test_access_conductance.py::test_ver17_access_conductance_matches_maxwell_hall]** Uncharged pore at 1 M, classical PNP,
`G = σ[L/(πa²) + 1/(2a)]⁻¹` ([Hall (1975)][hall1975]) with `σ = F Σ z_i² μ_i⁰ c_i` = 12.64 S/m: 0.15 % error at a 50 nm
reservoir and 0.39 % at 100 nm, with `G` moving 0.23 % between them, so the benchmark measures the
discretisation and not the truncation of the domain. The transport number comes out 0.3963, the
NaCl value `D_Na/(D_Na + D_Cl)`. This is the only Tier-2 benchmark that pins an *absolute* current,
so it is what verifies the `2π` convention and the NUM-09 current scale `F D₀ c₀ a`; route agreement
alone would not notice both routes being scaled by the same wrong constant.

**On a 3D mesh the factor is 1 and the indicator steps along `z`.** The restored factor belongs to the
measure: `Measures.azimuthal_factor` is `2π` under the axisymmetric measure and 1 under `planar3d`, whose
integral is over the volume already. It refuses `planar`, whose integral is per unit depth (NUM-27's
NOTE). **[tested: tests/tier1/physics/test_measures.py::test_num27_the_restored_factor_is_the_measures]** On the
small pore's 3D mesh (`CylinderPore(2.0, 6.0, 10.0)`, 2,939 tetrahedra) with its velocity set to (0, 0, 1),
`indicator_eof` under `PLANAR_3D` is `πa²` in the flow-rate scale within 1.3 × 10⁻⁴. A 2D reaction-flux
current taken under the axisymmetric default on that mesh is refused.
**[tested: tests/tier1/physics/test_qoi.py::test_num27_a_3d_flow_rate_and_current_carry_no_two_pi]** The indicator
steps along the mesh's last coordinate, the axial one. A step along `y` on the 3D mesh fails
`check_indicator`, and along `z` the fluid's `∫ ∂_z ψ dV` is `πa²` within 1.3 × 10⁻⁴.
**[tested: tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_steps_along_a_3d_meshs_axis]** The two
together give VER-17's conductance on the pore's 3D mesh, 0.194 % from the closed form on `R/6` and `R/12`:
a `2π` left in would be a factor of 6.3.
**[tested: tests/tier2/numerics/test_three_d_benchmarks.py::test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall]**

**Force on an embedded body.** `F = ∮_S (T_M + T_H)·n dS` with `T_M = ε(E⊗E − ½|E|²I)` and
`T_H = −pI + η(∇u + ∇uᵀ)`, but **evaluate in domain form** for the same superconvergence reason:
`F_z = −∫_Ω (T_M + T_H) : ∇w dV` with `w` a smooth extension of `e_z` from the body.

> **No code or field data to regress against.** The thesis's trapping work used equilibrium APBS
> Poisson–Boltzmann on a coarse-grained bead model plus a 1D analytic rate model, with no
> Maxwell/hydrodynamic stress integral and no computed force profile. The one published continuum
> force computation, [Huang et al. (2022)][huang2022] (PlyAB + haemoglobin), evaluates exactly this tensor
> framework, but its simulation details sit in a Supporting Information that was not retrievable;
> the main-text values are the regression targets of `knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md#106-validation-targets-plyab-hb`.
> Consequence: verify the analyte force first against **analytic** benchmarks
> ([Smoluchowski (1903)][smoluchowski1903]/[Hückel (1924)][huckel1924] electrophoretic mobility limits, Stokes drag on a sphere, Maxwell stress on
> a sphere in a uniform field), then against those published targets.

**Pore-averaged quantities.** The thesis's pore averages appear to omit the `2πr` Jacobian while
being described as volume averages (flagged in `knowledge/04-clya-geometry-and-charge/index.md`). Any regression
target that is a pore average must state which convention it uses.

### 7.1.1 Measured: with the wall corrections on, route agreement *is* a mesh statement **[tested: tests/tier2/numerics/test_current_routes.py::test_ver40_the_admissible_mesh_passes_the_gate_and_both_routes]** {#711-measured-with-the-wall-corrections-on-route-agreement-is-a-mesh-statement}

§7.1's "3.8 × 10⁻⁶ throughout — set by the Newton residual, not the mesh" was measured on
**classical PNP**, where every coefficient is constant. It does not carry over to ePNP-NS. The same
pore (`a` = 2 nm, `L` = 6 nm, reservoir 10 nm), 0.1 M NaCl, +20 mV, `willems2020_nacl` corrections
with `wall: true` on diffusivity, mobility and viscosity, `default_ladder`, stabilisation `none`,
`ψ` band ±2.4 nm, P2:

| mesh (`maxh`/`wall_h`, nm) | elements | ndof | NUM-25 reaction (A) | NUM-24 indicator (A) | relative difference |
|---|---|---|---|---|---|
| 4.0 / 1.0 | 124 | 1 232 | 8.7622 × 10⁻¹¹ | 1.46142 × 10⁻¹⁰ | **4.00 × 10⁻¹** |
| 2.0 / 0.5 | 257 | 2 408 | 2.93993 × 10⁻¹¹ | 2.94022 × 10⁻¹¹ | 9.63 × 10⁻⁵ |
| 1.0 / 0.25 | 793 | 7 357 | 2.61972 × 10⁻¹¹ | 2.61972 × 10⁻¹¹ | 1.56 × 10⁻⁶ |

The coarsest row converges — Newton reports no complaint, the gates pass, and both routes return a
plausible current — and the two routes disagree by 40 %, four hundred times NUM-26's 10⁻³. The cause
is resolution of the wall functions, not of the fields: `1 − exp(−6.2(d̄ + 0.01))` rises over a
tenth of the pore radius, and on the 124-element mesh the PHY-02 distance field carries 273 degrees
of freedom in total. The reaction flux and the indicator form disagree because they sample that
coefficient differently — the residual on the constrained `cis` dofs, against `∇ψ` over the fluid.

**The mechanism is sharper than "under-resolved", and it is a sign error the field commits on its
own [tested: tests/tier1/mesh/test_wall_distance.py::test_ver06_distance_matches_the_exact_field_near_the_wall].** The P2 Varadhan distance field ([Varadhan (1967)][varadhan1967]) *undershoots below zero* at the re-entrant corner of
the pore mouth (`r ≈ 2.0`, `z ≈ ±3.0`), and `FittedCorrection.evaluate` clamps the concentration
driver but not `d`. A negative `d` puts `1 − exp(−6.2(d + 0.01))` below zero, so the diffusivity and
mobility factors change sign in that neighbourhood: ions are driven *up* their own gradient there.
Measured on the same pore, sampling the fluid domain:

| mesh (`maxh`/`wall_h`, nm) | elements | fluid area with `d < 0` | min `d` (nm) | min `f^w_D` | samples with `f^w_D < 0` |
|---|---|---|---|---|---|
| 4.0 / 1.0 | 124 | 2.186 % | −0.9913 | −437.7 | 8.257 % |
| 2.0 / 0.5 | 257 | 0.687 % | −1.2347 | −1983.1 | 2.373 % |
| 1.0 / 0.25 | 793 | 0.101 % | −0.9628 | −366.8 | 0.264 % |
| 0.5 / 0.125 | 2 618 | 0.000 % | +0.0079 | +0.1 | 0.000 % |

The undershoot is a genuine property of the discrete field and not an export artefact: the same
negative values reach the IF-07 export and the correction chain alike. It vanishes by `maxh` 0.5 nm
on this toy pore, and WP8's ClyA reference mesh (44 316 triangles) is far finer than that
everywhere, so production runs are expected clean.

**Closed out under WP11: PHY-02's clamp and NUM-34's gate, and neither alone.** **[tested: tests/tier1/mesh/test_wall_distance.py::test_ver40_both_wall_forms_return_their_wall_value_for_every_non_positive_sample]** **[tested: tests/tier1/mesh/test_wall_distance.py::test_num34_the_coarse_mesh_is_refused_naming_everything_it_measured]**
`FittedCorrection.evaluate` clips `d̄` at zero before either wall form reads it, and
`solve/stage.py` gates `min d̄ ≥ −1 × 10⁻³ nm` over the fluid once per solve wherever a wall
correction is active. The arithmetic behind the threshold is in `SPECIFICATION.md` NUM-34.

**The transition is a regime change, not a gradient, and `wall_h` alone decides it. [tested: tests/tier1/mesh/test_wall_distance.py::test_num34_the_coarse_mesh_is_refused_naming_everything_it_measured]**
Measured on the same toy pore, sampling the fluid at the P2 nodal set the NUM-17 gates walk:

| `maxh` / `wall_h` (nm) | elements | min `d̄` (nm) | fraction of samples < 0 |
|---|---|---|---|
| 4.0 / 1.0   | 124 | −0.9401 | 9.75 % |
| 6.0 / 0.6   | 199 | −1.4557 | 11.94 % |
| 5.0 / 0.4   | 354 | −1.0800 | 0.31 % |
| 2.0 / 0.5   | 257 | −1.2377 | 2.14 % |
| 1.0 / 0.25  | 793 | −0.9749 | 0.31 % |
| **4.0 / 0.35** | **392** | **+9.48 × 10⁻⁶** | **0** |
| 4.0 / 0.3   | 461 | +7.80 × 10⁻⁶ | 0 |
| 4.0 / 0.25  | 529 | +5.96 × 10⁻⁶ | 0 |
| 2.0 / 0.15  | 956 | +4.00 × 10⁻⁶ | 0 |
| 6.0 / 0.09  | 1 539 | +2.47 × 10⁻⁶ | 0 |

`maxh` barely moves the answer — 4.0/0.35 gives 392 elements against 2.0/0.35's 419, and both give
`+9.5 × 10⁻⁶` — while `wall_h` moves it from −1.08 nm to +9.5 × 10⁻⁶ nm across a single step from
0.4 to 0.35. Two consequences: the coarsest admissible wall spacing on this geometry is
**0.35 nm**, and a test that wants a cheap mesh with the corrections on should coarsen `maxh` and
leave `wall_h` alone.

Note also that the residual `Set` leaves behind here is a few times `10⁻⁶` nm and *positive*, two
orders inside NUM-34's threshold — the "few times `10⁻⁴` with a platform-dependent sign" of
NUM-34's rationale is the unzeroed-projection case, which `physics/distance.py` does not produce.

**The clamp alone would have been worse than nothing, and this is the measurement that says so.
[tested: tests/tier2/numerics/test_current_routes.py::test_ver40_the_plausible_mesh_passes_num26_and_is_still_refused]** With the driver clamped, the toy pore at 0.1 M and +20 mV gives:

| `maxh` / `wall_h` (nm) | min `d̄` (nm) | current (A) | NUM-26 route difference |
|---|---|---|---|
| 4.0 / 1.0  | −0.94 | 1.539 × 10⁻¹¹ | 5.5 × 10⁻² |
| 4.0 / 0.5  | −1.2  | 2.303 × 10⁻¹¹ | **2.6 × 10⁻⁵** |
| 2.0 / 0.5  | −1.24 | 2.204 × 10⁻¹¹ | **3.0 × 10⁻⁵** |
| 4.0 / 0.35 | +9.5 × 10⁻⁶ | 2.6468 × 10⁻¹¹ | 5.9 × 10⁻⁶ |
| 2.0 / 0.35 | +9.5 × 10⁻⁶ | 2.6514 × 10⁻¹¹ | 6.0 × 10⁻⁶ |
| 2.0 / 0.25 | +6.0 × 10⁻⁶ | 2.6538 × 10⁻¹¹ | 1.6 × 10⁻⁶ |

The `wall_h` 0.5 nm rows are the ones that matter. They **pass NUM-26 comfortably** — forty times
inside the tolerance — and their current is 13 to 17 % below the resolved value. Removing the sign
inversion removed the only signal an unresolved wall had: unclamped, the 124-element row disagreed
between the routes by 40 % (§7.1.1) and the 257-element row by 9.6 × 10⁻⁵. So the
clamp turns "loudly wrong" into "quietly wrong" wherever the field is genuinely negative, and
NUM-34 is what turns it back into "refused". `tests/tier2/numerics/test_current_routes.py` asserts exactly
this pair of facts about the 0.5 nm mesh.

Two consequences worth keeping:

- **NUM-26 is a resolution diagnostic as well as an extraction check.** A run that fails it with
  corrections on is more likely under-resolved at the wall than wrong in its extraction, and the
  refinement to look at is `wall_h`, not `maxh`.
- **A mesh sized for a classical run is not sized for the corrected one.** Any correction-on test
  that asserts a current needs the route agreement asserted with it, or it is measuring the mesh.

### 7.1.2 Measured: a reassembled residual reproduces the live one bit for bit **[tested: tests/tier1/solve/test_solution_state.py::test_ver34_the_restored_operator_gives_the_same_reaction_flux]** {#712-measured-a-reassembled-residual-reproduces-the-live-one-bit-for-bit}

The NUM-25 route needs `ModelSolution.residual`, which a state loaded from disk does not have. Built
by re-running the rung construction against the **stored** wall-distance coefficient vector, the
restored residual gives `reaction_flux_currents` identical to the live solution's in every bit —
`{'Na+': 1.4334969509489461e-11, 'Cl-': 2.1835946796916437e-11}` from both, on the 124-element mesh
above with corrections off. Reassembly is therefore exact, and the storage of the distance vector is
what makes it so: the screened-Poisson solve behind that field is not bit-reproducible across
library versions, so a re-solved field would give a different operator with no diagnostic.

### 7.2 The force on an embedded body: three routes, and the term NUM-28 hides

The domain form of NUM-28 is the divergence theorem applied to the traction on the body. With `w`
equal to `e_z` on the body, zero on every other boundary, and `T = T_M + T_H`:

```
F_z = ∮_∂B (T·n_B)·e_z dS = −∫_Ω T:∇w dV − ∫_Ω (∇·T)·w dV
```

**NUM-28 prints only the first term, and the second is not zero in this model. [verified][^specification]**
`∇·T_M = (ρ_ion + ρ_pore) E − ½|E|²∇ε` ([Landau, Lifshitz & Pitaevskii (1984)][landau1984];
derivation: [Derivations of numerical methods and analytic benchmarks](derivations-of-numerical-methods.md))
and `∇·T_H = −f_total + Re ϱ(u·∇)u`, so each *component* carries a
body-force term of the same order as the force itself — `∫ρ_ion E·w` is the electrical body force
on the fluid inside the shell where `w` varies, an O(10 pN) number that depends entirely on where
that shell was put. **Omit it and each half of the force is a function of the band you chose**,
while the sum is unaffected, because the two body-force terms cancel between the halves. That is
the RSK-04 failure mode exactly: a total that agrees between routes over a split that is wrong.

**Three routes, and what each is good for.** **[tested: tests/tier2/physics/test_force_routes.py::test_ver22_both_halves_of_the_force_are_large_and_opposed]** **[tested: tests/tier2/physics/test_force_routes.py::test_ver22_the_domain_and_surface_routes_agree_to_better_than_a_tenth_of_a_piconewton]** **[tested: tests/tier2/physics/test_force_routes.py::test_ver22_the_reaction_route_confirms_the_hydrodynamic_split]**

| Route | What it is | Independent of `w`? |
|---|---|---|
| A, domain | `−∫T:∇w` plus each component's consistency term | no — that is the point |
| B, surface | `∮(T·n)·e_z r ds` over the body's own boundary | yes; shares no quadrature point with A |
| C, reaction | the assembled momentum residual paired with a velocity-block test function equal to `e_z` on the body | **exactly**, being a discrete identity |

A and B agree **component by component whatever the model omits**, because A's `F^em` carries
`∇·T_M` and its `F^hd` carries `∇·T_H`, which are the divergences of the very tensors B takes the
tractions of. So B is a check on quadrature, not on the split. C is the check on the split: the
body's surface is Dirichlet for `u`, the residual vanishes on every free degree of freedom, and the
result is `F^hd` from the solve itself. **There is no route-C analogue for `F^em`** — `φ` is not
constrained on the body — which is why the `F = qE₀` anchor of VER-20 is not optional.

Measured on a charged sphere in an applied field at 0.3 M, with `F^em = −15.45 pN` against
`F^hd = +9.95 pN` (`tests/tier2/`): A against B is 1.3–2.7 × 10⁻² pN and wanders under refinement,
being surface quadrature on a different support. A against C is 5 to 6 × 10⁻¹⁴ pN on all three meshes, round-off, since
every form gained an order for the `r` weight (NUM-07's NOTE; WP12.01). On the backend's own order it was
4.6 × 10⁻⁴ → 1.3 × 10⁻⁴ → 3.4 × 10⁻⁵ pN, so all of that gap was the assembled momentum's quadrature. **[tested: tests/tier2/physics/test_force_convergence.py::test_num29_the_reaction_route_converges_to_the_domain_route]**

**The residual `−∫ f_KH·w = +∫ ½|E|²∇ε·w` (from the omitted Korteweg–Helmholtz body force
`f_KH = −½|E|²∇ε` that PHY-23 leaves off by default)** is not a discretisation error: it is the
gap `F_true − F_printed` between NUM-28 *as printed* and the force all three routes agree on. It is
identically zero classically and −4.0 × 10⁻⁴ pN on the reference-shaped ePNP-NS case, i.e. 0.02 %
of `F^em` there. **[tested: tests/tier2/physics/test_force_convergence.py::test_rsk04_the_omitted_korteweg_helmholtz_term_is_measured_not_assumed]** **[tested: tests/tier2/physics/test_force_routes.py::test_ver22_the_korteweg_helmholtz_residual_vanishes_in_the_classical_model]**

**No `1/r` term, and `singular=True` is not needed.** For an axial `w`, `(∇w)_φφ = w_r/r = 0`, so
the hoop components of both tensors are contracted against zero and `T:∇w = T_rz ∂_r w_z +
T_zz ∂_z w_z`. The integrals still go through `Measures` for the `r` weight and the order floor.
`physics/operators.strain`'s documented omission of `ε_θθ = u_r/r` is harmless here for the same
reason. **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_axisymmetric_strain_rate_omits_hoop_component_and_stress_contraction_is_2x2]**

**The `2π` is restored once**, in `post/forces.py`, as `post/qoi.py` restores the axisymmetric measure's
factor: every solver integral is `∫ f r dr dz`. The constant is one object, `numerics/measures.py:TWO_PI`, which
`Measures.azimuthal_factor` returns and the forces reach through `post/qoi.py`. The forces restore it under any
measure and have not been tried in 3D. **[tested: tests/tier1/post/test_forces.py::test_num27_the_azimuthal_factor_is_defined_in_one_place]**
The force scale is `ε V_T² = 4.5677 × 10⁻¹³ N` — `p₀ a²` with the `a²`
cancelling, so it does **not** depend on the reference length. NUM-29's 0.1 pN is 0.219 in those
units. **[tested: tests/tier1/post/test_forces.py::test_num28_force_scale_is_eps_vt_squared_and_carries_no_length]** **[tested: tests/tier1/post/test_forces.py::test_num29_the_route_tolerance_is_a_fifth_of_a_force_unit]**

---

[^specification]: `SPECIFICATION.md` §4.2, PHY-06, NUM-24, NUM-28 and NUM-29.

<!-- bibliography-refs:start -->
[hall1975]: ../../docs/reference/bibliography.md#hall1975
[huang2022]: ../../docs/reference/bibliography.md#huang2022
[huckel1924]: ../../docs/reference/bibliography.md#huckel1924
[hughes2000]: ../../docs/reference/bibliography.md#hughes2000
[landau1984]: ../../docs/reference/bibliography.md#landau1984
[smoluchowski1903]: ../../docs/reference/bibliography.md#smoluchowski1903
[varadhan1967]: ../../docs/reference/bibliography.md#varadhan1967
<!-- bibliography-refs:end -->
