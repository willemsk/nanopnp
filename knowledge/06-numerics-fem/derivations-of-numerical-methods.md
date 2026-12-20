---
type: Numerics
title: Derivations of numerical methods and analytic benchmarks
description: "Explicit symbolic derivations backing the numerical methods specification and Tier-2 analytic benchmarks: axisymmetric Stokes hoop-strain weak form, indicator vs reaction-flux equivalence, domain-form analyte force consistency identity, non-uniform Richardson extrapolation and GCI, nondimensional scaling and stabilisation bounds, and Tier-2 closed-form solutions."
tags:
- numerics
- fem
- verification
- derivation
sources:
- id: specification
  resource: SPECIFICATION.md
  title: Nanopnp Technical Specification (§6, §7.3)
generated:
  by: antigravity
  at: '2026-12-20T00:00:00Z'
verified:
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_axisymmetric_strain_rate_omits_hoop_component_and_stress_contraction_is_2x2
  at: '2026-12-20T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_reynolds_number_and_pspg_parameter_at_reference_scales
  at: '2026-12-20T00:00:00Z'
- by: process:tests/tier1/post/test_forces.py::test_num28_force_scale_is_eps_vt_squared_and_carries_no_length
  at: '2026-12-20T00:00:00Z'
---

## Derivations of numerical methods and analytic benchmarks

This note records explicit derivations backing `specification/06-numerics.md`,
`specification/07-verification/03-tier-2.md`, `knowledge/06-numerics-fem/`, and
`knowledge/08-validation-benchmarks/`. Algebraic and calculus identities were cross-checked
symbolically with `sympy` **[verified]**.

### 1. Axisymmetric Stokes weak form and the hoop-strain term (`NUM-04`–`NUM-06`)

Consider a swirl-free axisymmetric velocity field `u = (u_r(r, z), 0, u_z(r, z))` and test
function `v = (v_r(r, z), 0, v_z(r, z))` in cylindrical coordinates `(r, θ, z)` with pressure
`p(r, z)` and spatially varying dynamic viscosity `η(r, z)`. The full three-dimensional symmetric
rate-of-strain tensor `ε(u)` has components:

```
ε_rr = ∂_r u_r,    ε_zz = ∂_z u_z,    ε_rz = ε_zr = ½ (∂_z u_r + ∂_r u_z),    ε_θθ = u_r / r
```

and the cylindrical divergence is `d̂iv u = ∂_r u_r + u_r / r + ∂_z u_z`. The Newtonian Cauchy
stress tensor ([Landau & Lifshitz (1987)][landau1987]) is `T_H = −p I + 2η ε(u)`, giving
components:

```
T_{H,rr} = −p + 2η ε_rr,    T_{H,zz} = −p + 2η ε_zz
T_{H,rz} = 2η ε_rz,         T_{H,θθ} = −p + 2η u_r / r
```

In cylindrical coordinates the components of `∇·T_H` are:

```
(∇·T_H)_r = (1/r) ∂_r(r T_{H,rr}) − T_{H,θθ} / r + ∂_z T_{H,rz}
(∇·T_H)_z = (1/r) ∂_r(r T_{H,rz}) + ∂_z T_{H,zz}
```

Multiplying `−∇·T_H` by `v` and integrating over the meridian domain `Ω` with the cylindrical
Jacobian `r dr dz` (the azimuthal factor `2π` cancels from both sides) gives, by the product rule
and divergence theorem:

```
r (−∇·T_H)·v = [ 2η (ε_rr(u) ε_rr(v) + 2 ε_rz(u) ε_rz(v) + ε_zz(u) ε_zz(v))
                 + 2η u_r v_r / r² − p (∂_r v_r + v_r/r + ∂_z v_z) ] r
               − ∂_r [ r (T_{H,rr} v_r + T_{H,rz} v_z) ]
               − ∂_z [ r (T_{H,rz} v_r + T_{H,zz} v_z) ]
```

