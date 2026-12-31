---
type: Physics
title: Derivations of the ePNP-NS equations
description: "Explicit symbolic derivations backing §4: asymmetric steric flux, Maxwell stress and dielectric decrement, variable-density Navier–Stokes, Planck liquid-junction potential, Gaussian azimuthal projection, erfc per-plane identity, and smoothstep dielectric bounds."
tags:
- physics
- derivation
sources:
- id: paper
  resource: https://doi.org/10.1039/D0NR03114C
  title: Willems et al., Nanoscale 12, 16775-16795 (2020)
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: antigravity
  at: '2026-12-19T00:00:00Z'
verified:
- by: process:tests/tier2/api/test_reversal_potential.py::test_ver95_reversal_potential_is_plancks_junction_plus_the_electrodes_term
  at: '2026-12-19T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_charge_kernel_z_marginal_and_erfc_cumulative
  at: '2026-12-19T00:00:00Z'
- by: process:tests/tier1/physics/test_knowledge_arithmetic.py::test_exclusion_shell_planar_chi_mean
  at: '2026-12-19T00:00:00Z'
---

## Derivations of the ePNP-NS equations

This note records explicit derivations for the equations of `SPECIFICATION.md` §4 where no single
paper supplies the exact form or notation used by `nanopnp`. Algebraic and calculus identities were
cross-checked symbolically with `sympy` **[verified]**.

### Asymmetric steric flux (`PHY-04`, `PHY-05`)

Start from the lattice-gas entropic free-energy density for ions of cubic effective diameters `a_i`
in a solvent of diameter `a_0` ([Bikerman (1942)][bikerman1942];
[Borukhov et al. (1997)][borukhov1997]; [Kilic et al. (2007)][kilic2007];
[Bazant et al. (2009)][bazant2009]; [Lu & Zhou (2011)][lu2011]). Write the total ion packing
fraction as `Φ = Σ_j N_A a_j³ c_j`, with molar volumes `v_i = N_A a_i³` and `v_0 = N_A a_0³`, and
local solvent concentration `c_0 = (1 − Φ)/v_0`:

```
f_ent / (RT) = Σ_i c_i ln(v_i c_i) + ((1 − Φ) / v_0) ln(1 − Φ)
```

Differentiating with respect to `c_i` (holding all other ion concentrations fixed) uses
`∂Φ/∂c_i = N_A a_i³` and `N_A a_i³ / v_0 = a_i³ / a_0³`:

```
μ_i^ent / (RT) = ∂(f_ent / (RT)) / ∂c_i
               = ln(v_i c_i) + 1 − (a_i³ / a_0³) [ln(1 − Φ) + 1]
```

The additive constants drop out of the spatial gradient:

```
∇μ_i^ent / (RT) = (1 / c_i) ∇c_i + β_i ,
where  β_i = (a_i³ / a_0³) · (Σ_j N_A a_j³ ∇c_j) / (1 − Φ)
```

Adding the electrostatic contribution `z_i F φ` gives the electrochemical potential
`μ_i^ec = μ_i^ent + z_i F φ` (distinct from ionic mobility `μ_i` in `SPECIFICATION.md` §4.1.2).
Substituting into the dilute-limit Onsager flux `J_i = −(D_i c_i / (RT)) ∇μ_i^ec + u c_i` uses the
infinite-dilution Nernst–Einstein relation `μ_i⁰ = D_i⁰ F / (RT)`, which `PHY-04` and `PHY-14`
replace at finite concentration by the independently conductivity-fitted `μ_i(⟨c⟩, d)` while
retaining `D_i(⟨c⟩, d)` on the diffusion and steric terms, yielding `PHY-04`'s sign convention:

```
J_i = −[ D_i ∇c_i + z_i μ_i c_i ∇φ + D_i β_i c_i − u c_i ]
```

The prefactor `a_i³ / a_0³` measures the number of solvent lattice sites displaced by one ion of
species `i` and reduces to `1` only in the equal-size limit `a_i = a_0` of
[Kilic et al. (2007)][kilic2007]. For the reference NaCl parameters (`a_i = 0.5 nm`,
`a_0 = 0.311 nm`, `N_A = 6.022 × 10²³ mol⁻¹`):

- `a_i³ / a_0³ = (0.5 / 0.311)³ = 4.1556` (rounds to `4.16`);
- `c_max,ion = 1 / (N_A a_i³) = 13.28 M` (rounds to `13.3 M`);
- `c_max,w = 1 / (N_A a_0³) = 55.20 M` (rounds to `55.2 M`).

### Maxwell stress, Korteweg–Helmholtz force, and dielectric decrement (`PHY-08`, `PHY-23`)

