---
type: Reference Settings
title: E. What we must replicate for a like-for-like comparison
description: What must be replicated for a like-for-like comparison.
tags:
- comsol
- reference-settings
sources:
- id: comsol-report
  resource: COMSOL Multiphysics 5.4 model report of 22 May 2020
  title: COMSOL model report (5.4)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## E. What we must replicate for a like-for-like comparison

Ordered by expected effect on the ionic-current QoI.

| # | Setting to match | Value | Why it matters | nanopnp |
|---|---|---|---|---|
| 1 | **TDS stabilisation** | streamline + crosswind on, crosswind = Do Carmo and Galeão ([Galeão & Dutra do Carmo (1988)][galeao1988]; [Dutra do Carmo & Galeão (1991)][docarmo1991]), approximate residual, isotropic off | Adds a residual-based term to the transport operator that an unstabilised solve does not have; biases the current on any practical mesh | `willems2020` mode (NUM-14); the default is unstabilised |
| 2 | **Flow element pair + stabilisation** | P1+P1 with streamline + crosswind | Their pressure stabilisation is what makes equal-order legal; a Taylor–Hood P2/P1 solve ([Taylor & Hood (1973)][taylor1973]) is a *different* discretisation of the same PDE | `willems2020` mode with the equal-order pair (NUM-03, NUM-14); the default is Taylor–Hood |
| 3 | **Convective term form** | Conservative form | Changes the assembled operator and the mass balance at coarse resolution | Matched: NUM-04's divergence form (NUM-14 NOTE) |
| 4 | **Discretisation orders** | V quadratic, c quadratic, u/w/p linear | Directly sets the EDL resolution per element | NUM-02 |
| 5 | **Wall-distance definition** | closest-point general extrusion onto the **pore surface only**, membrane excluded, Euclidean | Sets every wall correction; including the membrane would change EOF and current near the mouth | §4's wall distance |
| 6 | **Permittivity parameters** | `epsr_ms = 30.08`, `epsr_alpha = 11.5`, `epsr0 = 78.15` ([Gavish & Promislow (2016)][gavish2016]) | What was solved ([D](05-contradictions-with-the-rest-of-this.md)) | §4.6 row 6 |
| 7 | **Concentration clamps** | `cdf` argument clamped to [10⁻⁶ M, 5.3 M]; charge density clamped to `c ≥ 0` | Without them the fits extrapolate and Newton diverges at 5 M | PHY-13 |
| 8 | **ε values** | pore 20 ([Li et al. (2013)][li2013]), membrane 3.2 ([Gramse et al. (2013)][gramse2013]) | Sets the fixed-charge screening | PHY-20 |
| 9 | **Mesh resolution** | 0.05 nm max on the pore wall, growth 1.05, 0.1 nm in the pore domain, 0.001 nm global min, ~1.2 × 10⁵ triangles, min quality ≥ 0.64 | Comparable resolution, not identical elements | NUM-30 to NUM-33 |
| 10 | **Nonlinear strategy** | fully coupled, damping 0.2 → min 0.01, ≤ 100 iterations, rel. tol. 1e-6 | Same converged state; different paths are fine as long as the tolerance matches | NUM-16 to NUM-20 |
| 11 | **Continuation** | ramp `V_bias`, reuse previous solution | Determines which branch is found at high bias / low salt | FR-17 |
| 12 | **Current extraction** | variational boundary flux, integration order 4 | Cross-section integrals of the CG flux disagree at the percent level | NUM-24, NUM-25 |
| 13 | **Steric flux weak form** | as printed in [C.6](04-physics-settings.md), `α_i = k_i/(1 − Σ c_j v_j)` | Sign and prefactor as given; trap 2 of `knowledge/00-orientation/02-the-five-things-most-likely-to-trip-you.md` | §4 |

<!-- bibliography-refs:start -->
[docarmo1991]: ../../docs/reference/bibliography.md#docarmo1991
[galeao1988]: ../../docs/reference/bibliography.md#galeao1988
[gavish2016]: ../../docs/reference/bibliography.md#gavish2016
[gramse2013]: ../../docs/reference/bibliography.md#gramse2013
[li2013]: ../../docs/reference/bibliography.md#li2013
[taylor1973]: ../../docs/reference/bibliography.md#taylor1973
<!-- bibliography-refs:end -->
