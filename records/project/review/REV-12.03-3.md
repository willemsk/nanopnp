---
id: REV-12.03-3
title: "The packing gate refuses the classical model at 1, 3 and 5 M, and at five of eight biases at 0.5 M"
area: numerics
severity: medium
status: fixed
ruling: 'RUL-12.04-1: the limit stops only a model with the steric term; fixed in WP12.04'
---

# REV-12.03-3: the classical model is refused from 0.5 M up

*Area:* numerics. *Severity:* medium. *Found:* WP12.03's item 8, 1 January 2027, by the full set of the comparison.

PHY-06's gate stops 29 of the 56 classical solves of ClyA-AS, at the pore's wall near r = 2.18 nm, z = 0.39 to 0.42 nm.
The classical model has no steric term to keep its ions under the gate's limit. VAL-10 is therefore judged at 27 points
alone, all of which pass.

| Salt | Refused at | Solved at | `Φ` |
|---|---|---|---|
| 0.5 M | −50, +50, +100, +150 and +200 mV | −200, −150 and −100 mV | 1.005 to 1.05 |
| 1 M | ±50, ±100, ±150 and ±200 mV | none | 1.003 to 1.21 |
| 3 M | the same | none | 1.20 to 1.60 |
| 5 M | the same | none | 1.37 to 1.82 |

The plan had foreseen this at 3 and 5 M alone. `HELD` of `src/nanopnp_dev/comparison/sets.py` names these solves, so that
the comparison reports them and passes.

*Recommendation:* decide in WP12.04 whether the gate should hold for a model that has no steric term, where point ions
may pass the packing limit by construction; a finer mesh is unlikely to remove it at 3 and 5 M. Take each solve that
then passes off `HELD`.

**Fixed** (WP12.04, 2 January 2027). The author ruled that the limit stops only a model that gives ions a size (RUL-12.04-1,
PHY-06). The classical model now solves at all 56 points, `HELD` is empty, and its excess current passes VAL-10 at each,
within 3.5 percentage points of the paper's.
