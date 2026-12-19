---
type: Background
title: 5. Electrophoresis and the force on a charged body
description: "The electrophoretic, dielectrophoretic and exact Maxwell-stress forces on a charged body, and the electrophoretic mobility."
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

## 5. Electrophoresis and the force on a charged body

| Force | Expression | Label |
|---|---|---|
| Electrophoretic | `F_ep = ∫_V rho*E dV = q*E` | `eq:nanopores_lorentz_force` **[verified][^thesis]** |
| Dielectrophoretic | `F_dep = (p·grad)E` | `eq:nanopores_dep_force` **[verified][^thesis]** |
| Electric, exact | `F_ele = ∮_Gamma (T_M·n) dGamma`, `T_M = eps*E*E - 0.5*eps*(E·E)*Id` | `eq:nanopores_electric_force` **[verified][^thesis]** ([Landau, Lifshitz & Pitaevskii (1984)][landau1984]) |
| Drag, 1st order | `F_drag = -6*pi*eta*R_h*u` (on a sphere moving at `u` relative to fluid; `+6*pi*eta*R_h*u` on a fixed sphere in flow `u`) | `eq:nanopores_drag_force` **[verified][^thesis]** ([Landau & Lifshitz (1987)][landau1987], §20) |
| Hydrodynamic, exact | `F_hyd = ∮_Gamma (sigma_H·n) dGamma`, `sigma_H = -p*Id + eta*(grad u + grad u^T)` (`n` outward from body into fluid) | `eq:nanopores_hydrodynamic_force` **[verified]** ([Landau & Lifshitz (1987)][landau1987], §15; `PHY-07`, `NUM-28`) |

*(Note: [Willems (2021)][willems2021thesis], `eq:nanopores_hydrodynamic_force`, prints the negated
tensor `T_H = p*Id - eta*(grad u + grad u^T) = -sigma_H`, which requires the opposite fluid-outward
normal; `nanopnp` uses the standard Cauchy stress `sigma_H` in `src/nanopnp/post/forces.py`.)*

`q*E` is strictly valid only in a uniform field **[verified][^thesis]**. The **stress-tensor forms assume nothing about particle shape
or field uniformity and are what to implement**; `sigma_H` also captures pressure build-up ahead of a
translocating particle, which Stokes drag does not **[verified][^thesis]**. Typical in-pore EP/EO forces: **1–100 pN** (ClyA at
−50 mV: ~3 mV/nm → `4.8 pN` on a `+10 e` protein; a 5 nm-**diameter** sphere, `R_h = 2.5 nm`, in `100 mm/s` water at `eta = 0.89 mPa·s` → `4.2 pN`) **[verified][^thesis]**.
The pore Reynolds number is `Re = rho*u*L/eta ≈ 5.6e-4` (for `L = 5 nm`, `u = 0.1 m/s`, `rho = 997 kg/m^3`, `eta = 0.89 mPa·s`),
always laminar **[verified]** (see [`derivations-of-electrokinetics.md`](derivations-of-electrokinetics.md)).
EP dominates for DNA; for proteins the balance is even or EO-dominated — which is how ClyA captures
proteins *against* the field **[verified][^thesis]** ([Willems et al. (2019)][willems2019]).

**Electrophoretic mobility** `mu_ep = v_drift/E` **[verified]**:
- Thick-EDL (Hückel) limit (`kappa*R_h ≪ 1`): `mu_ep = (2*eps0*eps_r*zeta)/(3*eta) = q/(6*pi*eta*R_h)` ([Hückel (1924)][huckel1924]).
- Thin-EDL (Smoluchowski) limit (`kappa*R_h ≫ 1`): `mu_ep = eps0*eps_r*zeta/eta = -mu_eo` ([Smoluchowski (1903)][smoluchowski1903]).
- General low-potential sphere: `mu_ep = (2*eps0*eps_r*zeta/(3*eta)) * f(kappa*R_h)`, where Henry's function interpolates smoothly from `f(0) = 1` to `f(∞) = 3/2` ([Henry (1931)][henry1931]; [Delgado et al. (2007)][delgado2007]).

The thesis computes forces directly instead **[verified][^thesis]**. Do not use "effective charge" shortcuts without stating the EOF assumption: for dsDNA
in ClyA, EOF is estimated to halve it from −2 to −1 e/bp **[verified][^thesis]**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[delgado2007]: ../../docs/reference/bibliography.md#delgado2007
[henry1931]: ../../docs/reference/bibliography.md#henry1931
[huckel1924]: ../../docs/reference/bibliography.md#huckel1924
[landau1984]: ../../docs/reference/bibliography.md#landau1984
[landau1987]: ../../docs/reference/bibliography.md#landau1987
[smoluchowski1903]: ../../docs/reference/bibliography.md#smoluchowski1903
[willems2019]: ../../docs/reference/bibliography.md#willems2019
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->