Here the `−p v_r / r` term arises directly from `T_{H,θθ} v_r / r` and combines with
`−p (∂_r v_r + ∂_z v_z)` into `−p d̂iv v`, while the viscous part of `T_{H,θθ} v_r / r` produces the
hoop-strain term `2η u_r v_r / r²`. Writing `ε̂(u)` for the in-plane 2×2 symmetric gradient
(omitting `ε_θθ`,
**[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_axisymmetric_strain_rate_omits_hoop_component_and_stress_contraction_is_2x2]**),
integration over `Ω` yields:

```
∫_Ω (−∇·T_H)·v r dr dz = ∫_Ω [ 2η ε̂(u):ε̂(v) + 2η u_r v_r / r² − p d̂iv v ] r dr dz
                         − ∮_{∂Ω} (T_H·n)·v r ds
```

This identity holds verbatim for spatially varying `η(r, z)`. When `η = η₀` is constant and
`d̂iv u = 0`, the radial strong-form operator reduces to:

```
(−∇·T_H)_r = ∂_r p − η₀ (∂²_r u_r + (1/r) ∂_r u_r − u_r / r² + ∂²_z u_r)
```

so the weak-form term `+2η u_r v_r / r²` is the exact variational counterpart of the strong-form
`−η₀ u_r / r²` contribution (`NUM-05`).

In the weighted Sobolev space `H¹_1(Ω)` with norm squared `∫_Ω (|w|² + |∇w|²) r dr dz`
([Mercier & Raugel (1982)][mercier1982]; [Bernardi, Dauge & Maday (1999)][bernardi1999]), the
radial velocity belongs to the subspace `V¹_1(Ω) = { w ∈ H¹_1(Ω) : ∫_Ω (w²/r²) r dr dz < ∞ }`,
which requires the essential condition `u_r = 0` on the axis `r = 0` so that the hoop-strain
integral `2η u_r v_r / r` remains integrable. For scalar fields (`φ`, `c_i`) and `u_z`, the
boundary weight `r` vanishes identically along `r = 0`, annihilating the axis boundary integral so
that `∂_r φ = ∂_r c_i = ∂_r u_z = 0` remain natural conditions (`NUM-06`).

### 2. Indicator vs variational reaction-flux current equivalence (`NUM-24`–`NUM-26`)

Let `Ω_w` denote the fluid domain, `Γ_cis` and `Γ_trans` the Dirichlet electrode caps, `Γ_wall` the
insulating walls with `J_i·n = 0`, and `Γ_axis` the symmetry axis (`r = 0`). Let `ψ` be a smooth
indicator equal to `1` on `Γ_cis` and `0` on `Γ_trans`. Under steady conservation `∇·J_i = 0`, the
cylindrical divergence theorem gives:

```
∫_{Ω_w} J_i·∇ψ r dr dz = ∮_{∂Ω_w} ψ (J_i·n) r ds − ∫_{Ω_w} ψ (∇·J_i) r dr dz
                       = ∫_{Γ_cis} (J_i·n) r ds
```

because `ψ = 0` on `Γ_trans`, `J_i·n = 0` on `Γ_wall`, and `r = 0` on `Γ_axis`. Here `n` is the
outward normal from `Ω_w`, so `∫_{Γ_cis} (J_i·n) r ds` is the species flux leaving through the cis
cap (trans → cis, along `+z`). Restoring the azimuthal factor `2π` once during
quantity-of-interest extraction (`NUM-27`) gives the physical current
`I_i = 2π F z_i ∫_{Ω_w} J_i·∇ψ r dr dz`.

At the discrete level ([Hughes et al. (2000)][hughes2000]), the assembled species residual
functional for any test function `w_h ∈ V_h` is:

```
R_i(w_h) = ∫_{Ω_w} J_{i,h}·∇w_h r dr dz + S_i(w_h)
```

