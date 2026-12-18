# Multiscale integration — Brownian dynamics, molecular dynamics, and quantum chemistry

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

`SPECIFICATION.md` §3.5 deliberately excludes MD production (`N2`), transient / BD current traces
(`N3`), flexible/off-axis analytes (`N5`), and MD correction parameterisation (`N6`) from v1. Beyond
v1, these capabilities integrate cleanly as **optional extension packages** (keeping core `nanopnp`
BSD-3 under `CON-09` and compiler-free under `CON-07`), wired together by a **Study orchestration
layer above `Case`/`STAGES`** (note that `Registrar.stage` runs strictly post-`report` outside
`solve` keys and cannot serve as an upstream DAG stage).

## 1. Brownian dynamics (`nanopnp-bd`) — highest synergy and nearest ROI

Steady-state ePNP-NS produces static fields, conductances, and axial force profiles $F(z)$
(`FR-22`), whereas patch-clamp experiments record stochastic **time-series current traces $I(t)$**,
capture rates, dwell-time histograms, and power spectral densities (`N3`).

### BD-1 — Analyte overdamped Smoluchowski BD on ePNP-NS fields (MVP)

- **Required physics inputs (addressing Phase 11 gaps):**
  1. **Static axial force $F(z) = F^{\text{em}}(z) + F^{\text{hd}}(z)$ and blocked-pore current $I(z)$**
     from Phase 11 (`FR-21`/`FR-22`, gated on PlyAB SI `OPN-03`). Because large analytes produce
     ~60% current drops and 5–30 atm pressure spikes while $|F^{\text{em}}| \approx |F^{\text{hd}}|$
     nearly cancel (`knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md`),
     open-pore field superposition breaks whenever $R_{\text{analyte}}/R_{\text{pore}} \gtrsim 0.3$
     and explicit blocked-pore $I(r, z)$ tabulation is required (quantified by Spike 3).
  2. **Spatially varying hydrodynamic drag $\gamma(z)$:** Phase 11 computes static force at
     $U_a = 0$, not drag. Confined drag with wall-enhanced $\eta(d)$ exceeds Stokes bulk
     $6\pi \eta_0 a$ dramatically and requires a **second linear unit-velocity Stokes solve** per
     position ($U_a = 1$, $E = 0$, zero fluid slip on walls) to obtain $\gamma(z)$ and
     $D(z) = k_B T / \gamma(z)$.
- **Integrator and non-equilibrium caveats:**
  - Use a **standalone NumPy/Numba overdamped Smoluchowski integrator** (not OpenMM, whose
    `BrownianIntegrator` assumes scalar constant friction). Include the **Itô spurious-drift term
    $+D'(z)\,\mathrm{d}t$** (valid strictly for overdamped Smoluchowski equations, *not* inertial
    Langevin) and verify Boltzmann equilibrium recovery on conservative test potentials.
  - Under 2D/3D EOF vortices, $F^{\text{em}} + F^{\text{hd}}$ is non-conservative, so trajectories
    should integrate the force field directly rather than assuming a scalar equilibrium PMF.
- **Scoped `TrajectoryDataset` MVP:** Export raw synthetic `I(t)` arrays + simple thermal noise and
  Bessel low-pass filtering + event dwell/amplitude summaries (HDF5/Parquet/CSV), keeping complex
  amplifier $1/f$ noise and full event-picking pipelines optional/external so `results.yaml` does
  not turn into a full signal-processing suite.

### BD-2 (polymers) and BD-3 (multi-ion BD)

- **BD-2 (flexible DNA/RNA/peptide bead-spring chains, `N5`):** Uses **OpenMM 8.6+**
  (`BrownianIntegrator` + `CustomExternalForce` over tabulated ePNP-NS fields, accepting constant
  per-bead drag as a coarse-grained approximation) for flexible translocation statistics.
- **BD-3 (explicit multi-ion GCMC-BD / ARBD):** OpenMM lacks native Grand Canonical Monte Carlo
  reservoirs needed for open-boundary unequal-salt pores. Treat `BD-3` strictly as a specialised
  external connector (e.g. ARBD) rather than building on OpenMM.

## 2. Molecular dynamics (`nanopnp-md`, `nanopnp-electrolyte-fit`)

Standardise on **OpenMM 8.6+** (MIT/LGPL, official PyPI wheels + `openmm[cuda12]` + `openmm-ml`) as
the single in-process Python MD engine, paired with **HPC export/ingest connectors** for GROMACS and
NAMD.

1. **MD-1 — Mutant relaxation and conformational ensembles (`nanopnp-md`):**
   Energy minimisation and short restrained equilibration of Phase 9 (`FR-41`) mutants feeding
   Stage 1 (`FR-01`). Strictly an **outer-loop verification step** for top-$K$ Tier A candidates
   (never run inside a fast inner optimisation loop).
