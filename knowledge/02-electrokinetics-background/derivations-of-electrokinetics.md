---
type: Background
title: Derivations of classical electrokinetics results
description: "Explicit symbolic derivations backing the electrokinetics background notes: Gouy–Chapman and Grahame relation, Debye–Falkenhagen charging time, non-integrability of zero-flux ePNP, constant-charge cylindrical electro-osmosis, Hall access resistance and hemispherical spreading, and GHK vs Planck reversal potentials."
tags:
- electrokinetics
- background
- derivation
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: antigravity
  at: '2026-12-19T00:00:00Z'
verified:
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms
  at: '2026-12-19T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_reynolds_number_and_pspg_parameter_at_reference_scales
  at: '2026-12-19T00:00:00Z'
---

## Derivations of classical electrokinetics results

This note records explicit derivations backing the background notes in
`knowledge/02-electrokinetics-background/`. Algebraic and calculus identities were cross-checked
symbolically with `sympy` **[verified]**.

### Planar Gouy–Chapman profile and Grahame equation

Consider a planar charged wall at `x = 0` facing a semi-infinite symmetric `z:z` electrolyte
(`x > 0`) of bulk molar concentration `c₀` (in `mol m⁻³` in SI; `1000 × c_M` for molarity in `M`),
permittivity `ε = ε₀ ε_r`, and temperature `T`. Under Boltzmann statistics, the 1D
Poisson–Boltzmann equation ([Gouy (1910)][gouy1910]; [Chapman (1913)][chapman1913]) is:

```
d²ψ/dx² = (2 z e N_A c₀ / ε) sinh(z e ψ / (k_B T))
```

Multiplying both sides by `2 (dψ/dx)` and integrating from the bulk (`x → ∞`, where `ψ → 0` and
`dψ/dx → 0`) to any position `x` yields:

```
(dψ/dx)² = (4 k_B T N_A c₀ / ε) [cosh(z e ψ / (k_B T)) − 1]
         = (8 k_B T N_A c₀ / ε) sinh²(z e ψ / (2 k_B T))
```

Because `ψ(x)` decays monotonically towards zero into the electrolyte, `dψ/dx` carries the sign
opposite to `ψ`, so:

```
dψ/dx = −√(8 k_B T N_A c₀ / ε) sinh(z e ψ / (2 k_B T))
```

By Gauss's law with the normal pointing into the electrolyte, `+e_x`, at `x = 0` (assuming no field
inside the insulating wall), `σ_s = ε E·(+e_x) = −ε (dψ/dx)|_{x=0}`, which gives the Grahame equation
([Grahame (1947)][grahame1947]):

```
σ_s = √(8 ε k_B T N_A c₀) sinh(z e ψ₀ / (2 k_B T))
```

Expanding `sinh(u) ≈ u` for `|z e ψ₀| ≪ k_B T` and substituting the Debye length
`λ_D = √(ε k_B T / (2 z² e² N_A c₀))` recovers the linearised relation `σ_s = ε ψ₀ / λ_D`.
Integrating the first-order ODE directly also gives the Gouy–Chapman profile
`ψ(x) = (4 k_B T / (z e)) artanh(tanh(z e ψ₀ / (4 k_B T)) exp(−x / λ_D))`.
**[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms]**

### Linearised Debye–Falkenhagen double-layer charging timescale

Consider a dilute, symmetric binary electrolyte of equal diffusivity `D` between parallel blocking
electrodes at `x = ±L` with compact Stern layers of effective thickness `λ_S` and a suddenly
applied voltage `±V` ([Bazant, Thornton & Ajdari (2004)][bazant2004]). Linearising the coupled
Poisson–Nernst–Planck equations for small voltage (`|z e V| ≪ k_B T`) decouples the charge density
`ρ(x, t)` from the neutral salt concentration, yielding the Debye–Falkenhagen equation:

```
∂ρ/∂t = D (∂²ρ/∂x² − ρ / λ_D²)
```

with zero ionic flux at `x = ±L` and the Robin Stern-layer boundary condition
`φ ± λ_S (∂φ/∂x) = ±V` at `x = ±L`. Seeking odd-mode eigenfunctions `ρ ∝ sinh(kx) exp(−st)` with
`k² = λ_D⁻² − s/D` and defining the Debye time `τ_D = λ_D² / D`, the zero-flux and Stern-layer
boundary conditions yield the exact dispersion relation for the relaxation rate `s`:

```
s τ_D = (k⁻¹ tanh(kL) + λ_S) / (L + λ_S)
```

