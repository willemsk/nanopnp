# First-principles electrolyte models — from MSA to confined double-layer transport

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and pre-implementation
spikes.

Today's validated ePNP-NS model (`data/corrections/willems2020_nacl.yaml`)[^willems2020] achieves high accuracy on
NaCl via empirical bulk-concentration fits driven by a single local unweighted mean concentration
$\langle c \rangle$ (`CON-05`) and empirical wall-distance decays $f^w(d)$ at fixed temperature
(298.15 K). That empirical structure has four well-known boundaries:

1. **Non-electroneutral electrical double layers (`CON-05`):** Inside an EDL, counterion
   concentrations exceed co-ion concentrations by orders of magnitude and local electric fields
   reach $10^8\text{–}10^9\text{ V/m}$, where bulk electroneutral fits have unknown accuracy.
2. **Multivalent and asymmetric electrolytes ($\text{CaCl}_2$, $\text{MgCl}_2$, $\text{LaCl}_3$):**
   Strong ion–ion electrostatic correlations cause overscreening and charge inversion beyond
   mean-field PNP.[^bsk2011]
3. **Mixed electrolytes and buffers:** Single-salt $\langle c \rangle$ polynomials cannot represent
   cross-species friction or selective ion pairing in mixtures (e.g. KCl + $\text{CaCl}_2$ + Tris).
4. **Temperature, salt, and wall-chemistry transferability:** Empirical tables require re-fitting
   for every salt, temperature, and pore surface, and combining independent empirical fits for
   $\varepsilon_r$, $\eta$, $D_i$, and $\mu_i$ does not guarantee thermodynamic consistency.

---

## Guiding principle: variational free-energy consistency

