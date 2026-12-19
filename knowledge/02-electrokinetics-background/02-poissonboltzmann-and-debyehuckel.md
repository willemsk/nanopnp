---
type: Background
title: 2. Poisson–Boltzmann and Debye–Hückel
description: "The Poisson-Boltzmann equation, its APBS normalised form, the Debye-Hückel linearisation and its validity, and the electrostatic energy."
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

## 2. Poisson–Boltzmann and Debye–Hückel

```
laplacian(phi) = -(1/(eps0*eps_r)) * sum_i [ N_A*c_i0*z_i*e*exp(-z_i*e*phi/(kB*T)) ]
```

[`eq:nanopores_pbe`] **[verified][^thesis]** ([Gouy (1910)][gouy1910]; [Chapman (1913)][chapman1913]).
APBS's normalised form (potential in `kT/e`) splits charge into fixed and mobile; for a 1:1 salt,
`−div(eps_r * grad(phi)) + kappa_bar^2 * sinh(phi) = f`, where `f = (e/(eps0*kB*T)) * rho_fix`
(dimensions `length^-2`) and the mobile part is `rho_mob = -kappa_bar^2 * sinh(phi)`, with
`kappa_bar^2 = eps_r * kappa^2 = 2*e^2*N_A*c0/(eps0*kB*T)` (dimensions `length^-2`) absorbing bulk
concentration **and an ion-accessibility mask** excluding ions from the protein interior
[`eq:electrostatics_scdm_salt`] **[verified][^thesis]** ([Baker et al. (2001)][baker2001], Eq. 1).
*(Note: an earlier revision of this note printed `kappa_bar^-2`, which is dimensionally inverted
because `kappa = 1/lambda_D`.)*

**Linearised PB (Debye–Hückel)**, valid for `|z_i*e*phi|/(kB*T) < 1` (`|phi| < ~26 mV`):
`laplacian(phi) = kappa^2*phi`, `kappa = 1/lambda_D` [`eq:nanopores_pbe_linear`] **[verified][^thesis]**
([Debye & Hückel (1923)][debye1923]).

> **Erratum.** The thesis prints the prefactor with `z_i` to the *first* power; that sum is zero for any
> electroneutral bulk. It must be `z_i^2`, which is what reproduces `kappa^2`. Implement `z_i^2`.

**Validity** [§`sec:np:edl`]: PB is mean-field — point charges in a structureless dielectric, no ion–ion
correlations **[verified][^thesis]**. Care is needed above a few `kT/e` surface potential and for
anything needing specific ion–ion or ion–water chemistry **[verified]**
([Borukhov, Andelman & Orland (1997)][borukhov1997]; [Bazant et al. (2009)][bazant2009]).
Nevertheless PB captured measured selectivity reversals and DNA-translocation ability across ClyA,
FraC and PlyAB variants [ch. 3, `electrostatics.tex`] **[verified][^thesis]**
([Willems (2021)][willems2021thesis]; [Willems et al. (2019)][willems2019];
[Huang et al. (2020)][huang2020]).

**Energy.** In APBS's dimensionless potential (`phi = e*psi/(kB*T)`),
`G(phi,eps_r) = eps0*(kB*T/e)^2 * ∫_Omega [ f*phi - (eps_r/2)*|grad phi|^2 - kappa_bar^2*(cosh(phi)-1) ] dr`
[`eq:pbe_energy`] in joules; dividing by `kB*T` gives the prefactor `eps0*kB*T/e^2 = 1/(4*pi*l_B,vac)`
for `G` in units of `kB*T`. Equivalently, in SI form,
`∫ [ rho_fix*psi - (eps0*eps_r/2)*|grad psi|^2 - 2*kB*T*N_A*c0*(cosh(e*psi/(kB*T))-1) ] dr`
([Sharp & Honig (1990)][sharp1990]; [Baker et al. (2001)][baker2001]; corrected from
`kappa_bar^-2`); the interaction energy of placing a particle in a pore is the three-solve
difference `dG_elec = G(pore+part) - G(pore) - G(part)` [`eq:electrostatic_energy`]
**[verified][^thesis]**. Magnitudes: 38 kT for ssDNA through WtFraC vs 14 kT through ReFraC;
~60 kT for dsDNA through ClyA's constriction at 0.15 M, ~10 kT at 2.5 M **[verified][^thesis]**.
Its gradient splits into three named terms [`eq:nanopores_electrostatic_force`]: **RF** (reaction field ≡
Coulomb), **DB** (dielectric boundary, from `grad eps`; repulsive when a low-`eps_r` analyte displaces water
in a constriction), and **IB** (ionic boundary — EDL screening, always reduces RF) **[verified][^thesis]**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[baker2001]: ../../docs/reference/bibliography.md#baker2001
[bazant2009]: ../../docs/reference/bibliography.md#bazant2009
[borukhov1997]: ../../docs/reference/bibliography.md#borukhov1997
[chapman1913]: ../../docs/reference/bibliography.md#chapman1913
[debye1923]: ../../docs/reference/bibliography.md#debye1923
[gouy1910]: ../../docs/reference/bibliography.md#gouy1910
[huang2020]: ../../docs/reference/bibliography.md#huang2020
[sharp1990]: ../../docs/reference/bibliography.md#sharp1990
[willems2019]: ../../docs/reference/bibliography.md#willems2019
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->

