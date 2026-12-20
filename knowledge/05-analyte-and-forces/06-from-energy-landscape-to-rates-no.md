---
type: Domain
title: 5. From energy landscape to rates (no Boltzmann inversion, no Kramers)
description: From an energy landscape to rates, without Boltzmann inversion or Kramers theory.
tags:
- analyte
- domain
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 5. From energy landscape to rates (no Boltzmann inversion, no Kramers)

The PMF is built **forward** (energy → rates), never inverted from a force profile.

1. **Equilibrium landscape:** `E_elec(z) = G_pore+part − G_pore − G_part`
   (`electrostatics.tex eq:electrostatic_energy`), one APBS ([Baker et al. (2001)][baker2001]) triple per z (`electrostatics.tex` `eq:electrostatic_energy`; `trapping.tex` `sec:trapping:methods`; [Willems et al. (2019)][willems2019]) **[verified][^thesis]**
2. **Tilt by bias** (`trapping.tex eq:external_energy_model`), N_tot = N_body + N_tag + N_eo:
   `E_ext(z) = −e N_tot·(V_b/14 nm)·(z − 11 nm)` for −3 < z < 11 nm; `0` for z ≥ 11 nm; `e N_tot·V_b` for
   z ≤ −3 nm (continuous at `z = −3 nm` and consistent with `F_z = −dE_ext/dz = e N_tot V_b / L < 0` pushing *cis* → *trans* when `V_b < 0`, `N_tot > 0`; cf. [§4](05-force-computation-the-analytic-model.md)). Total `E_V = E_elec + E_ext` (`trapping.tex` `eq:external_energy`, `eq:external_energy_model`) **[verified][^thesis]**.
3. **Escape rate:** from a Boltzmann kinetic-energy distribution, energy-independent density of
   states Z, step transmission `c(E)=c₀·θ(E−ΔG)` → `k = Z c₀ exp(−ΔG/kT) ≡ k₀ exp(−ΔG/kT)` (`trapping_appendix.tex` `eq:rate`, `sec:trapping_appendix:single_barrier_system`) **[verified][^thesis]**.
   Arrhenius, **not Kramers** ([Kramers (1940)][kramers1940]) — no friction or curvature prefactor anywhere.
4. **Double barrier:** `1/τ = k = k_eff^cis·exp(−ΔG^cis/kT) + k_eff^trans·exp(−ΔG^trans/kT)`,
   ΔG = ΔG_steric,0 + ΔG_static,0 + N_tag·e·Ψ_tag ∓ (N_net+N_eo)·e·(Δx/L)·V_b (`Ψ_tag` in V here; `eq:double_barrier_complex`) **[verified][^thesis]**.
5. **Translocation probability:** `P_trans = k^trans/(k^cis + k^trans)` (`eq:ptrans`) **[verified][^thesis]**.
6. **Dwell-time statistics:** single bound state → exponential, τ = 1/k, Var = τ². Multi-state →
   sum of exponentials whose expectation is the **arithmetic mean of the level lifetimes**
   (`eq:tau_arithmetic_mean`) — hence the experimental τ is a plain mean (`trapping_appendix.tex` `sec:trapping_appendix:single_bound_state`; `trapping.tex` "Dwell time measurements") **[verified][^thesis]**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`. `trapping.tex` = `chapters/trapping/trapping.tex`, `trapping_appendix.tex` = `chapters/trapping_appendix/trapping_appendix.tex`, `electrostatics.tex` = `chapters/electrostatics/electrostatics.tex`; `Lnnn` is the line in that commit.

<!-- bibliography-refs:start -->
[baker2001]: ../../docs/reference/bibliography.md#baker2001
[kramers1940]: ../../docs/reference/bibliography.md#kramers1940
[willems2019]: ../../docs/reference/bibliography.md#willems2019
<!-- bibliography-refs:end -->