For thin double layers (`λ_D ≪ L`) and `s τ_D ≪ 1` (`k ≈ λ_D⁻¹`, `tanh(kL) ≈ 1`), the leading-order
reciprocal charging rate is:

```
τ_RC = τ_D (L + λ_S) / (λ_D + λ_S)
     ≈ (λ_D L / D) / (1 + λ_S / λ_D) = τ_c / (1 + δ)
```

where `τ_c = λ_D L / D = √(τ_D τ_L)` is the geometric mean of the Debye time `τ_D = λ_D² / D` and
the bulk diffusion time `τ_L = L² / D`, and `δ = λ_S / λ_D`. This expression is strictly positive
for all `L, λ_D, λ_S > 0`.

For the reference estimate `L = 10 nm`, `D = 2 nm² ns⁻¹`, `λ_D = 1 nm`, and `λ_S = 0.1 nm`:
- `τ_D = 0.50 ns`, `τ_c = 5.00 ns`, `τ_L = 50.0 ns`;
- `τ_RC = τ_D (L + λ_S)/(λ_D + λ_S) = 4.59 ns` (leading `τ_c/(1 + δ) = 4.55 ns`);
- the exact lowest root of the dispersion relation gives `τ = 1/s = 4.34 ns`.

By contrast, [Willems (2021)][willems2021thesis] (`eq:nanopores_relaxation_time`) writes the
subtractive form `τ ~ λ_D L/D − λ_D²/D − λ_D λ_S/D` (`= 4.45 ns` for those inputs). That form
agrees in order of magnitude only when `λ_D + λ_S ≪ L`, and turns unphysically negative whenever
`L < λ_D + λ_S`.

### Non-integrability of zero-flux ePNP when `D_i(⟨c⟩)/μ_i(⟨c⟩)` varies spatially

Setting `J_i = 0` and `u = 0` (with steric flux omitted) in the Nernst–Planck equation (`PHY-04`,
`PHY-14`) gives:

```
D_i(⟨c⟩) ∇c_i + z_i μ_i(⟨c⟩) c_i ∇φ = 0
```

Dividing by `D_i c_i` yields:

```
∇(ln c_i) = −z_i [μ_i(⟨c⟩) / D_i(⟨c⟩)] ∇φ
```

Taking the curl of both sides uses `∇ × ∇(ln c_i) = 0` and `∇ × ∇φ = 0`:

```
0 = −z_i ∇[μ_i(⟨c⟩) / D_i(⟨c⟩)] × ∇φ
```

Whenever `μ_i / D_i` varies with the unweighted mean concentration `⟨c⟩` (which happens in ePNP-NS
because `D_i(⟨c⟩)` and `μ_i(⟨c⟩)` are fitted independently; `PHY-14`), this condition fails in
general 2D and 3D pore geometries unless `∇⟨c⟩ ∥ ∇φ` everywhere. The expression
`c_i = c_{i0} exp(−z_i φ / (D_i/μ_i))` is therefore valid **only** when `D_i / μ_i` is spatially
constant (as at infinite dilution where `D_i / μ_i = V_T = k_B T / e`). Even in a 1D geometry where
`⟨c⟩` is a function of `φ` alone, exact integration yields a path integral:

```
ln(c_i / c_{i0}) = −z_i ∫₀^φ [μ_i(⟨c(φ')⟩) / D_i(⟨c(φ')⟩)] dφ'
```

not the local algebraic substitution `exp(−z_i φ / (D_i(⟨c⟩)/μ_i(⟨c⟩)))`. Consequently,
Poisson–Boltzmann is a distinct equilibrium model rather than ePNP at zero bias (`PHY-24`).

### Constant-`σ_s` cylindrical electro-osmotic flow rate

Consider a long, straight cylindrical pore of radius `a` carrying uniform wall surface charge
density `σ_s`, filled with a Newtonian electrolyte of constant viscosity `η` and permittivity `ε`
under a uniform axial electric field `E_z` and zero pressure gradient
([Rice & Whitehead (1965)][rice1965]).

In the Debye–Hückel (low-potential) limit, the equilibrium radial potential satisfies:

```
(1/r) d/dr (r dψ/dr) = κ² ψ ,   κ = 1 / λ_D
```

Regularity at `r = 0` and `ψ(a) = ψ₀` give `ψ(r) = ψ₀ I₀(κr) / I₀(κa)`, where `I_n` are modified
Bessel functions of the first kind.
**[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_gouy_chapman_and_debye_huckel_closed_forms]**

With the normal pointing into the electrolyte, `−e_r`, at `r = a` (electrolyte inside the pore),
Gauss's law gives `σ_s = ε E·(−e_r)`, that is:

