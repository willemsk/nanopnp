---
id: REV-12.03-2
title: "The packing gate refuses the full model at 5 M, and at four of five biases at 4 M"
area: numerics
severity: medium
status: open
ruling: 'none; WP12.04 solves these points again, and the author rules on what stays refused (the Phase 12 plan, open decision 6)'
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
