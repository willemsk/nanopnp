# Multiscale integration — Brownian dynamics, molecular dynamics, and quantum chemistry

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

`SPECIFICATION.md` §3.5 deliberately excludes MD production (`N2`), transient / BD current traces
(`N3`), flexible/off-axis analytes (`N5`), and MD correction parameterisation (`N6`) from v1. Beyond
v1, these capabilities integrate cleanly as **optional extension packages** (keeping core `nanopnp`
BSD-3 under `CON-09` and compiler-free under `CON-07`), wired together by a **Study orchestration
layer above `Case`/`STAGES`** (note that `Registrar.stage` runs strictly post-`report` outside
`solve` keys and cannot serve as an upstream DAG stage).

## 1. Brownian dynamics (`nanopnp[bd]`) — highest synergy and nearest ROI

Steady-state ePNP-NS[^willems2020] produces static fields, conductances, and axial force profiles $F(z)$
(`FR-22`), whereas patch-clamp experiments record stochastic **time-series current traces $I(t)$**,
capture rates, dwell-time histograms, and power spectral densities (`N3`).

### BD-1 — Analyte overdamped Smoluchowski BD on ePNP-NS fields (MVP)

**Scope (author, 18 December 2026), "Trends, after Phase 11":** BD-1 stays the first multiscale tool, planned
after Phase 11's forces are validated (`VAL-12` to `VAL-14`). It promises relative results: rankings,
trends with voltage and pH, capture against escape. An absolute dwell time is reported with a band
from the barrier's error, not as a prediction: the time depends exponentially on the barrier, so 1
$k_BT$ of error changes it 2.7-fold, and the barrier is a small difference of two forces of about
10 pN. Absolute claims follow only if Phase 11's validation shows barriers within about 1 $k_BT$ on
PlyAB.

- **Required physics inputs (addressing Phase 11 gaps):**
  1. **Static axial force $F(z) = F^{\text{em}}(z) + F^{\text{hd}}(z)$ and blocked-pore current $I(z)$**
     from Phase 11 (`FR-21`/`FR-22`; their validation, `VAL-12` to `VAL-14`, is gated on PlyAB SI
     `OPN-03`).[^huang2022] Because large analytes produce
     ~60% current drops and 5–30 atm pressure spikes while $|F^{\text{em}}| \approx |F^{\text{hd}}|$
     nearly cancel (`knowledge/05-analyte-and-forces/05-force-computation-the-analytic-model.md` and
     `11-correction-continuum-force-computation.md` beside it), open-pore field superposition breaks
     above some ratio $R_{\text{analyte}}/R_{\text{pore}}$ and explicit blocked-pore $I(r, z)$
     tabulation is required. No source gives that ratio; 0.3 is this note's first guess, and Spike 3
     measures it.
  2. **Spatially varying hydrodynamic drag $\gamma(z)$:** Phase 11 computes static force at
     $U_a = 0$, not drag. Confined drag with wall-enhanced $\eta(d)$ exceeds Stokes bulk
     $6\pi \eta_0 a$ dramatically[^happel1983][^bungay1973] and requires a **second linear unit-velocity Stokes solve** per
     position ($U_a = 1$, $E = 0$, zero fluid slip on walls) to obtain $\gamma(z)$ and
     $D(z) = k_B T / \gamma(z)$.
- **Integrator and non-equilibrium caveats:**
  - Use a **standalone NumPy/Numba overdamped Smoluchowski integrator**[^ermak1978] (not OpenMM, whose
    `BrownianIntegrator` assumes scalar constant friction). *Chosen (author, 18 December 2026), "Numba as
    optional speed-up", against the review's recommendation of NumPy alone:* the NumPy kernel is the
    reference, and BD-1 uses Numba where the user has installed it. Numba is a JIT, and `CON-07`
    allows no JIT toolchain the end-user path requires. `CON-07` carries no NOTE today, so
    `/np-plan project` rules whether the pure-NumPy fallback already satisfies the clause and,
    where it does not, adds one for an optional accelerator with that fallback. A test holds the two paths to
    the same trajectories from one seed. Include the **Itô spurious-drift term
    $+D'(z)\,\mathrm{d}t$**[^lau2007] (valid strictly for overdamped Smoluchowski equations, *not* inertial
    Langevin) and verify Boltzmann equilibrium recovery on conservative test potentials.
  - Under 2D/3D EOF vortices,[^huang2020] $F^{\text{em}} + F^{\text{hd}}$ is non-conservative, so trajectories
    should integrate the force field directly rather than assuming a scalar equilibrium PMF.
