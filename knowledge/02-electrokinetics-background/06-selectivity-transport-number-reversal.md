---
type: Background
title: 6. Selectivity, transport number, reversal potential
description: "The transport number and permeability ratio, the reversal potential through Goldman-Hodgkin-Katz, and why that is not the simulated quantity."
tags:
- electrokinetics
- background
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 6. Selectivity, transport number, reversal potential

`t_Na = P_Na/(P_Na + 1) = G_Na/(G_Na + G_Cl)` [`eq:tna`] — the fraction of current carried by Na⁺;
`P_Na = G_Na/G_Cl` is the permeability ratio. `t > 0.5` cation-selective **[verified][^thesis]**
([Willems (2021)][willems2021thesis]). Bulk NaCl at infinite dilution has
`t_Na0 = D_Na⁰/(D_Na⁰ + D_Cl⁰) = 1.334/(1.334 + 2.032) = 0.3963` **[verified]**
([Bianchi, Corti & Fernández-Prini (1989)][bianchi1989], `data/corrections/willems2020_nacl.yaml`).

Experimentally, `t` comes from the **reversal potential** `V_rev` (the bias at which `I = 0` under a cis/trans
salt gradient), converted via the **Goldman–Hodgkin–Katz** (GHK) constant-field equation
([Goldman (1943)][goldman1943]; [Hodgkin & Katz (1949)][hodgkin1949]); for a 1:1 salt with cis
grounded and `r = c_trans/c_cis` (excluding Ag/AgCl electrode offsets),
`V_GHK = V_T ln((P_+ r^(-1) + P_-) / (P_+ + P_- r^(-1))) = V_T ln((p + r) / (p r + 1))` where
`p = P_+/P_-`. (See [`derivations-of-electrokinetics.md`](derivations-of-electrokinetics.md) for a
comparison with the electroneutral liquid-junction limit of [Planck (1890)][planck1890].)
[Willems (2021)][willems2021thesis] lists three reasons this is not the simulated quantity: GHK
ignores EOF-carried flux; GHK assumes Nernst–Einstein at all concentrations; and since selectivity
depends on ionic strength, a gradient measurement reports selectivity at an undetermined
intermediate concentration **[verified][^thesis]**. nanopnp computes `V_rev` on request (NUM-27);
[Planck's limit and the reversal potential between Ag/AgCl electrodes](plancks-limit-and-the-reversal-potential.md)
measures it against the closed form of an uncharged pore. Example: measured `t_Na = 0.66` for ClyA
vs simulated 0.57 at 1 M (cis) and 0.84 at 0.15 M (trans) — the measurement sits near their average
**[verified][^thesis]** ([Willems et al. (2020)][willems2020]). Simulated ClyA-AS is
cation-selective up to ~2 M, bottoming at `t_Na = 0.45` at 5 M (still 1.27× bulk NaCl's 0.35 at
that concentration), and selectivity is voltage-dependent **[verified][^thesis]**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[bianchi1989]: ../../docs/reference/bibliography.md#bianchi1989
[goldman1943]: ../../docs/reference/bibliography.md#goldman1943
[hodgkin1949]: ../../docs/reference/bibliography.md#hodgkin1949
[planck1890]: ../../docs/reference/bibliography.md#planck1890
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->