```
σ_s = ε (dψ/dr)|_{r=a} = ε κ ψ₀ I₁(κa) / I₀(κa)
```

Using Poisson's equation `ρ_ion = −ε (1/r) d/dr (r dψ/dr)`, the axial Stokes balance
`η (1/r) d/dr (r du_z/dr) = −ρ_ion E_z` becomes:

```
η (1/r) d/dr (r du_z/dr) = ε E_z (1/r) d/dr (r dψ/dr)
```

Integrating twice with symmetry at `r = 0` and no-slip `u_z(a) = 0` gives:

```
u_z(r) = −(ε ψ₀ E_z / η) [1 − I₀(κr) / I₀(κa)]
```

The volumetric flow rate is `Q = ∫₀^a 2πr u_z(r) dr`. Applying the Bessel integral
`∫₀^a r I₀(κr) dr = (a/κ) I₁(κa)` and the recurrence `I₀(x) − I₂(x) = (2/x) I₁(x)` yields the
fixed-potential result:

```
Q = −(π a² ε ψ₀ E_z / η) [1 − 2 I₁(κa) / (κa I₀(κa))]
  = −(π a² ε ψ₀ E_z / η) I₂(κa) / I₀(κa)
```

Eliminating `ψ₀` in favour of the constant surface charge density `σ_s` via
`ε ψ₀ = σ_s I₀(κa) / (κ I₁(κa))` yields:

```
Q = −(π a² / (η κ)) H(κa) E_z σ_s ,   H(x) = I₂(x) / I₁(x)
```

Both asymptotic limits match physical expectations:
- **Thin EDL (`κa ≫ 1`):** `I₂(x)/I₁(x) → 1`, and the velocity outside the double layer reduces to
  the Helmholtz–Smoluchowski slip `u_slip = −(ε ψ₀ / η) E_z` ([Helmholtz (1879)][helmholtz1879];
  [Smoluchowski (1903)][smoluchowski1903]), with `σ_s ≈ ε κ ψ₀`.
- **Thick EDL (`κa → 0`):** expanding `I₂(x) ∼ x²/8` and `I₁(x) ∼ x/2` gives `H(x) ∼ x/4`, so
  `Q → −π a³ E_z σ_s / (4 η)`. This equals Poiseuille flow `Q = π a⁴ f_z / (8 η)` driven by the
  uniform neutralising counterion body force `f_z = ρ_ion E_z = −(2 σ_s / a) E_z` (since
  `π a² ρ_ion = −2π a σ_s`).

### Hall (1975) access resistance and hemispherical spreading

Consider a circular aperture of radius `a = d/2` held at potential `φ₀` in a thin insulating wall at
`z = 0`, opening into a semi-infinite reservoir (`z > 0`) of uniform conductivity `σ` with `φ → 0`
at infinity ([Hall (1975)][hall1975]). Introduce oblate spheroidal coordinates `(ξ, η)` with
`ξ ≥ 0` and `0 ≤ η ≤ π/2`:

```
r = a cosh ξ sin η ,   z = a sinh ξ cos η
```

Here `ξ = 0` is the disc (`z = 0, r ≤ a`) and `η = π/2` is the insulating wall (`z = 0, r > a`).
Because the potential depends only on `ξ`, Laplace's equation reduces to:

```
d/dξ (cosh ξ dφ/dξ) = 0
```

Integrating with `φ(0) = φ₀` and `φ(∞) = 0` (using `∫₀^∞ sech(ξ) dξ = π/2`) yields:

```
φ(ξ) = φ₀ [1 − (2/π) arctan(sinh ξ)]
```

On the disc (`ξ = 0`), `z ≈ a ξ cos η` and `cos η = √(1 − r²/a²)`, so the normal electric field is
`−∂φ/∂z|_{z=0} = (2 φ₀ / π) (a² − r²)⁻¹/²`. Integrating the current density over the disc gives:

```
I = ∫₀^a σ [2 φ₀ / (π √(a² − r²))] 2πr dr
  = 4 σ a φ₀ = 2 σ d φ₀
```

Hence the one-sided access resistance is `R_access = φ₀ / I = 1/(4 σ a) = 1/(2 σ d)`, and the
two-sided access resistance is `2 R_access = 1/(σ d)`.

Along the symmetry axis (`r = 0`, where `η = 0` and `sinh ξ = z/a`), using
`π/2 − arctan(z/a) = arctan(a/z)` gives:

```
φ(z)   = (2 φ₀ / π) arctan(a / z)
E_z(z) = −dφ/dz = (2 φ₀ / π) a / (z² + a²)
```

