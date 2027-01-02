---
id: REV-7.15-1
title: NUM-18's ladder is refused on the worked protein pore at 5 M and +200 mV
area: numerics
severity: medium
status: fixed
ruling: 'found by WP7.15''s trial, item 4''s Outcome; FR-17, NUM-18, PHY-06, NUM-30; RUL-7.17-4: accepted for Phase 12, the validation: WP12.04 (RUL-P12.1-8); fixed in WP12.04'
---

# REV-7.15-1: NUM-18's ladder is refused on the worked protein pore at 5 M and +200 mV

Found by WP7.15's continuation trial ([plan](../../plans/phase-7/wp7.15-the-continuation-trial.md), item 4's
Outcome). Example 07's case, `2wcd.case.yaml` as shipped, at 5 M and +200 mV, climbs NUM-18's ladder to its last
rung, `9-salt-5M`, and the packing fraction gate refuses it with every correction and the steric term on:
Φ = 1.2042 at r = 2.366 nm, z = −1.734 nm (PHY-06). The rung before it, `9-salt-1.581M`, converged. FR-17 asks for
0.005 to 5 M at ±200 mV with every correction on. The case's mesh, `size_scale` 4, has a wall layer of 0.109 nm at
5 M, four times λ_D/5 = 0.027 nm (NUM-30). The trial's path is refused earlier on this corner, on `7-salt-0.5M`, so
neither path reaches it.

*Recommendation:* climb the corner again on a mesh that resolves the wall at 5 M (`size_scale` 1), and with more
salt rungs above 1.581 M, to tell a coarse mesh from a step too large. If a resolved climb is still refused, the
ePNP-NS state of this pore at 5 M passes the packing limit, and FR-17's envelope or PHY-06's gate needs the
author's ruling. It needs runs and possibly a ruling, so it is more than a small edit.

**Accepted** at WP7.17's item 6 (RUL-7.17-4): placed in Phase 12, the validation, as its reviewer recommends.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, with REV-7.15-2.

**Fixed** (WP12.04, 2 January 2027). The cause was a salt step too large, not the mesh and not the pore: the start of the
step from 1.58 to 5 M scales the ions at the wall past the packing limit. NUM-18's ladder now splits such a step, at
2.81 M here. The corner converges at `size_scale` 4, 2 and 1, its two routes within 2.8 × 10⁻⁵, 4.4 × 10⁻⁶ and
6.2 × 10⁻⁷. FR-17's range does not change ([the measured points](../../../knowledge/06-numerics-fem/the-worked-protein-pore-on-finer-meshes.md)).
