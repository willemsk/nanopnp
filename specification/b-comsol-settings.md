---
type: Specification
title: "Appendix B. Reference COMSOL model settings"
description: "Condenses the reference COMSOL model settings from the 162-page model report; the full detail is in the knowledge base."
---

## Appendix B. Reference COMSOL model settings

Condensed from the 162-page model report ([Willems (2020)][willems2020comsol]). Full detail is in
`knowledge/09-comsol-reference-settings/index.md`; the mesh rows' home is
`02-mesh-27.md` A.1 and A.2 there, and the solver and sweep rows' `03-solver-3-4.md`. A value marked
(inactive) is printed in the report with its override cleared, so the global size applies.

| Aspect | Setting |
|---|---|
| Model file | `npgrid_clya_v8_NaCl_report.mph`, report dated 22 May 2020 |
| Software version | COMSOL Multiphysics 5.4, build 388 |
| Dimensionality | 2D axisymmetric, steady state |
| Mesh type | Free triangular throughout, no boundary layers |
| Mesh statistics | 120,917 triangles, 1,879 edge elements, 196 vertex elements; minimum element quality 0.6378, average 0.9765 |
| Global size ("Finer") | max 10 nm, min 0.001 nm, curvature factor 0.25, growth rate 1.05 |
| Pore boundary size | max 0.05 nm, min 0.001 nm, curvature factor 0.25, growth rate 1.05 |
| Pore domain size ("Extremely fine") | max 0.1 nm; min 0.004 nm and curvature factor 0.2 (inactive) |
| Reservoir domain size | growth rate 1.04; max 2.8 nm and min 0.04 nm (inactive) |
| Reservoir outer boundary size | max 5 nm; min 0.025 nm and growth rate 1.25 (inactive) |
| Symmetry axis inside pore | max 0.075 nm; min 0.04 nm (inactive) |
| Linear solver | PARDISO ([Schenk & Gärtner (2004)][schenk2004]), pivoting perturbation 1 × 10⁻¹³ |
| Nonlinear solver | Fully coupled; initial damping 0.2, minimum damping 0.01, recovery damping 0.2; maximum 100 iterations; relative tolerance 1 × 10⁻⁶ |
| Continuation | On `V_bias` |
| Stabilisation, Transport of Diluted Species | Streamline diffusion on; crosswind diffusion on, type "Do Carmo and Galeão" ([Galeão & Dutra do Carmo (1988)][galeao1988]; [Dutra do Carmo & Galeão (1991)][docarmo1991]), equation residual "Approximate residual"; isotropic diffusion off; convective term in conservative form |
| Stabilisation, Laminar Flow | Streamline and crosswind diffusion on, isotropic off |
| Discretisation | Potential quadratic, concentrations quadratic, velocity and pressure both linear (P1+P1, not Taylor–Hood; [Taylor & Hood (1973)][taylor1973]) |
| Assembly integration orders | Crosswind terms order 6, streamline order 4, most other weak terms order 4, order 2 in the flow interface |
| Current extraction | Variational reaction flux ([Hughes et al. (2000)][hughes2000]) at integration order 4: `F*(z_cpos*tds.ntflux_cpos + z_cneg*tds.ntflux_cneg)` over the cis reservoir boundary, the grounded one; the paper's main text names it and the report does not print it (`04-physics-settings.md` C.10) |
| Permittivity parameters | `epsr_ms = 30.08`, `epsr_alpha = 11.5` (Gavish NaCl; [Gavish & Promislow (2016)][gavish2016]) |
| Sweep | Parameter switch over 5 physics cases × 35 bias values × 21 salt concentrations = 3,675 solves |
| Runtime | 41 h |
| Mesh convergence study | None present in the report (RSK-09) |

<!-- bibliography-refs:start -->
[docarmo1991]: ../docs/reference/bibliography.md#docarmo1991
[galeao1988]: ../docs/reference/bibliography.md#galeao1988
[gavish2016]: ../docs/reference/bibliography.md#gavish2016
[hughes2000]: ../docs/reference/bibliography.md#hughes2000
[schenk2004]: ../docs/reference/bibliography.md#schenk2004
[taylor1973]: ../docs/reference/bibliography.md#taylor1973
[willems2020comsol]: ../docs/reference/bibliography.md#willems2020comsol
<!-- bibliography-refs:end -->