For an inhomogeneous dielectric with permittivity `ε(c, x) = ε_0 ε_r(c, x)` and electric field
`E = −∇φ` satisfying Gauss's law `∇·(ε E) = ρ_f`, the electrostatic Maxwell stress tensor is
([Landau, Lifshitz & Pitaevskii (1984)][landau1984]; [Zhao & Zhai (2013)][zhao2013]):

```
T = ε (E ⊗ E − ½ |E|² I)
```

Taking the divergence component-wise in Cartesian coordinates (and using the curl-free identity
`∂_j E_k = ∂_k E_j`):

```
(∇·T)_k = ∂_j(ε E_j) E_k + ε E_j ∂_j E_k − ½ (∂_k ε) |E|² − ε E_j ∂_k E_j
        = ρ_f E_k − ½ |∇φ|² ∂_k ε
```

Hence `∇·T = ρ_f E − ½ |∇φ|² ∇ε` identically (any electrostriction term `½ ∇[|E|² ϱ (∂ε/∂ϱ)_T]`
is a pure gradient and is absorbed into the modified pressure for incompressible flow).

The fixed-potential Legendre electrostatic free-energy density is
`g_el = −½ ε(c, x) |∇φ|² + (ρ_pore + F Σ_i z_i c_i) φ`
([Ben-Yaakov et al. (2011)][benyaakov2011]; [Zhao & Zhai (2013)][zhao2013]), whose variation with
respect to `φ` recovers `PHY-03`. Differentiating with respect to species concentration `c_i`
yields `∂g_el / ∂c_i = z_i F φ + μ_i^diel`, adding an excess molar chemical potential:

```
μ_i^diel = −½ |∇φ|² ∂ε / ∂c_i
```

(in `J mol⁻¹`), whose gradient enters the Nernst–Planck flux bracket as `+(D_i c_i / (RT)) ∇μ_i^diel`
(`PHY-23`, matching `src/nanopnp/physics/nernst_planck.py`). Because both terms descend from the
same free-energy functional `g_el`, enabling the Korteweg–Helmholtz body force `−½ |∇φ|² ∇ε`
without `μ_i^diel` (or vice versa) violates thermodynamic consistency.
With the smoothed dielectric blend `ε_r(r, z) = χ ε_p + (1 − χ) ε_r,f(⟨c⟩)` of `PHY-20`, the
product rule gives:

```
∇ε_r       = (1 − χ) ∇ε_r,f + (ε_p − ε_r,f) ∇χ + χ ∇ε_p
∂ε_r / ∂c_i = (1 − χ) ∂ε_r,f / ∂c_i
```

When a permittivity wall-distance fit is active (`PHY-23`), the fluid gradient expands by the full
chain rule `∇ε_r,f = Σ_i (∂ε_r,f / ∂c_i) ∇c_i + (∂ε_r,f / ∂d) ∇d`, with `∂ε_r,f / ∂d = 0` for
`willems2020_nacl` (`src/nanopnp/physics/flow.py`, `src/nanopnp/physics/nernst_planck.py`).

### Variable-density Navier–Stokes equations (`PHY-07`)

For a diffusive multicomponent electrolyte mixture of barycentric velocity `u` and variable mass
density `ϱ(⟨c⟩)`, steady total mass conservation is ([Landau & Lifshitz (1987)][landau1987], §1;
[Dreyer, Guhlke & Müller (2013)][dreyer2013], Eqs. 10, 54):

```
∇·(ϱ u) = ϱ ∇·u + u·∇ϱ = 0
```

Expanding the conservative momentum-advection divergence gives:

```
∇·(ϱ u ⊗ u) = ϱ (u·∇)u + u [∇·(ϱ u)]
```

Hence, whenever `∇·(ϱ u) = 0`, conservative momentum advection reduces identically to `ϱ (u·∇)u`
(matching `src/nanopnp/physics/flow.py`). Writing the momentum balance with the standard Newtonian
Cauchy stress tensor `σ = −p I + η[∇u + (∇u)ᵀ]` (neglecting the bulk-dilation term
`(ζ − 2/3 η)(∇·u) I = −(ζ − 2/3 η)(u·∇ϱ/ϱ) I`; [Landau & Lifshitz (1987)][landau1987], §§15, 58;
[Dreyer, Guhlke & Müller (2013)][dreyer2013], Eq. 32) yields:

```
ϱ (u·∇)u − ∇·σ = f
```

In contrast, the non-diffusive variable-density incompressible system of
[Axelsson et al. (2015)][axelsson2015] imposes `u·∇ϱ = 0` alongside `∇·u = 0` (which is
overdetermined in a diffusive electrolyte where `ϱ` depends on spatially varying ion
concentrations rather than being purely advected by `u`). By default the
continuity row is mass conservation, `ϱ ∇·u + u·∇ϱ = 0`, so that the reduction above holds as solved
(`RUL-12.02-3`). Under `physics.density_continuity: false`, a deviation from the default, omitting
`u·∇ϱ` from the continuity row leaves the discrepancy `u(u·∇ϱ)` between `∇·(ϱ u ⊗ u)` and
`ϱ (u·∇)u`.

