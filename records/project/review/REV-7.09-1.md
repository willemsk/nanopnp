---
id: REV-7.09-1
title: Grad-div is not residual-consistent under the density continuity
area: physics
severity: medium
status: fixed
ruling: 'found by the review of pull request 714, [wp7.09](../../code_reviews/wp7.09.md), finding 1; PHY-07''s NOTE, NUM-14, RUL-7.09-1; RUL-7.17-4: accepted for Phase 12, the validation: WP12.03 (RUL-P12.1-8); fixed at WP12.02 (RUL-12.02-3)'
---

# REV-7.09-1: Grad-div is not residual-consistent under the density continuity

Found by the hunt of WP7.09's review ([wp7.09](../../code_reviews/wp7.09.md), finding 1). With
`physics.density_continuity` on, the exact solution has `div u = -u·∇ϱ/ϱ`, but the grad-div term of NUM-14's flow
stabilisation (`src/nanopnp/physics/stabilisation.py:517`) still penalises `τ_c (div v)(div u)`, which pulls `div u`
towards zero, against the term. The error scales with `τ_c = Re ϱ‖u‖h/2`; `Re` is about 6 × 10⁻⁴ here, so it is small
and vanishes with `h`. Every measurement of the package ran `stabilisation: none`, so no recorded number carries it.
It is not measured: the manufactured solution under `reference` stopped at Newton's 100-iteration limit.

*Recommendation:* before Phase 12 runs NUM-14's `reference` mode, give `FlowState` the continuity residual divided by
`ϱ̃`, summed from the continuity slot's terms in force, and have grad-div penalise that. `FlowState` is a record the
`stabilisation` door takes, so the change needs a `CHANGELOG.md` entry and a sentence in NUM-14's NOTE. Interim
alternative: the case check refuses the switch under a flow stabilisation, which amends PHY-07's NOTE. Either moves
RUL-7.09-1's contract or an extension record, so neither is a small edit.

**Accepted** at WP7.17's item 6 (RUL-7.17-4): placed in Phase 12, the validation, as its reviewer recommends.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.03, which solves in NUM-14's `reference` mode for its marks. It binds only where `physics.density_continuity` is on.

**Placed again** (RUL-12.02-3, 31 December 2026): WP12.02, which makes the density continuity the default, so that the item binds in every run of that mode.

**Fixed** at WP12.02's item 2 (31 December 2026): `FlowState` holds the continuity's residual over the density, `dilation`,
and grad-div penalises it (NUM-14's NOTE). A flow in closed form that keeps its mass is penalised by less than 10⁻¹² of
what the divergence alone gave (`tests/tier1/physics/test_stabilisation.py`).
