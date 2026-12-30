---
type: Numerics
title: The water at rest, and the pressure that the ions' own force needs (WP12.01)
description: Why the classical model moved the water at 0 mV between equal reservoirs, at up to 1.9 mm/s in ClyA on the default mesh, and what brought it to rest. A first-order pressure cannot follow the ions' osmotic pressure, and primitive concentrations leave the ions slightly out of equilibrium. Logarithms of the ions with the osmotic part taken out of the pressure leave round-off on a cylinder and 7e-6 of the speed at +10 mV in ClyA.
tags:
- numerics
- electro-osmosis
- discretisation
sources:
- id: wp12.01-plan
  resource: records/plans/phase-12/wp12.01-the-water-at-rest.md
  title: WP12.01 plan, the Outcomes of items 2, 4 and 7
- id: water-at-rest
  resource: docs/project/water-at-rest.json
  title: The trial's record, 80 solves of eight candidates and the full model on three pores
generated:
  by: claude-code/2.1.358
  at: '2026-12-30T00:00:00Z'
verified:
- by: process:tests/tier2/physics/test_water_at_rest.py::test_ver138_the_exported_pressure_at_rest_is_the_ions_osmotic_pressure
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier2/physics/test_water_at_rest.py::test_ver138_the_fastest_water_at_rest_is_a_hundredth_of_the_slowest_drive
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier2/physics/test_water_at_rest.py::test_ver138_the_split_moves_no_water_between_unequal_reservoirs
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier2/physics/test_water_at_rest.py::test_ver138_the_water_at_rest_stands_still_in_clya
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier2/physics/test_water_at_rest.py::test_ver138_third_order_ions_leave_the_water_at_rest_too
  at: '2026-12-30T00:00:00Z'
---

## The water at rest, and the pressure that the ions' own force needs (WP12.01)

In the classical model between equal reservoirs at 0 mV each ion is at equilibrium. The ions' force on the water is then
the gradient of their osmotic pressure `RT Σ_i (c_i − c_0)`, a pressure balances it, and the water is at rest. VER-138
states the limits, NUM-02 the ions' unknown, and NUM-03's NOTE the pressure's.

### Two errors move it

- **The pressure.** A first-order pressure misses the double layer's osmotic pressure, by an estimated `(h/ℓ)²/8` of it
  for elements of size `h` in a layer of thickness `ℓ`, and what is left drives water along the wall. The solver therefore
  finds the pressure less the ions' part, and the forms add that part exactly.
- **The ions.** At equilibrium `ln c̃_i = −z_i φ̃` lies in the space of the potential, and `c̃_i` does not. Primitive
  concentrations therefore carry a small flux at rest, and their force is not quite a gradient. No pressure can balance
  that remainder. Logarithms make each flux zero at every point.

A control shows that nothing else moves the water: with logarithms and the ions' osmotic gradient written as a force, it
stands still to round-off on both pores, 3.5 × 10⁻¹⁶ and 4.4 × 10⁻¹⁵ of the speed at +10 mV. That form is no repair,
because the force stands outside the stress and changes the open boundaries: between reservoirs of 0.1 and 0.3 M it
drives 135 mm/s, where the whole pressure has 0.79 **[verified][^wp1201]**.

### What each candidate leaves

The fastest water and the flow rate at 0 mV, over their values at +10 mV on the same mesh. Classical model,
unstabilised, 0.05 nm at the wall, with the extra quadrature order of NUM-07's NOTE **[verified][^wp1201]**:

| Candidate | Cylinder, 11,040 triangles: speed | Flow rate | ClyA, 44,989 triangles: speed | Flow rate |
|---|---|---|---|---|
| The whole pressure, primitive ions | 4.5 × 10⁻⁴ | 2.3 × 10⁻⁵ | 3.4 × 10⁻¹, 1.93 mm/s | 1.2 × 10⁻³ |
| The same, the pore's rims rounded | 2.5 × 10⁻⁴ | 1.4 × 10⁻⁶ | 3.1 × 10⁻¹ | 1.4 × 10⁻³ |
| The whole pressure at second order, the velocity at third | 1.6 × 10⁻⁵ | 1.8 × 10⁻⁷ | 2.6 × 10⁻² | 3.8 × 10⁻³ |
| The split pressure, primitive ions | 2.5 × 10⁻⁵ | 9.9 × 10⁻⁸ | 3.4 × 10⁻² | 3.8 × 10⁻³ |
| The split pressure, third-order ions and potential | 6.5 × 10⁻⁷ | 5.6 × 10⁻⁸ | 2.4 × 10⁻³ | 7.6 × 10⁻⁴ |
| The split pressure, logarithms (the default) | 8.3 × 10⁻¹² | 3.5 × 10⁻¹³ | 7.0 × 10⁻⁶ | 1.1 × 10⁻⁷ |

VER-138 holds the last row on both pores
**[tested: tests/tier2/physics/test_water_at_rest.py::test_ver138_the_fastest_water_at_rest_is_a_hundredth_of_the_slowest_drive]**
**[tested: tests/tier2/physics/test_water_at_rest.py::test_ver138_the_water_at_rest_stands_still_in_clya]**, and the one
above it on the cylinder's middle mesh
**[tested: tests/tier2/physics/test_water_at_rest.py::test_ver138_third_order_ions_leave_the_water_at_rest_too]**.

- **A smaller flow rate at rest can be two errors that cancel.** On ClyA the split raises it from −2.3 to
  −7.1 × 10⁻²³ m³/s while the speed falls tenfold: the two errors above have opposite signs there. The speed shows the
  repair, and the flow rate alone does not.
- **The false flow adds the same amount at every bias tried.** For each candidate but the rounded rims, ClyA's flow rate
  at +10 mV less the one at 0 mV is the same within 0.012 %. It therefore weighs most at the smallest bias.
- **A coarse mesh hides how fast it falls.** `size_scale` multiplies the wall's element size too, so two meshes that
  differ in `size_scale` and in `wall_h_nm` can have one size at the wall and one false flow.

### What the split costs

- **Time and memory** **[verified][^wp1201]**: on ClyA the default takes 2 to 7 % more time than primitive ions, in a run
  on another occasion, the same memory (3.2 GB) and as many Newton steps. Third-order ions take 2.2 to 2.4 times the time
  and 6.1 GB.
- **A flow of its own between unequal reservoirs.** Where the solution is neutral no force acts, and the first-order
  unknown must cancel the osmotic part, which it does not do exactly. Between 0.1 and 0.3 M, on the cylinder without its
  charge, that changes the water by 1.5 × 10⁻³ of the charged pore's speed at +10 mV on the finest mesh, falling with it
  **[tested: tests/tier2/physics/test_water_at_rest.py::test_ver138_the_split_moves_no_water_between_unequal_reservoirs]**.
- **A reader must add the ions' part back**, once: the exported pressure at rest is the osmotic pressure
  **[tested: tests/tier2/physics/test_water_at_rest.py::test_ver138_the_exported_pressure_at_rest_is_the_ions_osmotic_pressure]**.
  A manufactured pressure that does not follow the ions costs the split accuracy: in VER-99's case its order falls from
  2.52 to 2.03 **[verified][^wp1201]**.
- **NUM-22's iterative solve** meets a step of the ions as a force in the momentum row unless the preconditioner takes
  that part from the pressure first (its NOTE).

### What it does not settle

With its corrections on, the model also moves the water at 0 mV: 1.12 mm/s in ClyA with the whole pressure and primitive
ions. Its corrections break the Einstein relation (PHY-14), so its ions need not be at equilibrium. Under logarithms it
moved at 0.70 mm/s, on a mesh of 7,988 triangles alone. How much of either is a real circulation is not separated.

NUM-14's mode `willems2020` keeps the whole pressure and primitive ions, as the reference model does, so its water still
moves.

[^wp1201]: WP12.01, 30 December 2026, NGSolve 6.2.2608: `docs/project/water-at-rest.json` (commits `ae2cda3a0` and `b99a322fe`), and the Outcomes of items 2 and 4 in `records/plans/phase-12/wp12.01-the-water-at-rest.md`.