where `S_i(w_h)` is the stabilisation form (`0` in mode `none`). The converged finite-element
solution satisfies `R_i(v_h) = 0` (up to Newton's stopping residual) for every free test function
`v_h ∈ V_{h,0}` vanishing on `Γ_cis ∪ Γ_trans`. Let `φ_cis ∈ V_h` be the discrete boundary
indicator equal to `1` on every `Γ_cis` degree of freedom and `0` elsewhere; `R_i(φ_cis)` is the
variational reaction flux (`NUM-25`). Because `ψ_h = 1` on `Γ_cis` and `ψ_h = 0` on `Γ_trans`, the
difference `ψ_h − φ_cis` belongs to `V_{h,0}`, whence:

```
R_i(ψ_h) − R_i(φ_cis) = R_i(ψ_h − φ_cis) ≈ 0
```

Four implementation properties follow directly from this identity:

1. **Section-band independence.** Any two indicators `ψ_1`, `ψ_2` equal to `1` on `Γ_cis` and `0`
   on `Γ_trans` satisfy `ψ_1 − ψ_2 ∈ V_{h,0}`, so their currents agree to the Newton residual as
   long as neither transition band touches an electrode cap (`RUL-8.24-2`).
2. **Stabilised modes.** `S_i(ψ_h)` must be added to the indicator integral (`NUM-24` NOTE) because
   the discrete conservation identity applies to the full assembled residual `R_i`, not to the bare
   flux integral alone.
3. **Fluid-only interpolation.** Interpolating `ψ_h` across the solid membrane smears non-zero
   values onto `Γ_trans` via elements sharing a corner vertex, so `ψ_h − φ_cis ∉ V_{h,0}` and the
   equivalence fails.
4. **Smooth transition profile.** The cubic smoothstep `S(t) = t²(3 − 2t)` on `t ∈ [0, 1]` satisfies
   `S(0) = 0`, `S(1) = 1`, and `S'(0) = S'(1) = 0`, giving a `C¹` indicator with no jump in `∇ψ` at
   the ends of the transition band.

### 3. Domain-form analyte force consistency identity (`NUM-28`–`NUM-29`)

Let `Ω_f` be the fluid region surrounding an embedded analyte body `B`, with internal boundary
`∂B` oriented by unit normal `n_B` pointing from the body into the fluid (so the outward normal
from `Ω_f` on `∂B` is `n_f = −n_B`) and outer boundary `∂Ω_ext`. For a smooth axial extension
`w = (0, w_z)` satisfying `w = e_z` on `∂B` and `w = 0` on `∂Ω_ext`, applying the divergence
theorem to any symmetric stress tensor `T` gives:

```
F_z = ∮_{∂B} (T·n_B)·e_z dS = −∮_{∂Ω_f} (T·n_f)·w dS
    = −∫_{Ω_f} ∇·(T·w) dV = −∫_{Ω_f} T : ∇w dV − ∫_{Ω_f} (∇·T)·w dV
```

Because `w_r = 0` everywhere, `(∇w)_rr = (∇w)_θθ = 0`, `(∇w)_zr = ∂_r w_z`, and
`(∇w)_zz = ∂_z w_z`. The hoop components of `T` are therefore contracted against zero, leaving no
`1/r` factor:

```
T : ∇w = T_rz ∂_r w_z + T_zz ∂_z w_z
```

For the Maxwell stress tensor `T_M = ε (E⊗E − ½|E|² I)`
([Landau, Lifshitz & Pitaevskii (1984)][landau1984]) with `E = −∇φ` and Gauss's law
`∇·(εE) = ρ_ion + ρ_pore`, the cylindrical divergence evaluates identically to:

```
∇·T_M = (ρ_ion + ρ_pore) E − ½|E|² ∇ε = f_ion + f_pore + f_KH
```

where `f_ion = ρ_ion E`, `f_pore = ρ_pore E`, and `f_KH = −½|E|² ∇ε` is the Korteweg–Helmholtz
dielectric-gradient force density. Substituting into the domain identity gives the exact
electromagnetic split component:

```
F^em = −∫_{Ω_f} T_M : ∇w dV − ∫_{Ω_f} (f_ion + f_KH + f_pore)·w dV
```

For the hydrodynamic Cauchy stress `T_H = −p I + η (∇u + ∇uᵀ)`, the momentum balance
`Re ϱ (u·∇)u − ∇·T_H = f` implies `∇·T_H = −f + Re ϱ (u·∇)u`, yielding:

```
F^hd = −∫_{Ω_f} T_H : ∇w dV + ∫_{Ω_f} f·w dV − Re ∫_{Ω_f} ϱ (u·∇)u·w dV
```

Adding the two contributions gives:

```
F^em + F^hd = −∫_{Ω_f} (T_M + T_H) : ∇w dV + ∫_{Ω_f} (f − f_ion − f_KH − f_pore)·w dV
              − Re ∫_{Ω_f} ϱ (u·∇)u·w dV
```

When `f = f_ion` (`PHY-23` validated default), `ρ_pore = 0` in the fluid, and `Re = 0`, the true
force differs from the bare printed form `F_printed = −∫_{Ω_f} (T_M + T_H) : ∇w dV` by exactly:

```
F_true − F_printed = −∫_{Ω_f} f_KH·w dV = +∫_{Ω_f} ½|E|² ∇ε·w dV
```

which `post/forces.py` reports as `dielectric_gradient_N`.

With NUM-09 pressure scale `p₀ = ε V_T² / L₀²` and area scale `L₀²`, the reference force scale is
`F₀ = p₀ L₀² = ε V_T² = 4.5677 × 10⁻¹³ N` (at `T = 298.15 K`, `ε_r = 78.15`), independent of `L₀`
**[tested: tests/tier1/post/test_forces.py::test_num28_force_scale_is_eps_vt_squared_and_carries_no_length]**.
NUM-29's `0.1 pN` route tolerance equals `0.219 F₀`.

### 4. Non-uniform Richardson extrapolation and Grid Convergence Index (`NUM-32`)

Consider three meshes ordered coarse to fine with representative 2D mesh sizes
`h_k = N_k^(−1/2)` (`h₁ > h₂ > h₃`), where `N_k` is the triangle count, and refinement ratios
`r₂₁ = h₁ / h₂ > 1` and `r₃₂ = h₂ / h₃ > 1`. Assuming an asymptotic expansion
`f_k = F + C h_k^p` of unknown limit `F`, constant `C`, and apparent order `p`:

```
f₂ − f₁ = C (h₂^p − h₁^p) = −C h₂^p (r₂₁^p − 1)
f₃ − f₂ = C (h₃^p − h₂^p) = −C h₃^p (r₃₂^p − 1)
```

Taking the ratio eliminates `C` and yields the nonlinear equation solved by Brent's method in
`post/mesh_error.py`:

```
(f₂ − f₁) / (f₃ − f₂) = (h₂ / h₃)^p (r₂₁^p − 1) / (r₃₂^p − 1)
                      = r₃₂^p (r₂₁^p − 1) / (r₃₂^p − 1)
```

where the two differences must share a sign (`(f₂ − f₁)(f₃ − f₂) > 0`). Eliminating `C h₃^p` from
`f₃ − F` gives the generalised Richardson limit:

```
F = f₃ + (f₃ − f₂) / (r₃₂^p − 1)
```

This matches [Celik et al. (2008)][celik2008], noting the reversed index convention: our
coarse-to-fine triple `(1, 2, 3)` corresponds to Celik's fine-to-coarse `(3, 2, 1)`, so our
`(r₂₁, r₃₂)` maps to Celik's `(r₃₂, r₂₁)`. The error bar multiplies the estimate
`δ = max(|f₁ − F|, max_k |f₁ − f_k|)` by the Grid Convergence Index safety factors of
[Roache (1994)][roache1994] and [Celik et al. (2008)][celik2008]: `1.25` for an asymptotic ladder
(at least two consistent triples with `p` in `[0.5, 2q + 0.5]` and spread at most `0.5`, where `q`
is the highest field polynomial order) and `3.0` otherwise (including three-mesh ladders).

### 5. Nondimensional scaling, cell Péclet number, and stabilisation bounds (`NUM-09`, `NUM-12`, `NUM-14`)

At `T = 298.15 K`, `ε_r = 78.15`, `η₀ = 0.8904 mPa·s`, `ϱ₀ = 997.05 kg m⁻³`,
`D₀ = 1.334 × 10⁻⁹ m² s⁻¹`, and `L₀ = 1 nm`:

- **Thermal voltage and Slotboom spread.** `V_T = RT/F = 25.693 mV`, so `±200 mV` spans
  `φ̃ = ±7.784`. The exponential Slotboom transformation ([Slotboom (1973)][slotboom1973]) scales
  the flux diffusivity by `exp(∓z_i φ̃)`, producing a coefficient spread across one solve of
  `exp(2 |φ̃|) = 5.77 × 10⁶` (rejected in `NUM-02`).
- **Péclet and Reynolds numbers.** `Pe = ε V_T² / (η D₀) = 0.385` (`η = 0.890 mPa·s`; `0.3845` at
  `0.8904 mPa·s`, compared with `0.34` at `20 °C` where `η = 1.00 mPa·s`). The reference Reynolds
  number `Re = ϱ₀ u₀ L₀ / η₀ = ϱ₀ ε V_T² / η₀² = 5.74 × 10⁻⁴` is independent of `L₀`
  **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_reynolds_number_and_pspg_parameter_at_reference_scales]**.