### Planck liquid-junction potential and Ag/AgCl electrode offset (`PHY-09`)

Consider an uncharged pore separating two reservoirs of a symmetric 1:1 salt at bulk concentrations
`c_cis` and `c_trans`, with thin double layers (`λ_D ≪ a`), zero flow (`u = 0`), no steric flux
(`β_i = 0`), constant infinite-dilution diffusivities `D_+⁰`, `D_-⁰`, and `μ_i⁰ = D_i⁰ / V_T`.
Under local electroneutrality `c_+ = c_- = c(z)`, zero ionic current `I = F(J_+ − J_-) = 0`
requires `J_+ = J_-`:

```
−D_+⁰ (dc/dz + (c / V_T) dφ/dz) = −D_-⁰ (dc/dz − (c / V_T) dφ/dz)
```

Solving for `dφ/dz` yields the diffusion-potential gradient of [Planck (1890)][planck1890]:

```
dφ/dz = −t V_T (1/c) dc/dz ,    t = (D_+⁰ − D_-⁰) / (D_+⁰ + D_-⁰) = t_+⁰ − t_-⁰
```

where `t` is the difference of the infinite-dilution cation and anion transport numbers (distinct
from the single-ion transport number `t_Na⁰` tabulated in `PHY-12`). Integrating from *cis* to
*trans* gives the liquid-junction potential
`E_j = φ_S,trans − φ_S,cis = −t V_T ln(c_trans / c_cis)`.

For two Ag/AgCl electrodes reversible to chloride (`AgCl + e⁻ ⇌ Ag + Cl⁻`), the Nernst equation
gives `φ_M − φ_S = E° − V_T ln(c_Cl / c°)` (taking concentrations for activities). With the *cis*
metal grounded (`φ_M,cis = 0`) and the *trans* metal at `φ_M,trans = V_bias`, `E°` and `c°` cancel:

```
φ_S,trans − φ_S,cis = V_bias + V_T ln(c_Cl,trans / c_Cl,cis)
```

The current vanishes when `φ_S,trans − φ_S,cis = E_j`, giving:

```
E_rev = E_j − V_T ln(c_Cl,trans / c_Cl,cis) = −(1 + t) V_T ln(c_trans / c_cis)
```

For NaCl (`D_Na⁰ = 1.334 × 10⁻⁹ m² s⁻¹`, `D_Cl⁰ = 2.032 × 10⁻⁹ m² s⁻¹`, `T = 298.15 K`,
`V_T = 25.6926 mV`) at `c_cis = 1 M` and `c_trans = 3 M`: `t = −0.207368`,
`E_j = +5.8532 mV`, and `E_rev = −22.3730 mV`. **[tested: tests/tier2/api/test_reversal_potential.py::test_ver95_reversal_potential_is_plancks_junction_plus_the_electrodes_term]**

### 3D-to-axisymmetric Gaussian azimuthal kernel (`PHY-16` step 5)

A normalised 3D Cartesian Gaussian centred at `(r_i, θ_i, z_i)` with width `w_i` is

```
ρ_i(x) = q_i e π^(−3/2) w_i^(−3) exp(−|x − x_i|² / w_i²)
```

Expanding the squared distance in cylindrical coordinates gives
`|x − x_i|² = (r − r_i)² + (z − z_i)² + 2 r r_i [1 − cos(θ − θ_i)]`. Averaging over the azimuthal
angle `θ ∈ [0, 2π)` yields

```
ρ̄_i(r, z) = q_i e π^(−3/2) w_i^(−3) exp(−((r − r_i)² + (z − z_i)²)/w_i²)
             · e^(−α) · (1/(2π)) ∫₀^{2π} exp(α cos φ) dφ ,    α = 2 r r_i / w_i²
```

The integral is the modified Bessel function `I₀(α)`, so `e^(−α) I₀(α) = Ĩ₀(α)` (the
exponentially scaled Bessel function `i0e`):

```
ρ̄_i(r, z) = q_i e π^(−3/2) w_i^(−3) exp(−((r − r_i)² + (z − z_i)²)/w_i²) · Ĩ₀(2 r r_i / w_i²)
```

