---
type: Numerics
title: 1. Discretisation
description: 'The discretisation: elements, spaces and assembly.'
tags:
- numerics
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 1. Discretisation

**Elements.** Continuous Galerkin: `P2` for `φ` and each `c_i`; Taylor–Hood `P2/P1` for `(u, p)` ([Taylor & Hood (1973)][taylor1973]; [Boffi, Brezzi & Fortin (2013)][boffi2013]).
Triangles. All measures `r`-weighted (`02-axisymmetric-weak-forms.md`). NUM-01 and NUM-03 state them.

**Nernst–Planck formulation.** The logarithms of `c_i` by default where the model solves the flow, and primitive `c_i` elsewhere ([Metti, Xu & Liu (2016)][metti2016]); Slotboom
([Slotboom (1973)][slotboom1973]) rejected: NUM-02, with its table and the ±7.78 `φ̃` range that rules Slotboom out. The flag is the case key
`numerics.log_variables`, a switch record of `io/switches.py` that brings no term in force and excludes PHY-23's switch.
Its default follows a rule, and a stated value is a deviation where it differs from that rule
[tested: tests/tier1/physics/test_switches.py]. The NUM-18 ladder solves each rung that has ions in the case's own
unknown, and on a charged pore it ends at the single rung's state [tested: tests/tier2/numerics/test_ladder.py]. Changing the
unknown moves example 02's current by 6.5e-6 and its flow rate by 1.0e-5 (VER-80)
[tested: tests/tier2/solve/test_guard_numbers.py]. Why the logarithms are the default with the flow:
[The water at rest](the-water-at-rest.md).

---

<!-- bibliography-refs:start -->
[boffi2013]: ../../docs/reference/bibliography.md#boffi2013
[metti2016]: ../../docs/reference/bibliography.md#metti2016
[slotboom1973]: ../../docs/reference/bibliography.md#slotboom1973
[taylor1973]: ../../docs/reference/bibliography.md#taylor1973
<!-- bibliography-refs:end -->