- **Debye lengths.** From `λ_D = √(ε RT / (2 F² c₀))`, a 1:1 salt at `298.15 K` and `ε_r = 78.15`
  gives `λ_D = 1.357, 0.3035, 0.1752, 0.1357 nm` at `0.05, 1, 3, 5 M`. The `NUM-30` first-layer
  target `min(0.05 nm, λ_D/5)` crosses over at `c₀ = 1.474 M`.

**SUPG artificial diffusivity.** With element wind `b̃_i`, diffusivity `D̃_i`, element size `h_K`,
and cell Péclet number `Pe_K = ‖b̃_i‖ h_K / (2 D̃_i)`, the streamline parameter
([Brooks & Hughes (1982)][brooks1982]; [Chaudhry et al. (2014)][chaudhry2014]) is
`τ_i = (h_K / (2‖b̃_i‖)) min(Pe_K, 1)`. Below unit Péclet, `τ_i = h_K² / (4 D̃_i)`, so the ratio of
streamline artificial diffusivity to physical diffusivity is identically:

```
τ_i ‖b̃_i‖² / D̃_i = ( ‖b̃_i‖ h_K / (2 D̃_i) )² = Pe_K²
```

**Crosswind Cauchy–Schwarz bound.** For the Do Carmo–Galeão type crosswind term
([Galeão & Dutra do Carmo (1988)][galeao1988]; [Dutra do Carmo & Galeão (1991)][docarmo1991]),
`ν_K = max(0, C_cw h_K |R̃_i| / (2 ‖∇c̃_i‖) − D̃_i)` with approximate residual
`R̃_i = b̃_i·∇c̃_i − s̃_i`. When `s̃_i = 0`, Cauchy–Schwarz gives `|R̃_i| ≤ ‖b̃_i‖ ‖∇c̃_i‖`, whence:

```
ν_K ≤ D̃_i max(0, C_cw Pe_K − 1)
```

which vanishes identically whenever `C_cw Pe_K ≤ 1`.

**Approximate-residual identity.** In the flux convention `J̃_i = −(D̃_i ∇c̃_i + b̃_i c̃_i)`, an exact
solution with source `s̃_i` satisfies `∇·J̃_i = s̃_i`, or equivalently
`−∇·(D̃_i ∇c̃_i + b̃_i c̃_i) = s̃_i` (note that `src/nanopnp/validation/mms.py` defines the source
passed to the solver with opposite sign convention `s_mms = −∇·J̃_i = ∇·(D̃_i ∇c̃_i + b̃_i c̃_i)` and
`coupled.py` enters `−s_mms` into the residual). Expanding the product rule in the solver's
`s_mms` convention gives:

```
R̃_i = b̃_i·∇c̃_i − s_mms = −∇·(D̃_i ∇c̃_i) − c̃_i (∇·b̃_i)
```

Thus, on the exact solution, the approximate residual balances both the dropped diffusive
divergence and the wind-divergence term `−c̃_i (∇·b̃_i)` (not `+∇·(D̃_i ∇c̃_i)` alone).

### 6. Analytic Tier-2 verification benchmarks (`VER-19`, `VER-20`, `VER-21`, `VER-31`, `VER-59`, `VER-94`, `VER-100`)

