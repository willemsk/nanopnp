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
first-principles v2 electrolyte is built around **a single Legendre-transformed free-energy
(electric-enthalpy) density** $\tilde{f}_{\text{tot}}(\{c_j\}, \mathbf{E}, T) = f_{\text{Helmholtz}}(\{c_j\}, \mathbf{D}, T) - \mathbf{E}\cdot\mathbf{D}$:

$$\tilde{f}_{\text{tot}}(\{c_j\}, \mathbf{E}, T) = f_{\text{id}}(\{c_j\}, T) + f_{\text{HS}}^{\text{BMCSL}}(\{c_j\}, T) + f_{\text{el}}^{\text{MSA}}(\{c_j\}, T) - \int_0^{|\mathbf{E}|} \varepsilon_0\,\varepsilon_r(\{c_j\}, E', T)\,E'\,dE'$$

From this single generating functional, every equilibrium coupling across Poisson, Nernst–Planck,
and Navier–Stokes follows automatically by differentiation (with $\mathbf{E} = -\nabla\phi$; note
that `PHY-09` uses the opposite-sign FEM convention $\mathbf{D}_{\text{PHY-09}} = \varepsilon_0 \varepsilon_r \nabla\phi = -\mathbf{D}_{\text{phys}}$,
so surface-charge jump signs must remain aligned with `PHY-09`):

- **Poisson (`PHY-03`):** Electric displacement
  $\mathbf{D}_{\text{phys}} = -\partial \tilde{f}_{\text{tot}} / \partial \mathbf{E} = \varepsilon_0\,\varepsilon_r(\{c_j\}, |\mathbf{E}|, T)\,\mathbf{E}$.
- **Nernst–Planck (`PHY-05`, `PHY-23`):** Electrochemical potential
  $\tilde{\mu}_i = \partial \tilde{f}_{\text{tot}} / \partial c_i + z_i F \phi$, which automatically
  generates the BMCSL steric gradient, the MSA electrostatic activity gradient (preserving Maxwell
  reciprocity $\partial\mu_i/\partial c_j = \partial\mu_j/\partial c_i$ even when
  $\sum_k z_k c_k \neq 0$ inside an EDL), and the exact field-dependent dielectric-decrement
  potential:
  $$\mu_i^{\text{diel}} = -\int_0^{|\mathbf{E}|} \varepsilon_0 \frac{\partial \varepsilon_r(\{c_j\}, E', T)}{\partial c_i}\,E'\,dE'$$
  *(Critical distinction from v1: when $\varepsilon_r$ depends on $|\mathbf{E}|$ via Booth saturation,
  the linear-dielectric expression $-\frac{1}{2}\varepsilon_0 (\partial\varepsilon_r/\partial c_i)|\mathbf{E}|^2$
  breaks free-energy consistency. Evaluating the exact Legendre integral in closed form keeps
  Poisson, NP, and NS conjugate.)*
- **Navier–Stokes body force (`PHY-08`, `NUM-28`):** The exact conjugate dielectric body-force
  density integrates **only the $\{c_j\}$-partial gradient** inside the Legendre integral — never
  the $(\partial\varepsilon_r/\partial|\mathbf{E}|)\nabla|\mathbf{E}|$ term that naive reuse of
  linear `flow.dielectric_force` would pick up:
  $$\mathbf{f}_{\text{diel}} = -\int_0^{|\mathbf{E}|} \varepsilon_0 \left(\sum_i \frac{\partial\varepsilon_r(\{c_j\}, E', T)}{\partial c_i}\,\nabla c_i\right) E'\,dE' = +\sum_i \mu_i^{\text{diel}}\,\nabla c_i$$
  Together with the ionic Coulomb force $\rho_{\text{ion}}\mathbf{E}$, this satisfies the
  Gibbs–Duhem identity: on a **sharp fluid–solid boundary** ($\chi = 0$ in $\Omega_w$, no explicit
  spatial wall-$d$ dependence in $\varepsilon_r$) at zero applied bias and uniform reservoir chemical
  potentials ($\nabla \tilde{\mu}_i = \mathbf{0}$ everywhere), **hydrostatic equilibrium
  ($\mathbf{u} = \mathbf{0}$, zero spurious osmotic or dielectric vortices) holds as an exact
  mathematical identity**, provided the transport law vanishes identically whenever
  $\nabla\tilde{\mu}_i = \mathbf{0}$. *(Note: under `PHY-20`, diffuse `SolidBlend` $\chi > 0$
  penetrating $\Omega_w$ adds non-curl-free $\nabla|\mathbf{E}|^2 \times \nabla\chi$ terms that
  break exact $\mathbf{u} = \mathbf{0}$ locally in the blend band.)*

**Ablation discipline:** Strict free-energy consistency is the default and cannot be silently broken.
Dropping a conjugate term (e.g. disabling $\mathbf{f}_{\text{diel}}$ while keeping Booth
$\varepsilon_r(\{c_j\}, |\mathbf{E}|)$ for diagnostic ablation) requires an explicit non-default
override that marks the run's manifest and agentic `trust` envelope as thermodynamically inconsistent.

---

## Phased architecture — four physical pillars mapped to `nanopnp`'s kernel

Reviewing the four physical pillars (excess chemical potential, field-driven solvent/EDL laws,
finite-concentration transport, and multivalent strong coupling) against `nanopnp`'s weak-form kernel
(`src/nanopnp/physics/{kernel,coefficients,steric,nernst_planck,flow,coupled,stabilisation}.py`,
`NUM-02`, `NUM-16`, `NUM-22`, `QR-13`, `CON-07`) separates the roadmap into three engineering phases.

### Phase A (Primary target — Spike 5): General 1:1 salts, mixtures, temperature, and field-driven EDLs

Phase A replaces salt-specific bulk polynomials and purely geometric $f^w_\eta(d)$ wall decays for
arbitrary **1:1 aqueous electrolytes, binary/multi-component mixtures, and temperatures**, while
staying compatible with `nanopnp`'s existing diagonal per-species `KernelTerm` slots.

1. **BMCSL multi-species hard-sphere sterics (Pillar 1a):** Generalises Borukhov's `PHY-05` lattice
   gas to unequal hydrated ion diameters $a_i$ and mixtures. Pure steric `"bmcsl"` registers cleanly
   in `STERIC_MODELS` (`src/nanopnp/physics/steric.py`) because `StericForm` already receives all
   species' values and gradients via `ConcentrationVariables`. *(Composite free-energy models do
   **not** go in `STERIC_MODELS`; they belong on a dedicated `PhysicsModel`/`KernelTerm` abstraction
   so `coupled_model.py` does not mislabel them as `PHY-05` steric flux or omit conjugate NS forces.)*
2. **MSA electrostatic excess chemical potential $\mu_i^{\text{MSA}}$ (Pillar 1b):** Captures
   finite-size ionic-atmosphere screening up to ~1–2 M.
   - *Non-electroneutral reciprocity requirement:* Blum's (1975) bulk-neutral algebraic $\mu_i^{\text{MSA}}$
     expressions lose Maxwell reciprocity ($\partial\mu_i/\partial c_j \neq \partial\mu_j/\partial c_i$)
     when $\sum_k z_k c_k \neq 0$ inside an EDL. Phase A therefore defines $\mu_i^{\text{MSA}} \equiv \partial f_{\text{el}}^{\text{MSA}} / \partial c_i$
     strictly from one scalar free-energy density $f_{\text{el}}^{\text{MSA}}$.
   - *FEM implementation (`CON-07` & `SplitGmres`-safe):* Restricted (equal-size) MSA has an exact
     closed-form $\Gamma_{\text{res}}(I)$. For unrestricted (unequal-size) MSA, `SplitGmres._kind`
     (`src/nanopnp/numerics/iterative.py`) accepts only leading `ngs.H1` scalar spaces (an `L2`
     auxiliary DOF crashes `SplitGmres`, while an algebraic `H1` DOF pollutes `potential_vertices`
     direct solves). Spike 5 therefore benchmarks **3–4 unrolled symbolic Halley/Newton steps in
     `NGSolveOps`** starting from $\Gamma_{\text{res}}(I)$ — converging $\Gamma(\{c_j\})$ pointwise
     to machine precision with **zero extra FEM DOFs**, full `SplitGmres` compatibility, and exact
     symbolic `AssembleLinearization` Jacobians — against outer-Picard updates.
3. **Coupled Gavish–Promislow concentration decrement + Booth dielectric saturation $\varepsilon_r(\{c_j\}, |\mathbf{E}|, T)$ (Pillar 2a):**
   Pairs temperature-dependent pure-water $\varepsilon_{r,0}(T)$ with per-ion Gavish–Promislow
   dipolar-microfield decrement parameters ($\alpha_i$) and Booth high-field water-dipole alignment
   ($\varepsilon_r$ halves near $|\mathbf{E}| \approx 0.5\text{ V/nm}$), coupled through the exact
   Legendre integral above so bulk decrement and EDL field saturation flow from one physical
   ion-parameter table (`nanopnp/corrections/v0.6+`).
4. **Jones–Dole–Falkenhagen + viscoelectric viscosity $\eta(\{c_j\}, |\mathbf{E}|, T) = \eta_{\text{bulk}}(\{c_j\}, T)\,(1 + f|\mathbf{E}|^2)$ (Pillar 2b):**
   Combines temperature-dependent pure-water $\eta_0(T)$ and lightweight per-ion
   Jones–Dole–Falkenhagen mixture viscosity ($\eta_{\text{bulk}}/\eta_0 = 1 + A\sqrt{I} + \sum_i B_i(T) c_i + D_{\text{mix}} I^2$,
   with Vand/Krieger–Dougherty crowding check at high $c$) with the viscoelectric field surge
   (Lyklema & Overbeek 1961; directly measured in water via surface force balance by Jin et al.,
   *PNAS* 2022). Unlike v1's purely geometric $f^w_\eta(d)$, the viscoelectric surge automatically
   vanishes at uncharged surfaces and strengthens at highly charged constrictions.
5. **Strict variational single-mobility transport $\mathbf{J}_i = -(c_i \mu_i^{\text{eff}}/F)\,\nabla\tilde{\mu}_i$ (Pillar 3a):**
   Fits today's per-species `FLUX` slots in `src/nanopnp/physics/coupled.py` while strictly enforcing
   Onsager-diagonal consistency ($D_i^{\text{eff}} \equiv \mu_i^{\text{eff}} V_T$ multiplying the
   entire electrochemical-potential gradient $\nabla\tilde{\mu}_i$, with $\mu_i^{\text{eff}}$ scaled
   by local viscosity/MSA mobility factors). Chemical diffusion still departs from electrical
   mobility through the exact thermodynamic factor $(1 + \partial\ln\gamma_i/\partial\ln c_i)$ from
   BMCSL + MSA with zero double-counting, and exact $\Delta V = 0$ hydrostatic equilibrium
   ($\mathbf{u} = \mathbf{0}$, Rung 1.2) holds identically. Genuine hydrodynamic cation–anion
   cross-friction ($D_i^{\text{self}}/\mu_i \neq V_T$, `VER-05`) is reserved strictly for Phase B's
   Onsager matrix $\mathbf{J}_i = -\sum_j L_{ij}\nabla\tilde{\mu}_j$, which preserves exact
   $\mathbf{u} = \mathbf{0}$.

#### Code hooks and v1 blockers to clear for Phase A

| Component | Current v1 state | Phase A extension / blocker to clear |
|---|---|---|
| `src/nanopnp/physics/steric.py` & `numerics/gates.py` | `STERIC_MODELS` holds `"borukhov"` (`PHY-05`); `PackingFractionGate` (`PHY-06`) checks cubic $\Phi = \sum N_A a_j^3 c_j < 1$; `pipeline/checks.py` enforces scalar `a_ion_nm`. | Register pure steric `"bmcsl"` via `Registrar.steric_model`; generalise `PackingFractionGate` to spherical $\eta_3 = \frac{\pi}{6}\Phi < 1$ and per-species hydrated diameters. |
| `src/nanopnp/physics/coefficients.py` + callers | `NondimensionalCoefficients` passes only scalar `driver_M` ($\langle c \rangle$) and `wall_distance_nm` to `Electrolyte.*`; has no `potential` / $|\nabla\phi|$ input. | Extend `NondimensionalCoefficients` (keeping `driver_M` intact for v1) to expose `{c_j}`, ionic strength $I$, and regularised $|\nabla\phi|$; update callers (`coupled_model.py`, `post/forces.py`, `post/export.py`, `validation/mms.py` `_SympyOps`) and keep an $|\mathbf{E}| = 0$ pre-solve fallback for `mesh/sizing.py`. |
| `src/nanopnp/physics/{nernst_planck,flow,coupled_model}.py` | `coefficients.permittivity_sensitivity` uses `.Diff(c~_i)` (blocked on `log_variables=True`, `NUM-02`); `nernst_planck.state_gradient` omits $|\nabla\phi|$; `excess_potential_gradient` & `flow.dielectric_force` hardcode linear $\frac{1}{2}\varepsilon|\mathbf{E}|^2$. | Introduce a variational `FreeEnergyModel` on `PhysicsModel`/`KernelTerm` (`Registrar.model`/`Registrar.variant`) supplying $\mathbf{D}$, $\nabla\mu_i^{\text{ex}}$ (via `hesse(phi)`), and conjugate $\mathbf{f}_{\text{diel}} = +\sum_i \mu_i^{\text{diel}}\nabla c_i$ (carrying `SolidBlend` $(1-\chi)$), differentiating analytically w.r.t. concentrations so both primitive and `log_variables=True` (`NUM-02`) work. |
| `src/nanopnp/pipeline/{checks,case,reservoirs}.py`, `solve/state.py` & `physics/registry.py` | `checks.py` refuses `temperature_K` differing from the parameter file; `reservoirs.py` requires `"Cl-"` for `trans_concentration_M`; `solve/state.py` uses ideal concentrations (not activities $a_{\text{Cl}}$); `PHY-09` zero-traction BCs omit unequal-reservoir $\Delta\Pi_{\text{osm}}$; `registry.py` locks `LADDER_TARGETS = ("epnp-ns", "pnp-ns")` (`NUM-18`). | Unlock $T$-dependent per-ion tables (`nanopnp/corrections/v0.6+` under `data/corrections/`); allow continuation ladders on registered extension models; upgrade unequal-reservoir BCs to thermodynamically consistent ionic activities ($a_i = c_i \gamma_i$, removing the $\text{Cl}^-$-only lock) plus exact bulk osmotic pressure offset $\Delta\Pi_{\text{osm}}$. |
| `src/nanopnp/physics/{coupled,stabilisation,backend}.py` | `FLUX` slots use `extra_order=0`; decrement drift in `stabilisation.py` previously enlarged compiled assembly ~100×. | Profile quadrature `extra_order` and compiled assembly cost for Booth/BMCSL/MSA inside Spike 5 before locking defaults. |

### Phase B (Conditional kernel redesign): Stefan–Maxwell / Onsager $L_{ij}$ cross-diffusion

Triggered once Phase A is benchmarked if concentrated regimes ($> 2\text{ M}$), genuine hydrodynamic
non-Einstein $D_i^{\text{self}}/\mu_i \neq V_T$ (`VER-05`), or mixed-salt cross-ion drag exceed
Phase A's accuracy target.

- **Physics:** Replaces diagonal per-species mobilities with the symmetric positive-definite Onsager
  flux matrix $\mathbf{J}_i = -\sum_j L_{ij}(\{c_k\}, |\mathbf{E}|, T)\,\nabla\tilde{\mu}_j$. Because
  $\mathbf{J}_i = \mathbf{0}$ still holds identically whenever $\nabla\tilde{\mu}_j = \mathbf{0}$,
  Phase B captures true non-Einstein cross-friction **without breaking exact zero-bias hydrostatic
  equilibrium ($\mathbf{u} = \mathbf{0}$)**, bridging smoothly from analytical MSA friction below
  ~2 M to **MD-2 Mode A Green–Kubo Onsager matrices** at high concentration.
- **Architectural cost:** Breaks `coupled_slots`'s per-species diagonal `FLUX` (`src/nanopnp/physics/coupled.py`)
  and per-species scalar drift stabilisation (`streamline`/`crosswind` in `src/nanopnp/physics/stabilisation.py`),
  requiring a coupled multi-species flux-matrix slot and a coupled transport stabilisation scheme.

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
until it clears all five rungs below (extending `nanopnp`'s existing Tier 1–4 verification discipline):

### Rung 1 — Exact analytical, variational, and MMS limiting benchmarks
1. **Dilute & ideal reduction:** As $c_0 \to 0$, $a_i \to 0$, and $f \to 0$, the coupled solve reduces
   identically to Gouy–Chapman 1D EDL profiles, classical slit EOF, and Rice–Whitehead /
   Smoluchowski cylindrical-pore conductance.
2. **Zero-bias hydrostatic equilibrium (Gibbs–Duhem variational check):** On a sharp-boundary
   ($\chi = 0$ in $\Omega_w$) strongly charged nanopore at $\Delta V = 0$ with symmetric reservoirs,
   verify $\|\mathbf{J}_i\| \to 0$ and $\|\mathbf{u}\| \to 0$ to solver tolerance despite steep
   $\nabla c_i$, $\nabla\varepsilon_r$, and $|\mathbf{E}|$ gradients. Any non-zero parasitic vortex
   immediately flags a broken free-energy conjugate term.
3. **1D exact / semi-analytical nonlinear ODE checks:**
   - Equal-size steric limit matches Bikerman/Borukhov analytical PB; unequal-size 1D planar EDL
     matches high-precision ODE integration of BMCSL–MSA–PB.
   - 1D Booth–Langevin–Poisson planar double-layer differential capacitance $C(\phi_0)$ matches the
     exact closed-form first integral.
   - Bulk conductivity reproduces the exact Debye–Hückel–Onsager limiting slope
     $\Lambda(c) = \Lambda_0 - S\sqrt{c}$ as $c \to 0$.
4. **Tier 2 Method of Manufactured Solutions (MMS):** Match `nanopnp`'s Tier 2 MMS discipline
   (`VER-18`, `VER-98`): $O(h^3)$ convergence for $\phi$ and $\mathbf{u}$, and `VER-98`-style
   $O(h^2)$ convergence for $c_i$ and $p$ when $\nabla\mu_i^{\text{diel}}$ uses piecewise-constant
   `hesse(phi)` under $P_2$ elements (deferring mixed $\mathbf{E}$-recovery unless Spike 5 uncovers
   mesh-sensitivity or Newton issues under strong Booth saturation).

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
- **ClyA-AS (`VAL-07`–`VAL-10`, Phase 12 baselines):** Match or improve on v1 across $0.05\text{–}3\text{ M}$
  NaCl and $\pm 150\text{ mV}$, plus ion selectivity (reversal potentials) and **non-NaCl salts**
  (KCl, LiCl) where v1 has no empirical fit.
- **Solid-state nanopores & conical nanocapillaries** ($\text{SiN}_x$, quartz): wide-concentration
  conductance ($10^{-3}\text{–}2\text{ M}$, crossing the surface-charge-governed plateau into the
  bulk-governed linear regime) and asymmetric ionic current rectification across $\pm 1\text{ V}$.
- **Secondary biological pores** ($\alpha$-hemolysin, MspA, or FraC) across multiple salts and
  temperatures without pore-specific parameter refitting, confirming true physical transferability.

### Rung 5 — Numerics, performance, and provenance promotion gate
- No continuation regressions across the high-$\sigma$ / high-$c$ verification matrix (`NUM-16`
  Newton convergence and `NUM-22` block preconditioning validated in Spike 5).
- Bounded runtime and compiled-assembly overhead relative to v1 ePNP-NS, and full provenance
  recording of all ion parameters, free-energy terms, and consistency flags in the run manifest.

---

## Selected technical references

- **BMCSL multi-species hard spheres:** Boublík, *J. Chem. Phys.* **53**, 471 (1970); Mansoori,
  Carnahan, Starling & Leland, *J. Chem. Phys.* **54**, 1523 (1971).
- **MSA equilibrium & transport:** Blum, *Mol. Phys.* **30**, 1529 (1975); Bernard, Kunz, Turq &
  Blum, *J. Phys. Chem.* **96**, 398 & 3833 (1992); Dufrêche, Bernard, Durand-Vidal & Turq,
  *J. Phys. Chem. B* **109**, 9873 (2005).
- **Booth dielectric saturation & concentration decrement:** Booth, *J. Chem. Phys.* **19**, 391
  (1951); Gavish & Promislow, *Phys. Rev. E* **94**, 012611 (2016).
- **Viscoelectric effect in water & confined EDLs:** Lyklema & Overbeek, *J. Colloid Sci.* **16**,
  501–512 (1961); Jin, Hwang, Chai, Kampf & Klein, *PNAS* **119**, e2113690119 (2022),
  `https://doi.org/10.1073/pnas.2113690119`.
- **BSK fourth-order Poisson in cylindrical nanopores:** Bazant, Storey & Kornyshev, *Phys. Rev.
  Lett.* **106**, 046102 (2011); de Souza & Bazant, *J. Phys. Chem. C* **124**, 11414 (2020);
  cylindrical-nanopore BSK–Stern vs. Monte Carlo benchmark (`arXiv:2609.10103`, Sept 2026).
