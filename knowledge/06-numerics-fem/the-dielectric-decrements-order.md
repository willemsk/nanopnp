---
type: Numerics
title: The dielectric decrement's order under P2 elements (WP7.12)
description: Why the ion concentrations converge at second order, not third, when PHY-23's dielectric decrement is in force, what VER-98 measured on a manufactured solution, and what the other fields and the two terms' sizes did.
tags:
- numerics
- fem
- verification
- mms
sources:
- id: wp7.12-plan
  resource: records/plans/phase-7/wp7.12-the-verification-ledger.md
  title: WP7.12 plan, D5 and its Grounding
- id: rul-7.12-2
  resource: specification/history/wp7.12-the-verification-ledger.md
  title: RUL-7.12-2, second order, as measured
- id: phy-23
  resource: specification/04-physics.md
  title: SPECIFICATION.md PHY-23 and its NOTE on the decrement's order
- id: ledger
  resource: tests/data/ledger.json
  title: The verification ledger, VER-98's measurements, recorded on ace4901
generated:
  by: claude-code/0.8.0-alpha.4
  at: '2026-12-04T00:00:00Z'
verified:
- by: process:tests/tier2/materials/test_mms.py::test_ver98_dielectric_decrement_and_force_converge_under_a_varying_permittivity
  at: '2026-12-04T00:00:00Z'
---

## The dielectric decrement's order under P2 elements (WP7.12)

PHY-23's switch, `physics.dielectric_gradient_forces`, puts two terms in force together: the Korteweg–Helmholtz
force `−½|∇φ̃|²∇ε̃_r` in the momentum equation, and the dielectric decrement in each ion's Nernst–Planck flux, the
drift `D̃_i c̃_i ∇μ̃_ex,i` with `μ̃_ex,i = −|∇φ̃|² s_i/(2S)` and `s_i = ∂ε̃_r/∂c̃_i`. The drift's gradient is
`−(2 H(φ̃)∇φ̃ s_i + |∇φ̃|² ∇s_i)/(2S)`, with `H` the potential's Hessian (NGSolve's `hesse` operator)
[tested: test_ver98_dielectric_decrement_and_force_converge_under_a_varying_permittivity].[^plan]

**The order.** A P2 potential holds its second derivatives to first order in the mesh size, a degree below its
gradient. The decrement's drift carries them into the flux of every ion, so the concentrations converge in L² at
second order, where VER-18 gives them the third; the potential and the velocity keep the third. This is the
term's construction, not a fault, and PHY-23's NOTE states it (RUL-7.12-2).[^phy23]

**VER-98's measurement.** A manufactured solution on `polynomial()`'s fields, the permittivity's fit of
`willems2020_nacl` alone at 2 M (it has no wall fit), the switch on, steric `borukhov` on, the potential's
amplitude 0.6, no stabilisation; meshes of 0.4, 0.2 and 0.1 nm. The smallest rate of each field, against its
mark, and its error on the finest mesh [tested: test_ver98_dielectric_decrement_and_force_converge_under_a_varying_permittivity]:[^ledger]

| Field | Smallest rate | Mark | Finest error |
|---|---|---|---|
| `φ̃` | 2.94 | above 2.8 | 7.1 × 10⁻⁶ |
| `ũ` | 3.04 | above 2.8 | 2.9 × 10⁻⁶ |
| `c̃_Na` | 2.61 | above 1.8 | 7.4 × 10⁻⁷ |
| `c̃_Cl` | 2.12 | above 1.8 | 6.0 × 10⁻⁷ |
| `p̃` | 2.68 | above 1.8 | — |

Each finest error is held under 10⁻⁴. The test runs in about 15 s.

**The order's onset.** In the plan's prototype at amplitude 0.6, the concentrations' rates fell from 2.62 and
2.60 between 0.4 and 0.2 nm to 2.09 and 1.93 between 0.2 and 0.1 nm, and were 2.04 and 2.00 between 0.1 and 0.05 nm.
At amplitude 0.3 they were 2.74 and 2.24, then 2.41 and 2.10: the second-order part is the decrement's, under a
hundredth of the migration there, so on coarse meshes the third-order error of the rest still shows. At P3 they
were 2.23 and 2.19 between 0.4 and 0.2 nm, with `φ̃` at 4.49.[^plan]

**Each term's size.** A term too small to move the error would pass whether or not it were assembled. From
`r = 0.05` nm, on planar divergences, the force's largest magnitude is compared with the ionic force's, and each
ion's decrement divergence with its migration divergence; each must be at least 10⁻³ of the other
[tested: test_ver98_dielectric_decrement_and_force_converge_under_a_varying_permittivity]. At amplitude 0.3 the
ratios were 1.5 × 10⁻³ and 8 × 10⁻³, and both double at 0.6. There, a source without the force left the velocity
at 2.3 × 10⁻⁵ against 2.9 × 10⁻⁶, and one without the decrement left the concentrations at 6.4 × 10⁻⁵ against
6.4 × 10⁻⁷.[^plan]

**Where it stops.** At amplitude 0.6 a cold solve on a fourth mesh, 0.035 nm, fails the positivity gate, and at
amplitude 1.2 the one at 0.2 nm does; VER-98 stays on three meshes at 0.6.[^plan]

[^plan]: WP7.12 plan, D5's Grounding (`records/plans/phase-7/wp7.12-the-verification-ledger.md`).
[^phy23]: `SPECIFICATION.md` PHY-23, NOTE on the decrement's order; RUL-7.12-2 (`specification/history/wp7.12-the-verification-ledger.md`).
[^ledger]: `tests/data/ledger.json`, VER-98's measurements, recorded on `ace4901`, linux-x86_64.