**Stokes flow past a sphere (`VER-19`).** For a no-slip sphere of radius `a` held in a fluid of
viscosity `η` moving with far-field velocity `U e_z` (`R = √(r² + z²)`), the exact creeping-flow
solution ([Happel & Brenner (1983)][happel1983]) is:

```
u_r = −(3aU / 4) (zr / R³) + (3a³U / 4) (zr / R⁵)
u_z = U − (3aU / 4) (1/R + z²/R³) − (a³U / 4) (1/R³ − 3z²/R⁵)
p   = −(3ηaU / 2) (z / R³)
```

Direct differentiation confirms `∇·u = 0`, `−∇p + η ∇²u = 0`, `u = 0` at `R = a`, and the surface
traction integral `F_z = ∫₀^π (T_{H,rz} sin θ + T_{H,zz} cos θ) 2π a² sin θ dθ = 6πηaU`. For a
sphere inside a concentric rigid spherical container of radius `b` (`λ = a/b`), the drag correction
factor ([Happel & Brenner (1983)][happel1983]) is:

```
K(λ) = (1 − λ⁵) / (1 − (9/4)λ + (5/2)λ³ − (9/4)λ⁵ + λ⁶)
     = 1 + (9/4)λ + (81/16)λ² + O(λ³)
```

At `λ = 0.1` (`b = 10a`), `K(0.1) = 1.286`, a `+28.6 %` drag increase.

**Dielectric sphere in a uniform field (`VER-20`).** For a sphere of permittivity `ε_p` in a
uniform medium `ε_m` under an applied field `E₀ e_z`, setting `β = (ε_p − ε_m)/(ε_p + 2ε_m)` gives:

```
φ_in  = −E₀ z · 3ε_m / (ε_p + 2ε_m)
φ_out = −E₀ z (1 − β a³ / R³)
```

Both potentials satisfy `∇²φ = 0`, match continuously at `R = a`, satisfy
`ε_p ∂_R φ_in = ε_m ∂_R φ_out` at `R = a`, and yield an exactly zero net Maxwell stress integral
`∮_{∂B} (T_M·n_B)·e_z dS = 0` ([Landau, Lifshitz & Pitaevskii (1984)][landau1984]).

**Henry's function and Ohshima's approximation (`VER-21`).** In the low-`ζ` limit, the
electrophoretic mobility is `μ_e = (2εζ / (3η)) f(κa)` ([Henry (1931)][henry1931]), interpolating
between Hückel's `f(0) = 1` ([Hückel (1924)][huckel1924]) and Smoluchowski's `f(∞) = 3/2`
([Smoluchowski (1903)][smoluchowski1903]). [Ohshima (1994)][ohshima1994] gives the closed-form
approximation:

```
f(x) = 1 + 1 / ( 2 [ 1 + 2.5 / ( x (1 + 2 e^{−x}) ) ]³ )
```

which evaluates to `f(0.5) = 1.014` and `f(16.5) = 1.327` (`1 − f(16.5)/(3/2) = 11.5 %` below the
Smoluchowski limit).

