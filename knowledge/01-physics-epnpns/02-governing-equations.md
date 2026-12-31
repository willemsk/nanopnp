---
type: Physics
title: 2. Governing equations
description: "The Poisson weak form, with pointers to PHY-03 to PHY-09 for the equations, domains and boundaries."
tags:
- physics
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 2. Governing equations

`SPECIFICATION.md` §4.2 states the equations, their signs and their boundary conditions (PHY-03 to
PHY-09). This concept keeps the headings that other concepts link to, each with a pointer, and the
Poisson weak form, which §4 does not state.

### 2.1 Poisson

PHY-03 (thesis eq. 5.1, `eq:poisson`, [Willems (2021)][willems2021thesis]): solved over the whole
domain `Ω`, with piecewise permittivity. `ε_r,p = 20` is the default protein permittivity, a
calibration parameter reported as fitted (PHY-20, ruling 5; [Li et al. (2013)][li2013]);
`ε_r,m = 3.2` ([Gramse et al. (2013)][gramse2013], measured on DPPC and adopted for DPhPC); the
electrolyte's `ε_r,f(⟨c⟩)` is PHY-11's.

**Weak form** (ESI §1.4; thesis App. B §B.1, `epnpns_appendix.tex`), test function `ψ`, over `Ω = Ω_w + Ω_p + Ω_m`:

```
∫_Ω ∇ψ · (−D) dΩ + ∫_Γ ψ (D·n) dΓ = ∫_Ω ψ ρ_pore dΩ + ∫_Ω ψ ρ_ion dΩ ,    D = −ε_0 ε_r ∇φ
```

equivalently `∫_Ω ε_0 ε_r ∇ψ · ∇φ dΩ − ∫_Γ ψ (ε_0 ε_r ∇φ · n) dΓ = ∫_Ω ψ ρ_pore dΩ + ∫_Ω ψ ρ_ion dΩ`,
with `Γ_PE = Γ_w,c + Γ_w,t + Γ_m`. Dirichlet `φ = 0` on `Γ_w,c`, `φ = V_bias` on `Γ_w,t`, and zero
charge `n·D = 0` on `Γ_m`.

**Sign-convention note (`PHY-09`, resolved 2026-12-19):** the thesis and ESI wrote
`D_thesis = +ε_0 ε_r ∇φ` (giving `n·(D_s − D_f) = σ_s`), whereas `PHY-09` and the workbench display
metadata now use the standard SI electric displacement `D = ε_0 ε_r E = −ε_0 ε_r ∇φ` (giving
`n·(D_f − D_s) = σ_s` for `n` pointing from solid into electrolyte). The solver in
`src/nanopnp/physics/poisson.py` does not instantiate `D` and already assembles the standard weak
form directly (`∫_Ω ε_0 ε_r ∇ψ · ∇φ dΩ = ∫_Ω (ρ_pore + ρ_ion) ψ dΩ + ∫_wall σ_s ψ dS`).

### 2.2 Size-modified Nernst–Planck

PHY-04 states the flux, PHY-05 the steric flux vector and its sign (`β_i` enters the bracket with
`+`, and the bracket is negated), and PHY-06 the packing assertion (thesis eqs. 5.4 and 5.5,
`eq:sm-nernst-planck`, `eq:epnp-ns_steric_flux_vector`). Solved on `Ω_w` only. See
[Derivations of the ePNP-NS equations](derivations-of-the-epnpns-equations.md) for the asymmetric
steric free-energy derivation.

### 2.3 Navier–Stokes, variable density and viscosity

PHY-07 states the steady variable-density, variable-viscosity Navier–Stokes equations for a
diffusive electrolyte mixture ([Landau & Lifshitz (1987)][landau1987];
[Dreyer, Guhlke & Müller (2013)][dreyer2013]) using the standard Cauchy stress
`σ = −p I + η[∇u + (∇u)ᵀ]` and `ϱ(u·∇)u` inertia, not constant-density Navier–Stokes; PHY-08
states the body force `ρ_ion E` and why it carries no dielectric-gradient term (thesis eqs. 5.9 to
5.13). Solved on `Ω_w` only.

**Continuity and stress-sign note (`PHY-07`, resolved 2026-12-19):**
[Willems et al. (2020)][willems2020] cited the non-diffusive formulation of
[Axelsson et al. (2015)][axelsson2015] (`u·∇ϱ = 0` and `∇·u = 0`) with the negated stress
`−σ = p I − η[∇u + (∇u)ᵀ]`. In a diffusive electrolyte, exact mass conservation is `∇·(ϱu) = 0`,
under which conservative momentum advection `∇·(ϱu ⊗ u)` reduces identically to `ϱ(u·∇)u`
(already assembled by `src/nanopnp/physics/flow.py`, `src/nanopnp/post/forces.py`, and
`src/nanopnp_dev/mms.py` with the standard Cauchy stress `σ`). Since WP12.02 the program keeps the
mass by default wherever the flow and a varying density are solved (`RUL-12.02-3`), where the COMSOL
row keeps neither mass nor volume; `physics.density_continuity: false` keeps the volume. See
[Derivations of the ePNP-NS equations](derivations-of-the-epnpns-equations.md).

### 2.4 Domains and boundaries

`SPECIFICATION.md` §4.1.1 names the domains and boundaries, and its NOTE the reference geometry:
hemispherical reservoirs of 250 nm on each side and a DPhPC bilayer 2.8 nm thick. PHY-09 states the
boundary conditions (thesis App. B §B.1).

---

<!-- bibliography-refs:start -->
[axelsson2015]: ../../docs/reference/bibliography.md#axelsson2015
[dreyer2013]: ../../docs/reference/bibliography.md#dreyer2013
[gramse2013]: ../../docs/reference/bibliography.md#gramse2013
[landau1987]: ../../docs/reference/bibliography.md#landau1987
[li2013]: ../../docs/reference/bibliography.md#li2013
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
