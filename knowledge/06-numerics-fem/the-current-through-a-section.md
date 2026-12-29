---
type: Numerics
title: The current through a section, by the indicator's band moved to it (WP8.24)
description: Why the indicator form with its band at a section gives the run's current there to what Newton left, how close it came on the test pore, and why a section at or beyond a membrane face is refused.
tags:
- numerics
- post-processing
- fem
sources:
- id: wp8.24-plan
  resource: records/plans/phase-8/wp8.24-the-results-extended.md
  title: WP8.24 plan, D4 and its Grounding
- id: spec-num-24
  resource: specification/06-numerics.md
  title: SPECIFICATION.md NUM-24, NOTE on a section's band
- id: rul-8.24-2
  resource: specification/history/wp8.24-the-results-extended.md
  title: RUL-8.24-2, the current through a section between the membrane's faces alone
generated:
  by: claude-code/0.9.0-alpha.16
  at: '2026-12-18T00:00:00Z'
verified:
- by: process:tests/tier1/post/test_results.py::test_ver114_d_the_current_through_each_section_between_the_faces_is_the_runs_current
  at: '2026-12-18T00:00:00Z'
- by: process:tests/tier1/post/test_results.py::test_ver114_d_a_section_at_a_face_or_beyond_it_is_refused_naming_the_span
  at: '2026-12-18T00:00:00Z'
---

## The current through a section, by the indicator's band moved to it (WP8.24)

NUM-24 governs the reported current: the converged residual tested against an indicator `ψ` that is 1 on the cis
electrode and 0 on trans, falling across a band of the membrane. NUM-24's NOTE on a section's band moves that band
to a section `z = z₀`; this concept records why that is exact and what was measured.

### Why the band can move

Two indicators that are each 1 on cis and 0 on trans differ by a function that vanishes on both electrodes, which is
a test function of the converged residual ([Hughes et al. (2000)][hughes2000]; derivation:
[Derivations of numerical methods and analytic benchmarks](derivations-of-numerical-methods.md)). Their currents therefore differ by what Newton left in the residual, not
by any discretisation error, so each section's current is the run's own to the nonlinear tolerance. A cross-section
sum of the sampled current density has no such property: it misses by the projection's error, 1.6 × 10⁻⁴ on the test
pore ([the sampled current density](the-sampled-current-density-at-a-wall.md)).

`post.sections.section_currents` gives the band at `z₀` a half-width of the lesser of a tenth of the membrane's span
and the distance to the nearer face (`post.stage.membrane_band(data, fraction=1.0)` is the span). On the walked test
pore, nine sections evenly inside the span each carry the recorded total and species currents within 10⁻⁶ of the
largest species current [tested: `tests/tier1/post/test_results.py::test_ver114_d_the_current_through_each_section_between_the_faces_is_the_runs_current`].

Measured over eight bands inside the span, 0.02 to 0.6 nm wide, on the Tier 1 fixture `cylindrical_pore_case` (pore
radius 2 nm, membrane 6 nm): the total within 2.9 × 10⁻⁸ of the recorded `current_A` and each species within
8.7 × 10⁻⁸ of it, both relative to the largest species current, while the two current routes' recorded gap is
3.3 × 10⁻¹⁰ [verified][^wp824-plan]. The 10⁻⁶ gate sits between those and the sampled sum's 1.6 × 10⁻⁴, so it tells the
exact route from the sampled one.

### Why a section beyond a face is refused

The argument needs `ψ` to be exactly 1 on the whole cis boundary and 0 on the whole trans boundary. Both
`geometry/pore.py` and `geometry/region/faces.py` name a reservoir's whole outer boundary `cis` or `trans`, so a band
in a reservoir puts `∇ψ` on a boundary carrying the electrode's condition, and `post.indicator.check_indicator`
refuses it. A band at 3.5 to 4.5 nm, beyond the upper face, unchecked, gave a total
9.8% off the recorded current [verified][^wp824-plan]. A section at a face or beyond it is refused, naming the
span [tested: `tests/tier1/post/test_results.py::test_ver114_d_a_section_at_a_face_or_beyond_it_is_refused_naming_the_span`],
and no current is offered through a reservoir's section (RUL-8.24-2). An indicator that steps in the lumen alone gives
the exact current beyond the membrane too, and only the documentation's explainers use it ([the current of each term of
an ion's flux](the-current-of-each-term-of-an-ions-flux.md)).

[^wp824-plan]: WP8.24's plan, *Grounding* D4: measured outside the repository on the Tier 1 fixture `cylindrical_pore_case` before the plan was written, 18 December 2026.

<!-- bibliography-refs:start -->
[hughes2000]: ../../docs/reference/bibliography.md#hughes2000
<!-- bibliography-refs:end -->