**Planar and cylindrical Stern shells (`VER-31`, `VER-59`).** Across a planar charge-free Stern
layer of thickness `λ_S` and permittivity `ε` ([Stern (1924)][stern1924];
[Grahame (1947)][grahame1947]), the electric field is constant and `φ₀ = φ_d + σ_s λ_S / ε`. At
`0.1 M`, `ζ̃_d = 2` (`φ_d = 51.39 mV`, `σ_s = 0.04353 C m⁻²`), and `λ_S = 0.25 nm`, this yields
`φ₀ = 67.11 mV` (`+30.6 %` relative to `φ_d`, or a `23.4 %` share of `φ₀`). Across a charge-free
cylindrical shell `R − a ≤ r ≤ R` enclosing linear mobile charge density
`λ_enc = F Σ_i z_i ∫₀^{R−a} c_i 2πr dr` in an axially uniform region (`∂²φ/∂z² = 0`), radial
Laplace's equation `∂_r(r ∂_r φ) = 0` and Gauss's law `−2π r ε ∂_r φ = λ_enc` integrate to:

```
φ(R − a) − φ(R) = λ_enc ln(R / (R − a)) / (2π ε)
```

and at the geometric-mean radius `r_gm = √(R(R − a))`, `ln(R/r_gm) = ½ ln(R/(R − a))`, so
`φ(r_gm) = ½ [φ(R − a) + φ(R)]`.

**Conical pore resistance (`VER-94`).** For a circular cone of length `h` tapering linearly from
`r(0) = a` to `r(h) = b`, `r(z) = a + (b − a) z / h`, integrating the differential slice resistance
over the lumen gives:

```
R_cone = ∫₀^h dz / (σ π r(z)²) = h / (σ π a b)
```

Adding one-sided Hall access resistances `1/(4σa) + 1/(4σb)` ([Hall (1975)][hall1975]) yields
`G = σ [ h/(πab) + 1/(4a) + 1/(4b) ]⁻¹`.

**Exact Rice–Whitehead flow rate (`VER-100(a)`).** In NUM-09 dimensionless variables (`ũ_z` in
`u₀ = ε V_T² / (η L₀)`, `Ẽ` in `V_T / L₀`, `ζ̃` in `V_T`, and lengths `r`, `a`, `L`, `λ_D` in `L₀`,
where `ε/η` scales to `1`), integrating the linearised cylindrical electro-osmotic velocity profile
`ũ_z(r) = Ẽ ζ̃ [I₀(r/λ_D)/I₀(a/λ_D) − 1]` ([Rice & Whitehead (1965)][rice1965]) over `0 ≤ r ≤ a`,
`0 ≤ z ≤ L` using `d/dx [x I₁(x)] = x I₀(x)` gives:

```
∫₀^L ∫₀^a ũ_z(r) r dr dz = Ẽ ζ̃ L ( a λ_D I₁(a/λ_D) / I₀(a/λ_D) − a² / 2 )
```

(In dimensional variables, multiply the right-hand side by `ε/η`.)

**Exact coaxial Gouy–Chapman current (`VER-100(c)`).** On the annulus `a ≤ r ≤ b`, `0 ≤ z ≤ H`,
let `ψ(z) = 4 artanh(tanh(ζ̃/4) exp(−z/λ_D))` be the planar 1:1 Gouy–Chapman profile
([Gouy (1910)][gouy1910]; [Chapman (1913)][chapman1913]) satisfying `ψ'' = λ_D⁻² sinh(ψ)` and
`ψ' = −(2/λ_D) sinh(ψ/2)`. Set `φ̃(r, z) = ψ(z) + V ln(r/b) / ln(a/b)` and
`c̃_i(z) = exp(−z_i ψ(z))` (`z_i = ±1`). Then:

- The axial flux vanishes identically everywhere:
  `J̃_{i,z} = −D̃_i (∂_z c̃_i + z_i c̃_i ∂_z φ̃) = −D̃_i (−z_i ψ' + z_i ψ') e^{−z_i ψ} = 0`.