2. **MD-2 — Electrolyte, confinement, and EDL MD characterisation (`nanopnp-electrolyte-fit`, `N6`):**
   - **Mode A (bulk boxes, 0.05–5 M):** Extracts $D_i(c)$ (MSD + Yeh–Hummer $L^{-1}$ correction),
     $\mu_i(c)$ (weak-field NEMD / Green–Kubo $L_{ij}$ preserving non-Einstein $D_i/\mu_i$, `VER-05`),
     $\eta(c)$, $\varepsilon_r(c)$, and $\rho(c)$ for arbitrary salts and mixtures.
   - **Mode B (neutral & charged slit/cylindrical nanopores):** Measures spatially resolved ion and
     water $D_i(r)$, $\mu_i(r)$, effective $\eta(r)$, anisotropic $\varepsilon_\perp(r)/\varepsilon_\parallel(r)$,
     and slip length $b$ directly inside confined double layers—attacking `CON-05` and providing
     ground-truth benchmarks for Topic 4 ([first-principles-electrolyte-models.md](first-principles-electrolyte-models.md)).
   - **Critical force-field & cost guardrails (Spike 4):**
     - TIP3P underpredicts water viscosity by ~3× ($\eta_0 \approx 0.31$ vs. $0.890\text{ mPa}\cdot\text{s}$);
       require experimental bulk calibration benchmarks ($\kappa, \eta, \varepsilon_r$) with accurate
       water/ion models (`OPC` / `TIP4P-2005` / `Madrid-2019`).
     - Never mix Electronic Continuum Correction (ECC, $\pm 0.85 e$) bulk ions naively with unscaled
       fixed-charge protein walls without checking interfacial distortion.
     - Converged Green–Kubo $\eta(c), \varepsilon_r(c), L_{ij}$ typically require 20–200 ns per
       state point—HPC-class compute, best supported via automated HPC deck generation + ingestion.
   - **Schema bump required (`nanopnp/corrections/v0.6+`):** Current `CorrectionDocument`
     (`src/nanopnp/materials/corrections.py:155–169`, `extra="forbid"`) supports only one salt,
     fixed `temperature_K`, six `CORRECTION_FORMS`, and coupled wall definitions. Extending to
     separated $f^w_D(d)$ vs. $f^w_\eta(d)$, temperature dependence, mixed salts, and uncertainty
     intervals requires a versioned `v0.6+` corrections schema.
3. **MD-3 — Short-range analyte–pore PMFs (HPC-backed):** Umbrella sampling / metadynamics decks
   exported to HPC and ingested back to supply short-range H-bonding/sticking $\Delta U_{\text{short}}(z)$
   summed with ePNP-NS's long-range $\Delta U_{\text{ePNP-NS}}(z)$ inside BD-1.

## 3. Quantum chemistry and universal MLIPs (`nanopnp-qc`)

Full *ab initio* DFT locally has poor ROI and stays behind an HPC connector (ORCA / PySCF on
cluster). Desktop/workstation `tblite` (GFN2-xTB, LGPL-3.0), `PySCF` (Apache-2.0), and MLIPs
(`openmm-ml`) on 10–150 atom subsystems cover three targeted niches:

1. **QC-1 — Non-standard analyte, PTM, and covalent-adapter parameterisation (highest QC ROI):**
   Standardise on **AM1-BCC or HF/6-31G\* RESP** partial charges compatible with CHARMM/AMBER
   Lennard–Jones radii (`PHY-16`), rather than raw uncalibrated `tblite` CM5/Mulliken charges,
   emitting valid PQR/charge artefacts for Stage 7 or analyte bodies.
2. **QC-2 — Local $pK_a$ refinement for non-standard ligands and cofactors:**
   Scoped specifically to non-standard chemical moieties (small-molecule analytes, modified bases,
   covalent adapters) where PROPKA lacks parameters; avoid overclaiming 10–150 atom cluster QM for
   general interior protein rings (where missing conformational sampling and H-bond networks cause
   1–3 pK-unit errors).
3. **QC-3 — Single-molecule chemical reactions (nanoreactor CTMC/BD traces):**
   Computes reactant/product charge states and barriers $\Delta G^\ddagger$ on the local reactive
   centre, pairs each discrete chemical state with its ePNP-NS conductance $I_s$, and drives a
   CTMC / hybrid BD-Markov simulator. At $10^8\text{–}10^9\text{ V/m}$ inside a pore, field-dependent
   barriers must account for **induced polarisability ($-\frac{1}{2}\Delta \boldsymbol{\alpha} \mathbf{E}^2$)
   and local/cavity-field factors** alongside linear dipole tilt ($-\Delta \boldsymbol{\mu} \cdot \mathbf{E}$);
   note that standard `MACE-OFF` does not natively model external electric fields or reactive charge
   transfer.

## Platform, packaging, and wheel boundary — [Settled; see 00-overview.md]

- **Packaging split:** Core `nanopnp` plus lightweight extras (`nanopnp[optimise]`, `nanopnp[bd]`,
  `nanopnp[mcp]`) uphold `CON-07`, `CON-13`, and `QR-09` natively on Windows, macOS, and Linux for
  Python 3.12–3.14. Heavy stacks (`nanopnp-md`, `nanopnp-electrolyte-fit`, `nanopnp-qc`,
  `nanopnp-denovo`) ship as separate companion packages via `nanopnp.extensions` targeting
  Linux/WSL2/macOS and upstream-supported Python versions, with clear ASD-STE100 diagnostics on
  unsupported hosts.
- **Pragmatic binary distribution policy:** Prefer upstream PyPI wheels first (clean `uv` install),
  use WSL2, conda-forge/Pixi, or remote/HPC dispatch where upstream lacks native Windows or
  Python-3.14 wheels (`tblite`, `PySCF`, `openmm-ml`), and reserve CI-built `cibuildwheel` packages
  strictly as an escape hatch for small, self-contained native libraries rather than maintaining
  custom builds of large Fortran/CUDA suites (`PySCF`, `OpenMM`).
