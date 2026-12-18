# Future directions — post-v1 capability exploration and decisions

**Status:** exploratory planning bundle, created 18 December 2026 and revised after critical
architecture/physics review. Companion to
[beyond-v1-the-audits-platform-vision.md](../beyond-v1-the-audits-platform-vision.md) as input to
the post-Phase-8 project re-plan (`RUL-P8.4-13`). Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

## Topic map

*(Each topic note below carries verified inline references and full bibliographic footnotes for its
physical, mathematical, numerical, and methodological claims.)*

- [Reverse nanopore design — Tier B (continuum shape and charge sculpting)](reverse-design-tier-b.md)
- [Reverse nanopore design — Tier A (rational mutant engineering)](reverse-design-tier-a.md)
- [Reverse nanopore design — Tier C (*de novo* protein nanopore generation)](reverse-design-tier-c.md)
- [Agentic AI support — CLI skill, MCP server, and workbench co-piloting](agentic-ai.md)
- [Multiscale integration — Brownian dynamics, molecular dynamics, and quantum chemistry](multiscale-bd-md-qc.md)
- [Electrolyte models beyond v1 — consistent thermodynamics, pH, and multi-species transport](first-principles-electrolyte-models.md)

## Architectural principles

1. **Keep core `nanopnp` lean, BSD-3 (`CON-09`), offline-first (`WB-109`), and compiler-free (`CON-07`).**
   Heavy optimisation, generative protein, MD, QC, MLIP, and AI-copilot dependencies live in
   optional extras or separate extension packages (`nanopnp.extensions`).
2. **80/20 standalone prototypes before deep core rewrites.** Deliver lightweight high-leverage
   capabilities first (Level 1 derivative-free optimisation over `Exposed values`, standalone
   NumPy/Numba BD-1 kernel, CLI Skill + read/validate MCP, bulk electrolyte YAML fitting) before
   committing to multi-module core changes (3-stage wall-distance adjoints, multi-species flux
   matrices, remote authenticated HPC runners).
3. **Explicit schema and layering discipline.** Capabilities placed under `src/nanopnp/` require
   updates to `SPECIFICATION.md` §5.1 (`VER-79`) and `docs/project/modularity-layering.yaml`
   (`VER-61`). New physics inputs (spatial wall charge, separate `protein`/`membrane` faces,
   extended electrolyte YAML) require explicit versioned schema bumps (`nanopnp/case/v0.9+`,
   `nanopnp/corrections/v0.6+`).

## v1 prerequisites and gating matrix

Many post-v1 tracks build on unfinished Phase 8–11 work packages (`docs/plans/phase-8/audit-ledger.md`,
`docs/plans/sessions/phases-6-to-11.md`):