- The radial potential is harmonic, so `∇²φ̃ = ψ'' = λ_D⁻² sinh(ψ)`, matching the mobile charge
  density `−(1/(2λ_D²)) Σ_i z_i c̃_i`.
- The radial flux is `J̃_{i,r} = −z_i D̃_i c̃_i(z) V / (r ln(a/b))`, which satisfies
  `(1/r) ∂_r(r J̃_{i,r}) = 0` identically.

For `ζ̃ ≠ 0` (when `ζ̃ = 0`, `ψ ≡ 0` and the final expression gives `H` directly), using
`e^{−z_i ψ} − 1 = −2 e^{−z_i ψ/2} sinh(z_i ψ/2) = −2 z_i e^{−z_i ψ/2} sinh(ψ/2)` (valid for
`z_i = ±1` and either sign of `ψ`) and `dz = −λ_D dψ / (2 sinh(ψ/2))`, the axial integral becomes:

```
∫₀^H e^{−z_i ψ(z)} dz = H + ∫_{ζ̃}^{ψ(H)} z_i λ_D e^{−z_i ψ/2} dψ
                      = H + 2λ_D ( e^{−z_i ζ̃/2} − e^{−z_i ψ(H)/2} )
```

Multiplying by the radial current density integrated around `r = a` yields the exact dimensionless
current:

```
Ĩ = (2π V / ln(a/b)) Σ_i z_i² D̃_i [ H + 2λ_D ( e^{−z_i ζ̃/2} − e^{−z_i ψ(H)/2} ) ]
```

At `1 M` (`λ_D = 0.3035 nm`), `a = 2 nm`, `b = 5 nm`, `H = 3 nm`, `ζ̃ = −2`, and `V = 1` (with
`D_Na⁰ = 1.334 × 10⁻⁹ m² s⁻¹`, `D_Cl⁰ = 2.032 × 10⁻⁹ m² s⁻¹`, `I₀ = F D₀ c₀ L₀`), this evaluates to
`I = −7.085779 × 10⁻⁹ A`.

---

<!-- bibliography-refs:start -->
[bernardi1999]: ../../docs/reference/bibliography.md#bernardi1999
[brooks1982]: ../../docs/reference/bibliography.md#brooks1982
[celik2008]: ../../docs/reference/bibliography.md#celik2008
[chapman1913]: ../../docs/reference/bibliography.md#chapman1913
[chaudhry2014]: ../../docs/reference/bibliography.md#chaudhry2014
[docarmo1991]: ../../docs/reference/bibliography.md#docarmo1991
[galeao1988]: ../../docs/reference/bibliography.md#galeao1988
[gouy1910]: ../../docs/reference/bibliography.md#gouy1910
[grahame1947]: ../../docs/reference/bibliography.md#grahame1947
[hall1975]: ../../docs/reference/bibliography.md#hall1975
[happel1983]: ../../docs/reference/bibliography.md#happel1983
[henry1931]: ../../docs/reference/bibliography.md#henry1931
[huckel1924]: ../../docs/reference/bibliography.md#huckel1924
[hughes2000]: ../../docs/reference/bibliography.md#hughes2000
[landau1984]: ../../docs/reference/bibliography.md#landau1984
[landau1987]: ../../docs/reference/bibliography.md#landau1987
[mercier1982]: ../../docs/reference/bibliography.md#mercier1982
[ohshima1994]: ../../docs/reference/bibliography.md#ohshima1994
[rice1965]: ../../docs/reference/bibliography.md#rice1965
[roache1994]: ../../docs/reference/bibliography.md#roache1994
[slotboom1973]: ../../docs/reference/bibliography.md#slotboom1973
[smoluchowski1903]: ../../docs/reference/bibliography.md#smoluchowski1903
[stern1924]: ../../docs/reference/bibliography.md#stern1924
<!-- bibliography-refs:end -->
