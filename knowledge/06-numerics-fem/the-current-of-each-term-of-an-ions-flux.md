---
type: Numerics
title: The current of each term of an ion's flux
description: Why each flux term has a current of its own in the indicator form, why only their sum is the same at every height, and against what a departure of that sum is measured.
tags:
- numerics
- post-processing
- fem
sources:
- id: spec-num-24
  resource: specification/06-numerics.md
  title: SPECIFICATION.md NUM-24, NOTEs on a section's band and on a section of the lumen
- id: wp0.1127-plan
  resource: records/plans/standalone/wp0.1127-interactive-explainers.md
  title: WP0.1127 plan, D3, Q4, Q16, its Grounding of D3 and Measured after the author's answers
generated:
  by: claude-code
  at: '2026-12-28T00:00:00Z'
verified:
- by: process:tests/tier2/numerics/test_current_routes.py::test_ver130_each_term_of_the_extended_flux_carries_its_own_current
  at: '2026-12-28T00:00:00Z'
- by: process:tests/tier2/numerics/test_current_routes.py::test_ver130_every_section_of_the_lumen_gives_the_runs_current
  at: '2026-12-28T00:00:00Z'
---

## The current of each term of an ion's flux

NUM-24 gives an ion's current as its whole flux tested against the gradient of an indicator `ψ`. The flux is a sum of
terms (diffusion, migration, the steric flux, advection), and the form is linear in it, so each term closed with the
same `ψ` gives a current, and these add up to the ion's. The stabilisation needs one of its own, because its wind is the
drift of all the terms together. On two pores the sum returns the indicator's current within 10⁻¹⁰ of the largest term
**[tested: tests/tier2/numerics/test_current_routes.py::test_ver130_each_term_of_the_extended_flux_carries_its_own_current]**.

### Only the sum is conserved

`∇·J = 0` holds for the whole flux, not for a term. Where diffusion takes over from migration along the pore, one
grows as the other falls. A term's current therefore belongs to a height, and in the indicator form it is the mean over
the band of `ψ`. A report has to state that band, or two numbers from different bands seem to disagree.

A term's vector, assembled once with the test function of `ψ`'s own space, gives its current at any height as a product
with `ψ`'s coefficients. A hundred heights of ClyA took 1.3 s in all on 6,059 triangles, against 28 s where each height
is integrated again **[verified][^wp0.1127-plan]**.

### Beyond the membrane

A band beyond a membrane's face is refused to a user, because it crosses the electrode's boundary
([the current through a section](the-current-through-a-section.md)). An indicator that steps in the lumen alone, and is 1
or 0 on the rest of the fluid, avoids that and is as exact: on a small pore whose body reaches beyond the membrane,
every section of the lumen gives the run's current within 10⁻⁶ of the largest species current **[tested:
tests/tier2/numerics/test_current_routes.py::test_ver130_every_section_of_the_lumen_gives_the_runs_current]**. The documentation's explainers alone use it (NUM-24's
NOTE).

### What to hold a departure against

With wall corrections the sum still departs a little from the run's current, by their quadrature. In 52 states of ClyA
(0.05 to 1 M, −150 to +150 mV; 7,988 triangles, unstabilised) the departure is 0.013 to 0.086 pA, much the same at every
voltage **[verified][^wp0.1127-plan]**. How large that reads depends on the measure:

| Relative to | Largest over the 52 states |
|---|---|
| The largest species current | 1.1 × 10⁻³ at 0.15 M and +25 mV, 3.3 × 10⁻³ at 0.05 M, and of order one at 0 mV |
| The largest term's current | 4.7 × 10⁻⁵ |

The current is what is left of terms that nearly cancel, some hundreds of pA each, and at zero bias nothing is left. A
limit relative to the current itself therefore fails where the numbers are good. The largest term is the scale on which
the error is made.

[^wp0.1127-plan]: WP0.1127's plan, *Grounding* D3 and *Measured after the author's answers*, measured on ClyA (PDB 2WCD) under `epnp-ns` on 28 December 2026.