In the far field (`z ≫ a`), substituting `φ₀ = I / (4 σ a)` yields:

```
φ(z)   ∼ I / (2π σ z)
E_z(z) ∼ I / (σ · 2π z²)
```

The spreading area outside the pore is therefore the **hemisphere** `S(z) = 2π z²`, not `π z²`.
This also reconciles with the series conductance expression `I = ΔV σ 2π d_c`, where
`d_c = (1/(2π)) (4L/(π d²) + 1/d)⁻¹`, because `φ(z) = I / (2π σ z) = ΔV d_c / z`.

### Goldman–Hodgkin–Katz vs Planck reversal potential

For a symmetric 1:1 salt separating cis (`c_cis`, grounded) and trans (`c_trans = r c_cis`)
reservoirs, let `p = P_+ / P_-` be the cation-to-anion permeability ratio and `V_T = k_B T / e =
R T / F`. Under the constant-field approximation ([Goldman (1943)][goldman1943];
[Hodgkin & Katz (1949)][hodgkin1949]), the zero-current membrane potential (trans minus cis,
excluding Ag/AgCl electrode offsets) is:

```
V_GHK = V_T ln((p + r) / (p r + 1))
```

Under local electroneutrality with `p = D_+⁰ / D_-⁰`, the Planck liquid-junction potential
([Planck (1890)][planck1890]; derived in
[`knowledge/01-physics-epnpns/derivations-of-the-epnpns-equations.md`](../01-physics-epnpns/derivations-of-the-epnpns-equations.md))
in the same trans-minus-cis convention is:

```
V_Planck = [(1 − p) / (1 + p)] V_T ln r = −t V_T ln r ,   t = (D_+⁰ − D_-⁰) / (D_+⁰ + D_-⁰)
```

For NaCl (`p < 1` because Cl⁻ diffuses faster than Na⁺), `t < 0`, so at `r > 1` with cis grounded
the trans reservoir floats positive relative to cis (`+5.853 mV` at `r = 3`; adding the Ag/AgCl
electrode term `−V_T ln r = −28.226 mV` yields `E_rev = −(1 + t) V_T ln r = −22.373 mV` in
`PHY-09`).

Expanding `V_GHK − V_Planck` in powers of `(r − 1)` around `r = 1` shows that both the `O(r − 1)`
and `O((r − 1)²)` terms vanish identically; the two models diverge at `O((r − 1)³)`. For NaCl
(`p = D_Na⁰ / D_Cl⁰ = 1.334 / 2.032`, `V_T = 25.693 mV`) at `r = 3`:
- `V_GHK = +5.347 mV`
- `V_Planck = +5.853 mV`

This ~9% difference arises solely from replacing electroneutrality with a constant electric field,
before electro-osmotic advection or finite-concentration departures from Nernst–Einstein are
included.

For the Reynolds-number order-of-magnitude check quoted in
[`05-electrophoresis-and-the-force-on-a.md`](05-electrophoresis-and-the-force-on-a.md), taking
`ϱ = 997 kg m⁻³`, `η = 0.89 mPa s`, `L = 5 nm`, and `u = 0.1 m s⁻¹` gives
`Re = ϱ u L / η = 5.6 × 10⁻⁴` **[verified]**. In mesh units (`L₀ = 1 nm`, `u₀ = 0.513 m s⁻¹`,
`ϱ₀ = 997 kg m⁻³`, `η₀ = 0.8904 mPa s`) the reference-scale value is `Re = ϱ₀ u₀ L₀ / η₀ = 5.74 × 10⁻⁴`
**[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_reynolds_number_and_pspg_parameter_at_reference_scales]**.

<!-- bibliography-refs:start -->
[bazant2004]: ../../docs/reference/bibliography.md#bazant2004
[chapman1913]: ../../docs/reference/bibliography.md#chapman1913
[goldman1943]: ../../docs/reference/bibliography.md#goldman1943
[gouy1910]: ../../docs/reference/bibliography.md#gouy1910
[grahame1947]: ../../docs/reference/bibliography.md#grahame1947
[hall1975]: ../../docs/reference/bibliography.md#hall1975
[helmholtz1879]: ../../docs/reference/bibliography.md#helmholtz1879
[hodgkin1949]: ../../docs/reference/bibliography.md#hodgkin1949
[planck1890]: ../../docs/reference/bibliography.md#planck1890
[rice1965]: ../../docs/reference/bibliography.md#rice1965
[smoluchowski1903]: ../../docs/reference/bibliography.md#smoluchowski1903
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
