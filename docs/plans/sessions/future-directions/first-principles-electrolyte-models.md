# First-principles electrolyte models — from MSA to confined double-layer transport

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and pre-implementation
spikes.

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
4. **Temperature, salt, and wall-chemistry transferability:** Empirical tables require re-fitting
   for every salt, temperature, and pore surface, and combining independent empirical fits for
   $\varepsilon_r$, $\eta$, $D_i$, and $\mu_i$ does not guarantee thermodynamic consistency.

---

## Guiding principle: variational free-energy consistency

Over a century of electrolyte theory (Debye–Hückel, Onsager–Fuoss, Booth, Blum's MSA, BMCSL,
Bazant–Storey–Kornyshev, and modern Stochastic DFT / cDFT) shows that **no single closed-form
analytical equation** is simultaneously exact across dilute bulk, 4 M brine, $10^9\text{ V/m}$ EDLs,
and multivalent overscreening. Rather than bolting disparate empirical corrections together, `nanopnp`'s
first-principles v2 electrolyte is built around **a single Helmholtz/grand-potential free-energy
density** $f_{\text{tot}}(\{c_j\}, \mathbf{E}, T)$:

$$f_{\text{tot}}(\{c_j\}, \mathbf{E}, T) = f_{\text{id}}(\{c_j\}, T) + f_{\text{HS}}^{\text{BMCSL}}(\{c_j\}, T) + f_{\text{el}}^{\text{MSA}}(\{c_j\}, T) - \int_0^{|\mathbf{E}|} \varepsilon_0\,\varepsilon_r(\{c_j\}, E', T)\,E'\,dE'$$

From this single generating functional, every equilibrium coupling across Poisson, Nernst–Planck,
and Navier–Stokes follows automatically by differentiation:

- **Poisson (`PHY-03`):** Electric displacement $\mathbf{D} = -\partial f_{\text{tot}} / \partial \mathbf{E} = \varepsilon_0\,\varepsilon_r(\{c_j\}, |\mathbf{E}|, T)\,\mathbf{E}$.
- **Nernst–Planck (`PHY-05`, `PHY-23`):** Electrochemical potential
  $\tilde{\mu}_i = \partial f_{\text{tot}} / \partial c_i + z_i F \phi$, which automatically generates
  the BMCSL steric gradient, the MSA electrostatic activity gradient, and the exact field-dependent
  dielectric-decrement term:
  $$\mu_i^{\text{diel}} = -\int_0^{|\mathbf{E}|} \varepsilon_0 \frac{\partial \varepsilon_r(\{c_j\}, E', T)}{\partial c_i}\,E'\,dE'$$
  *(Critical distinction from v1: when $\varepsilon_r$ depends on $|\mathbf{E}|$ via Booth saturation,
  the naive linear-dielectric expression $-\frac{1}{2}\varepsilon_0 (\partial\varepsilon_r/\partial c_i)|\mathbf{E}|^2$
  breaks free-energy consistency. Evaluating the exact Legendre integral in Booth's closed form keeps
  Poisson, NP, and NS conjugate.)*
- **Navier–Stokes body force (`PHY-08`, `NUM-28`):** The conjugate thermodynamic force density
  $\mathbf{f}_{\text{body}}$ (Maxwell + Korteweg–Helmholtz + excess-osmotic divergence) satisfies the
  Gibbs–Duhem identity: at zero applied bias and uniform reservoir chemical potentials
  ($\nabla \tilde{\mu}_i = \mathbf{0}$ everywhere), **hydrostatic equilibrium ($\mathbf{u} = \mathbf{0}$,
  zero spurious osmotic or dielectric vortices) holds as an exact mathematical identity**, regardless
  of how steep $\nabla c_i$, $\nabla\varepsilon_r$, or $|\mathbf{E}|$ become inside the EDL.

**Ablation discipline:** Strict free-energy consistency is the default and cannot be silently broken.
Dropping a conjugate term (e.g. disabling the Korteweg–Helmholtz force while keeping Booth
$\varepsilon_r(\{c_j\}, |\mathbf{E}|)$ for diagnostic ablation) requires an explicit non-default
override that marks the run's manifest and agentic `trust` envelope as thermodynamically inconsistent.

---

## Phased architecture — four physical pillars mapped to `nanopnp`'s kernel

Reviewing the four physical pillars (excess chemical potential, field-driven solvent/EDL laws,
finite-concentration transport, and multivalent strong coupling) against `nanopnp`'s weak-form kernel
(`src/nanopnp/physics/{kernel,coefficients,steric,nernst_planck,coupled}.py`, `NUM-16`, `NUM-22`,
`QR-13`, `CON-07`) separates the roadmap into three engineering phases.

### Phase A (Primary target — Spike 5): General 1:1 salts, mixtures, temperature, and field-driven EDLs

Phase A replaces salt-specific bulk polynomials and purely geometric $f^w_\eta(d)$ wall decays for
arbitrary **1:1 aqueous electrolytes, binary/multi-component mixtures, and temperatures**, while
staying compatible with `nanopnp`'s existing diagonal per-species `KernelTerm` slots.

1. **BMCSL multi-species hard-sphere sterics (Pillar 1a):** Generalises Borukhov's `PHY-05` lattice
   gas to unequal hydrated ion diameters $a_i$ and mixtures. Drops straight into `STERIC_MODELS`
   (`src/nanopnp/physics/steric.py`) because `StericForm` already receives all species' values and
   gradients via `ConcentrationVariables`.
2. **MSA electrostatic excess chemical potential $\mu_i^{\text{MSA}}$ (Pillar 1b):** Captures
   finite-size ionic-atmosphere screening up to ~1–2 M.
   - *FEM implementation:* Start with **restricted (equal-size) MSA**, whose screening parameter
     $\Gamma(I)$ is closed-form algebraic and differentiates cleanly in NGSolve. For **unrestricted
     (unequal-size) MSA**, where $\Gamma$ satisfies an implicit local nonlinear equation, Spike 5
     benchmarks two `CON-07`-compliant options (no custom C++): outer-Picard lagged updates of
     $\Gamma$ vs. an auxiliary scalar FEM DOF solving $F(\Gamma, \{c_j\}) = 0$ inside Newton.
3. **Booth / Langevin–Poisson dielectric saturation $\varepsilon_r(\{c_j\}, |\mathbf{E}|, T)$ (Pillar 2a):**
   Captures water-dipole alignment in high-field EDLs ($\varepsilon_r$ halves near
   $|\mathbf{E}| \approx 0.5\text{ V/nm}$), coupled through the exact Legendre free-energy integral
   above so Poisson, `PHY-23` decrement drift, and `PHY-08` Korteweg–Helmholtz forces remain strictly
   conjugate.
4. **Viscoelectric viscosity $\eta(\{c_j\}, |\mathbf{E}|, T) = \eta_{\text{bulk}}(\{c_j\}, T)\,(1 + f|\mathbf{E}|^2)$ (Pillar 2b):**
   Direct surface-force measurements (Jin et al., *PNAS* 2021) and nanochannel MD-vs-continuum
   studies show that the viscoelectric viscosity surge at charged interfaces frequently dominates
   over steric and dielectric saturation in suppressing EOF and high-salt surface conductance. Unlike
   v1's purely geometric $f^w_\eta(d)$, it automatically vanishes at uncharged surfaces and strengthens
   at highly charged constrictions.
5. **Diagonal MSA-transport + viscoelectric scaling for $D_i, \mu_i$ (Pillar 3a):**
   Bernard–Turq–Blum–Dufrêche MSA-transport computes relaxation and electrophoretic corrections to
   $D_i$ and $\mu_i$ directly from hydrated ion radii, valences, $\varepsilon_r(T)$, and $\eta(T)$
   with no salt-specific empirical polynomials, fitting today's per-species `FLUX` slots in
   `src/nanopnp/physics/coupled.py`.
   - *Explicit physical caveats:* Classic MSA-transport assumes **local electroneutrality** (violated
     inside EDLs, `CON-05`) and loses accuracy above ~1.5–2 M where ion pairing and solvent structure
     take over. Phase A's validation ladder tests both ceilings directly against bulk data and MD-2
     Mode B confined EDLs before deciding whether Phase B is required.

#### Code hooks required in `nanopnp` for Phase A

| Component | Current v1 state | Phase A extension |
|---|---|---|
| `src/nanopnp/physics/steric.py` | `STERIC_MODELS` holds `"borukhov"` (`PHY-05`). | Register `"bmcsl"` (and composite free-energy excess-$\mu$ forms) via `Registrar.steric_model`. |
| `src/nanopnp/physics/coefficients.py` | `NondimensionalCoefficients` passes only scalar `driver_M` ($\langle c \rangle$) and `wall_distance_nm` to `Electrolyte.*`. | Extend `NondimensionalCoefficients` (backward-compatibly alongside `driver_M`) to expose full species concentrations `{c_j}`, local ionic strength $I$, and field magnitude $|\nabla\phi|$ (regularised near zero for smooth Newton derivatives). |
| `src/nanopnp/physics/nernst_planck.py` & `flow.py` | `permittivity_sensitivity` differentiates $\tilde{\varepsilon}_r$ w.r.t. $\tilde{c}_i$ assuming linear $\frac{1}{2}\varepsilon |\mathbf{E}|^2$. | Introduce a variational `FreeEnergyModel` abstraction supplying $\mathbf{D}$, $\nabla\mu_i^{\text{ex}}$, and conjugate $\mathbf{f}_{\text{body}}$ (exact Booth Legendre integral), with manifest warning if any conjugate term is manually disabled. |
| `data/electrolytes/` / schema | Empirical NaCl YAML (`nanopnp/corrections/v0.5`). | Add versioned schema (`nanopnp/corrections/v0.6+`) for physical ion tables ($z_i, a_i^{\text{HS}}, a_i^{\text{hyd}}, D_i^0(T)$, viscoelectric $f$, Booth solvent parameters). |

### Phase B (Conditional kernel redesign): Stefan–Maxwell / Onsager $L_{ij}$ cross-diffusion

Triggered once Phase A is benchmarked if concentrated regimes ($> 2\text{ M}$), strong non-Einstein
$D_i/\mu_i$ drift (`VER-05`), or mixed-salt cross-ion drag exceed Phase A's accuracy target.

- **Physics:** Replaces diagonal per-species mobilities with the Onsager flux matrix
  $\mathbf{J}_i = -\sum_j L_{ij}(\{c_k\}, |\mathbf{E}|, T)\,\nabla\tilde{\mu}_j$, which is
  thermodynamically exact even in non-electroneutral EDLs and bridges smoothly from analytical MSA
  friction below ~2 M to **MD-2 Mode A Green–Kubo Onsager matrices** at high concentration.
- **Architectural cost:** Breaks `coupled_slots`'s per-species diagonal `FLUX` and per-species scalar
  drift stabilisation (`streamline`/`crosswind` in `src/nanopnp/physics/coupled.py`), requiring a
  coupled multi-species flux-matrix slot and a coupled transport stabilisation scheme.

### Phase C (Later research plugin & offline calibration): Multivalent overscreening and hydration layering

Deferred until Phase A is validated on 1:1 and mixed electrolytes.

- **Bazant–Storey–Kornyshev (BSK) fourth-order Poisson
  ($\varepsilon(1 - \ell_c^2 \nabla^2)\nabla^2 \phi = -\rho$):** Cylindrical-nanopore Monte Carlo
  benchmarks (`arXiv:2609.10103`, Sept 2026) confirm that standard PB–Stern already tracks MC well
  for 1:1 salts at realistic nanopore $\sigma$; BSK pays off specifically for **2:1 and 3:1
  multivalent salts** ($\text{CaCl}_2$, $\text{MgCl}_2$, $\text{LaCl}_3$) where overscreening and
  charge inversion occur, provided it uses de Souza & Bazant's outer-Helmholtz-plane Maxwell-stress
  BC and a calibrated correlation length $\ell_c$. Ships as an optional mixed-FEM research model
  plugin (doubles potential DOFs, modifies `NUM-28` Maxwell stress, and requires $\Gamma_{p+m}$
  transmission BCs).
- **Offline cDFT / Fundamental Measure Theory (FMT):** Purely local-density models (BMCSL, local MSA)
  cannot reproduce discrete hydration/ion layering within $< 0.6\text{ nm}$ of a pore wall, while
  nonlocal weighted-density convolutions violate sparse local FEM assembly (`QR-13`). cDFT/FMT is
  therefore used **offline alongside MD-2 Mode B confined/charged-wall MD** to quantify the exact
  residual $< 0.6\text{ nm}$ wall discrepancy and calibrate optional short-range wall potentials if
  needed.

---

## Five-rung verification and validation (V&V) graduation ladder

No first-principles closure graduates from **experimental plugin** to **recommended `nanopnp` model**
until it clears all five rungs below (extending `nanopnp`'s existing Tier 1–3 verification discipline):

### Rung 1 — Exact analytical, variational, and MMS limiting benchmarks (exact / machine-precision)
1. **Dilute & ideal reduction:** As $c_0 \to 0$, $a_i \to 0$, and $f \to 0$, the coupled solve reduces
   identically to Gouy–Chapman 1D EDL profiles, classical slit EOF, and Rice–Whitehead /
   Smoluchowski cylindrical-pore conductance.
2. **Zero-bias hydrostatic equilibrium (Gibbs–Duhem variational check):** On a strongly charged
   nanopore at $\Delta V = 0$ with symmetric reservoirs, verify $\|\mathbf{J}_i\| \to 0$ and
   $\|\mathbf{u}\| \to 0$ to solver tolerance despite steep $\nabla c_i$, $\nabla\varepsilon_r$, and
   $|\mathbf{E}|$ gradients. Any non-zero parasitic vortex immediately flags a broken free-energy
   conjugate term.
3. **1D exact / semi-analytical nonlinear ODE checks:**
   - Equal-size steric limit matches Bikerman/Borukhov analytical PB; unequal-size 1D planar EDL
     matches high-precision ODE integration of BMCSL–MSA–PB.
   - 1D Booth–Langevin–Poisson planar double-layer differential capacitance $C(\phi_0)$ matches the
     exact closed-form first integral.
   - Bulk conductivity reproduces the exact Debye–Hückel–Onsager limiting slope
     $\Lambda(c) = \Lambda_0 - S\sqrt{c}$ as $c \to 0$.
4. **Method of Manufactured Solutions (MMS):** Optimal $h$-convergence orders across all coupled
   fields ($\phi, c_i, \mathbf{u}, p$, and auxiliary $\Gamma$ if used), matching `nanopnp`'s Tier 1
   verification suite.

### Rung 2 — Bulk experimental thermophysical benchmarks (no pore geometry)
- Benchmark bulk conductivity $\kappa(c, T)$, cation transference number $t_+(c, T)$, mean activity
  coefficient $\gamma_\pm(c, T)$, shear viscosity $\eta(c, T)$, and static permittivity
  $\varepsilon_r(c, T)$ across **NaCl, KCl, LiCl, and CsCl** (plus at least one binary mixture such
  as NaCl + KCl) over $c \in [10^{-3}, 3]\text{ M}$ and $T \in [278, 330]\text{ K}$.
- Publish an explicit **quantitative accuracy envelope** (e.g. $< 5\%$ error ceiling in $(c, T)$)
  documenting exactly where Phase A holds and where $> 2\text{ M}$ ion pairing justifies Phase B.

### Rung 3 — Confined & high-field EDL physics vs. MD-2 Mode B (and offline cDFT/FMT)
- Planar charged slits and cylindrical nanopores ($R \in [1, 5]\text{ nm}$,
  $\sigma \in [-0.02, -0.3]\text{ C/m}^2$, $c \in [0.05, 2]\text{ M}$): compare radial ion density
  $c_i(r)$, potential $\phi(r)$, EOF velocity $u_z(r)$, and pore conductance $G(\sigma, c)$ against
  **MD-2 Mode B** trajectories (and offline cDFT/FMT).
- Explicitly answer the core scientific question: **how much of v1's empirical geometric wall decay
  $f^w(d)$ is explained physically by viscoelectric $\eta(|\mathbf{E}|)$ + Booth
  $\varepsilon_r(|\mathbf{E}|)$ + BMCSL/MSA, and how much residual $< 0.6\text{ nm}$ hydration-layer
  correction remains?**

### Rung 4 — Experimental nanopore $I$–$V$, rectification, selectivity, and temperature benchmarks
- **ClyA-AS (`VAL-07`–`VAL-10`):** Match or improve on v1 across $0.05\text{–}3\text{ M}$ NaCl and
  $\pm 150\text{ mV}$, plus ion selectivity (reversal potentials) and **non-NaCl salts** (KCl, LiCl)
  where v1 has no empirical fit.
- **Solid-state nanopores & conical nanocapillaries** ($\text{SiN}_x$, quartz): wide-concentration
  conductance ($10^{-3}\text{–}2\text{ M}$, crossing the surface-charge-governed plateau into the
  bulk-governed linear regime) and asymmetric ionic current rectification across $\pm 1\text{ V}$.
- **Secondary biological pores** ($\alpha$-hemolysin, MspA, or FraC) across multiple salts and
  temperatures without pore-specific parameter refitting, confirming true physical transferability.

### Rung 5 — Numerics, performance, and provenance promotion gate
- No continuation regressions across the high-$\sigma$ / high-$c$ verification matrix (`NUM-16`
  Newton convergence and `NUM-22` block preconditioning validated in Spike 5).
- Bounded runtime overhead relative to v1 ePNP-NS, and full provenance recording of all ion
  parameters, free-energy terms, and consistency flags in the run manifest.

---

## Selected technical references

- **BMCSL multi-species hard spheres:** Boublík, *J. Chem. Phys.* **53**, 471 (1970); Mansoori,
  Carnahan, Starling & Leland, *J. Chem. Phys.* **54**, 1523 (1971).
- **MSA equilibrium & transport:** Blum, *Mol. Phys.* **30**, 1529 (1975); Bernard, Kunz, Turq &
  Blum, *J. Phys. Chem.* **96**, 3833 & 398 (1992); Dufrêche, Bernard, Durand-Vidal & Turq,
  *J. Phys. Chem. B* **109**, 9873 (2005).
- **Booth dielectric saturation & variational coupling:** Booth, *J. Chem. Phys.* **19**, 391 (1951);
  Gavish & Promislow, *Phys. Rev. E* **94**, 012611 (2016).
- **Viscoelectric effect in confined EDLs:** Jin, Ma, Shen, Wu & Klein, *PNAS* **118**,
  e2100637118 (2021).
- **BSK fourth-order Poisson in cylindrical nanopores:** Bazant, Storey & Kornyshev, *Phys. Rev.
  Lett.* **106**, 046102 (2011); de Souza & Bazant, *J. Phys. Chem. C* **124**, 11414 (2020);
  cylindrical-nanopore BSK–Stern vs. Monte Carlo benchmark (`arXiv:2609.10103`, Sept 2026).
