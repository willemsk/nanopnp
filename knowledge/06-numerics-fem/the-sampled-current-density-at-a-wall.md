---
type: Numerics
title: The sampled current density and its error at a wall (WP7.05)
description: How each ion's current density is sampled with a run's fields from the residual's flux bracket, how close its cross-section sum comes to the recorded current, and how far it misses at a wall on a coarse mesh.
tags:
- numerics
- post-processing
- fem
sources:
- id: wp7.05-plan
  resource: records/plans/phase-7/wp7.05-the-definitions.md
  title: WP7.05 plan, D9 and its Grounding
- id: spec-3.1
  resource: specification/03-requirements.md
  title: SPECIFICATION.md §3.1, NOTE on a definition over a solved run
- id: rul-7.05-5
  resource: specification/history/wp7.05-the-definitions.md
  title: RUL-7.05-5, as solved, limits stated
generated:
  by: claude-code/0.8.0-alpha.4
  at: '2026-12-02T00:00:00Z'
verified:
- by: process:tests/tier1/post/test_results.py::test_ver92_the_sampled_current_density_sums_to_each_species_current
  at: '2026-12-02T00:00:00Z'
---

## The sampled current density and its error at a wall (WP7.05)

A run's fields hold each species' current density, `j_<species>_A_m2`, an `(n, 2)` field of `(r, z)` in A/m² on
the fluid's nodes. It is `zᵢ F D₀ c₀ / a` times the negated sum of the species' flux slot's contributions, the
bracket the residual assembles (`post/qoi.py:current_densities`): diffusion, migration, every extension's drift in
force, and no stabilisation term. The bracket is written once, in `physics/` (QR-13).

### A projection, not the solver's flux

The flux of a continuous concentration jumps between cells. The sampled field sets it into a carrier of the
concentration's order over the fluid and reads it at the nodes: a projection, continuous across cells. It is for a
map, an arrow and a cut. No current reads it: the reported current is the indicator route's (NUM-23; the flux
trap of [the quantities of interest](07-quantities-of-interest-and-the-flux-trap.md)).

### Away from the walls

Summed over the cross-section `z = 0` of the 2 nm test pore (`mesh_cylinder_pore`, `maxh_nm=4.0`,
`wall_h_nm=1.0`), uncharged, at 4,000 midpoints with `2πr Δr`, each species' axial density is its recorded current
within 1.6 × 10⁻⁴ for Na⁺ and 1.8 × 10⁻⁴ for Cl⁻ [tested: `tests/tier1/post/test_results.py::test_ver92_the_sampled_current_density_sums_to_each_species_current`],
at a tolerance of 10⁻³. A wrong sign, charge number, scale or `2π`, a swapped species and a dropped diffusion or
migration part each miss by order one.

At wall sizes of 1, 0.5, 0.25 and 0.125 nm the total at `z = 0` is within 1.7 × 10⁻⁴, 6.2 × 10⁻⁵, 2.0 × 10⁻⁵ and
3.3 × 10⁻⁶ of the recorded current; 0.1 nm inside the pore's mouth, where the flux turns the corner, it is 19%, 13%,
5% and 2% below it. The wall-normal part over the pore's middle two thirds is 6%, 0.9%, 0.1% and 0.01% of the
axial one [verified][^wp705-plan].

### At a charged wall

The model's flux through a wall is zero. On `examples/02-charged-pore/epnpns.case.yaml`, a charged wall under
ePNP-NS, Na⁺'s sampled wall-normal density at the wall is 1.4 × 10⁶ A/m² at the shipped wall size of 0.35 nm,
1.0 × 10⁵ at 0.1 nm and 1.7 × 10⁴ at 0.05 nm: 42%, 3% and 0.5% of the fluid's largest, 3.2 × 10⁶. The diffusive part
alone is 3.3 × 10⁶ there, and migration cancels it: the projection of two large opposed parts keeps the error of
each. The cross-section's total at `z = 0` is within 2.7 × 10⁻³, 7.9 × 10⁻⁴ and 2.0 × 10⁻⁴ of the recorded current
[verified][^wp705-plan].

The density is delivered as solved (RUL-7.05-5): its entry's description, its components' and the guide state the
error, and the library computes no caution for a run. Arrows into a wall are the sign; a finer wall mesh cures it.

### The current into the wall, measured for each run (WP7.11)

From WP7.11 each run measures the error (RUL-7.11-2). Sampling its fields integrates each species' density into
the boundary `wall`, `2π ∫ |j_i · n| r ds`, a current that is zero in the model, and records it as
`wall_current_A` (`post/export.py:wall_currents`). Each wall edge is read from its fluid cell, with a quadrature
order of at least 6. On example 02 the current over the species' recorded current is 0.0954 for Na⁺ and 0.0508
for Cl⁻ at the shipped wall size of 0.35 nm, and 0.0224 and 0.0173 at 0.1 nm, falls of 4.25 and 2.93
[tested: `tests/tier2/post/test_wall_current.py::test_ver97_each_ions_current_into_the_wall_falls_with_the_walls_mesh`].
On a uniform concentration with `φ̃ = αr` it is the closed form `2πRL · zᵢ² F Dᵢ⁰ c₀ α / L₀` within 10⁻¹⁰ relative
[tested: `tests/tier1/post/test_field_export.py::test_ver96_each_ions_current_into_the_wall_is_its_closed_form`]. The
share gates nothing and moves no reported number.

Sampling the two densities takes 0.21 s on 2,839 cells, where the fields took 0.18 s before, and the fields file
grows from 540 kB to 647 kB [verified][^wp705-plan].

[^wp705-plan]: WP7.05's plan, *Grounding* D9: spikes outside the repository on the test pore and on example 02 at four and three wall sizes, before the plan was written, 2 December 2026.
