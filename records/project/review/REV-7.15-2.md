---
id: REV-7.15-2
title: NUM-18's ladder is refused on the worked protein pore at 5 M and −200 mV
area: numerics
severity: medium
status: fixed
ruling: 'found by WP7.15''s trial, item 4''s Outcome; FR-17, NUM-18, PHY-06, NUM-30; RUL-7.17-4: accepted for Phase 12, the validation: WP12.04 (RUL-P12.1-8); fixed in WP12.04'
---

# REV-7.15-2: NUM-18's ladder is refused on the worked protein pore at 5 M and −200 mV

Found by WP7.15's continuation trial ([plan](../../plans/phase-7/wp7.15-the-continuation-trial.md), item 4's
Outcome). Example 07's case, `2wcd.case.yaml` as shipped, at 5 M and −200 mV, climbs NUM-18's ladder to its last
rung, `9-salt-5M`, and the packing fraction gate refuses it with every correction and the steric term on:
Φ = 1.2772 at r = 2.366 nm, z = −1.734 nm (PHY-06), the point where the +200 mV corner is refused (REV-7.15-1).
FR-17 asks for 0.005 to 5 M at ±200 mV with every correction on. The case's mesh, `size_scale` 4, has a wall layer
of 0.109 nm at 5 M, four times λ_D/5 = 0.027 nm (NUM-30). The trial's path is refused earlier on this corner, on
`7-salt-0.1581M` (Φ = 1.866), so neither path reaches it.

*Recommendation:* as REV-7.15-1's, in the same runs: a mesh that resolves the wall at 5 M and more salt rungs
above 1.581 M; if a resolved climb is still refused, a ruling on FR-17's envelope or PHY-06's gate for this pore.

**Accepted** at WP7.17's item 6 (RUL-7.17-4): placed in Phase 12, the validation, as its reviewer recommends.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, with REV-7.15-1.

**Fixed** (WP12.04, 2 January 2027). The cause and the fix are REV-7.15-1's. The corner converges at `size_scale` 4, 2
and 1, its two routes within 1.4 × 10⁻⁶, 1.4 × 10⁻⁶ and 2.1 × 10⁻⁷ ([the measured points](../../../knowledge/06-numerics-fem/the-worked-protein-pore-on-finer-meshes.md)).
