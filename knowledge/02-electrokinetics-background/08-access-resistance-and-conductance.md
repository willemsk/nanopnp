---
type: Background
title: 8. Access resistance and conductance decomposition
description: "R_total = R_pore + 2 R_access, the potential and field profiles, and four decompositions of the conductance."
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

## 8. Access resistance and conductance decomposition

`R_total = R_pore + 2*R_access` [§`sec:np:potential`] **[verified][^thesis]**. Access (a.k.a. convergence/spreading) resistance is the
cost of funnelling current from bulk into the aperture — a property of the reservoir, and it does not vanish
as the pore shortens.

```
R_pore   = 4*L/(pi*sigma*d^2)              R_access = 1/(2*sigma*d)
I        = dV*sigma*(4*L/(pi*d^2) + 1/d)^-1  ==  dV*sigma*2*pi*d_c
d_c      = (1/(2*pi)) * (4*L/(pi*d^2) + 1/d)^-1
```

`sigma` electrolyte conductivity (constant in bulk, **position-dependent in a pore**), `L` length, `d`
diameter. The access resistance `R_access = 1/(2*sigma*d) = 1/(4*sigma*a)` follows from Laplace's
equation in oblate spheroidal coordinates for a circular disc of radius `a = d/2` in an insulating
wall ([Hall (1975)][hall1975]; derived in
[`derivations-of-electrokinetics.md`](derivations-of-electrokinetics.md)). Profiles follow from
`E(z) = -dphi/dz = I/(sigma*S(z))` with `S = pi*d^2/4` inside and the **hemispherical** spreading area
`S(z) = 2*pi*z^2` outside (`z ≫ a`) [`eq:nanopores_potential_profile`, `eq:nanopores_efield_profile`]:
outside, `phi(z) ~ I/(2*pi*sigma*z) = dV*d_c/z ∝ 1/z` and `E(z) ~ I/(2*pi*sigma*z^2) ∝ 1/z^2` (a
short-ranged but non-zero capture field); inside a uniform cylinder `E` is constant; in a real pore `E`
tracks `1/S(z)`, so a 2× diameter change is a 4× field change **[verified]** ([Hall (1975)][hall1975];
[Schoch, Han & Renaud (2008)][schoch2008]; [Willems (2021)][willems2021thesis]). *(Note: an earlier
revision of this note printed `pi*z^2`, omitting the factor of 2 required both by hemispherical
spreading into a half-space and by `d_c`'s own `1/(2*pi)` prefactor.)* Baseline: `d = 3 nm`,
`L = 10 nm`, `0.15 M KCl` (`sigma ≈ 1.8 S/m`) → `G ≈ 1.03 nS` → `103 pA` at `0.1 V` ≈ `6.4e8 ions/s`
**[verified][^thesis]**.

| Decomposition | Terms |
|---|---|
| Series | `1/G = R_pore + 2*R_access` |
| Per species | `G = G_Na + G_Cl` (gives `t_Na`) |
| Bulk vs surface | bulk-electrolyte + EDL/counterion conduction; ClyA is bulk-dominated above ~0.15 M, counterion-dominated below (co-ions excluded) |
| Per mechanism | migration + diffusion + convection (the three NP flux terms); the convective term is absent from GHK and is not negligible |

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[hall1975]: ../../docs/reference/bibliography.md#hall1975
[schoch2008]: ../../docs/reference/bibliography.md#schoch2008
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->

