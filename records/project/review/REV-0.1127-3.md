---
id: REV-0.1127-3
title: "The solver gives the water a flow at 0 mV in the classical model, where it must be at rest"
area: numerics
severity: medium
status: fixed
ruling: 'none; found by the main session of WP0.1127, 28 December 2026, in the solver''s older code (RUL-p988-4). Owned by Phase 12, the validation of the published model, which investigates and fixes it (RUL-p1150-13): WP12.01 (RUL-P12.1-8), which fixed it on 30 December 2026 (RUL-12.01-1, RUL-12.01-4)'
---

# REV-0.1127-3: a false flow of the water at 0 mV

Owner: Phase 12, the validation of the published model, which investigates and fixes it before a flow number is compared (RUL-p1150-13).

In the classical model (all corrections off, the density's kept; ClyA, 0.15 M, unstabilised, no continuation) the ions
are in equilibrium at 0 mV and the water must be at rest. It is not. Measured on 28 December 2026 by the main session,
with no script committed:

| Model and mesh | Fastest water | On the axis | Median, -4 < z < 14 nm and r < 6 nm |
|---|---|---|---|
| Classical, 7,988 triangles | 5.6 mm/s at r = 2.00, z = 0.46 nm | 0.40 mm/s | 0.065 mm/s |
| Classical, 14,011 triangles (`size_scale: 2.0`) | 5.3 mm/s at r = 2.06, z = 0.49 nm | 0.36 mm/s | 0.076 mm/s |
| Full, 7,988 triangles | 1.6 mm/s at r = 5.28, z = 12.10 nm | 0.12 mm/s | not measured |
| Full, 14,011 triangles | 2.3 mm/s at r = 5.33, z = 3.29 nm | 0.07 mm/s | not measured |

For comparison, the flow on the axis at -150 mV is about 32 mm/s near z = 0. The current at 0 mV is 0.02 pA. So at least
a part is an error of the discretisation, and one refinement does not clearly lessen it. The likely cause, not proven, is
that the pressure, of first order, does not balance the osmotic gradient of the ions at the charged wall. In the full
model a real circulation is possible too, because the corrections break the Einstein relation.

Not tried: the default mesh, a second-order pressure, and a pressure-robust formulation.

A user notices it as a speed near a charged wall at 0 mV. The explainer pages say *at rest* where a speed's digits read as
zero and draw no arrow there, but their colours still show the flow
([screen review, m5](../../design/explainers/round-3/findings.md)).

*Recommendation:* a spike that separates the two causes, the discretisation and the model's own circulation, before anyone
reads flow speeds near a charged wall as results.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.01, the water at rest. Its plan tests rounded rims first (the author's answer A3 of 26 December 2026).

**Fixed** (WP12.01, 30 December 2026). The cause was the discretisation, in two parts: a first-order pressure cannot follow
the ions' osmotic pressure, and primitive concentrations are slightly out of equilibrium. The solver now finds the pressure
less the ions' osmotic part, and the logarithms of the ions by default. On ClyA's default mesh the fastest water at 0 mV is
7 × 10⁻⁶ of the one at +10 mV, where it was 0.34. VER-138 holds it
(`tests/tier2/physics/test_water_at_rest.py`). The two meshes of the table above have one element size at the wall, which is
why the refinement seemed to do nothing. The full model still moves the water at 0 mV, and how much of that is a real
circulation is not separated ([the note](../../../knowledge/06-numerics-fem/the-water-at-rest.md)).