| Unfinished v1 item | Current status | Post-v1 tracks gated by it |
|---|---|---|
| `WP8.24` (results extended, experimental CSV overlays, `api.results.quantity_differences`) | Merged (PR #904) | Tier B experimental calibration; Agentic run comparison |
| `WP8.25` (Python console & Marimo notebook bridge) | Built and reviewed; its pull request (#911) awaits the merge | Agentic Marimo distillation; live external mutation refresh |
| `WP8.29` (sweep samplers & cluster scripts) | Open | Tier B Level 1 sampling; HPC script patterns |
| Phase 9 `FR-41` (structural mutator), `FR-43` (fractional protonation — §8.2.51 BA9 starts it from the author's customised `PDB2PQR`; the review proposes an implementation of the project's own), `FR-47` (atomic-charge adjoint) | Not started | Tier A mutagenesis funnel; Tier B Level 2 adjoints; Topic 4 steps 0 and 2 (pH series, regulated charge) |
| Phase 10 `FR-42` (2D sketcher) | Not started | Tier B sketcher-constrained shape editing |
| Phase 11 `FR-21`/`FR-22` (analyte bodies & axial forces — awaits PlyAB SI `OPN-03`) | Not started | Tier B/A analyte-targeted design; BD-1 synthetic traces |
| Phase 12 `FR-49` (validated-regime classification) | Not started | Agentic `trust` envelope regime status |
| Post-v1 `N4` (production 3D solves beyond benchmarks) | Excluded from v1 | 3D verification tier; asymmetric monomeric barrels; accurate heteromeric binding |

## Canonical decision log

*(Single source of truth for decisions across all six topic notes; topic notes reference this table
rather than duplicating it.)*

**Status values.** *Settled* is the author's choice among the options a brainstorming session offered.
*Under review* marks a settled row that the physics and feasibility review of 18 December 2026
reopened. *Proposed* is that review's recommendation, which the author has not yet ruled on. No row
is a ruling of `specification/history/` until `/np-plan project` records it (`RUL-P8.4-13`).

| Date | Track | Decision | Status | Rationale |
|---|---|---|---|---|
| 2026-12-18 | All | Relocate exploratory roadmap notes from `knowledge/` into `docs/plans/sessions/future-directions/`. | Settled | `knowledge/` is published on ReadTheDocs via `docs/scripts/generate.py` and reserved for verified/tested facts (`04-provenance-and-how-to-extend-this.md`). |
| 2026-12-18 | Reverse design | Tackle **Tier B (continuum)** first, then **Tier A (mutants)**, then **Tier C (*de novo*)**. | Settled | Establishes core optimisation machinery on fast continuum domains before layering discrete protein mutations and external generative pipelines. |
| 2026-12-18 | Tier B | Support all three use cases (calibration, functional design, analyte-targeted design) via one objective grammar; use **2D-axisymmetric** as the design workhorse with optional **3D (`N4`) verification** later. | Settled | A coarse 2D cylinder solves in seconds on a desktop and a ClyA reference case in tens of minutes, whereas 3D `epnp-ns` is ~13× slower than 3D `pnp-ns` (`CON-01` NOTE). |
| 2026-12-18 | Tier B | Start with parametric `PoreShape` + `ChargeForm` supporting **both surface $\sigma(z)$ and volumetric $\rho(r, z)$ charge**, expanding later to splines and Phase 10's sketcher. | Settled | Surface charge serves solid-state pores; volumetric charge serves biological blueprints feeding Tier C (requires `Case` schema additions for $\sigma(z)$ and a separate `protein` face). |
| 2026-12-18 | Tier B | Ship **Level 1 (`scipy` + `optuna`/`cma`, `botorch` optional)** before **Level 2 (adjoint gradients)**; spike **1D radial-PB + Hall ROM** multi-fidelity. | Settled | Level 1 needs zero FEM solver changes and stays `CON-07` compliant; adjoints require resolving `wall_distance` and `VoxelCoefficient` traps first. |
| 2026-12-18 | Tier A | Treat **stability/foldability checks as essential** via tiered built-in structural guards + plugin (`stability_scorer`); make the **evaluation pipeline composable** (fast fixed-mesh charge edits up to full `FR-41` + PROPKA/`FR-43`, with `MD-1` strictly outer-loop top-$K$ verification); support **Tier B → Tier A projection**. | Settled | Prevents unphysical folds without reinventing stability models or putting GPU-hour MD inside fast inner optimisation loops. |
| 2026-12-18 | Tier C | Keep `nanopnp` model-agnostic (**blueprint/MPNN-bias exporter + batch physics oracle + Tier A polisher**; external generators via thin plugins with licence tags). Milestone 1 = batch-rank external PDBs (hard folding gate + physics ranking) + Tier A polishing; prioritise **$C_n$ oligomers** until 3D (`N4`) matures (without hard-coding `n >= 2`). | Settled | Generative protein models change rapidly; $C_n$ oligomers match 2D accuracy (`CON-01`, `CON-04`), whereas asymmetric barrels require 3D (`N4`). |
| 2026-12-18 | Tier C | **Two stages (author, at the review):** larger pores with shapes tailored to proteins of different sizes are the main avenue, ranked by the 2D oracle; constrictions tailored to sense specific things, as an enzyme's active site does, come later and only with 3D solves, BD or MD. *Proposed by the review, not yet ruled:* the oracle refuses to rank below a size floor that validation sets (`FR-49`). | Settled | Published *de novo* barrels are 0.5 to 1.5 nm wide, below the only constriction validation has measured (3.3 nm) and where a continuum of ions and water fails. |
| 2026-12-18 | Agentic AI | Share one zero-physics tool layer over `nanopnp.api`: **Layer 1 (CLI Skill) + Layer 2 (`nanopnp-mcp`)** first, then **Layer 3 (opt-in workbench assistant plugin)**. Use tiered autonomy (auto read/check/forecast; undoable edits; confirmation/budget cap for heavy compute) and **first-class local/enterprise LLM endpoints**. | Settled | Maximises cross-tool composability while keeping core `nanopnp` offline-first (`WB-109`) and protecting unpublished IP. |
| 2026-12-18 | Agentic AI | Reliability & provenance: rely on **hard `nanopnp.api` boundary refusals**, compact **`trust` envelopes** (escalated only when non-clean), **manifest-first `compare_runs`**, opt-in **`FR-46` winner verification**, **artefact-backed value chips** (Layer 3), a **server-recorded JSONL action log**, and **on-demand Marimo distillation**; skip verbose per-step checklists and raw chat-log provenance. | Settled | Catches silent errors and apples-to-oranges comparisons without alert fatigue or unreadable chat dumps. |
| 2026-12-18 | Multiscale | Prioritise **BD-1** (standalone NumPy/Numba Smoluchowski kernel with Stokes $\gamma(z)$ and optional Bessel/thermal noise) and **MD-2** (Mode A bulk + Mode B confined/EDL MD) first, then **MD-1** (outer-loop OpenMM relaxation) and **QC-1** (AM1-BCC/RESP analyte charges), then **BD-2** & **QC-3**. Standardise on **OpenMM** for in-process MD/BD-2/MLIPs + **HPC connectors** (GROMACS/NAMD/ORCA). | Settled | Highest experimental ROI without multi-engine maintenance or misusing OpenMM's scalar-friction integrator for BD-1/BD-3. |
| 2026-12-18 | Topic 4 | Build **first-principles v2 electrolyte closures** around **strict variational free-energy consistency** (Legendre-transformed $\tilde{f}_{\text{tot}}(\{c_j\}, \mathbf{E}, T)$ generating Poisson $\mathbf{D}$, $\nabla\mu_i^{\text{ex}}$, exact Booth Legendre decrement, and conjugate $\mathbf{f}_{\text{diel}} = +\sum_i \mu_i^{\text{diel}}\nabla c_i$; ablation overrides require explicit inconsistent-run flags). Target **Phase A first** (general 1:1 salts, mixtures, temperature, field-driven EDLs), deferring **Phase B** (Stefan–Maxwell $L_{ij}$ flux-matrix kernel redesign) and **Phase C** (BSK 4th-order multivalent plugin + offline cDFT/FMT). Require a **five-rung V&V ladder** before graduating beyond experimental plugin status. | Under review | Eliminates the thermodynamic inconsistencies and salt/temperature-specific refitting of Willems 2020's[^willems2020] empirical fits without prematurely rewriting `coupled_slots` for cross-diffusion or doubling potential DOFs for 1:1 electrolytes. |
| 2026-12-18 | Topic 4 | **Phase A transport, bulk closures, and reservoir/MMS boundaries:** (1) Enforce strict Onsager-diagonal single-mobility transport ($\mathbf{J}_i = -(c_i \mu_i^{\text{eff}}/F)\nabla\tilde{\mu}_i$, zero activity double-counting, exact $\mathbf{u} = \mathbf{0}$ in Rung 1.2), reserving genuine hydrodynamic non-Einstein $D_i^{\text{self}}/\mu_i \neq V_T$ for Phase B ($L_{ij}$); (2) include lightweight per-ion bulk mixing closures in `nanopnp/corrections/v0.6+` (Jones–Dole–Falkenhagen $\eta_{\text{bulk}}(\{c_j\}, T)$ + Gavish–Promislow concentration decrement coupled with Booth field saturation); (3) upgrade unequal-reservoir BCs to ionic activities ($a_i = c_i \gamma_i$, lifting the $\text{Cl}^-$-only lock) + exact $\Delta\Pi_{\text{osm}}$ offset, and accept `VER-98`-style $O(h^2)$ $c_i$ MMS convergence under `hesse(phi)` (deferring mixed $\mathbf{E}$-recovery unless Spike 5 flags issues). | Under review | Preserves exact Gibbs–Duhem equilibrium and reversal-potential thermodynamic consistency across arbitrary 1:1 salts, mixtures, and temperatures without bloating Phase A's FEM space or `SplitGmres` preconditioner. |
| 2026-12-18 | Topic 4 | **Priorities (author, at the review):** low salt (50 to 150 mM); unequal reservoirs for reversal potentials; pH as a first-class condition, with pH-series datasets on PlyAB and FraC; CaCl₂ relevant (calcium imaging) but not at the price of Phase A's tractability. | Settled | These are the experiments the model must serve first; `FR-48` already gives unequal reservoirs of one salt. |
| 2026-12-18 | Topic 4 | **Phase A re-ordered:** step 0 fractional protonation (`FR-43`, v1 Phase 9); step 1 a multi-species electrolyte with each reservoir's composition and activities (chloride rule kept, salt-bridge option, no $\Delta\Pi_{\text{osm}}$ offset under the mechanical pressure); step 2 buffer species and titratable charge regulated by the local pH; step 3 Stefan–Maxwell transport for the main salt from measured $\kappa$, $t_+$, $D_{\text{salt}}$ and $\gamma_\pm$. Replaces the strictly diagonal transport law and the conditional Phase B of the two rows above. | Proposed | A diagonal law with the Einstein relation exact cannot hold $\kappa$, $t_+$ and $D_{\text{salt}}$ together, and loses what a concentration gradient drives; consistency needs only a symmetric Onsager matrix, which measured data can feed. |
| 2026-12-18 | Topic 4 | **Theory closures as optional research terms:** BMCSL, local MSA, Booth saturation, the Gavish–Promislow decrement and the viscoelectric viscosity enter a `FreeEnergyModel` only once Rung 3 (confined MD) shows a benefit; v1's Borukhov sterics, linear decrement and wall functions (`PHY-10`) stay the default inside the variational structure. | Proposed | A bulk free energy does not fix the double layer, and the viscoelectric law is measured about two orders of magnitude below the fields it would be applied at. |
| 2026-12-18 | Topic 4 | **`FR-43`'s route:** the author will supply the customised `PDB2PQR` and prefers an implementation of the project's own, an upstream contribution, or both. The review recommends the project's own first (step 2 needs each group's fraction inside the solve), with the customised tool as a cross-check and upstream optional; amending §8.2.51 BA9's condition is the author's ruling at `/np-plan phase 9`. | Proposed | Keeps the pH series from waiting on an external release. |
| 2026-12-18 | Tier B | **Drop Brinkman fixed-mesh topology (`solid_fraction`);** focus Level 2 strictly on smooth B-spline boundary deformation (`DiffShape` / `SetDeformation`) + quality-gated remeshing. | Settled | `PHY-20` blends permittivity only; ions partition unphysically into $\chi = 1$ without a non-standard exclusion potential, and real pores are almost always single-lumen topologies well covered by smooth wall curves (Brinkman remains possible later as an external research plugin). |
| 2026-12-18 | Tier A | **Allow heteromeric ($m$-of-$n$ chain) optimisation in 2D** from day one (PROPKA evaluated on the exact asymmetric 3D oligomer), paired with **explicit accuracy warnings** (`CON-04` azimuthal smearing and `FR-06` residual variance) whenever the optimiser uses heteromeric stoichiometry. | Settled | Enables fine-grained net-charge tuning in high-oligomer pores (e.g. ClyA $C_{12}$, where all-chain mutations jump in $\pm 12 e$ steps) while transparently warning users that localised binding/steric asymmetry is averaged out in 2D until 3D (`N4`) verification runs. |
| 2026-12-18 | Architecture | **Orchestrate cross-scale workflows above `Case`/`STAGES` (in `Study`);** ship lightweight tools (`optimise`, `mcp`, `bd-1`) as `nanopnp` extras and heavy/platform-constrained stacks (`nanopnp-md`, `nanopnp-electrolyte-fit`, `nanopnp-qc`, `nanopnp-denovo`) as separate companion packages via `nanopnp.extensions` (with consolidated `Registrar` doors). | Settled | Keeps single-run `Case`/manifests clean and `uv.lock`/CI lean while giving experimentalists effortless `uv` install for core-adjacent tools and independent cadence for heavy MD/QC/ML stacks. |
| 2026-12-18 | Agentic AI | **Route live `nanopnp-mcp` edits through the workbench's loopback HTTP/SSE API with ETag generation locking** (falling back to direct `nanopnp.api` when headless); keep the workbench loopback-only until a dedicated authenticated remote worker specification exists. | Under review | Preserves `WP8.22` byte-for-byte Undo/Redo and live browser refreshes without silent file-clobbering or premature network exposure (`ADR-004`). *Review, 18 December 2026:* `WP8.25` on `main` rules that the server takes requests from its own page alone and that undo refuses over a file changed outside; see [agentic-ai.md](agentic-ai.md). |
| 2026-12-18 | Multiscale | **Keep full Windows/macOS/Linux + Python 3.12–3.14 guarantee for core `nanopnp` (and lightweight extras);** scope heavy optional MD/QC/generative packages to Linux/WSL2/macOS and upstream-supported Python versions, using upstream PyPI wheels first, conda-forge/Pixi or remote compute where needed, and CI-built wheels (`cibuildwheel`) only as an escape hatch for small native libraries (not large native suites like `tblite`'s Fortran core or `OpenMM`'s CUDA platform). | Settled | Preserves `CON-07`/`CON-13`/`QR-09` for core users without blocking MD/QC extensions on upstream Windows Fortran/CUDA packaging or burning maintenance effort rebuilding huge upstream suites. |

## Pre-implementation technical spikes

1. **Tier B Adjoint Spike:** Verify a hand-wired 3-stage `wall_distance` transpose adjoint + symbolic (non-`VoxelCoefficient`) `ChargeForm` + $\det(F)^{-1}$ `DepositedCharge` pullback against finite-difference Taylor remainders on a 2D test pore without tripping `WallDistanceGate` (`wall_h = 0.35 nm` cliff).
2. **Tier B 1D ROM Spike:** Measure rank correlation of a 1D radial-PB + Maxwell–Hall access-resistance closure against 2D ePNP-NS across `[0.01, 1.0] M` and `R ∈ [0.5, 5] nm`.
3. **BD-1 Spike:** Compare open-pore $(\mathbf{u}, \mathbf{E}, \eta)$ + unit-velocity Stokes $\gamma(z)$ against explicit blocked-pore 2D solves across $R_{\text{analyte}}/R_{\text{pore}} \in [0.1, 0.7]$.
4. **MD-2 Calibration Spike:** Quantify box/trajectory lengths needed to converge Green–Kubo $\eta(c), \varepsilon_r(c), L_{+-}$ on `0.1–2.0 M` NaCl/KCl (`Madrid-2019` vs. `OPC`/`TIP4P-2005`) and measure ECC ion–wall distortion against unscaled fixed wall charges.
5. **Topic 4 Consistent-Transport Spike:** On a registered model beside `epnp-ns`, prototype (a) the variational pair of v1's own closures (Borukhov sterics, linear decrement) with the Einstein relation exact, and (b) a coupled two-ion Stefan–Maxwell flux slot with its `streamline` and `crosswind` stabilisation. Measure the zero-bias residual flow against the mesh on v1 and on the prototype, including across `PHY-20`'s blend band; the uncharged pore between unequal reservoirs (no net flow); `NUM-02` log-concentration support; `NUM-16` Newton convergence; `NUM-22` `SplitGmres` cost with one and two further species; and compiled-assembly cost. *(The first draft's spike, BMCSL with an unrolled MSA $\Gamma$, Booth and viscoelectric terms, follows only if the research closures are admitted.)*

[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
