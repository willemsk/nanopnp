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
`P_Na = G_Na/G_Cl` is the permeability ratio. `t > 0.5` cation-selective **[verified][^thesis]**. Bulk NaCl `t_Na0 = 0.3963`.

Experimentally, `t` comes from the **reversal potential** `V_rev` (the bias at which `I = 0` under a cis/trans
salt gradient), converted via the **Goldman–Hodgkin–Katz** equation. The thesis lists three reasons this is
not the simulated quantity: GHK ignores EOF-carried flux; GHK assumes Nernst–Einstein at all concentrations;
and since selectivity depends on ionic strength, a gradient measurement reports selectivity at an undetermined
intermediate concentration **[verified][^thesis]**. nanopnp computes `V_rev` on request (NUM-27); [Planck's limit and the reversal potential between Ag/AgCl
electrodes](plancks-limit-and-the-reversal-potential.md) measures it against the closed form of an uncharged pore. Example: measured `t_Na = 0.66` for ClyA vs simulated 0.57 at 1 M (cis) and 0.84
at 0.15 M (trans) — the measurement sits near their average **[verified][^thesis]**. Simulated ClyA-AS is cation-selective up to
~2 M, bottoming at `t_Na = 0.45` at 5 M (still 1.27× bulk NaCl's 0.35 at that concentration), and selectivity is voltage-dependent **[verified][^thesis]**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.
