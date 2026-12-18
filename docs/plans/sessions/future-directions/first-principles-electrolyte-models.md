# First-principles electrolyte models — from MSA to confined double-layer transport

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

Today's validated ePNP-NS model (`data/corrections/willems2020_nacl.yaml`) achieves high accuracy on
NaCl via empirical bulk-concentration fits driven by a single local unweighted mean concentration
$\langle c \rangle$ (`CON-05`) and empirical wall-distance decays $f^w(d)$ at fixed temperature
(298.15 K). That empirical structure has four well-known boundaries:

1. **Non-electroneutral electrical double layers (`CON-05`):** Inside an EDL, counterion
   concentrations exceed co-ion concentrations by orders of magnitude and local electric fields
   reach $10^8\text{–}10^9\text{ V/m}$, where bulk electroneutral fits have unknown accuracy.
2. **Multivalent and asymmetric electrolytes ($\text{CaCl}_2$, $\text{MgCl}_2$, $\text{LaCl}_3$):**
   Strong ion–ion electrostatic correlations cause overscreening and charge inversion beyond
   mean-field PNP.
3. **Mixed electrolytes and buffers:** Single-salt $\langle c \rangle$ polynomials cannot represent
   cross-species friction or selective ion pairing in mixtures (e.g. KCl + $\text{CaCl}_2$ + Tris).
4. **Temperature and wall-chemistry transferability:** Empirical tables require re-fitting for every
   salt, temperature, and pore surface.

## Realistic three-tier split by FEM and kernel compatibility

Reviewing first-principles theories against `nanopnp`'s actual kernel (`src/nanopnp/physics/kernel.py`,
`NUM-16`, `NUM-22`, `QR-13`, `CON-07`) shows they do **not** all plug in equally via
`Registrar.model` / `Registrar.correction_model`. They separate cleanly into three engineering tiers:

### Tier 1 — Local, explicit FEM-ready closures (compatible with today's `KernelTerm` — Spike 5)
- **BMCSL multi-species hard-sphere excess chemical potential:** Directly generalises Borukhov's
  `PHY-05` steric flux to arbitrary unequal ion diameters $a_i$ as an explicit local algebraic
  function of $\{c_j\}$ (registerable via `Registrar.steric_model`).
- **Equal-size (restricted) or outer-Picard MSA activity corrections:** Closed-form screening
  parameter $\Gamma$ when ion diameters are equal, or lagged Picard updates for unequal sizes
  (whereas *implicit* unrestricted MSA $\Gamma$ solves a coupled local nonlinear equation at every
  quadrature point and cannot sit natively in an NGSolve `CoefficientFunction` without auxiliary
  FEM DOFs or custom C++ violating `CON-07`).
- **Local high-field EDL closures:** Field-dependent Booth / Gavish–Promislow dielectric saturation
  $\varepsilon_r(c, |\mathbf{E}|)$ and viscoelectric viscosity
  $\eta(c, |\mathbf{E}|) = \eta_0(1 + f|\mathbf{E}|^2)$, reducing reliance on purely geometric
  $f^w(d)$ decays.

### Tier 2 — Multi-species flux-matrix kernel redesign (moderate core rework)
- **Stefan–Maxwell / Onsager cross-diffusion ($L_{ij}$):** Couples every species' flux to every
  other species' electrochemical-potential gradient $\nabla \tilde{\mu}_j$, capturing finite
  concentration non-Einstein $D_i/\mu_i$ departures (`VER-05`) and mixed-salt drag from first
  principles.
- **Architectural catch:** Breaks `KernelTerm`'s current per-species diagonal drift (`c̃_i b_i` →
  `FLUX`) and per-species scalar stabilisation wind (`src/nanopnp/physics/kernel.py:160–205`),
  requiring a **coupled multi-species flux-matrix slot** and coupled stabilisation design.
- **Physical caveat on MSA-transport:** Classic Bernard–Turq–Blum–Dufrêche MSA-transport equations
  assume **local electroneutrality**, which breaks inside nanopore EDLs (`CON-05`) and requires
  careful extension or EDL validation against MD-2 Mode B.

### Tier 3 — Nonlocal / higher-order theories (high numerical cost or offline calibration only)
- **Bazant–Storey–Kornyshev (BSK) fourth-order Poisson
  ($\varepsilon(1 - \ell_c^2 \nabla^2)\nabla^2 \phi = -\rho$):** Captures overscreening and charge
  inversion in concentrated/multivalent salts via a mixed FEM formulation, but doubles potential
  DOFs, alters Maxwell stress (`NUM-28`), introduces unsettled higher-order transmission BCs across
  solid–fluid boundaries ($\Gamma_{p+m}$), and can induce unphysical oscillations in dilute aqueous
  NaCl unless $\ell_c$ scales carefully.
- **Classical Density Functional Theory (cDFT / Fundamental Measure Theory):** Nonlocal weighted
  density convolutions violate sparse local FEM assembly (`QR-13`). Best used **offline** (alongside
  MD-2 Mode B confined/charged-wall MD) to calibrate and benchmark Tier 1–2 interfacial closures for
  the first 1–2 hydration layers ($< 0.6\text{ nm}$ from the wall).

## Open questions for future discussion

1. **Target regime priority:** Start with **Tier 1** (BMCSL unequal-size sterics + restricted/Picard
   MSA + Booth/viscoelectric EDL laws, Spike 5) before touching `KernelTerm` for Stefan–Maxwell
   cross-diffusion (Tier 2)?
2. **Validation ladder:** Pair experimental bulk conductivity/transference benchmarks (NaCl, KCl,
   LiCl, $\text{CaCl}_2$) with **MD-2 Mode B confined/charged-wall MD** profiles to establish an
   objective Tier-2/Tier-3 validation suite before any first-principles model is promoted beyond
   experimental plugin status.
