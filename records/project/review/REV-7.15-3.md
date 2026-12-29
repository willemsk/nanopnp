---
id: REV-7.15-3
title: The worked protein pore's two current routes disagree at 0.005 M and +200 mV
area: numerics
severity: medium
status: accepted
ruling: 'found by WP7.15''s trial, item 4''s Outcome; FR-17, NUM-24, NUM-25, NUM-12; RUL-7.17-4: accepted for Phase 12, the validation: WP12.04 (RUL-P12.1-8)'
---

# REV-7.15-3: The worked protein pore's two current routes disagree at 0.005 M and +200 mV

Found by WP7.15's continuation trial ([plan](../../plans/phase-7/wp7.15-the-continuation-trial.md), item 4's Outcome).
Example 07's case, `2wcd.case.yaml` as shipped, at 0.005 M and +200 mV, climbs NUM-18's ladder to its top, 25 rungs and
148 iterations, and the quantities are refused: the indicator current is 1.068080 × 10⁻¹² A and the reaction flux
1.070408 × 10⁻¹² A, a relative difference of 2.175 × 10⁻³ against the tolerance 10⁻³ (NUM-24, NUM-25). The trial's path
ends on the same state and is refused alike. At −200 mV the routes agree to 2.86 × 10⁻⁴, and the current there,
−3.0925 × 10⁻¹¹ A, is 29 times this corner's in magnitude: a rectification the finer meshes must confirm or remove. The
cell Péclet diagnostic reaches 2.45 for Cl⁻ at r = 1.678 nm, z = −0.378 nm, over 108 fluid samples, against 1.83 over 41
at −200 mV (NUM-12), on the case's mesh at `size_scale` 4, 6,059 elements with a wall of 0.200 nm.

*Recommendation:* climb the corner again on finer meshes (`size_scale` 2 and 1). If the routes then agree, the
refusal measures the example's coarse mesh, and the example's README or its envelope says so; if they do not, one
route is wrong at a weak salt and a strong bias, and that is a defect to find. It needs runs, so it is more than a
small edit.

**Accepted** at WP7.17's item 6 (RUL-7.17-4): placed in Phase 12, the validation, as its reviewer recommends.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04.