Over a century of electrolyte theory (Debye–Hückel,[^dh1923] Onsager–Fuoss,[^onsager1926][^onsagerfuoss1932] Booth,[^booth1951] Blum's MSA,[^blum1975][^blumhoye1977] BMCSL,[^boublik1970][^mansoori1971]
Bazant–Storey–Kornyshev,[^bsk2011] and modern Stochastic DFT[^avni2022] / cDFT[^rosenfeld1989][^roth2010]) shows that **no single closed-form
analytical equation** is simultaneously exact across dilute bulk, 4 M brine, $10^9\text{ V/m}$ EDLs,
and multivalent overscreening. Rather than bolting disparate empirical corrections together, `nanopnp`'s
first-principles v2 electrolyte is built around **a single Legendre-transformed free-energy
(electric-enthalpy) density**[^landau1984][^benyaakov2011][^frydel2011][^hatlo2012] $\tilde{f}_{\text{tot}}(\{c_j\}, \mathbf{E}, T) = f_{\text{Helmholtz}}(\{c_j\}, \mathbf{D}, T) - \mathbf{E}\cdot\mathbf{D}$:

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
  potential:[^benyaakov2011][^frydel2011][^hatlo2012]
  $$\mu_i^{\text{diel}} = -\int_0^{|\mathbf{E}|} \varepsilon_0 \frac{\partial \varepsilon_r(\{c_j\}, E', T)}{\partial c_i}\,E'\,dE'$$
  *(Critical distinction from v1: when $\varepsilon_r$ depends on $|\mathbf{E}|$ via Booth saturation,
  the linear-dielectric expression $-\frac{1}{2}\varepsilon_0 (\partial\varepsilon_r/\partial c_i)|\mathbf{E}|^2$
  breaks free-energy consistency. Evaluating the exact Legendre integral in closed form keeps
  Poisson, NP, and NS conjugate.)*
- **Navier–Stokes body force (`PHY-08`, `NUM-28`):** The exact conjugate dielectric body-force
  density (consistent with the Korteweg–Helmholtz electrohydrodynamic stress tensor)[^landau1984] integrates **only the $\{c_j\}$-partial gradient** inside the Legendre integral — never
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
   gas[^bikerman1942][^borukhov1997] to unequal hydrated ion diameters $a_i$ and mixtures.[^boublik1970][^mansoori1971] Pure steric `"bmcsl"` registers cleanly
   in `STERIC_MODELS` (`src/nanopnp/physics/steric.py`) because `StericForm` already receives all
   species' values and gradients via `ConcentrationVariables`. *(Composite free-energy models do
   **not** go in `STERIC_MODELS`; they belong on a dedicated `PhysicsModel`/`KernelTerm` abstraction
   so `coupled_model.py` does not mislabel them as `PHY-05` steric flux or omit conjugate NS forces.)*
2. **MSA electrostatic excess chemical potential $\mu_i^{\text{MSA}}$ (Pillar 1b):** Captures
   finite-size ionic-atmosphere screening up to ~1–2 M.[^blum1975][^blumhoye1977]
   - *Non-electroneutral reciprocity requirement:* Blum's (1975)[^blum1975] bulk-neutral algebraic $\mu_i^{\text{MSA}}$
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
   dipolar-microfield decrement parameters ($\alpha_i$)[^gavish2016] and Booth high-field water-dipole alignment
   ($\varepsilon_r$ halves near $|\mathbf{E}| \approx 0.5\text{ V/nm}$),[^booth1951] coupled through the exact
   Legendre integral above so bulk decrement and EDL field saturation flow from one physical
   ion-parameter table (`nanopnp/corrections/v0.6+`).
4. **Jones–Dole–Falkenhagen + viscoelectric viscosity $\eta(\{c_j\}, |\mathbf{E}|, T) = \eta_{\text{bulk}}(\{c_j\}, T)\,(1 + f|\mathbf{E}|^2)$ (Pillar 2b):**
   Combines temperature-dependent pure-water $\eta_0(T)$ and lightweight per-ion
   Jones–Dole–Falkenhagen mixture viscosity ($\eta_{\text{bulk}}/\eta_0 = 1 + A\sqrt{I} + \sum_i B_i(T) c_i + D_{\text{mix}} I^2$,[^jonesdole1929][^falkenhagen1929][^jenkins1995]
   with Vand/Krieger–Dougherty crowding check at high $c$)[^vand1948][^krieger1959] with the viscoelectric field surge
   (Lyklema & Overbeek 1961;[^lyklema1961] directly measured in water via surface force balance by Jin et al.,
   *PNAS* 2022[^jin2022]). Unlike v1's purely geometric $f^w_\eta(d)$, the viscoelectric surge automatically
   vanishes at uncharged surfaces and strengthens at highly charged constrictions.
5. **Strict variational single-mobility transport $\mathbf{J}_i = -(c_i \mu_i^{\text{eff}}/F)\,\nabla\tilde{\mu}_i$ (Pillar 3a):**
   Fits today's per-species `FLUX` slots in `src/nanopnp/physics/coupled.py` while strictly enforcing
   Onsager-diagonal consistency[^onsager1931] ($D_i^{\text{eff}} \equiv \mu_i^{\text{eff}} V_T$ multiplying the
   entire electrochemical-potential gradient $\nabla\tilde{\mu}_i$, with $\mu_i^{\text{eff}}$ scaled
   by local viscosity/MSA mobility factors[^bernard1992a][^bernard1992b][^dufreche2005]). Chemical diffusion still departs from electrical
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
  flux matrix $\mathbf{J}_i = -\sum_j L_{ij}(\{c_k\}, |\mathbf{E}|, T)\,\nabla\tilde{\mu}_j$ (equivalent to concentrated-solution Stefan–Maxwell transport).[^onsager1931][^newman2004] Because
  $\mathbf{J}_i = \mathbf{0}$ still holds identically whenever $\nabla\tilde{\mu}_j = \mathbf{0}$,
  Phase B captures true non-Einstein cross-friction **without breaking exact zero-bias hydrostatic
  equilibrium ($\mathbf{u} = \mathbf{0}$)**, bridging smoothly from analytical MSA friction[^bernard1992a][^bernard1992b][^dufreche2005] below
  ~2 M to **MD-2 Mode A Green–Kubo Onsager matrices**[^green1954][^kubo1957] at high concentration.
- **Architectural cost:** Breaks `coupled_slots`'s per-species diagonal `FLUX` (`src/nanopnp/physics/coupled.py`)
  and per-species scalar drift stabilisation (`streamline`/`crosswind` in `src/nanopnp/physics/stabilisation.py`),
  requiring a coupled multi-species flux-matrix slot and a coupled transport stabilisation scheme.

### Phase C (Later research plugin & offline calibration): Multivalent overscreening and hydration layering

Deferred until Phase A is validated on 1:1 and mixed electrolytes.

- **Bazant–Storey–Kornyshev (BSK) fourth-order Poisson
  ($\varepsilon(1 - \ell_c^2 \nabla^2)\nabla^2 \phi = -\rho$):**[^bsk2011] Cylindrical-nanopore Monte Carlo
  benchmarks (`arXiv:2609.10103`, Sept 2026)[^nekoubin2026] confirm that standard PB–Stern already tracks MC well
  for 1:1 salts at realistic nanopore $\sigma$; BSK pays off specifically for **2:1 and 3:1
  multivalent salts** ($\text{CaCl}_2$, $\text{MgCl}_2$, $\text{LaCl}_3$) where overscreening and
  charge inversion occur, provided it uses de Souza & Bazant's outer-Helmholtz-plane Maxwell-stress
  BC[^desouza2020] and a calibrated correlation length $\ell_c$. Ships as an optional mixed-FEM research model
  plugin (doubles potential DOFs, modifies `NUM-28` Maxwell stress, and requires $\Gamma_{p+m}$
  transmission BCs).
- **Offline cDFT / Fundamental Measure Theory (FMT):**[^rosenfeld1989][^roth2010] Purely local-density models (BMCSL, local MSA)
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
   identically to Gouy–Chapman 1D EDL profiles,[^gouy1910][^chapman1913] classical slit EOF, and Rice–Whitehead /
   Smoluchowski cylindrical-pore conductance.[^rice1965]
2. **Zero-bias hydrostatic equilibrium (Gibbs–Duhem variational check):** On a sharp-boundary
   ($\chi = 0$ in $\Omega_w$) strongly charged nanopore at $\Delta V = 0$ with symmetric reservoirs,
   verify $\|\mathbf{J}_i\| \to 0$ and $\|\mathbf{u}\| \to 0$ to solver tolerance despite steep
   $\nabla c_i$, $\nabla\varepsilon_r$, and $|\mathbf{E}|$ gradients. Any non-zero parasitic vortex
   immediately flags a broken free-energy conjugate term.
3. **1D exact / semi-analytical nonlinear ODE checks:**
   - Equal-size steric limit matches Bikerman/Borukhov analytical PB;[^bikerman1942][^borukhov1997] unequal-size 1D planar EDL
     matches high-precision ODE integration of BMCSL–MSA–PB.
   - 1D Booth–Langevin–Poisson planar double-layer differential capacitance $C(\phi_0)$ matches the
     exact closed-form first integral.[^booth1951]
   - Bulk conductivity reproduces the exact Debye–Hückel–Onsager limiting slope
     $\Lambda(c) = \Lambda_0 - S\sqrt{c}$ as $c \to 0$.[^dh1923][^onsager1926]
4. **Tier 2 Method of Manufactured Solutions (MMS):**[^roache2002] Match `nanopnp`'s Tier 2 MMS discipline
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

[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^dh1923]: P. Debye and E. Hückel, *Zur Theorie der Elektrolyte. I. Gefrierpunktserniedrigung und
verwandte Erscheinungen*, *Phys. Z.* **24**, 185–206 (1923); *II. Das Grenzgesetz für die elektrische
Leitfähigkeit*, *Phys. Z.* **24**, 305–325 (1923).
[^onsager1926]: L. Onsager, *Zur Theorie der Elektrolyte. I*, *Phys. Z.* **27**, 388–392 (1926);
*Zur Theorie der Elektrolyte. II*, *Phys. Z.* **28**, 277–298 (1927).
[^onsagerfuoss1932]: L. Onsager and R. M. Fuoss, *Irreversible Processes in Electrolytes. Diffusion,
Conductance and Viscous Flow in Arbitrary Mixtures of Strong Electrolytes*, *J. Phys. Chem.*
**36**(11), 2689–2778 (1932), `https://doi.org/10.1021/j150341a001`.
[^bikerman1942]: J. J. Bikerman, *XXXIX. Structure and capacity of electrical double layer*,
*Philos. Mag.* **33**(220), 384–397 (1942), `https://doi.org/10.1080/14786444208520813`.
[^borukhov1997]: I. Borukhov, D. Andelman, and H. Orland, *Steric Effects in Electrolytes: A Modified
Poisson-Boltzmann Equation*, *Phys. Rev. Lett.* **79**(3), 435–438 (1997),
`https://doi.org/10.1103/PhysRevLett.79.435`.
[^boublik1970]: T. Boublík, *Hard-Sphere Equation of State*, *J. Chem. Phys.* **53**(1), 471–472
(1970), `https://doi.org/10.1063/1.1673824`.
[^mansoori1971]: G. A. Mansoori, N. F. Carnahan, K. E. Starling, and T. W. Leland, *Equilibrium
Thermodynamic Properties of the Mixture of Hard Spheres*, *J. Chem. Phys.* **54**(4), 1523–1525
(1971), `https://doi.org/10.1063/1.1675048`.
[^blum1975]: L. Blum, *Mean spherical model for asymmetric electrolytes: I. Method of solution*,
*Mol. Phys.* **30**(5), 1529 (1975), `https://doi.org/10.1080/00268977500103051`.
[^blumhoye1977]: L. Blum and J. S. Høye, *Mean spherical model for asymmetric electrolytes. 2.
Thermodynamic properties and the pair correlation function*, *J. Phys. Chem.* **81**(13), 1311–1316
(1977), `https://doi.org/10.1021/j100528a019`.
[^bernard1992a]: O. Bernard, W. Kunz, P. Turq, and L. Blum, *Self-diffusion in electrolyte solutions
using the mean spherical approximation*, *J. Phys. Chem.* **96**(1), 398–403 (1992),
`https://doi.org/10.1021/j100180a074`.
[^bernard1992b]: O. Bernard, W. Kunz, P. Turq, and L. Blum, *Conductance in electrolyte solutions
using the mean spherical approximation*, *J. Phys. Chem.* **96**(9), 3833–3840 (1992),
`https://doi.org/10.1021/j100188a049`.
[^dufreche2005]: J.-F. Dufrêche, O. Bernard, S. Durand-Vidal, and P. Turq, *Analytical Theories of
Transport in Concentrated Electrolyte Solutions from the MSA*, *J. Phys. Chem. B* **109**(20),
9873–9884 (2005), `https://doi.org/10.1021/jp050387y`.
[^booth1951]: F. Booth, *The Dielectric Constant of Water and the Saturation Effect*, *J. Chem. Phys.*
**19**(4), 391–394 (1951), `https://doi.org/10.1063/1.1748233`.
[^gavish2016]: N. Gavish and K. Promislow, *Dependence of the dielectric constant of electrolyte
solutions on ionic concentration: A microfield approach*, *Phys. Rev. E* **94**(1), 012611 (2016),
`https://doi.org/10.1103/PhysRevE.94.012611`.
[^benyaakov2011]: D. Ben-Yaakov, D. Andelman, and R. Podgornik, *Dielectric decrement as a source of
ion-specific effects*, *J. Chem. Phys.* **134**(7), 074705 (2011),
`https://doi.org/10.1063/1.3549915`.
[^frydel2011]: D. Frydel, *Polarizable Poisson–Boltzmann equation: The study of polarizability
effects on the structure of a double layer*, *J. Chem. Phys.* **134**(23), 234704 (2011),
`https://doi.org/10.1063/1.3598476`.
[^hatlo2012]: M. M. Hatlo, R. van Roij, and L. Lue, *The electric double layer at high surface
potentials: The influence of excess ion polarizability*, *EPL* **97**(2), 28010 (2012),
`https://doi.org/10.1209/0295-5075/97/28010`.
[^landau1984]: L. D. Landau, E. M. Lifshitz, and L. P. Pitaevskii, *Electrodynamics of Continuous
Media*, 2nd ed., Course of Theoretical Physics Vol. 8 (Pergamon / Butterworth-Heinemann, 1984),
ISBN 978-0-7506-2634-7.
[^jonesdole1929]: G. Jones and M. Dole, *The Viscosity of Aqueous Solutions of Strong Electrolytes
with Special Reference to Barium Chloride*, *J. Am. Chem. Soc.* **51**(10), 2950–2964 (1929),
`https://doi.org/10.1021/ja01385a012`.
[^falkenhagen1929]: H. Falkenhagen and M. Dole, *Phys. Z.* **30**, 611–622 (1929).
[^jenkins1995]: H. D. B. Jenkins and Y. Marcus, *Viscosity B-Coefficients of Ions in Solution*,
*Chem. Rev.* **95**(8), 2695–2724 (1995), `https://doi.org/10.1021/cr00040a004`.
[^vand1948]: V. Vand, *Viscosity of Solutions and Suspensions. I. Theory*, *J. Phys. Colloid Chem.*
**52**(2), 277–299 (1948), `https://doi.org/10.1021/j150458a001`.
[^krieger1959]: I. M. Krieger and T. J. Dougherty, *A Mechanism for Non-Newtonian Flow in Suspensions
of Rigid Spheres*, *Trans. Soc. Rheol.* **3**(1), 137–152 (1959),
`https://doi.org/10.1122/1.548848`.
[^lyklema1961]: J. Lyklema and J. Th. G. Overbeek, *On the interpretation of electrokinetic
potentials*, *J. Colloid Sci.* **16**(5), 501–512 (1961).
[^jin2022]: D. Jin, Y. Hwang, L. Chai, N. Kampf, and J. Klein, *Direct measurement of the
viscoelectric effect in water*, *Proc. Natl. Acad. Sci. U.S.A.* **119**(1), e2113690119 (2022),
`https://doi.org/10.1073/pnas.2113690119`.
[^onsager1931]: L. Onsager, *Reciprocal Relations in Irreversible Processes. I.*, *Phys. Rev.*
**37**(4), 405–426 (1931), `https://doi.org/10.1103/PhysRev.37.405`; *II.*, *Phys. Rev.*
**38**(12), 2265–2279 (1931), `https://doi.org/10.1103/PhysRev.38.2265`.
[^newman2004]: J. Newman and K. E. Thomas-Alyea, *Electrochemical Systems*, 3rd ed.
(Wiley-Interscience, 2004), ISBN 978-0-471-47756-3.
[^green1954]: M. S. Green, *Markoff Random Processes and the Statistical Mechanics of Time-Dependent
Phenomena. II. Irreversible Processes in Fluids*, *J. Chem. Phys.* **22**(3), 398–413 (1954),
`https://doi.org/10.1063/1.1740082`.
[^kubo1957]: R. Kubo, *Statistical-Mechanical Theory of Irreversible Processes. I. General Theory and
Simple Applications to Magnetic and Conduction Problems*, *J. Phys. Soc. Jpn.* **12**(6), 570–586
(1957), `https://doi.org/10.1143/JPSJ.12.570`.
[^bsk2011]: M. Z. Bazant, B. D. Storey, and A. A. Kornyshev, *Double Layer in Ionic Liquids:
Overscreening versus Crowding*, *Phys. Rev. Lett.* **106**(4), 046102 (2011),
`https://doi.org/10.1103/PhysRevLett.106.046102` (Erratum: *Phys. Rev. Lett.* **109**, 149903, 2012,
`https://doi.org/10.1103/PhysRevLett.109.149903`).
[^desouza2020]: J. P. de Souza and M. Z. Bazant, *Continuum Theory of Electrostatic Correlations at
Charged Surfaces*, *J. Phys. Chem. C* **124**(21), 11414–11421 (2020),
`https://doi.org/10.1021/acs.jpcc.0c01261`.
[^nekoubin2026]: N. Nekoubin, D. Fertig, D. Boda, and M. Janssen, *Modeling electrolytes in nanopores
by Monte Carlo simulations and the Bazant--Storey--Kornyshev model*, arXiv:2609.10103 (2026),
`https://arxiv.org/abs/2609.10103`.
[^rosenfeld1989]: Y. Rosenfeld, *Free-energy model for the inhomogeneous hard-sphere fluid mixture
and density-functional theory of freezing*, *Phys. Rev. Lett.* **63**(9), 980–983 (1989),
`https://doi.org/10.1103/PhysRevLett.63.980`.
[^roth2010]: R. Roth, *Fundamental measure theory for hard-sphere mixtures: a review*, *J. Phys.:
Condens. Matter* **22**(6), 063102 (2010), `https://doi.org/10.1088/0953-8984/22/6/063102`.
[^avni2022]: Y. Avni, R. M. Adar, D. Andelman, and H. Orland, *Conductivity of Concentrated
Electrolytes*, *Phys. Rev. Lett.* **128**(9), 098002 (2022),
`https://doi.org/10.1103/PhysRevLett.128.098002`.
[^gouy1910]: M. Gouy, *Sur la constitution de la charge électrique à la surface d'un électrolyte*,
*J. Phys. Theor. Appl.* **9**(1), 457–468 (1910), `https://doi.org/10.1051/jphystap:019100090045700`.
[^chapman1913]: D. L. Chapman, *LI. A contribution to the theory of electrocapillarity*, *Philos.
Mag.* **25**(148), 475–481 (1913), `https://doi.org/10.1080/14786440408634187`.
[^rice1965]: C. L. Rice and R. Whitehead, *Electrokinetic Flow in a Narrow Cylindrical Capillary*,
*J. Phys. Chem.* **69**(11), 4017–4024 (1965), `https://doi.org/10.1021/j100895a062`.
[^roache2002]: P. J. Roache, *Code Verification by the Method of Manufactured Solutions*, *J. Fluids
Eng.* **124**(1), 4–10 (2002), `https://doi.org/10.1115/1.1436090`.
