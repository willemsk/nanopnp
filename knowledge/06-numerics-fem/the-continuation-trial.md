---
type: Numerics
title: The continuation trial, the corrections at the target salt (WP7.15)
description: Why NUM-18's ladder keeps the corrections ahead of the salt sweep. The other path, which sweeps the salt in the classical model and switches the corrections on at the target, passes the packing limit at a strongly charged tube's 5 M corners; where both paths return quantities they agree to 2e-12, and the log branch moves the quantities by up to 2.5e-4.
tags:
- numerics
- continuation
- verification
sources:
- id: wp7.15-plan
  resource: records/plans/phase-7/wp7.15-the-continuation-trial.md
  title: WP7.15 plan, D1 to D6 and item 4's Outcome, the corner table
- id: num-18
  resource: specification/06-numerics.md
  title: SPECIFICATION.md NUM-18, NOTE on the trial of another path
- id: rul-7.15
  resource: specification/history/wp7.15-the-continuation-trial.md
  title: RUL-7.15-1, the corners; RUL-7.15-2, the second mark
generated:
  by: claude-code/0.8.0-alpha.15
  at: '2026-12-05T00:00:00Z'
verified:
- by: process:tests/tier2/physics/test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge
  at: '2026-12-05T00:00:00Z'
---

## The continuation trial, the corrections at the target salt (WP7.15)

NUM-18's ladder switches the corrections and the steric term on at the build salt, 0.05 M, and carries them through
the salt sweep. The trial's path ran the sweep in the classical model and switched the corrections on last, at the
target salt. Both were climbed at FR-17's four corners, 0.005 and 5 M at −200 and +200 mV, every correction on: on
an idealised tube of 2 nm radius through a 13 nm membrane at −0.02 and −0.05 C/m², and on worked example 07's
protein pore. The path missed its first mark, so NUM-18's ladder stands and the second mark, VER-62's walks within
10⁻⁶, was not run.[^num18]

### Why the path fails at strong salt

The classical model has no steric term, so at 5 M against a wall of −0.05 C/m² its counter-ions crowd past the packing
limit. The path's last classical rung, `7-salt-5M`, reached Φ = 1.0006 on the tube's wall near its mouths, r = 2 nm,
z = −5.725 and +5.726 nm (the mouths at ±6.5 nm), and the packing gate refused it (PHY-05, PHY-06). That gate then
stopped every model; since RUL-12.04-1 it stops only a model with the steric term, and the trial has not been run again
under the new rule. NUM-18's ladder,
whose sweep carries the steric term, converges at both corners. At −0.02 C/m² the classical state stays below the limit
and both paths return.[^plan]

### Where both return quantities, they agree

At every tube corner where the path returned, and on the protein pore at 0.005 M, −200 mV, its quantities differ
from the ladder's by at most 2.0 × 10⁻¹² relative. They took the same number of rungs and within two Newton
iterations of each other. At these corners the order of the rungs is therefore not a source of difference in a stored
number: only a convergence failure tells the paths apart.[^plan]

### The corners

Each climb is in the reference environment, one thread per worker of four, stabilisation `none`. The tube's first
wall layer is `min(0.035 nm, λ_D/5)`: 64,042 unknowns at 0.005 M and 81,970 at 5 M. The protein pore is example
07's case at `size_scale` 4. Seconds are wall time.[^plan]

| Pore | Corner | Ladder: iterations, smallest damping, seconds | Path | Log branch, largest difference |
|---|---|---|---|---|
| tube −0.02 | 0.005 M, ∓200 mV | 132 and 131, 0.20, 86 and 83 | returns | 7.0 × 10⁻⁵ and 8.1 × 10⁻⁵ (I(Cl⁻)) |
| tube −0.02 | 5 M, ∓200 mV | 132, 0.20, 116 and 114 | returns | 4.0 × 10⁻⁷ and 9.0 × 10⁻⁷ (I(Na⁺)) |
| tube −0.05 | 0.005 M, ∓200 mV | 142, 0.08, 89 and 87 | returns | 2.1 × 10⁻⁴ and 2.5 × 10⁻⁴ (I(Cl⁻)) |
| tube −0.05 | 5 M, ∓200 mV | 146, 0.08, 130 and 125 | refused on `7-salt-5M`, Φ = 1.0006 | refused on the same rung |
| 2wcd | 0.005 M, −200 mV | 149, 0.08, 86 | returns | not climbed |
| 2wcd | 0.005 M, +200 mV | 148, 0.08, 87; the routes differ by 2.2 × 10⁻³ | returns, the same refusal | not climbed |
| 2wcd | 5 M, ∓200 mV | refused on `9-salt-5M`, Φ = 1.28 and 1.20 | refused earlier, Φ = 1.87 and 1.22 | not climbed |

### The protein pore

The protein pore fails at three of its corners on NUM-18's ladder, each a review item (REV-7.15-1 to REV-7.15-3). At 5 M
the packing gate refuses its last rung with the corrections on, Φ = 1.28 and 1.20 at r = 2.366 nm, z = −1.734 nm.
At 0.005 M, +200 mV both paths return, but the two current routes differ by 2.175 × 10⁻³ against NUM-24's 10⁻³,
and the cell Péclet number reaches 2.45 for Cl⁻ (NUM-12). This mesh's wall layer at 5 M is 0.109 nm, coarser than
λ_D/5 = 0.027 nm (NUM-30).[^plan] Since WP12.04 both 5 M corners converge, because a salt step too large is split, and
the routes at 0.005 M, +200 mV agree on finer meshes ([the finer meshes](the-worked-protein-pore-on-finer-meshes.md)).

### The log branch

The path climbed a third time with every transport rung on NUM-02's log branch. It moves the quantities by up to
2.5 × 10⁻⁴ at 0.005 M and 9.0 × 10⁻⁷ at 5 M, the largest in I(Cl⁻), the co-ion, at the weak salt. At −0.05 C/m² and
0.005 M it climbs the charge ramp at damping 0.2, where the primitive climb needs 0.08, in 132 iterations against
142. It is refused at the same strong-salt rung: the logarithm keeps a concentration positive but does not stop it
passing the packing limit. No default moved, and GU-23 stays "keep".[^plan]

### What a test holds

The ladder shipped converges at the tube's four corners at −0.05 C/m², each to a steric last rung that met NUM-16's
test [tested: tests/tier2/physics/test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge]. Its run
under `--slow -n 4` took 127.5 s.

[^num18]: `SPECIFICATION.md` NUM-18, NOTE on the trial of another path (`specification/06-numerics.md`);
    RUL-7.15-1, RUL-7.15-2; §8.2.53 BC24; REV-283.
[^plan]: WP7.15 plan, item 4's Outcome (`records/plans/phase-7/wp7.15-the-continuation-trial.md`), from the records of
    `tests/tier2/test_continuation_trial.py`, since withdrawn, on linux-x86_64, one thread per worker.