Because `0 < Ĩ₀(α) ≤ 1` for all `α ≥ 0`, the expression avoids exponential overflow even when
`α ~ 10⁶`. Lattice trapezoid accuracy, the on-axis `h²/(6w²)` end correction, and the
pointwise difference against the reference's 2D Gaussian construction are measured in
[`03-fixed-charge-pipeline.md`](../04-clya-geometry-and-charge/03-fixed-charge-pipeline.md#33-the-closed-form-kernel-on-the-0005-nm-lattice).

### Gaussian-smoothed per-plane cumulative identity (`PHY-19`)

Integrating `2π r ρ̄_i(r, z)` over `r ∈ [0, ∞)` integrates the 3D Gaussian over the transverse
`(x, y)` plane, preserving its exact `z`-marginal:

```
∫₀^∞ 2π r ρ̄_i(r, z) dr = q_i e · (w_i √π)^(−1) exp(−(z − z_i)² / w_i²)
```

That marginal is the density of `Z = z_i + (w_i / √2) G₁`, where `G₁ ~ N(0, 1)`. The per-plane
weight `W(z; p, s) = ½ erfc((z − p)/s)` equals the probability `P(z + (s / √2) G₂ < p)` for an
independent `G₂ ~ N(0, 1)`. Averaging `W(Z; p, s)` over `Z` therefore adds the variances of the
two independent Gaussians:

```
∫_{−∞}^{∞} W(z; p, s) · (w_i √π)^(−1) exp(−(z − z_i)² / w_i²) dz
  = P(z_i + √((s² + w_i²)/2) · G < p)
  = ½ erfc((z_i − p) / √(s² + w_i²))
```

Multiplying by `q_i e` gives the closed-form per-atom contribution below plane `p` used by
`PHY-19`'s producer-path check. **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_charge_kernel_z_marginal_and_erfc_cumulative]**

### Smoothstep dielectric transition bounds (`PHY-20`)

The derived solid fraction uses the cubic Hermite smoothstep `S(x) = 3x² − 2x³` on `[0, 1]`
(`0` for `x ≤ 0`, `1` for `x ≥ 1`) with `χ(s) = S(s/δ + ½)`, where `s` is signed distance to the
protein interface (positive inside the protein, negative into the water/exclusion shell).

- **Planar exclusion-shell mean.** A planar shell occupies `s ∈ [−a, 0]`. For `a ≥ δ/2`, `χ` is
  non-zero only on `[−δ/2, 0]`; substituting `x = s/δ + ½ ∈ [0, ½]` gives:

  ```
  ⟨χ⟩ = (1/a) ∫_{−δ/2}^{0} S(s/δ + ½) ds
      = (δ/a) ∫₀^{1/2} (3x² − 2x³) dx
      = (δ/a) [x³ − ½ x⁴]₀^{1/2}
      = 3δ / (32a)
  ```

  **[tested: tests/tier1/physics/test_knowledge_arithmetic.py::test_exclusion_shell_planar_chi_mean]**

- **Bilinear interpolation bound.** For a `C¹` function `g` whose first derivative is `M`-Lipschitz
  (`ess sup |g''| ≤ M`), the 1D linear-interpolation error on spacing `h` is at most `(h² / 8) M`
  (including across the `s = ±δ/2` knots where `S''` jumps). On `[0, 1]`, `S''(x) = 6 − 12x`, so
  `max|S''| = 6` and `ess sup |χ''(s)| = 6 / δ²`. Along a straight interface inclined at angle `θ`
  to the grid, `|∂_rr χ| + |∂_zz χ| = (cos²θ + sin²θ) |χ''| = |χ''|`, yielding the 2D bilinear error
  bound:

  ```
  |χ − I_h χ| ≤ (h² / 8) · (6 / δ²) = 0.75 (h / δ)²
  ```

  At the `PHY-20` sampling spacing `h = δ/20`, this evaluates to `0.75 / 400 = 1.875 × 10⁻³`
  (`1.9 × 10⁻³`).

---

<!-- bibliography-refs:start -->
[axelsson2015]: ../../docs/reference/bibliography.md#axelsson2015
[bazant2009]: ../../docs/reference/bibliography.md#bazant2009
[benyaakov2011]: ../../docs/reference/bibliography.md#benyaakov2011
[bikerman1942]: ../../docs/reference/bibliography.md#bikerman1942
[borukhov1997]: ../../docs/reference/bibliography.md#borukhov1997
[dreyer2013]: ../../docs/reference/bibliography.md#dreyer2013
[kilic2007]: ../../docs/reference/bibliography.md#kilic2007
[landau1984]: ../../docs/reference/bibliography.md#landau1984
[landau1987]: ../../docs/reference/bibliography.md#landau1987
[lu2011]: ../../docs/reference/bibliography.md#lu2011
[planck1890]: ../../docs/reference/bibliography.md#planck1890
[zhao2013]: ../../docs/reference/bibliography.md#zhao2013
<!-- bibliography-refs:end -->
