---
type: Physics
title: Why migration can be switched off and diffusion cannot
description: Without migration the steady solution between equal reservoirs is the bulk itself, while without diffusion the no-flux walls ask for a field that a charged pore does not have.
tags:
- physics
- transport
sources:
- id: spec-phy-22
  resource: specification/04-physics.md
  title: SPECIFICATION.md PHY-04, PHY-05 and PHY-22, NOTE on migration
- id: wp0.1127-plan
  resource: records/plans/standalone/wp0.1127-interactive-explainers.md
  title: WP0.1127 plan, Eleven switches and its Grounding of D11
generated:
  by: claude-code
  at: '2026-12-28T00:00:00Z'
verified:
- by: process:tests/tier2/physics/test_without_migration.py::test_ver133_without_migration_each_ion_stays_at_its_bulk_and_no_current_flows
  at: '2026-12-28T00:00:00Z'
---

## Why migration can be switched off and diffusion cannot

Each ion's flux (PHY-04) has four parts: diffusion, migration, the steric flux and advection. A case can switch off
each of the last three (PHY-22), and not diffusion.

### Without migration

Between equal reservoirs the solution is exact at any bias: each ion stays at its bulk concentration. Diffusion and the
steric flux vanish with the gradients, the liquid holds no net charge, so no force moves the water, and advection
vanishes too. Every current is zero, and a computed one is round-off **[tested:
tests/tier2/physics/test_without_migration.py::test_ver133_without_migration_each_ion_stays_at_its_bulk_and_no_current_flows]**.
A check that compares two routes to the current then compares two round-offs, so it is skipped (NUM-26's NOTE). A term
of a package, or PHY-23's pair, can still drive a current at bulk concentrations, and it applies there again.

No ion then screens the pore's fixed charge. On a small pore with −0.05 C/m² at 0.15 M the potential reaches about 70
thermal voltages, and NUM-17's cap of one thermal voltage a step makes the solve take 127 iterations, though the
problem is linear. ClyA took 44 to 57 from a cold start **[verified][^wp0.1127-plan]**.

### Without diffusion

Derived here from PHY-04 and PHY-05; no solve has tested it. At a wall the water is at rest and no ion passes. Without
diffusion the two parts left must cancel there, for each ion present:

    D_i β_i·n = −z_i μ_i ∂_n φ

Na⁺ and Cl⁻ have equal steric diameters in `willems2020_nacl`, so `β_i·n` is the same for both, while `z_i` has opposite
signs. Both equations hold only where `β·n` and `∂_n φ` are zero. Beside fixed charge, or at a step of the permittivity,
`∂_n φ` is not zero, so no smooth steady state with both ions present at the wall is expected.

Diffusion is also the operator of the ion's equation. With it the equation is elliptic and takes a condition on every
boundary. Migration and advection alone leave a first-order one, which takes a condition at its inflow alone. The steric
flux does not make up for that: with equal diameters it holds second derivatives of the ions' sum, and none of their
difference.

[^wp0.1127-plan]: WP0.1127's plan, *Grounding*, "Found in item 2", measured on 28 December 2026: 708 elements, 150 mV, unstabilised; and ClyA (PDB 2WCD) at ±150 mV.
