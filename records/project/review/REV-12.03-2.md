---
id: REV-12.03-2
title: "The packing gate refuses the full model at 5 M, and at four of five biases at 4 M"
area: numerics
severity: medium
status: fixed
ruling: 'fixed in WP12.04, which splits a salt step that starts past the limit (NUM-18)'
---

# REV-12.03-2: the full model is refused at 4 and 5 M

*Area:* numerics. *Severity:* medium. *Found:* WP12.03's item 8, 1 January 2027, by the full set of the comparison.

PHY-06's gate stops 17 solves of ClyA-AS in the validated default, each at the pore's wall near r = 2.18 nm, z = 0.40 to
0.42 nm. The paper's tables hold a result at each of these points.

| Salt | Refused at | Solved at | `Φ` |
|---|---|---|---|
| 4 M | −100, 0, +100 and +200 mV | −200 mV | 1.03 to 1.12 |
| 5 M | 0, ±50, ±100, ±125, ±150, ±175 and ±200 mV | none | 1.16 to 1.27 |

At 5 M the reference's settings are refused too, at 0 and ±150 mV. `HELD` of `src/nanopnp_dev/comparison/sets.py` names
these solves, so that the comparison reports them and passes. They stay outside the range that matches the paper.

*Recommendation:* solve them in WP12.04 on a mesh that resolves the wall there. Where the gate still refuses one, the
author rules on FR-17's envelope or on the gate. Take each solve that then passes off `HELD`.

**Fixed** (WP12.04, 2 January 2027). The cause was a salt step too large, and not the wall's mesh: the ladder's last step,
to 4 or 5 M, scaled the ions at the wall past the packing limit before its first iteration. NUM-18's ladder now splits
such a step. The full set solved again refuses none of the 17, on the meshes that it had, and `HELD` is empty. Neither
FR-17's range nor the gate changes for this model. Each of the 17 misses one comparison with the paper (§7.4's NOTE on the
salts that were refused).