- **Scoped `TrajectoryDataset` MVP:** Export raw synthetic `I(t)` arrays + simple thermal noise and
  Bessel low-pass filtering + event dwell/amplitude summaries (HDF5/Parquet/CSV), keeping complex
  amplifier $1/f$ noise[^smeets2008][^rosenstein2012][^fragasso2020] and full event-picking pipelines optional/external so `results.yaml` does
  not turn into a full signal-processing suite.

### BD-2 (polymers) and BD-3 (multi-ion BD)

- **BD-2 (flexible DNA/RNA/peptide bead-spring chains, `N5`):** Uses **OpenMM 8.6+**[^eastman2024]
  (`BrownianIntegrator` + `CustomExternalForce` over tabulated ePNP-NS fields, accepting constant
  per-bead drag as a coarse-grained approximation) for flexible translocation statistics.
- **BD-3 (explicit multi-ion GCMC-BD):** OpenMM lacks native Grand Canonical Monte Carlo
  reservoirs[^im2000] needed for open-boundary unequal-salt pores. Treat `BD-3` strictly as a specialised
  external connector to a GCMC/BD code[^debiase2014] rather than building on OpenMM. ARBD[^comer2012]
  carries no grand-canonical reservoirs and serves atomic-resolution BD without them.

## 2. Molecular dynamics (`nanopnp-md`, `nanopnp-electrolyte-fit`)

Standardise on **OpenMM 8.6+**[^eastman2024] (MIT/LGPL, official PyPI wheels + `openmm[cuda12]`; `openmm-ml`, which PyPI holds as `openmmml`, a
source distribution only) as
the single in-process Python MD engine, paired with **HPC export/ingest connectors** for GROMACS[^abraham2015] and
NAMD.[^phillips2020]

1. **MD-1 — Variant relaxation and conformational ensembles (`nanopnp-md`):**
   Energy minimisation and short restrained equilibration of Phase 9 (`FR-41`) variants feeding
   Stage 1 (`FR-01`). Strictly an **outer-loop verification step** for top-$K$ Tier A candidates
   (never run inside a fast inner optimisation loop).
