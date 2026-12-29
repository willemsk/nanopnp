---
type: Test Evidence
title: 'Tier-1 test evidence: the domain indicator and the quality measures'
description: "Why the current indicator is built on the fluid, its leak past the band, the smoothstep's slope, why gamma is blind to an inverted element and SICN is not, and the two measures on tetrahedra, with the pore's 3D mesh gated on them."
tags:
- numerics
- test-evidence
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier1/mesh/test_indicator.py::test_num24_indicator_is_one_on_cis_and_zero_on_trans
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/mesh/test_indicator.py::test_num24_smoothstep_has_vanishing_slope_at_both_ends
  at: '2026-10-14T00:00:00Z'
- by: process:tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_is_built_on_the_fluid_and_that_is_load_bearing
  at: '2026-10-14T00:00:00Z'
- by: process:tests/tier1/mesh/test_mesh_quality.py::test_ver10_gamma_is_blind_to_inversion_and_sicn_is_not
  at: '2026-10-14T00:00:00Z'
- by: process:tests/tier1/mesh/test_mesh_quality.py::test_ver10_sicn_and_gamma_check_values_on_tetrahedra
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier1/mesh/test_mesh_quality.py::test_ver10_gmsh_agrees_on_tetrahedra
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier1/mesh/test_mesh_quality.py::test_qr12_a_bad_tetrahedron_aborts_naming_its_gate_element_and_centroid
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier1/mesh/test_primitives.py::test_ver10_the_3d_mesher_gates_what_it_generates
  at: '2026-11-29T00:00:00Z'
---

## Tier-1 test evidence: the domain indicator and the quality measures

- **[tested: tests/tier1/mesh/test_indicator.py::test_num24_the_indicator_is_built_on_the_fluid_and_that_is_load_bearing]** Interpolated over the whole mesh rather than the fluid, `psi` leaks onto an electrode and costs a factor of 170 in the route agreement: `07-quantities-of-interest-and-the-flux-trap.md`, "ψ must be built on the fluid domain alone".
- **[tested: tests/tier1/mesh/test_indicator.py::test_num24_indicator_is_one_on_cis_and_zero_on_trans]** On the deliberately coarse indicator mesh, the interpolated step leaks a fraction of a per cent past its band; the test checks orientation, not precision.
- **[tested: tests/tier1/mesh/test_indicator.py::test_num24_smoothstep_has_vanishing_slope_at_both_ends]** The C1 smoothstep `S` has maximum slope 3/2 per unit of its scaled coordinate, so `dS/dz` peaks at `1.5 / width`.
- **[tested: tests/tier1/mesh/test_mesh_quality.py::test_ver10_gamma_is_blind_to_inversion_and_sicn_is_not]** `gamma` is blind to inversion and SICN is not: a clockwise equilateral triangle scores `gamma` +1 and is caught only by SICN.
- **[tested: tests/tier1/mesh/test_mesh_quality.py::test_ver10_sicn_and_gamma_check_values_on_tetrahedra]** **[tested: tests/tier1/mesh/test_mesh_quality.py::test_ver10_gmsh_agrees_on_tetrahedra]** On a straight-sided tetrahedron SICN is `3/(‖J‖_F ‖J⁻¹‖_F)` with the sign of `det J`, `J = [p₀−p₃, p₁−p₃, p₂−p₃] W⁻¹` against the regular tetrahedron `W` in netgen's vertex order, and gamma is `3 r_in/R_circ`; both equal Gmsh's `minSICN` and `gamma` to 10⁻⁹. The mean ratio `3 det^(2/3)/‖J‖_F²` is another measure: 0.8399 against SICN's 0.8165 on the corner tetrahedron. In two dimensions `‖J⁻¹‖_F = ‖J‖_F/|det J|`, so the triangle's `2 det J/‖J‖_F²` is the same SICN (§5.2.2's NOTE).
- **[tested: tests/tier1/mesh/test_mesh_quality.py::test_qr12_a_bad_tetrahedron_aborts_naming_its_gate_element_and_centroid]** The two gates catch different flat tetrahedra at the triangle's floor of 0.3. On a unit equilateral base with the apex at height `t` over its centroid, `t` 0.2 scores SICN 0.483787 and gamma 0.290026, so gamma alone fires; `t` 0.1 scores 0.255041 and 0.084904, and SICN fires first. Two vertices exchanged give SICN −1 and gamma 1: an inverted element is SICN's alone.
- **The sign follows netgen's order [verified][^wp614-plan].** All 46,443 tetrahedra of the pore's registered 3D mesh have `det[p₀−p₃, p₁−p₃, p₂−p₃] > 0`, the Jacobian of NGSolve's map from its reference tetrahedron; `det[p₁−p₀, p₂−p₀, p₃−p₀]` is its negative, so a measure written in that order would call every element inverted.
- **[tested: tests/tier1/mesh/test_primitives.py::test_ver10_the_3d_mesher_gates_what_it_generates]** The 3D mesher's gate refuses an unoptimised mesh: with no optimisation step the small pore of the tests has a minimum SICN of 0.0301 and 210 tetrahedra under the floor. **[verified][^wp614-plan]** Netgen's default optimisation leaves the pore's 3D mesh under the floor at VER-17's sizes (`R` 50 nm, `maxh` `R/12`, wall 0.5 nm, grading 0.2):

  | `optsteps3d` | Tetrahedra | Unknowns, three fields | Min SICN | Min gamma |
  |---|---|---|---|---|
  | 3, the default | 58,445 | 260,406 | 0.4081 | 0.2701, two under the floor |
  | 4 | 53,785 | 241,800 | 0.4702 | 0.3842 |
  | 5 | 50,823 | 229,980 | 0.4829 | 0.2982 |
  | 6 | 48,859 | 222,132 | 0.5079 | 0.4018 |
  | 7 | 47,401 | 216,306 | 0.5071 | 0.4087 |
  | 8 | 46,443 | 212,466 | 0.5067 | 0.4162 |
  | 10 | 45,474 | 208,581 | 0.5079 | 0.4167 |

  The minimum is not monotone in the steps, and 6 fail at a wall of 0.7 nm; from 7, walls of 0.5, 0.7 and 1.0 nm all hold the floor, so the mesher takes 8.

---

[^wp614-plan]: WP6.14, 29 November 2026: *Grounding* D1 to D3 of `records/plans/phase-6/wp6.14-the-pores-3d-mesh.md`, measured at `0309966` on NGSolve 6.2.2606 and Gmsh 4.15.2.
