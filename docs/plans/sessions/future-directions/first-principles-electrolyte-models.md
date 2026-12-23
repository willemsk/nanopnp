# Electrolyte models beyond v1 — consistent thermodynamics, pH, and multi-species transport

See [00-overview.md](00-overview.md) for the decision log, v1 prerequisites, and pre-implementation
spikes.

**Status:** revised 18 December 2026 after a physics and feasibility review of the first draft (pull
request #910). The author confirmed the priorities under *What the author needs first* during that
review, and on the same day chose the transport law of step 3, the place of the research closures and
the route of step 0, each from options the review put. Those choices become rulings of
`specification/history/` at `/np-plan project` (`RUL-P8.4-13`). A number marked *review estimate* was computed in the review
from recalled handbook values or an order-of-magnitude argument; re-derive it from the published
tables before any clause cites it.

## Where v1 stands

Today's validated ePNP-NS model (`data/corrections/willems2020_nacl.yaml`)[^willems2020] is accurate
on NaCl with ClyA-AS. Five of its properties bound what it can do next:

1. **Whole-charge protonation (`PHY-16` step 3).** Each titratable group takes the whole charge of
   the state PROPKA gives it at the case's `ph`, so a group flips at its pKa. A ring of one residue
   in a $C_{12}$ pore then changes by 12 e at once, and a pH series near a pKa cannot be modelled.
   Fractional protonation is `FR-43` (Phase 9, v0.10).
2. **One driver inside non-neutral double layers (`CON-05`).** Every coefficient follows the local
   mean concentration $\langle c \rangle$, and the specification names this as the origin of the
   residual discrepancy below 0.05 M. At 50 mM the Debye length is about 1.4 nm against a ClyA-AS
   constriction radius of about 1.65 nm, so most of the lumen is double layer.
3. **Mismatched $D_i$ and $\mu_i$ (`PHY-14`, `VER-05`).** $D_i$ is fitted to self-diffusion data and
   $\mu_i$ to conductivity data, so $D_i/\mu_i$ rises to 1.2–1.7 $V_T$ between 0.15 M and 3 M. That
   mismatch is what lets v1 reproduce both the bulk conductivity and, approximately, the salt
   diffusion coefficient. It has three costs. A zero-flux double layer is not Boltzmann-distributed:
   the counter-ion enrichment follows $\exp(-z_i \phi\,\mu_i/D_i)$, so at $\phi = -2V_T$ and a ratio
   of 1.5 a cation enriches 3.8-fold where 7.4-fold is expected. No exact state of rest exists at
   zero bias, and no test asserts $\mathbf{u} = \mathbf{0}$ there. The validated default carries no
   dielectric body force (`PHY-08`); `PHY-23`'s switch adds the linear pair.
4. **One salt, one temperature, no buffer.** A correction file holds one electrolyte at one
   temperature, and the case checks refuse another temperature. The buffer of the experiments (10 mM
   MOPS or 15 mM Tris at pH 7.5,
   `knowledge/03-nanopore-biology/05-single-channel-electrophysiology.md`,
   `knowledge/05-analyte-and-forces/08-validation-targets.md`) is not modelled. *Review estimate:*
   10 mM MOPS at pH 7.5 (pKa about 7.2) adds about 6.7 mM of MOPS⁻ and of Na⁺, about 12 % of all
   ions at 50 mM NaCl.
5. **Mean-field electrostatics.** Ion–ion correlations and ion binding to the pore's residues, which
   matter for multivalent counter-ions, are absent.

## What the author needs first

Confirmed by the author on 18 December 2026:

- **Low salt**, 50 to 150 mM.
- **Unequal reservoirs**, which experiments use to measure reversal potentials. `FR-48` already
  gives each reservoir its own concentration of one salt, with the Ag/AgCl electrodes' term
  (`PHY-09`'s NOTE on unequal reservoirs; `VER-95`).
- **pH as a first-class condition.** The author holds several datasets of peptide and protein
  sensing at different pH values, on PlyAB and on FraC (constriction about 1.6 nm), with markedly
  different trapping behaviour.
- **CaCl₂ currents** matter experimentally (fluorescence-based current measurement by calcium
  imaging), yet salts of unequal valence are hard, and they must not make the first phase
  intractable.
- **Phase A stays tractable** as a starting point.

## Guiding principle: consistent thermodynamics, kept apart from the choice of closures

The first draft bundled three changes that are separable, and only the first is free of risk:

| Change | Effect on accuracy |
|---|---|
| A variational structure: Poisson, the chemical potentials and the body force all derive from one free-energy density | None lost; it removes the three costs of boundary 3 |
| A strictly diagonal transport law, one mobility per ion with the Einstein relation exact | Loses the salt diffusion coefficient (see *Step 3*) |
| Theory closures (BMCSL, local MSA, Booth, viscoelectric) in place of fitted bulk and wall laws | Uncontrolled; see *Research closures* |

Consistency is not accuracy, and it does not need first-principles closures: measured bulk data can
feed a consistent structure. Phase A below therefore keeps the structure and feeds it with data.

### The structure

Take one Legendre-transformed free-energy (electric-enthalpy) density, with
$\mathbf{E} = -\nabla\phi$:[^landau1984]

$$\tilde{f}(\{c_j\}, \mathbf{E}, T) = f_{\text{id}}(\{c_j\}, T) + f_{\text{ex}}(\{c_j\}, T) - \int_0^{|\mathbf{E}|} \varepsilon_0\,\varepsilon_r(\{c_j\}, E', T)\,E'\,dE'$$

- **Poisson (`PHY-03`):**
  $\mathbf{D}_{\text{phys}} = -\partial\tilde{f}/\partial\mathbf{E} = \varepsilon_0\varepsilon_r\mathbf{E}$.
  `PHY-09` writes $\mathbf{D} = -\varepsilon_0\varepsilon_r\nabla\phi$, which is the same field, so
  the surface-charge jump at `Γ_p+m` needs no sign reconciliation.
- **Nernst–Planck (`PHY-05`, `PHY-23`):**
  $\tilde{\mu}_i = \partial\tilde{f}/\partial c_i + z_i F\phi$, whose dielectric part is
  $$\mu_i^{\text{diel}} = -\int_0^{|\mathbf{E}|} \varepsilon_0 \frac{\partial\varepsilon_r(\{c_j\}, E', T)}{\partial c_i}\,E'\,dE'$$
  For a permittivity that does not depend on the field this is `PHY-23`'s
  $-\tfrac{1}{2}\varepsilon_0(\partial\varepsilon_r/\partial c_i)|\mathbf{E}|^2$, the form the
  modified Poisson–Boltzmann literature gives.[^benyaakov2011][^frydel2011][^hatlo2012] The integral
  form for a field-dependent permittivity follows from the thermodynamic potential alone and is
  this note's own step; those three papers do not state it.
- **Navier–Stokes (`PHY-07`, `PHY-08`):** with $p$ the mechanical pressure, the body force is
  $\rho_{\text{ion}}\mathbf{E} + \mathbf{f}_{\text{diel}}$ with
  $\mathbf{f}_{\text{diel}} = +\sum_i \mu_i^{\text{diel}}\nabla c_i$: only the concentrations'
  gradients enter under the integral, never $(\partial\varepsilon_r/\partial|\mathbf{E}|)\nabla|\mathbf{E}|$.
  (If used beside a blend-band or field-dependent permittivity, Phase 11's analyte force split in
  `NUM-28` must stay aligned with this $\mathbf{f}_{\text{diel}}$.)
- **Rest at equilibrium:** where $\nabla\tilde{\mu}_i = \mathbf{0}$ for every ion, the body force
  equals $\nabla\big(\Pi_{\text{loc}} + \sum_i c_i\mu_i^{\text{diel}}\big)$, with
  $\Pi_{\text{loc}} = \sum_i c_i\,\partial(f_{\text{id}} + f_{\text{ex}})/\partial c_i - (f_{\text{id}} + f_{\text{ex}})$,
  so the pressure balances it and $\mathbf{u} = \mathbf{0}$, provided every flux vanishes with
  $\nabla\tilde{\mu}_j$.

Four statements of the first draft are corrected here:

- **The blend band.** The first draft said that `PHY-20`'s solid blend breaks the state of rest
  locally. The review's derivation finds no such term: the identity above uses the total gradient of
  $\mu_i^{\text{diel}}$, so it holds for a permittivity that also depends on position, as long as
  Nernst–Planck and Navier–Stokes read the same $\mu_i^{\text{diel}}$ and Navier–Stokes applies the
  composition-only force $\mathbf{f}_{\text{diel}} = +\sum_i \mu_i^{\text{diel}}\nabla c_i$.
  *Implementation warning for Spike 5:* v1's `flow.dielectric_force`
  (`src/nanopnp/physics/flow.py:99–150`) calls `permittivity_gradient` → `blend_gradient`, which
  computes the total gradient $\nabla\varepsilon_{\text{eff}}$ and therefore includes the solid-jump
  term $-\tfrac{1}{2}\varepsilon_0|\mathbf{E}|^2(\varepsilon_p - \varepsilon_{r,f})\nabla\chi$
  (physically a force on the rigid protein, not the mobile liquid) as well as any spatial
  $+\chi\nabla\varepsilon_p$ or $(1-\chi)(\partial\varepsilon_{r,f}/\partial d)\nabla d$ terms.
  The variational model must assemble $+\sum_i \mu_i^{\text{diel}}\nabla c_i$ directly rather than
  reusing `blend_gradient`; Spike 5 checks the blend band numerically.
- **No osmotic offset under the mechanical pressure.** Both reservoirs are at ambient pressure, and
  `PHY-09`'s NOTE on unequal reservoirs already models no pressure difference. An offset
  $\Delta\Pi_{\text{osm}}$ belongs only to a formulation that solves for the reduced pressure
  $p - \Pi_{\text{loc}} - \sum_i c_i\mu_i^{\text{diel}}$ with the force written as
  $-\sum_i c_i\nabla\tilde{\mu}_i$. The two formulations must never be mixed: for 1 M against
  0.15 M the offset is tens of atmospheres. The test is that an uncharged pore between unequal
  reservoirs carries no net flow.
- **Rest holds to the discretisation's order, not to solver tolerance.** `NUM-01`'s Taylor–Hood pair
  is not pressure-robust: a body force that is nearly a gradient leaves a velocity error that scales
  with the pressure and falls with the mesh.[^john2017] The reduced-pressure form above is exactly
  balanced when the discrete $\tilde{\mu}_i$ are constant, and is the remedy to weigh if the
  residual flow matters.[^fuhrmann2015]
- **A bulk free energy does not fix the double layer.** Bulk data define $f_{\text{ex}}$ on
  electroneutral compositions only. Adding any function of the charge density
  $\sum_i z_i c_i$ that vanishes at zero leaves the bulk unchanged and shifts every $\mu_i$ inside a
  double layer by $z_i$ times its derivative. Each extension away from neutrality is therefore a
  modelling hypothesis, tested at Rung 3, not a derivation. The density-functional literature avoids
  the purely local form for this reason: the RFD functional takes an electroneutral reference
  fluid,[^gillespie2002] and the functionalised MSA uses weighted densities.[^rothgillespie2016]
  Thermodynamically consistent generalised Nernst–Planck models also carry a solvent species and a
  pressure term in each $\mu_i$,[^dreyer2013] which this structure leaves out.

**Ablation discipline:** the conjugate pair is the default of a model built on this structure.
Dropping one member needs an explicit non-default override that marks the run's manifest (`FR-25`)
as thermodynamically inconsistent.

## Phase A: a consistent, data-fed model

Phase A keeps v1's fitted bulk laws, its Borukhov sterics (`PHY-05`, both ions at 0.5 nm) and its
wall functions (`PHY-10`), places them in the structure above, and adds what the author's priorities
need. Step 0 belongs to v1; steps 1 to 3 are post-v1 and each is useful alone.

### Step 0 — Fractional protonation (`FR-43`, v1 Phase 9)

A pH series needs each titratable group's charge averaged over its states at the pH. `PHY-16`
step 3's NOTE already defines that average for display; `FR-43` makes the solve read it.

- **Route (author, 18 December 2026):** the author will supply the customised PDB2PQR, and prefers
  either an implementation of the project's own, or a contribution to PDB2PQR upstream, or both,
  with the project's own removed once upstream lands.
- **Chosen (author, 18 December 2026), "Our own first":** build the project's own first, and treat upstream as
  optional. Step 2 needs each group's fraction as a function of the local pH inside the solve, which no tool that
  runs before the solve can supply. The customised PDB2PQR then serves as a reference for a
  cross-check.
- **One protonation run for a whole pH sweep:** run PDB2PQR once at a reference pH and
  apply each group's fractional charge the way `FR-38` applies a charge change, spread over PROPKA's
  charge-centre atoms. A charge change moves no atom, so every pH shares one density, contour and
  mesh. The price is that the titratable hydrogens keep the reference state's positions. `FR-38`
  itself changes a net charge "by an integer placed on its titratable group ... on every chain", so
  only its deposition mechanism is reused; a fractional charge needs the clause amended, which
  `/np-plan phase 9` records beside §8.2.51 BA9's.
- **A ruling to amend:** §8.2.51 BA9 starts `FR-43` from the customised PDB2PQR and moves the
  package to after v1.0 if it has not arrived by `/np-plan phase 9`. The route chosen
  removes that condition; the amendment is recorded at that round.
- **The analyte titrates too.** Trapping changes with pH partly because the peptide or protein
  changes charge. Phase 11's analyte bodies (`FR-21`, `FR-22`) need the same treatment.

### Step 1 — A multi-species electrolyte with each reservoir's own composition

Reversal potentials, buffers and calcium imaging (a different salt on each side) all need the same
generalisation.

- **Species:** any number of ions and neutral species, among them buffer pairs. `Electrolyte` is
  written for several species; the correction file and the case's reservoirs are not.
- **Reservoirs:** each reservoir's composition by species, electroneutral by a case check.
- **Activities at the boundaries:** the reservoirs' boundary values and the electrodes' term read
  activities. `PHY-09`'s NOTE records that concentrations standing for activities leave the
  electrodes' term off by a few millivolts at molar salt.
- **Keep the chloride rule.** `pipeline/reservoirs.py` refuses unequal reservoirs without `Cl-`
  because Ag/AgCl electrodes read chloride. That rule is physics and stays. A salt-bridge option,
  which removes the electrodes' term, serves experiments that use agar bridges.
- **Correction schema `nanopnp/corrections/v0.6`:** several salts (KCl, LiCl, CsCl, CaCl₂) and
  temperatures in v1's fitted forms. This alone gives new salts without a new model.
- **Open:** the driver for a salt of unequal valence. The physics rules define $\langle c \rangle$
  as the unweighted mean, which equals the ionic strength only for a 1:1 salt.

### Step 2 — Titratable charge regulated by the local pH

The local pH differs from the bulk's by one unit for each 59 mV of local potential, so a lumen at
−30 to −60 mV sits 0.5 to 1 unit below the bulk. The effect is largest where the pH is near a pKa,
which is the acidic experiments' case.[^ninham1971]

- **Transport total buffer and labile proton excess, not uncoupled HB/B or free H⁺:**
  - *Why uncoupled HB and B break under bias:* Treating acid HB and base B as two ordinary
    non-reacting species ($\nabla\cdot\mathbf{J}_{\text{HB}} = 0$, $\nabla\cdot\mathbf{J}_{\text{B}} = 0$)
    and reading $\text{pH}_{\text{loc}} = \text{p}K_{\text{buf}} + \log_{10}(a_{\text{B}}/a_{\text{HB}})$
    reproduces the proton's Boltzmann shift exactly at equilibrium ($\Delta V = 0$). Under an
    applied voltage, however, one conjugate is charged (e.g. MOPS⁻ or TrisH⁺) and migrates strongly
    while the other is neutral (MOPS⁰ or Tris⁰); conserving $\mathbf{J}_{\text{HB}}$ and
    $\mathbf{J}_{\text{B}}$ separately omits microsecond-fast acid–base interconversion
    ($\text{HB} \rightleftharpoons \text{B} + \text{H}^+$) and lets $\text{pH}_{\text{loc}}$ drift
    unphysically under polarisation.
  - *Exact fast-equilibrium 2-PDE reduction (same 2 DOFs, zero stiff reactions):* Eliminate the fast
    dissociation rate analytically — standard in microfluidic electrokinetics[^palusinski1986][^persat2009a][^persat2009b][^bercovici2009] —
    by solving two conservation laws in the smooth $O(1)$ unknowns $(c_{\text{buf}}, \text{pH})$:
    total buffer $\nabla\cdot\big(\sum_{k=0}^{N}\mathbf{J}_{\text{H}_k\text{B}}\big) = 0$ and
    total labile proton excess
    $\nabla\cdot\big(\mathbf{J}_{\text{H}^+} - \mathbf{J}_{\text{OH}^-} + \sum_{k=1}^{N} k\,\mathbf{J}_{\text{H}_k\text{B}}\big) = 0$
    (reducing to $\mathbf{J}_{\text{HB}} + \mathbf{J}_{\text{B}}$ and
    $\mathbf{J}_{\text{H}^+} - \mathbf{J}_{\text{OH}^-} + \mathbf{J}_{\text{HB}}$ for a monoprotic
    buffer $N = 1$). With standard state $c^\circ = 1\text{ M}$, the algebraic equilibria recover
    $a_{\text{H}^+} = 10^{-\text{pH}}$, $a_{\text{OH}^-} = K_w 10^{\text{pH}}$, and every
    monoprotic or polyprotic buffer state in closed form; to preserve Rung 1.2 rest, either the
    dissociation equilibria read the same activities $a_s = \gamma_s c_s / c^\circ$ generated by
    $\tilde{f}$ (so $\sum \nu_s \tilde{\mu}_s = 0$ holds pointwise) or trace buffer and water
    species carry $\mu_s^{\text{ex}} = \mu_s^{\text{diel}} = 0$ ($\gamma_s = 1$,
    $c_{\text{H}^+} = c^\circ 10^{-\text{pH}}$, $c_{\text{OH}^-} = c^\circ K_w 10^{\text{pH}}$).
    Every charged buffer conjugate and $\text{H}^+$/$\text{OH}^-$ enters Poisson's $\rho_{\text{ion}}$
    and Navier–Stokes' $\rho_{\text{ion}}\mathbf{E}$. This preserves exact acid–base interconversion
    under bias and unequal reservoirs, keeps $\text{pH} \in [1, 13]$ well conditioned without
    separate H⁺/OH⁻ stiffness, handles polyprotic buffers (citrate, phosphate) in still two PDEs
    rather than one per protonation state, and covers acidic / weak-buffer regimes directly (for
    context, *review estimate* of the free proton's share
    $D_{\text{H}}c_{\text{H}}/(D_{\text{buf}}c_{\text{buf}})$: about $4\times10^{-5}$ at pH 7.5
    with 10 mM buffer, 0.03 at pH 4 with 50 mM, and 0.13 at pH 4 with 10 mM). *Numerics notes:*
    because $(c_{\text{buf}}, \text{pH})$ are cross-coupled composite PDEs, Step 2 already needs
    composite flux and stabilisation slots (not only Step 3); `pH` is already logarithmic and is
    never exponentiated under `NUM-02`'s log-concentration variables; weak-buffer rows scale their
    Jacobian with the local buffer capacity $\beta_{\text{buf}}$; and pure unbuffered water
    ($c_{\text{buf}} = 0$) drops to a 1-PDE labile-proton-excess solve.
  - *Correction of 23 December 2026, from Spike 5c:* the reduction is the limit of a reaction
    that is fast against transit, and a pore of a few nanometres is not in that limit. The
    interconversion above is fast on the microsecond scale, whereas an ion crosses a 6 nm pore at
    100 mV in about 1 ns (H⁺) to 8 ns (a buffer species). With 10 mM of an acetate-like buffer at
    pH 4 and ±100 mV, a four-species model at acetic acid's published rate carries conserved
    fluxes 16 to 19 % away from the reduction's and within 1.4 % of the uncoupled species', and
    its pH on the axis differs from the reduction's by up to 0.15. The independent check found
    reaction times of 15 to 1,280 ns and a reaction length of 7 to 9 nm there, and that a 30 nm
    membrane still leaves a gap of 0.085 in pH, most of the gain with length coming without any
    reaction. "Uncoupled HB and B break under bias" therefore holds in the reservoirs and over
    lengths well beyond the reaction length, and inside a short pore the uncoupled species are
    the nearer limit. The reduction and the uncoupled species bracket the truth, and a
    finite-rate model lies between them. The reduction's formulation itself is sound: it holds
    the equilibrium at rest and agrees with the four-species model as the rate grows. The case
    run is one buffer, one pH and one pore; see the spike's
    [check](spikes/spike-5c-species-buffer-cost/check.md).
- **The fixed charge becomes a function of the local pH:**
  $\rho_{\text{f}}(\mathbf{x}) = \rho_{\text{fix}}(\mathbf{x}) + \sum_k n_k(\mathbf{x})\,q_k(\text{pH}_{\text{loc}}(\mathbf{x}))$,
  with $n_k$ the deposited site density of group class $k$ and $q_k$ the average of step 0. Poisson
  gains a local, monotone nonlinear source.
- **Only groups near the pH are regulated.** ClyA-AS holds 1,092 titratable groups
  (`knowledge/07-software-stack/the-molecular-suite-in-the-rebuilt-workbench.md`). Groups whose pKa
  lies several units from the pH stay fixed, and the rest are binned by pKa.
- **Do not count electrostatic coupling twice — without losing 2D salt bridges.** PROPKA3 decomposes
  $\text{p}K_a = \text{p}K_{\text{model}} + \Delta\text{p}K_{\text{desolv}} + \Delta\text{p}K_{\text{H-bond}} + \Delta\text{p}K_{\text{Coulomb}}$,[^olsson2011]
  so feeding PROPKA's full $\text{p}K_a$ directly into a continuum potential $\phi$ double-counts
  long-range charge–charge coupling. Conversely, dropping *all* of $\Delta\text{p}K_{\text{Coulomb}}$
  in 2D (`CON-04`) strips short-range atomistic salt bridges (3–6 Å between neighbouring or buried
  side chains) that an azimuthally averaged $\phi(r, z)$ cannot reconstruct. Step 2 should therefore
  benchmark two treatments against the PlyAB and FraC pH series: (a) retaining short-range/buried
  $\Delta\text{p}K_{\text{Coulomb}}$ while letting continuum $\phi$ supply diffuse/long-range shifts,
  vs. (b) anchoring PROPKA's full $\text{p}K_a$ at a reference state potential $\phi_{\text{ref}}$
  so $\phi - \phi_{\text{ref}}$ supplies the shift with salt, pH, and bias.
- **The ring sees itself.** In 2D each group sees its own azimuthally smeared charge, so the pKa
  shift of a ring is approximate (`CON-04`).
- **Uncertainty bands.** PROPKA's error is about one pKa unit,[^olsson2011] which at pH = pKa moves
  a group between about 10 % and 90 % charged. `FR-47`'s adjoint gives the sensitivity of a quantity
  to every atomic charge in one solve, so a band from the pKa uncertainty costs one more solve.

### Step 3 — Consistent transport for the main salt

A binary electrolyte has three independent transport coefficients: the conductivity $\kappa$, a
transference number $t_+$ and the salt diffusion coefficient $D_{\text{salt}}$.[^miller1966][^newman2004] A diagonal law with
the Einstein relation exact has two. *Review estimate* for NaCl at 25 °C: with the mobilities set
from $\kappa$ and $t_+$, a diagonal law gives $D_{\text{salt}}$ about 16 % low at 0.1 M and 29 % low
at 1 M; set from self-diffusion instead, it gives $\kappa$ about 20 % high at 1 M. MSA transport
theory agrees that conductance, self-diffusion and mutual diffusion carry different
corrections.[^bernard1992a][^bernard1992b][^dufreche2005] A symmetric-salt conductance is little
affected. Whatever a concentration gradient along the pore drives is affected: concentration
polarisation (which scales roughly as $1/D_{\text{salt}}$), rectification, the curvature of a
low-salt current–voltage curve, and the salt flux between unequal reservoirs.

- **Law:** the Onsager form $\mathbf{J}_i = -\sum_j L_{ij}\nabla\tilde{\mu}_j$ with a symmetric
  $L$,[^onsager1931] written as Stefan–Maxwell friction between cation, anion and solvent, with
  fluxes relative to the solvent (taking $\mathbf{v}_0 \approx \mathbf{u}$ in the dilute-solvent
  frame of `PHY-07`):
  $c_i\nabla\tilde{\mu}_i = \sum_{j \neq i} K_{ij}(\mathbf{v}_j - \mathbf{v}_i)$,
  $K_{ij} = RT\,c_i c_j/(c_T \mathcal{D}_{ij})$.[^newman2004] For a binary main salt in water,
  inverting the 2×2 friction matrix $\mathbf{M}$ gives an **explicit closed-form
  $\mathbf{L}(c_+, c_-) = \mathbf{M}^{-1}$** (no quadrature-point matrix inversion needed), and
  scaling all three pair diffusivities $(\mathcal{D}_{+0}, \mathcal{D}_{-0}, \mathcal{D}_{+-})$ by
  `PHY-10`'s wall factor $f^w_D(d)$ automatically preserves Onsager symmetry and
  positive-definiteness.
- **Data:** the three pair diffusivities $\mathcal{D}_{+0}$, $\mathcal{D}_{-0}$ and
  $\mathcal{D}_{+-}$ come from measured $\kappa$, $t_+$ and $D_{\text{salt}}$, and the thermodynamic
  factor from the measured mean activity coefficient, so that Borukhov's term plus a fitted
  remainder reproduces it. No theory closure is needed for one salt. *Positive-definiteness guard:*
  strictly positive pair diffusivities ($\mathcal{D}_{+0}, \mathcal{D}_{-0}, \mathcal{D}_{+-} > 0$,
  as in 1:1 NaCl and KCl) guarantee unconditional positive-definiteness of $\mathbf{L}$ for all
  $(c_+, c_-) \ge 0$. Where a concentrated ion-pairing or asymmetric salt (such as $\text{CaCl}_2$)
  admits fitted $\mathcal{D}_{+-} < 0$,[^newman2004][^fong2020] both the corrections loader and a
  runtime gate must check $\det(\mathbf{M}) > 0$ across the full non-electroneutral packing box
  $\Phi < 1$ — not only along the electroneutral bulk line — to prevent double-layer poles where
  counter-ion accumulation drives $c_+ \gg c_{\text{bulk}}$.
- **Inside a double layer** the cation–anion friction scales with $c_+c_-$ and switches off where
  co-ions are depleted. That is a physical answer to `CON-05`, and it is the hypothesis of the
  structure's fourth correction: Rung 3 tests it.
- **A dilute species** (a buffer ion) puts no friction back on the main salt, but its own flux
  carries the main ions' drag. Its pair diffusivities with the main ions are unmeasured for most
  buffers and start from its limiting mobility.
- **Cost:** the off-diagonal term breaks `coupled_slots`' per-species `FLUX` and the per-species
  `streamline` and `crosswind` stabilisation. The review did not study that code closely; Spike 5
  measures the cost.
- **Chosen (author, 18 December 2026), "Ion-ion friction":** Phase A aims for this law, in place of the first
  draft's strictly diagonal one. It is conditional on Spike 5: if the coupled flux cannot be
  stabilised at an acceptable cost, Phase A stops at step 2 and the diagonal law, with the Einstein
  relation exact, is the fallback.
- **`VER-05` stays v1's.** The new model is a registered model beside `epnp-ns`, not a change to
  the validated default.

### Code hooks and v1 blockers to clear for Phase A

| Component | Current v1 state | Phase A change |
|---|---|---|
| `src/nanopnp/charge/` (`protonation.py`, `edits.py`, `deposit.py`) | Whole charges at the case's `ph`; `FR-38` spreads a charge change over PROPKA's charge-centre atoms; the deposited charge is one field | Fractional charges (`FR-43`); a site-density field for each regulated class; a Poisson source that reads the local pH |
| `src/nanopnp/materials/corrections.py` (`nanopnp/corrections/v0.5`) | `CorrectionDocument` holds one `electrolyte` and one `temperature_K`, with `extra="forbid"` | `v0.6`: several salts and temperatures; each salt's $\kappa$, $t_+$, $D_{\text{salt}}$ and activity data or the coefficients fitted to them; buffer species with their pKa |
| `src/nanopnp/io/case.py`, `src/nanopnp/pipeline/{checks,reservoirs}.py` | `species`, `concentration_M` and one `trans_concentration_M`; `Cl-` required beside it (`PHY-09`); a `temperature_K` other than the file's refused | Each reservoir's composition by species (`nanopnp/case/v0.9+`); the chloride rule kept; the electrodes' term on chloride activity; a salt-bridge option |
| `src/nanopnp/physics/coefficients.py` | `NondimensionalCoefficients` passes `driver_M` and `wall_distance_nm` to `Electrolyte.*` | Also expose $\{c_j\}$ and the ionic strength, keeping `driver_M` for v1; its consumers are `coupled_model.py`, `flow.py`, `nernst_planck.py`, `kernel.py`, `interface.py`, `post/forces.py` and `validation/mms.py` |
| `src/nanopnp/physics/{nernst_planck,flow}.py` | `excess_potential_gradient` and `dielectric_force` hold `PHY-23`'s linear pair, refused beside `log_variables` (`NUM-02`) | A `FreeEnergyModel` on the registered model that supplies each $\mu_i^{\text{ex}}$ and its conjugate force, differentiated analytically so that both variable sets work |
| `src/nanopnp/physics/{coupled,kernel,stabilisation}.py` | Per-species `FLUX` slots (`extra_order=0`) and per-species `streamline` and `crosswind` slots | Composite flux and stabilisation slots for both Step 2's cross-coupled $(c_{\text{buf}}, \text{pH})$ rows (`pH` exempt from `NUM-02` exponentiation, Jacobian scaled with $\beta_{\text{buf}}$) and Step 3's coupled two-ion Stefan–Maxwell flux (Spike 5) |
| `src/nanopnp/numerics/iterative.py` | `SplitGmres` takes leading scalar `H1` fields, a `VectorH1`, an `H1` pressure and a `NumberSpace`, and refuses any other layout (`NUM-22`) | Further species are leading scalar `H1` fields, which the layout should accept; Spike 5 measures the cost of each |
| `src/nanopnp/physics/{interface,registry}.py` | `LADDER_TARGETS = ("epnp-ns", "pnp-ns")` (`NUM-18`) | Continuation ladders on a registered model |

## Later phases

- **Phase B — mixtures at comparable concentrations.** A full Onsager matrix for several abundant
  salts, from MD-2 Mode A's Green–Kubo coefficients[^green1954][^kubo1957][^fong2020] where
  measurements are missing.
- **Phase C — multi-buffer mixtures and unbuffered water.** Step 2's 2-PDE total-buffer +
  labile-proton-excess reduction already covers single monoprotic/polyprotic buffers across low pH
  and weak-buffer regimes (with pure unbuffered water, $c_{\text{buf}} = 0$, dropping to a single
  1-PDE proton-excess solve). Extending to simultaneous multi-buffer mixtures adds one total-buffer
  conservation equation per independent buffer family while keeping one shared $\text{pH}$ field
  (and never introducing stiff reaction-rate kinetics).
- **Phase C — CaCl₂ beyond mean field.** Steps 1 and 3 give CaCl₂ its bulk behaviour. *Review
  estimate:* Ca²⁺ against a wall at 0.1 C/m² has an electrostatic coupling parameter of about 15,
  where mean-field theory starts to fail. Two candidates follow. Ca²⁺ binding to carboxylates may
  reuse step 2's regulation with a second ligand (an idea of the review, not checked against the
  literature). The Bazant–Storey–Kornyshev fourth-order Poisson equation[^bsk2011] was derived for
  solvent-free ionic liquids and extended to electrolytes with a Maxwell-stress condition at the
  charged interface.[^desouza2020] Against Monte Carlo in cylindrical pores it beat Poisson–Boltzmann
  with a Stern layer for 2:1 and 3:1 salts only with its correlation length fitted at each state
  point, and it failed in several regimes; for 1:1 salts at moderate surface charge both fitted
  equally well.[^nekoubin2026]
- **Offline cDFT.** Nonlocal functionals[^gillespie2002][^rothgillespie2016][^rosenfeld1989][^roth2010]
  stay outside the solver, as references beside MD-2 Mode B.

## Research closures: optional terms, admitted on evidence

Chosen (author, 18 December 2026), "Optional, on evidence". Each closure below enters only as an optional term of a `FreeEnergyModel`, and only once Rung 3
shows that it improves agreement. None replaces a fitted law of v1 by default.

- **BMCSL hard spheres.**[^boublik1970][^mansoori1971] At equal size BMCSL repels far more strongly
  than Borukhov's lattice gas.[^borukhov1997] *Review estimate:* hydrated diameters of 0.66 to
  0.72 nm give packing fractions of 0.54 to 0.71 at 3 M, beyond hard-sphere freezing, so its
  diameters would be fitted, not hydrated. A gate on $\eta_3 < 1$ is too lax for it.
- **Local MSA.**[^blum1975][^blumhoye1977] MSA reproduces measured activity coefficients with ion
  sizes fitted for each salt.[^simonin1996] A pointwise MSA inside a double layer is an unvalidated
  local-density approximation (see the structure's fourth correction). The first draft's statement
  that Blum's expressions lose Maxwell reciprocity away from neutrality has no source.
- **Booth saturation.**[^booth1951] Its Legendre integral has a closed form. The field at which
  $\varepsilon_r$ halves lies between 0.3 and 1.7 V/nm with the convention chosen, which a model
  must state. A saturating permittivity also raises each ion's Born energy: *review estimate*, 1.7
  to 5 $k_BT$ for a 0.2 nm ion as $\varepsilon_r$ falls from 78 to 40 or 20. Booth without that term
  is half a model.
- **Gavish–Promislow decrement.**[^gavish2016] The published model is fitted for each salt at zero
  field. Additive parameters for each ion and a coupling to Booth are constructions of the first
  draft. The measured static decrement also holds a kinetic part,[^hubbard1977] so reading all of it
  as an equilibrium permittivity overstates the equilibrium effect.
- **Viscoelectric viscosity $\eta(1 + f|\mathbf{E}|^2)$.**[^lyklema1961] The direct measurement gave
  $f = (9.9 \pm 2.8)\times10^{-16}$ m²/V² at mean fields up to about $4\times10^6$ V/m, and its
  authors warn that the quadratic form may fail at higher fields.[^jin2022] At $10^8$ to $10^9$ V/m
  it predicts a 10- to 1,000-fold viscosity, against at most about 2.6-fold in v1. It does not
  replace `PHY-10`'s wall functions, which are fitted to molecular dynamics at protein surfaces and
  carry no dependence on field or charge
  (`knowledge/01-physics-epnpns/04-rationale-worth-preserving.md`).

## Verification and validation ladder

No model of this note moves from experimental plugin to recommended model before it clears each
rung; under Ruling `2A`, Phase A's data-fed model may graduate for Wave 1 workflows after clearing
Rungs 1, 2, 3a, 4, and 5, while Rung 3b gates admitting any optional research closure or replacing
`PHY-10`.

### Rung 1 — Analytic limits and manufactured solutions

1. **Dilute reduction:** as $c \to 0$ the solve reduces to Gouy–Chapman double
   layers,[^gouy1910][^chapman1913] slit electro-osmosis and Rice–Whitehead conductance,[^rice1965]
   and the fitted transport coefficients approach the Onsager–Fuoss limiting
   law.[^onsagerfuoss1932]
2. **Rest at zero bias:** on a strongly charged pore with equal reservoirs, $\|\mathbf{J}_i\|$ and
   $\|\mathbf{u}\|$ fall with the mesh at the discretisation's order. The same run on v1 measures
   the residual flow that boundary 3 predicts.
3. **No flow without a wall charge:** an uncharged pore between unequal reservoirs carries no net
   flow.
4. **Junction potential:** the reversal potential of an uncharged pore matches Planck's junction and
   the electrodes' term, as `VER-95` checks for v1.
5. **Regulation in one dimension:** a regulated planar wall matches the charge-regulation solution
   of Poisson–Boltzmann.[^ninham1971]
6. **Manufactured solutions:**[^roache2002] `VER-98`'s marks, rates above 2.8 for $\tilde\phi$ and
   $\tilde{\mathbf{u}}$ and above 1.8 for each $\tilde{c}_i$ and for $\tilde{p}$, on the new terms.

### Rung 2 — Bulk properties

- **Round trip:** for each fitted salt and temperature the model returns the $\kappa$, $t_+$,
  $D_{\text{salt}}$ and activity data it was fitted to, over the file's range.
- **Predictions:** the conductivity of a mixture (NaCl with KCl) and of a salt with its buffer,
  which the fits did not see, with a stated error envelope.

### Rung 3 — Confined double layers (two-stage: published MD + 1D cDFT first, custom MD-2 Mode B second)

Chosen (author, 19 December 2026, Ruling `2A`): split Rung 3 into two stages so Wave 1 does not
wait on Wave 3's full MD companion package:

- **Rung 3a (Wave 1 bootstrap, zero HPC):** Benchmark Phase A's radial densities, potential, and
  conduction against published explicit-water MD — hydrophilic charged surfaces at 25–125 mM NaCl
  confirming that interfacial water structuring dominates over bulk field/salt nonlinearities[^rezaei2021]
  and a negatively charged 1.3 nm cylindrical silica nanopore in 1 M NaCl, $\text{CaCl}_2$, and
  their mixtures[^valisko2026] — paired with fast 1D cDFT / functionalised-MSA equilibrium
  profiles.[^gillespie2002][^rothgillespie2016]
- **Rung 3b (Wave 3 graduation gate, `nanopnp-electrolyte-fit` Mode B):** Custom explicit-water MD
  of charged protein-like slits and cylindrical pores ($R$ from 1 to 5 nm, 50 mM–1 M): ion
  densities, potential, electro-osmotic velocity $u_z(r)$, and conductance. Tests Step 3's
  cation–anion friction inside a double layer on matching surfaces and gates whether any optional
  research closure is admitted or replaces `PHY-10`.

### Rung 4 — Experiments

- **ClyA-AS:** match or improve on v1 across 0.05 to 3 M NaCl (`VAL-07`), over ±200 mV (`VAL-08`),
  and on $t_{\text{Na}^+}$ (`VAL-09`).
- **pH series on PlyAB:** a large pore, inside the size range that validation has measured, and
  already Phase 11's analyte reference (`OPN-03`). Trends across pH are differential tests, more
  robust than absolute dwell times.
- **pH series on FraC, open pore:** a constriction of about 1.6 nm is below ClyA-AS's 3.3 nm, so
  these runs class as extrapolated (`FR-49`). They measure where the model's size range ends,
  which is what `FR-49` needs. Blockade levels with a peptide in the constriction stay outside the
  continuum model, as do short-range chemistry and unfolding at low pH.
- **The author supplies** each pore's structure and data by `/np-plan phase 12` (§8.2.53 BC19).

### Rung 5 — Numerics and provenance

- No continuation regression across the high-charge, high-concentration matrix (`NUM-16`, `NUM-22`).
- Bounded runtime and compiled-assembly cost against v1, and every ion parameter, free-energy term
  and consistency flag in the manifest (`FR-25`).

[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**(32), 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^landau1984]: L. D. Landau, E. M. Lifshitz, and L. P. Pitaevskii, *Electrodynamics of Continuous
Media*, 2nd ed., Course of Theoretical Physics Vol. 8 (Pergamon / Butterworth-Heinemann, 1984),
ISBN 978-0-7506-2634-7.
[^benyaakov2011]: D. Ben-Yaakov, D. Andelman, and R. Podgornik, *Dielectric decrement as a source of
ion-specific effects*, *J. Chem. Phys.* **134**(7), 074705 (2011),
`https://doi.org/10.1063/1.3549915`.
[^frydel2011]: D. Frydel, *Polarizable Poisson–Boltzmann equation: The study of polarizability
effects on the structure of a double layer*, *J. Chem. Phys.* **134**(23), 234704 (2011),
`https://doi.org/10.1063/1.3598476`.
[^hatlo2012]: M. M. Hatlo, R. van Roij, and L. Lue, *The electric double layer at high surface
potentials: The influence of excess ion polarizability*, *EPL* **97**(2), 28010 (2012),
`https://doi.org/10.1209/0295-5075/97/28010`.
[^john2017]: V. John, A. Linke, C. Merdon, M. Neilan, and L. G. Rebholz, *On the Divergence
Constraint in Mixed Finite Element Methods for Incompressible Flows*, *SIAM Rev.* **59**(3), 492–544
(2017), `https://doi.org/10.1137/15M1047696`.
[^fuhrmann2015]: J. Fuhrmann, *Comparison and numerical treatment of generalised Nernst–Planck
models*, *Comput. Phys. Commun.* **196**, 166–178 (2015),
`https://doi.org/10.1016/j.cpc.2015.06.004`.
[^gillespie2002]: D. Gillespie, W. Nonner, and R. S. Eisenberg, *Coupling Poisson–Nernst–Planck and
density functional theory to calculate ion flux*, *J. Phys.: Condens. Matter* **14**(46),
12129–12145 (2002), `https://doi.org/10.1088/0953-8984/14/46/317`.
[^rothgillespie2016]: R. Roth and D. Gillespie, *Shells of charge: a density functional theory for
charged hard spheres*, *J. Phys.: Condens. Matter* **28**(24), 244006 (2016),
`https://doi.org/10.1088/0953-8984/28/24/244006`.
[^dreyer2013]: W. Dreyer, C. Guhlke, and R. Müller, *Overcoming the shortcomings of the
Nernst–Planck model*, *Phys. Chem. Chem. Phys.* **15**(19), 7075 (2013),
`https://doi.org/10.1039/c3cp44390f`.
[^ninham1971]: B. W. Ninham and V. A. Parsegian, *Electrostatic potential between surfaces bearing
ionizable groups in ionic equilibrium with physiologic saline solution*, *J. Theor. Biol.*
**31**(3), 405–428 (1971), `https://doi.org/10.1016/0022-5193(71)90019-1`.
[^palusinski1986]: O. A. Palusinski, A. Graham, R. A. Mosher, M. Bier, and D. A. Saville, *Theory of
electrophoretic separations. Part II: Construction of a numerical simulation scheme and its
applications*, *AIChE J.* **32**(2), 215–223 (1986), `https://doi.org/10.1002/aic.690320207`.
[^persat2009a]: A. Persat, R. D. Chambers, and J. G. Santiago, *Basic principles of electrolyte
chemistry for microfluidic electrokinetics. Part I: Acid–base equilibria and pH buffers*, *Lab Chip*
**9**(17), 2437–2453 (2009), `https://doi.org/10.1039/b906465f`.
[^persat2009b]: A. Persat, M. E. Suss, and J. G. Santiago, *Basic principles of electrolyte chemistry
for microfluidic electrokinetics. Part II: Coupling between ion mobility, electrolysis, and acid–base
equilibria*, *Lab Chip* **9**(17), 2454–2469 (2009), `https://doi.org/10.1039/b906468k`.
[^bercovici2009]: M. Bercovici, S. K. Lele, and J. G. Santiago, *Open source simulation tool for
electrophoretic stacking, focusing, and separation*, *J. Chromatogr. A* **1216**(6), 1008–1018
(2009), `https://doi.org/10.1016/j.chroma.2008.12.022`.
[^olsson2011]: M. H. M. Olsson, C. R. Søndergaard, M. Rostkowski, and J. H. Jensen, *PROPKA3:
Consistent Treatment of Internal and Surface Residues in Empirical pKa Predictions*, *J. Chem. Theory
Comput.* **7**(2), 525–537 (2011), `https://doi.org/10.1021/ct100578z`.
[^miller1966]: D. G. Miller, *Application of Irreversible Thermodynamics to Electrolyte Solutions.
I. Determination of Ionic Transport Coefficients l_ij for Isothermal Vector Transport Processes in
Binary Electrolyte Systems*, *J. Phys. Chem.* **70**(8), 2639–2659 (1966),
`https://doi.org/10.1021/j100880a033`.
[^newman2004]: J. Newman and K. E. Thomas-Alyea, *Electrochemical Systems*, 3rd ed.
(Wiley-Interscience, 2004), ISBN 978-0-471-47756-3.
[^bernard1992a]: O. Bernard, W. Kunz, P. Turq, and L. Blum, *Self-diffusion in electrolyte solutions
using the mean spherical approximation*, *J. Phys. Chem.* **96**(1), 398–403 (1992),
`https://doi.org/10.1021/j100180a074`.
[^bernard1992b]: O. Bernard, W. Kunz, P. Turq, and L. Blum, *Conductance in electrolyte solutions
using the mean spherical approximation*, *J. Phys. Chem.* **96**(9), 3833–3840 (1992),
`https://doi.org/10.1021/j100188a049`.
[^dufreche2005]: J.-F. Dufrêche, O. Bernard, S. Durand-Vidal, and P. Turq, *Analytical Theories of
Transport in Concentrated Electrolyte Solutions from the MSA*, *J. Phys. Chem. B* **109**(20),
9873–9884 (2005), `https://doi.org/10.1021/jp050387y`.
[^onsager1931]: L. Onsager, *Reciprocal Relations in Irreversible Processes. I.*, *Phys. Rev.*
**37**(4), 405–426 (1931), `https://doi.org/10.1103/PhysRev.37.405`; *II.*, *Phys. Rev.*
**38**(12), 2265–2279 (1931), `https://doi.org/10.1103/PhysRev.38.2265`.
[^green1954]: M. S. Green, *Markoff Random Processes and the Statistical Mechanics of Time-Dependent
Phenomena. II. Irreversible Processes in Fluids*, *J. Chem. Phys.* **22**(3), 398–413 (1954),
`https://doi.org/10.1063/1.1740082`.
[^kubo1957]: R. Kubo, *Statistical-Mechanical Theory of Irreversible Processes. I. General Theory and
Simple Applications to Magnetic and Conduction Problems*, *J. Phys. Soc. Jpn.* **12**(6), 570–586
(1957), `https://doi.org/10.1143/JPSJ.12.570`.
[^fong2020]: K. D. Fong, H. K. Bergstrom, B. D. McCloskey, and K. K. Mandadapu, *Transport phenomena
in electrolyte solutions: Nonequilibrium thermodynamics and statistical mechanics*, *AIChE J.*
**66**(12), e17091 (2020), `https://doi.org/10.1002/aic.17091`.
[^bsk2011]: M. Z. Bazant, B. D. Storey, and A. A. Kornyshev, *Double Layer in Ionic Liquids:
Overscreening versus Crowding*, *Phys. Rev. Lett.* **106**(4), 046102 (2011),
`https://doi.org/10.1103/PhysRevLett.106.046102` (Erratum: *Phys. Rev. Lett.* **109**, 149903, 2012,
`https://doi.org/10.1103/PhysRevLett.109.149903`).
[^desouza2020]: J. P. de Souza and M. Z. Bazant, *Continuum Theory of Electrostatic Correlations at
Charged Surfaces*, *J. Phys. Chem. C* **124**(21), 11414–11421 (2020),
`https://doi.org/10.1021/acs.jpcc.0c01261`.
[^nekoubin2026]: N. Nekoubin, D. Fertig, D. Boda, and M. Janssen, *Modeling electrolytes in nanopores
by Monte Carlo simulations and the Bazant–Storey–Kornyshev model*, arXiv:2609.10103 (2026),
`https://arxiv.org/abs/2609.10103`.
[^rosenfeld1989]: Y. Rosenfeld, *Free-energy model for the inhomogeneous hard-sphere fluid mixture
and density-functional theory of freezing*, *Phys. Rev. Lett.* **63**(9), 980–983 (1989),
`https://doi.org/10.1103/PhysRevLett.63.980`.
[^roth2010]: R. Roth, *Fundamental measure theory for hard-sphere mixtures: a review*, *J. Phys.:
Condens. Matter* **22**(6), 063102 (2010), `https://doi.org/10.1088/0953-8984/22/6/063102`.
[^boublik1970]: T. Boublík, *Hard-Sphere Equation of State*, *J. Chem. Phys.* **53**(1), 471–472
(1970), `https://doi.org/10.1063/1.1673824`.
[^mansoori1971]: G. A. Mansoori, N. F. Carnahan, K. E. Starling, and T. W. Leland, *Equilibrium
Thermodynamic Properties of the Mixture of Hard Spheres*, *J. Chem. Phys.* **54**(4), 1523–1525
(1971), `https://doi.org/10.1063/1.1675048`.
[^borukhov1997]: I. Borukhov, D. Andelman, and H. Orland, *Steric Effects in Electrolytes: A Modified
Poisson-Boltzmann Equation*, *Phys. Rev. Lett.* **79**(3), 435–438 (1997),
`https://doi.org/10.1103/PhysRevLett.79.435`.
[^blum1975]: L. Blum, *Mean spherical model for asymmetric electrolytes: I. Method of solution*,
*Mol. Phys.* **30**(5), 1529–1535 (1975), `https://doi.org/10.1080/00268977500103051`.
[^blumhoye1977]: L. Blum and J. S. Høye, *Mean spherical model for asymmetric electrolytes. 2.
Thermodynamic properties and the pair correlation function*, *J. Phys. Chem.* **81**(13), 1311–1316
(1977), `https://doi.org/10.1021/j100528a019`.
[^simonin1996]: J.-P. Simonin, L. Blum, and P. Turq, *Real Ionic Solutions in the Mean Spherical
Approximation. 1. Simple Salts in the Primitive Model*, *J. Phys. Chem.* **100**(18), 7704–7709
(1996), `https://doi.org/10.1021/jp953567o`.
[^booth1951]: F. Booth, *The Dielectric Constant of Water and the Saturation Effect*, *J. Chem. Phys.*
**19**(4), 391–394 (1951), `https://doi.org/10.1063/1.1748233`.
[^gavish2016]: N. Gavish and K. Promislow, *Dependence of the dielectric constant of electrolyte
solutions on ionic concentration: A microfield approach*, *Phys. Rev. E* **94**(1), 012611 (2016),
`https://doi.org/10.1103/PhysRevE.94.012611`.
[^hubbard1977]: J. Hubbard and L. Onsager, *Dielectric dispersion and dielectric friction in
electrolyte solutions. I.*, *J. Chem. Phys.* **67**(11), 4850–4857 (1977),
`https://doi.org/10.1063/1.434664`.
[^lyklema1961]: J. Lyklema and J. Th. G. Overbeek, *On the interpretation of electrokinetic
potentials*, *J. Colloid Sci.* **16**(5), 501–512 (1961),
`https://doi.org/10.1016/0095-8522(61)90029-0`.
[^jin2022]: D. Jin, Y. Hwang, L. Chai, N. Kampf, and J. Klein, *Direct measurement of the
viscoelectric effect in water*, *Proc. Natl. Acad. Sci. U.S.A.* **119**(1), e2113690119 (2022),
`https://doi.org/10.1073/pnas.2113690119`.
[^gouy1910]: M. Gouy, *Sur la constitution de la charge électrique à la surface d'un électrolyte*,
*J. Phys. Theor. Appl.* **9**(1), 457–468 (1910), `https://doi.org/10.1051/jphystap:019100090045700`.
[^chapman1913]: D. L. Chapman, *LI. A contribution to the theory of electrocapillarity*, *Philos.
Mag.* **25**(148), 475–481 (1913), `https://doi.org/10.1080/14786440408634187`.
[^rice1965]: C. L. Rice and R. Whitehead, *Electrokinetic Flow in a Narrow Cylindrical Capillary*,
*J. Phys. Chem.* **69**(11), 4017–4024 (1965), `https://doi.org/10.1021/j100895a062`.
[^onsagerfuoss1932]: L. Onsager and R. M. Fuoss, *Irreversible Processes in Electrolytes. Diffusion,
Conductance and Viscous Flow in Arbitrary Mixtures of Strong Electrolytes*, *J. Phys. Chem.*
**36**(11), 2689–2778 (1932), `https://doi.org/10.1021/j150341a001`.
[^roache2002]: P. J. Roache, *Code Verification by the Method of Manufactured Solutions*, *J. Fluids
Eng.* **124**(1), 4–10 (2002), `https://doi.org/10.1115/1.1436090`.
[^rezaei2021]: M. Rezaei, B. G. Mitterwallner, P. Loche, Y. Uematsu, R. R. Netz, and D. J. Bonthuis,
*Interfacial, Electroviscous, and Nonlinear Dielectric Effects on Electrokinetics at Highly Charged
Surfaces*, *J. Phys. Chem. B* **125**(18), 4767–4778 (2021),
`https://doi.org/10.1021/acs.jpcb.0c11280`.
[^valisko2026]: M. Valiskó, S. Shabbir, E. Molnárné Lakics, Z. Ható, and D. Boda, *Multiscale
Modeling of Ion Transport in Nanopores: Fitting Implicit-Water Radial Diffusion Profiles to
Explicit-Water Molecular Dynamics*, arXiv:2609.23575 (2026),
`https://arxiv.org/abs/2609.23575`.