2. **MD-2 — Electrolyte, confinement, and EDL MD characterisation (`nanopnp-electrolyte-fit`, `N6`):**
   - **Mode A (bulk boxes, 0.05–5 M):** Extracts $D_i(c)$ (MSD + Yeh–Hummer $L^{-1}$ correction),[^yeh2004]
     $\mu_i(c)$ (weak-field NEMD / Green–Kubo $L_{ij}$ preserving non-Einstein $D_i/\mu_i$, `VER-05`),[^green1954][^kubo1957][^wheeler2004][^fong2020]
     $\eta(c)$, $\varepsilon_r(c)$, and $\rho(c)$ for arbitrary salts and mixtures.
   - **Mode B (neutral & charged slit/cylindrical nanopores):** Measures spatially resolved ion and
     water $D_i(r)$, $\mu_i(r)$, effective $\eta(r)$, anisotropic $\varepsilon_\perp(r)/\varepsilon_\parallel(r)$,
     and slip length $b$ directly inside confined double layers—attacking `CON-05` and providing
     ground-truth benchmarks for Topic 4 ([first-principles-electrolyte-models.md](first-principles-electrolyte-models.md)).
   - **Critical force-field & cost guardrails (Spike 4):**
     - TIP3P underpredicts water viscosity by ~3× ($\eta_0 \approx 0.32$ vs. $0.890\text{ mPa}\cdot\text{s}$);[^gonzalez2010]
       require experimental bulk calibration benchmarks ($\kappa, \eta, \varepsilon_r$) with accurate
       water/ion models (`OPC`[^izadi2014] / `TIP4P-2005`[^abascal2005] / `Madrid-2019`[^zeron2019]).
     - Never mix Electronic Continuum Correction (ECC, about $\pm 0.75 e$; $\pm 0.85 e$ is `Madrid-2019`'s scaling)[^leontyev2011] bulk ions naively with unscaled
       fixed-charge protein walls without checking interfacial distortion.
     - Converged Green–Kubo $\eta(c), \varepsilon_r(c), L_{ij}$ typically require 20–200 ns per
       state point—HPC-class compute, best supported via automated HPC deck generation + ingestion.
   - **Schema bump required (`nanopnp/corrections/v0.6+`):** Current `CorrectionDocument`
     (`src/nanopnp/materials/corrections.py:155–169`, `extra="forbid"`) supports only one salt,
     fixed `temperature_K`, six `CORRECTION_FORMS`, and one `ion_wall_function` shared by both ion
     transport properties. The viscosity already carries its own wall fit at `solvent.viscosity.fw`,
     with `PHY-11`'s opposite offset sign, so $f^w_\eta$ is separate today; what is coupled is
     $f^w_D$ and $f^w_\mu$, which `PHY-11` gives the same coefficients. Extending to
     separated $f^w_D(d)$ vs. $f^w_\mu(d)$, temperature dependence, mixed salts, and uncertainty
     intervals requires a versioned `v0.6+` corrections schema.
3. **MD-3 — Short-range analyte–pore PMFs (HPC-backed):** Umbrella sampling[^torrie1977] / metadynamics[^laio2002] decks
   exported to HPC and ingested back to supply short-range H-bonding/sticking $\Delta U_{\text{short}}(z)$
   summed with ePNP-NS's long-range $\Delta U_{\text{ePNP-NS}}(z)$ inside BD-1.

## 3. Quantum chemistry and universal MLIPs (`nanopnp-qc`)

Full *ab initio* DFT locally has poor ROI and stays behind an HPC connector (ORCA[^neese2022] / PySCF[^sun2020] on
cluster). Desktop/workstation `tblite` (GFN2-xTB, LGPL-3.0),[^bannwarth2019] `PySCF` (Apache-2.0),[^sun2020] and MLIPs
(`openmm-ml`)[^eastman2024] on 10–150 atom subsystems cover three targeted niches:

1. **QC-1 — Non-standard analyte, PTM, and covalent-adapter parameterisation (highest QC ROI):**
   Standardise on **AM1-BCC[^jakalian2000][^jakalian2002] or HF/6-31G\* RESP[^bayly1993]** partial charges compatible with the CHARMM/AMBER
   charges and radii that `PHY-16`'s pipeline reads, rather than raw uncalibrated `tblite` CM5/Mulliken charges,
   emitting valid PQR/charge artefacts for Stage 7 or analyte bodies.
2. **QC-2 — Local $pK_a$ refinement for non-standard ligands and cofactors:**
   Scoped specifically to non-standard chemical moieties (small-molecule analytes, modified bases,
   covalent adapters) where PROPKA[^olsson2011][^sondergaard2011] lacks parameters; avoid overclaiming 10–150 atom cluster QM for
   general interior protein rings (where missing conformational sampling and H-bond networks cause
   1–3 pK-unit errors).
3. **QC-3 — Single-molecule chemical reactions (nanoreactor CTMC/BD traces):**
   Computes reactant/product charge states and barriers $\Delta G^\ddagger$ on the local reactive
   centre, pairs each discrete chemical state with its ePNP-NS conductance $I_s$, and drives a
   CTMC / hybrid BD-Markov simulator. At $10^8\text{–}10^9\text{ V/m}$ inside a pore, field-dependent
   barriers must account for **induced polarisability ($-\frac{1}{2}\mathbf{E}^\top\Delta\boldsymbol{\alpha}\,\mathbf{E}$)
   and local/cavity-field factors** alongside linear dipole tilt ($-\Delta \boldsymbol{\mu} \cdot \mathbf{E}$);[^shaik2016]
   note that standard `MACE-OFF`[^kovacs2025] does not natively model external electric fields or reactive charge
   transfer, and that the `MACE-OFF23` weights carry an academic-only licence (`CON-09`).

## Platform, packaging, and wheel boundary — [Settled; see 00-overview.md]

- **Packaging split:** Core `nanopnp` plus lightweight extras (`nanopnp[optimise]`, `nanopnp[bd]`,
  `nanopnp[mcp]`) uphold `CON-07`, `CON-13`, and `QR-09` natively on Windows, macOS, and Linux for
  Python 3.12–3.14. Heavy stacks (`nanopnp-md`, `nanopnp-electrolyte-fit`, `nanopnp-qc`,
  `nanopnp-denovo`) ship as separate companion packages via `nanopnp.extensions` targeting
  Linux/WSL2/macOS and upstream-supported Python versions, with clear ASD-STE100 diagnostics on
  unsupported hosts.
- **Pragmatic binary distribution policy:** Prefer upstream PyPI wheels first (clean `uv` install),
  use WSL2, conda-forge/Pixi, or remote/HPC dispatch where upstream lacks a native wheel (`tblite`
  has none for Windows; `openmmml` ships a source distribution only), and reserve CI-built `cibuildwheel` packages
  strictly as an escape hatch for small, self-contained native libraries rather than maintaining
  custom builds of large native suites (`tblite`'s Fortran core, `OpenMM`'s CUDA platform).

[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^huang2022]: G. Huang *et al.*, *PlyAB Nanopores Detect Single Amino Acid Differences in Folded
Haemoglobin from Blood*, *Angew. Chem. Int. Ed.* **61**(34), e202206227 (2022),
`https://doi.org/10.1002/anie.202206227`.
[^happel1983]: J. Happel and H. Brenner, *Low Reynolds Number Hydrodynamics: With Special Applications
to Particulate Media* (Martinus Nijhoff / Springer, 1983; orig. Prentice-Hall, 1965),
ISBN 978-90-247-2877-0.
[^bungay1973]: P. M. Bungay and H. Brenner, *The motion of a closely-fitting sphere in a fluid-filled
tube*, *Int. J. Multiphase Flow* **1**(1), 25–56 (1973),
`https://doi.org/10.1016/0301-9322(73)90003-7`.
[^ermak1978]: D. L. Ermak and J. A. McCammon, *Brownian dynamics with hydrodynamic interactions*,
*J. Chem. Phys.* **69**(4), 1352–1360 (1978), `https://doi.org/10.1063/1.436761`.
[^lau2007]: A. W. C. Lau and T. C. Lubensky, *State-dependent diffusion: Thermodynamic consistency
and its path integral formulation*, *Phys. Rev. E* **76**(1), 011123 (2007),
`https://doi.org/10.1103/PhysRevE.76.011123`.
[^huang2020]: G. Huang, K. Willems, M. Bartelds, P. van Dorpe, M. Soskine, and G. Maglia,
*Electro-Osmotic Vortices Promote the Capture of Folded Proteins by PlyAB Nanopores*, *Nano Lett.*
**20**(5), 3819–3827 (2020), `https://doi.org/10.1021/acs.nanolett.0c00877`.
[^smeets2008]: R. M. M. Smeets, U. F. Keyser, N. H. Dekker, and C. Dekker, *Noise in solid-state
nanopores*, *Proc. Natl. Acad. Sci. U.S.A.* **105**(2), 417–421 (2008),
`https://doi.org/10.1073/pnas.0705349105`.
[^rosenstein2012]: J. K. Rosenstein, M. Wanunu, C. A. Merchant, M. Drndic, and K. L. Shepard,
*Integrated nanopore sensing platform with sub-microsecond temporal resolution*, *Nat. Methods*
**9**(5), 487–492 (2012), `https://doi.org/10.1038/nmeth.1932`.
[^fragasso2020]: A. Fragasso, S. Schmid, and C. Dekker, *Comparing Current Noise in Biological and
Solid-State Nanopores*, *ACS Nano* **14**(2), 1338–1349 (2020),
`https://doi.org/10.1021/acsnano.9b09353`.
[^eastman2024]: P. Eastman *et al.*, *OpenMM 8: Molecular Dynamics Simulation with Machine Learning
Potentials*, *J. Phys. Chem. B* **128**(1), 109–116 (2024),
`https://doi.org/10.1021/acs.jpcb.3c06662`.
[^debiase2014]: P. M. De Biase, S. Markosyan, and S. Noskov, *Microsecond simulations of DNA and ion
transport in nanopores with novel ion–ion and ion–nucleotides effective potentials*, *J. Comput.
Chem.* **35**(9), 711–721 (2014), `https://doi.org/10.1002/jcc.23544`.
[^im2000]: W. Im, S. Seefeld, and B. Roux, *A Grand Canonical Monte Carlo-Brownian dynamics algorithm
for simulating ion channels*, *Biophys. J.* **79**(2), 788–801 (2000),
`https://doi.org/10.1016/S0006-3495(00)76336-3`.
[^comer2012]: J. Comer and A. Aksimentiev, *Predicting the DNA Sequence Dependence of Nanopore Ion
Current Using Atomic-Resolution Brownian Dynamics*, *J. Phys. Chem. C* **116**(5), 3376–3393 (2012),
`https://doi.org/10.1021/jp210641j`.
[^abraham2015]: M. J. Abraham *et al.*, *GROMACS: High performance molecular simulations through
multi-level parallelism from laptops to supercomputers*, *SoftwareX* **1–2**, 19–25 (2015),
`https://doi.org/10.1016/j.softx.2015.06.001`.
[^phillips2020]: J. C. Phillips *et al.*, *Scalable molecular dynamics on CPU and GPU architectures
with NAMD*, *J. Chem. Phys.* **153**(4), 044130 (2020), `https://doi.org/10.1063/5.0014475`.
[^yeh2004]: I.-C. Yeh and G. Hummer, *System-Size Dependence of Diffusion Coefficients and Viscosities
from Molecular Dynamics Simulations with Periodic Boundary Conditions*, *J. Phys. Chem. B*
**108**(40), 15873–15879 (2004), `https://doi.org/10.1021/jp0477147`.
[^green1954]: M. S. Green, *Markoff Random Processes and the Statistical Mechanics of Time-Dependent
Phenomena. II. Irreversible Processes in Fluids*, *J. Chem. Phys.* **22**(3), 398–413 (1954),
`https://doi.org/10.1063/1.1740082`.
[^kubo1957]: R. Kubo, *Statistical-Mechanical Theory of Irreversible Processes. I. General Theory and
Simple Applications to Magnetic and Conduction Problems*, *J. Phys. Soc. Jpn.* **12**(6), 570–586
(1957), `https://doi.org/10.1143/JPSJ.12.570`.
[^wheeler2004]: D. R. Wheeler and J. Newman, *Molecular Dynamics Simulations of Multicomponent
Diffusion. 1. Equilibrium Method*, *J. Phys. Chem. B* **108**(47), 18353–18361 (2004),
`https://doi.org/10.1021/jp047850b`; *2. Nonequilibrium Method*, *J. Phys. Chem. B* **108**(47),
18362–18367 (2004), `https://doi.org/10.1021/jp047849c`.
[^fong2020]: K. D. Fong, H. K. Bergstrom, B. D. McCloskey, and K. K. Mandadapu, *Transport phenomena
in electrolyte solutions: Nonequilibrium thermodynamics and statistical mechanics*, *AIChE J.*
**66**(12), e17091 (2020), `https://doi.org/10.1002/aic.17091`.
[^gonzalez2010]: M. A. González and J. L. F. Abascal, *The shear viscosity of rigid water models*,
*J. Chem. Phys.* **132**(9), 096101 (2010), `https://doi.org/10.1063/1.3330544`.
[^izadi2014]: S. Izadi, R. Anandakrishnan, and A. V. Onufriev, *Building Water Models: A Different
Approach*, *J. Phys. Chem. Lett.* **5**(21), 3863–3871 (2014), `https://doi.org/10.1021/jz501780a`.
[^abascal2005]: J. L. F. Abascal and C. Vega, *A general purpose model for the condensed phases of
water: TIP4P/2005*, *J. Chem. Phys.* **123**(23), 234505 (2005),
`https://doi.org/10.1063/1.2121687`.
[^zeron2019]: I. M. Zeron, J. L. F. Abascal, and C. Vega, *A force field of Li+, Na+, K+, Mg2+, Ca2+,
Cl−, and SO42− in aqueous solution based on the TIP4P/2005 water model and scaled charges for the
ions*, *J. Chem. Phys.* **151**(13), 134504 (2019), `https://doi.org/10.1063/1.5121392`.
[^leontyev2011]: I. Leontyev and A. Stuchebrukhov, *Accounting for electronic polarization in
non-polarizable force fields*, *Phys. Chem. Chem. Phys.* **13**(7), 2613–2626 (2011),
`https://doi.org/10.1039/c0cp01971b`.
[^torrie1977]: G. M. Torrie and J. P. Valleau, *Nonphysical sampling distributions in Monte Carlo
free-energy estimation: Umbrella sampling*, *J. Comput. Phys.* **23**(2), 187–199 (1977),
`https://doi.org/10.1016/0021-9991(77)90121-8`.
[^laio2002]: A. Laio and M. Parrinello, *Escaping free-energy minima*, *Proc. Natl. Acad. Sci. U.S.A.*
**99**(20), 12562–12566 (2002), `https://doi.org/10.1073/pnas.202427399`.
[^neese2022]: F. Neese, *Software update: The ORCA program system—Version 5.0*, *WIREs Comput. Mol.
Sci.* **12**(5), e1606 (2022), `https://doi.org/10.1002/wcms.1606`.
[^sun2020]: Q. Sun *et al.*, *Recent developments in the PySCF program package*, *J. Chem. Phys.*
**153**(2), 024109 (2020), `https://doi.org/10.1063/5.0006074`.
[^bannwarth2019]: C. Bannwarth, S. Ehlert, and S. Grimme, *GFN2-xTB—An Accurate and Broadly
Parametrized Self-Consistent Tight-Binding Quantum Chemical Method with Multipole Electrostatics and
Density-Dependent Dispersion Contributions*, *J. Chem. Theory Comput.* **15**(3), 1652–1671 (2019),
`https://doi.org/10.1021/acs.jctc.8b01176`.
[^jakalian2000]: A. Jakalian, B. L. Bush, D. B. Jack, and C. I. Bayly, *Fast, efficient generation
of high-quality atomic charges. AM1-BCC model: I. Method*, *J. Comput. Chem.* **21**(2), 132–146
(2000), `https://doi.org/10.1002/(SICI)1096-987X(20000130)21:2<132::AID-JCC5>3.0.CO;2-P`.
[^jakalian2002]: A. Jakalian, D. B. Jack, and C. I. Bayly, *Fast, efficient generation of
high-quality atomic charges. AM1-BCC model: II. Parameterization and validation*, *J. Comput. Chem.*
**23**(16), 1623–1641 (2002), `https://doi.org/10.1002/jcc.10128`.
[^bayly1993]: C. I. Bayly, P. Cieplak, W. Cornell, and P. A. Kollman, *A well-behaved electrostatic
potential based method using charge restraints for deriving atomic charges: the RESP model*,
*J. Phys. Chem.* **97**(40), 10269–10280 (1993), `https://doi.org/10.1021/j100142a004`.
[^olsson2011]: M. H. M. Olsson, C. R. Søndergaard, M. Rostkowski, and J. H. Jensen, *PROPKA3:
Consistent Treatment of Internal and Surface Residues in Empirical pKa Predictions*, *J. Chem. Theory
Comput.* **7**(2), 525–537 (2011), `https://doi.org/10.1021/ct100578z`.
[^sondergaard2011]: C. R. Søndergaard, M. H. M. Olsson, M. Rostkowski, and J. H. Jensen, *Improved
Treatment of Ligands and Coupling Effects in Empirical Calculation and Rationalization of pKa
Values*, *J. Chem. Theory Comput.* **7**(7), 2284–2295 (2011), `https://doi.org/10.1021/ct200133y`.
[^shaik2016]: S. Shaik, D. Mandal, and R. Ramanan, *Oriented electric fields as future smart reagents
in chemistry*, *Nat. Chem.* **8**(12), 1091–1098 (2016), `https://doi.org/10.1038/nchem.2651`.
[^kovacs2025]: D. P. Kovács *et al.*, *MACE-OFF: Short-Range Transferable Machine Learning Force
Fields for Organic Molecules*, *J. Am. Chem. Soc.* **147**(21), 17598–17611 (2025),
`https://doi.org/10.1021/jacs.4c07099`.
