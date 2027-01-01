# Project scope amendment proposal

**Status:** Draft proposal for author ruling. Nothing in this document modifies `SPECIFICATION.md` or any file outside `future-directions/`.
**Basis:** `SPECIFICATION.md` (`v0.9.x` tree, including `RUL-p1150-1` to `RUL-p1150-23`), the [Master design specification](./gui-next-design-spec.md), and the [branding and workbench unification guide](./branding-and-workbench-unification.md).
**Conventions:** RFC 2119 (`SHALL`, `SHOULD`, `MAY`), explicit SI units, British spelling (§1.5), and non-colliding requirement identifiers continuing from the current repository maxima (`FR-60`, `VER-146`, `VAL-17`, `RSK-24`).

---

## 1. Executive summary and rationale

Designing the Monograph perspective against [`SPECIFICATION.md`](../SPECIFICATION.md) surfaced three structural tensions that should be resolved cleanly by author ruling before implementation starts:

1. **Protecting `v1.0` and the JOSS release (`RSK-15`, `RSK-16`, `RUL-p1150-2` to `RUL-p1150-21`).** The `v1.0` sequence — main line `Phase 12 → 13 → 11 → 14 → 9 → 10 → 17 → v1.0.0`, side lane `Phase 15 → 16` — stays strictly 2D-axisymmetric and steady-state (`CON-01`). Shipping a second standalone web application or a parallel REST protocol would double front-end maintenance (`RSK-16`) and split project and undo state. Instead, the Monograph perspective (`Specimen`, `Causality`, `Landscape`) ships inside the existing Phase-8 workbench as a runtime plugin under `web/plugins/monograph/`.
2. **Unlocking 3D and time-domain physics without rewrites.** `nanopnp` already has dimension-neutral weak forms (`src/nanopnp/physics/terms.py`, `BL6`), `planar3d` integration measures (`src/nanopnp/numerics/measures.py`), and a coupled 3D iterative fallback (`SplitGmres` in `src/nanopnp/numerics/iterative.py`, `NUM-22`). Phasing production 3D, standalone 3D protein and enzyme electrostatics, and harmonic electrochemical impedance spectroscopy (`EIS`) to **`v1.5`**, and time-domain index-1 DAE integration with an online `POD-DEIM` reduced-order model to **`v2.0`** — while locking five low-cost *zero-regret seams* into `v1.0` — avoids misleading 2D-axisymmetric approximations of asymmetric enzymes and prevents architectural lock-out.
3. **Containing scope and dependency risk (`N1`, `CON-07`, `CON-15`).** Solid-state Bio-FETs, mediated redox electrochemistry, cluster-scale solvers, and neural surrogates belong in versioned companion packages registered through the `nanopnp.extensions` entry point (`§5.5`, `QR-14`) at **`v2.5+`**, with neural surrogates gated behind an isolated `/np-spike` charter in `willemsk/nanopnp-spikes` (see the [neural-surrogate research report](./neural-surrogate-sota-report.md)).

---

## 2. Proposed clause-by-clause amendments

### 2.1 Scope and exclusions (`specification/03-requirements.md`, §3.5 `N1`, `N3`, `N4`, `N5`)

| ID | Current normative text (`03-requirements.md:581–585`) | Proposed amended text |
|---|---|---|
| **N1** | Physics outside electrolyte transport in nanopores, shipped or validated by the project. The kernel and the registrar are neutral to the physics: an installed package may register terms and models of another physics (`FR-40`), which bring their own tests, a term stating the case that verifies it or reading unverified (`FR-45`). The project ships, documents and validates electrolyte transport in nanopores alone, and generalises nothing before a second domain brings its own case (`RUL-6.17-4`; `RUL-P7.1-4`). The reaction mechanism of `FR-51` is general in the same sense: the mechanism ships, the project validates the chemistry of the electrolyte, its buffers and the pore's titratable groups alone, and a rate law that a case writes or an installed package registers brings its own tests or reads unverified (`FR-45`; `RUL-p1150-11`). | Physics outside aqueous biomolecular electrokinetics (nanopores at `v1.0`; additionally 3D standalone proteins and enzymes in open electrolyte from `v1.5`, `FR-65`), shipped or validated by core `nanopnp`. Semiconductor drift–diffusion (Bio-FETs), Faradaic electrode kinetics (enzyme–electrodes), and neural surrogates SHALL NOT enter core `nanopnp`; they MAY ship at `v2.5+` strictly as companion packages registered through `nanopnp.extensions` (`FR-40`, `QR-14`, §5.5), each bringing its own tests or reading unverified (`FR-45`). Continuum uniform-permittivity (`PHY-20`, `ε_p = 20`) active-site vibrational Stark-field claims remain excluded in all releases. |
| **N3** | Time-dependent or transient solution of the continuum fields, which stay steady (`CON-01`), and an event trace computed from one. One time-dependent result is admitted from Phase 14's release: an analyte's overdamped trajectory computed from the forces and currents that a series of steady solves tabulates, with the dwell times, the trends and any current trace reconstructed from it, each with its band (`FR-55`; `RUL-p1150-5`). | **For `v1.0` and `v1.5`:** Time-dependent solution of the continuum fields, which stay steady (`CON-01`), admitting only Phase 14's tabulated overdamped trajectories (`FR-55`) and `v1.5`'s small-signal frequency-domain linearisation (`EIS`, `FR-66`). **Lifted at `v2.0` (`FR-67`):** Core `nanopnp` admits full time-domain index-1 DAE ePNP-NS integration (`TR-BDF2` or `ESDIRK3(2)` on `ln c_i`, `NUM-02`) with mandatory Maxwell displacement-current extraction (`NUM-24`, `NUM-26`). |
| **N4** | Full 3D solution. The architecture must not preclude it; v1 does not ship it. Benchmarks of Tier 2 solve in 3D, the flow among them from WP6.18, and no case file offers it (`CON-01`'s NOTE; §8.2.62 `BL4`; `RUL-P6.19-1`). | **For `v1.0`:** Full 3D production solution; Tier-2 3D benchmarks remain active (`BL4`, `RUL-P6.19-1`) and no `v1.0` case file offers 3D. **Lifted at `v1.5` (`FR-64`, `FR-65`):** Core `nanopnp` ships production 3D steady ePNP-NS and subdomain-restricted 3D Poisson–Boltzmann for asymmetric nanopores, unfitted 3D rigid analytes, and standalone 3D proteins and enzymes in open electrolyte. |
| **N5** | Flexible or deforming analytes, and analytes off the symmetry axis. | Flexible or deforming analytes (requiring conformational MD or mechanics, `N2`). Off-axis rigid 3D analytes and orientation-resolved poses are excluded in `v1.0` and admitted at `v1.5` via unfitted CutFEM (`ngsxfem`, `FR-64`). |

### 2.2 Functional requirements (`specification/03-requirements.md`, §3.2)

#### Amendments to existing `FR-` clauses and NOTEs

- **`FR-47` (NOTE amendment, Phase 13 / `v0.13`):**
  > *NOTE (`FR-47`, Stage-11 persistence and nonlinear regime guard):* Atomic and ring charge sensitivities `∂Q/∂q_i` (`Q ∈ {I₀, I_Na, I_Cl, Q_EOF}`) SHALL be computed via `LinearSolver.solve_transpose()` while the converged linear factorisation is resident at Stage 11 (`qoi`) and persisted as a compact artefact (roughly `10 KB`) keyed strictly to the run's `(V_bias, c_salt, pH)` manifest. UI consumers SHALL NOT reuse sensitivities across reversed bias polarity, SHALL present them strictly as fixed-atom charge-leverage rankings (`BC17`), and SHALL automatically badge perturbations with `|ΔQ| ≥ 6 e` or a sign inversion as `Nonlinear Regime — Queue FEM Sweep`.
- **`FR-56` and `FR-57` (NOTE alignment, Phase 15 / `v0.11`):**
  > *NOTE (`FR-56`, `FR-57`, two-layer `⌘K` governance):* The workbench command palette (`⌘K`) SHALL maintain a strict separation between **(a)** an always-available deterministic local command palette (navigation, study and run switching, perspective switches, and deep-link resolution; zero LLM and zero network calls per `CON-15`) and **(b)** the per-project opt-in `FR-57` assistant plugin (disabled by default, undo-routed through `Holder`, requiring explicit user *Approve* plus an `FR-56` solve budget before launching any solve, and marking every non-stored number). Structural inspection readouts SHALL report factual geometric counts (for example, inter-chain polar contacts `< 4.0 Å` and solvent accessibility) and SHALL NOT emit quantitative mutation-safety probabilities or `"SAFE"` verdicts without measured `ΔΔG_fold`.

#### Proposed new functional requirements (`FR-61` to `FR-68`)

| ID | Proposed normative clause (`specification/03-requirements.md`) | Target release |
|---|---|---|
| **FR-61** | SHALL provide a **Monograph perspective** inside the browser workbench as a runtime plugin (`web/plugins/monograph/`) served by the existing workbench host (`src/nanopnp/gui/workbench/app.py`), sharing `Opened`, `Holder` undo/redo, `ARRAYS_MEDIA_TYPE`, `FR-32` project folders, `Mol*`, and `vtk.js`. The perspective SHALL offer three lenses (`Specimen`, `Causality`, `Landscape`), optional detachable mini-widgets (`Compare Mini-Lens`, `Solver Outliner`), a `Presentation` mode, canonical `nanopnp/case/v0.10` content-hash deep links (`np://study/<name>@<run_hash8>?view=...`), real `NUM-24` sectional term attribution (`by_term=True` in `src/nanopnp/post/sections.py`, including Borukhov steric flux `PHY-05`), and server-computed `FR-48` / `NUM-27` `E_rev` (clearly distinguishing any analytic GHK estimate as `Analytic GHK Estimate ≠ FEM E_rev`). | `v1.0` (Phase 16 / Monograph) |
| **FR-62** | SHALL provide a validated experimental `I–V` CSV importer (supporting Clampfit exports) that SHALL require explicit user confirmation of current units (`pA` or `nA`), headstage ground convention (`cis` or `trans`, `NUM-24` NOTE), leak-subtraction state, and liquid-junction-potential (`V_LJP`) offset prior to overlaying experimental points onto simulated curves, recording the import metadata in the project results. | `v1.0` (Phase 16) |
| **FR-63** | SHALL implement five forward-compatible structural seams without altering `v1.0` numerical defaults: (a) generalised spine and slice coordinate descriptors `{frame: "axis_z" \| "path_3d", origin, normal, s_nm}` in view-models; (b) `(variant_id, time_s \| freq_Hz \| null)`-indexed `ARRAYS_MEDIA_TYPE` payloads and tape frames; (c) 3D world-plane fragment-shader clipping (`dot(vWorldPos - uClipOrigin, uClipNormal) < 0`) with dual-mesh FBO picking and shared locked LUTs for the 3D split-wipe; (d) `.solve_transpose()` on `LinearSolver` and `SplitGmres`; and (e) bounded in-hull sweep interpolation in log-concentrations (`w_i = ln c_i`) forbidding extrapolation outside solved `FR-24` bounds. | `v1.0` (Phases 13 and 16) |
| **FR-64** | SHALL support production 3D steady ePNP-NS on asymmetric pores and unfitted 3D rigid analytes (moving and rotating via `ngsxfem` level-set CutFEM with Nitsche and ghost-penalty stabilisation), with asymptotic Robin far-field reservoir boundary conditions and an optional browser WebGPU 3D Debye–Hückel onboarding preview explicitly badged `Preview · 3D Debye–Hückel`. | `v1.5` (Phase 18) |
| **FR-65** | SHALL support 3D standalone proteins and enzymes in open electrolyte (no bilayer or transmembrane bias) using subdomain-restricted 3D `pb` or `epnp`, exposing 3D surface and cleft potential `Δφ`, active-site structural inspection, reaction-path electrostatic steering `PMF(s)`, Smoluchowski association-rate modulation `k_on([salt], pH)`, and `Q(pH)` titration. Continuum uniform-`ε_p` (`PHY-20`) active-site vibrational Stark-field (`MV/cm`) predictions SHALL NOT be offered or claimed. | `v1.5` (Phase 18) |
| **FR-66** | MAY compute small-signal harmonic linearised frequency-domain impedance (`EIS`) around any converged steady state `u*` by solving `(J(u*) + iωM) û(ω) = b̂(ω)` across user-specified frequencies, reporting Nyquist and Bode impedance and differential capacitance with full manifest provenance. | `v1.5` (Phase 18) |
| **FR-67** | SHALL support time-domain index-1 DAE ePNP-NS integration using adaptive L-stable `TR-BDF2` or `ESDIRK3(2)` stepping on `NUM-02`'s log-concentration branch (`c_i = exp(w_i)`), archiving 4D fields in `VTKHDF` with chunked `Zarr v3` streaming to the Monograph `Timeline` tape. | `v2.0` (Phase 19) |
| **FR-68** | MAY build an online per-study parametric `POD-DEIM` reduced-order model in `(φ̃, ln c̃_i, ũ, p̃)` from `6` to `20` converged study snapshots (pure SciPy, zero external weights), pairing every interactive field prediction with a precomputed Riesz $H^{-1}$ dual-norm residual certificate (`< 2 ms`) and never writing ROM outputs into the `FEM ✓` cache. | `v2.0` (Phase 19) |

### 2.3 Physics and numerical methods (`specification/04-physics.md` and `specification/06-numerics.md`)

| Clause | File | Proposed normative amendment |
|---|---|---|
| **`PHY-20`** *(NOTE)* | `04-physics.md:449` | Add NOTE (`v1.5`, `FR-65`): uniform `ε_p = 20` is calibrated for nanopore conductance and long-range electrostatic steering (`PMF(s)`, `k_on`) and SHALL NOT be used to claim quantitative `< 3.5 Å` hydrogen-bonded catalytic Stark fields (`MV/cm`), which depend on electronic polarisability (`ε_eff ≈ 2–4`) and atomistic ensembles. |
| **`PHY-21`** *(NOTE)* | `04-physics.md:539` | Amend NOTE for **`v1.5` (`FR-65`)**: retain the `v1.0` solid-domain refusal on legacy whole-domain `pb` and `pb-linear`. At `v1.5`, restrict the ionic screening term (`sinh` / `λ_D⁻²`) strictly to the fluid subdomain `Ω_w` while solving `−∇·(ε_0 ε_p ∇φ) = ρ_fixed` in `Ω_solid`, unlocking subdomain-restricted 3D `pb` and `pb-linear` for standalone proteins and pores. |
| **`NUM-02`** *(Clause & NOTE)* | `06-numerics.md:31` | Retain primitive `c_i` as the `v1.0` steady default and keep Slotboom variables prohibited (`SHALL NOT be used` in core). Extend the `numerics.log_variables` (`c_i = exp(w_i)`) branch at **`v2.0` (`FR-67`, `FR-68`)** as the mandatory positivity-preserving formulation for transient DAE stepping and `POD-DEIM` / log-space interpolation. Note that companion `nanopnp-biofet` (`v2.5+`) uses quasi-Fermi potentials with 3D `EAFE` or `HDG` outside core `NUM-02`. |
| **`NUM-22`** *(Clause & NOTE)* | `06-numerics.md:484` | Extend `SplitGmres` at **`v1.5`** to replace direct UMFPACK vertex-coarse solves above roughly `3 × 10⁵` vertices with `PyAMG` (MIT), add wall-normal line-implicit block smoothing to avoid iteration stalls on `1000:1` stretched boundary layers, and implement `.solve_transpose()` for 3D `FR-47` adjoints. |
| **`NUM-24` & `NUM-26`** *(Clause & NOTE)* | `06-numerics.md:526, 597` | Extend the domain-indicator current functional at **`v2.0` (`FR-67`)** to include Maxwell displacement current: `I_total(t) = ∫_Ω (F Σ_i z_i J_i − ∂_t(ε_0 ε_r ∇φ))·∇ψ dV` (simplifying to `−ε_0 ε_r ∂_t ∇φ` when `ε_r` is stationary), requiring `NUM-26` dual-route conservation to hold across transient voltage steps and cyclic sweeps. Note that `NUM-24` keeps cis grounded with `+z` pointing trans → cis (`G = I/V_bias > 0` for an uncharged ohmic pore). |

### 2.4 Constraints, licensing audit, quality, and verification (`CON-`, `QR-`, `VER-`, `VAL-`)

- **Constraints preserved and clarified:**
  - **`CON-01` (amended wording):** *"v1.0 SHALL be restricted to 2D-axisymmetric, steady-state solution. Production 3D steady solution enters at v1.5 (FR-64, FR-65) and time-domain DAE integration enters at v2.0 (FR-67); the architecture SHALL keep every core term backend- and dimension-neutral (`BL6`)."*
  - **`CON-07`, `CON-09`, `CON-10`, `CON-12`, `CON-15`, `QR-13`, `QR-14`, `QR-16`:** Unchanged and strictly enforced across `web/plugins/monograph/`, `v1.5`, `v2.0`, and `v2.5+`. Specifically, `QR-16` adds explicit WCAG 2.2 AA focus-guard testing on Monograph `Spacebar`, residue picking, and the `10 px` Canvas text floor.

- **Licensing and packaging audit for post-`v1.0` enabling libraries (`CON-07`, `CON-09`, `CON-10`, `CON-12`):**

| Library / PyPI package | Role | Release / scope | Licence | `CON-07/09/10/12` compliance verdict |
|---|---|---|---|---|
| `ngsxfem` (PyPI: `xfem`) | Unfitted CutFEM moving and rotating 3D analytes | `v1.5` (core or extra) | **LGPL-3.0** | **Compliant** via dynamic linking (same precedent as `MDAnalysis` LGPLv3); ships `cp314` wheels on Linux, macOS, and Windows |
| `fTetWild` (PyPI: `pytetwild`) | Sliver-free 3D tetrahedral meshing | `v1.5` (optional or core) | MPL-2.0 | **Compliant** as an unmodified separate package (same precedent as `gemmi`). Check prebuilt wheel availability for the target Python ABI (`CON-07`) before promoting to a default dependency |
| `MMG3D` (PyPI: `mmgpy`) | Anisotropic wall-distance 3D metric adaptation | `v1.5` (optional or core) | LGPL-3.0-or-later (`mmgpy` wrapper MIT) | **Compliant** via dynamic linking (same precedent as `MDAnalysis`); `mmgpy` ships `cp314` wheels |
| `PyAMG` (`pyamg`) | Vertex-coarse algebraic multigrid for `SplitGmres` | `v1.5` (core wheel) | MIT | **Compliant** (permissive; ships `cp314` wheels) |
| `VTKHDF` / `Zarr v3` (`zarr`) | 4D archival and chunked browser streaming | `v2.0` (core wheel) | BSD-3-Clause / MIT | **Compliant** (permissive; `zarr` is pure-Python `py3`) |
| `ngsPETSc` + `PETSc` | Cluster `10⁶` to `10⁸` DOF Krylov–AMG | `v2.5+` (`nanopnp[hpc]`) | MIT / BSD-2-Clause | **Compliant** as an isolated optional extra (never in the core default wheel; `PETSc` build prerequisites mean it stays opt-in under `CON-07`) |
| `Gmsh` / `TetGen` | Optional only / prohibited | — | GPLv2+ / AGPLv3 | **Unchanged:** `Gmsh` is optional only (`CON-10`); `TetGen` 1.5 and `Triangle` remain forbidden (`CON-12`) |

> **Why `ngsxfem` is recorded as LGPL-3.0, not LGPL-2.1:** Both the upstream `ngsxfem/ngsxfem` repository and the `xfem` PyPI package declare **LGPL-3.0** (`GNU Lesser General Public License v3`). Under `CON-09`, LGPL-3.0 is permitted under dynamic linking on the same footing as `MDAnalysis` (LGPLv3), whereas `NGSolve`/`Netgen` and `PROPKA` are LGPL-2.1.

- **Proposed new verification and validation rows (`specification/07-verification/`):**

| ID | Tier | Proposed requirement |
|---|---|---|
| **VER-147** | Tier 1 | Stage-11 `FR-47` adjoint persistence and `.solve_transpose()` identity (`⟨J u, λ⟩ = ⟨u, J^T λ⟩` to `10⁻¹²`) plus finite-difference check of `∂Q/∂q_i` (`< 1 %`) on both UMFPACK (`v1.0`) and `SplitGmres` (`v1.5`). |
| **VER-148** | Tier 1 | Bounded in-hull sweep interpolation in `ln c_i` guarantees `c_i > 0` (`NUM-17`), refuses out-of-hull extrapolation, and reproduces exact nodal runs to `10⁻¹²` (`FR-63`). |
| **VER-149** | Tier 1 | Monograph plugin guards: `QR-13` zero physics constants or formulas in `web/plugins/monograph/`; `QR-16` Playwright WCAG 2.2 AA check confirming `Spacebar` never intercepts focused `<button>` controls, `≥ 10 px` Canvas font floor, and zero overflow at `1280 × 800` and `1440 × 900` in dark and light themes (`FR-61`, `FR-62`). |
| **VER-150** | Tier 2 | Subdomain-restricted 3D `pb` / `pb-linear` (`PHY-21`, `FR-65`) reproduces the analytic Born/Kirkwood dielectric sphere potential with solid interior `ε_p` at `O(h²)` (`P2`). |
| **VER-151** | Tier 2 | 3D `SplitGmres` + `PyAMG` + wall-normal line-implicit smoother (`NUM-22`) achieves mesh-independent iteration count (`≤ 45` GMRES steps) on `1000:1` stretched boundary-layer elements. |
| **VER-152** | Tier 2 | Unfitted 3D `ngsxfem` rigid analyte (`FR-64`) reproduces body-fitted `VER-19` to `VER-22` forces within `< 0.1 pN` (`RSK-04`) with smooth pose derivatives free of remeshing jitter. |
| **VER-153** | Tier 2 | Small-signal harmonic `EIS` (`FR-66`) matches the analytic RC/Warburg impedance of a 1D/3D electrolyte slab across `1 Hz` to `10 MHz` within `< 0.5 %`. |
| **VER-154** | Tier 2 | Transient `TR-BDF2` on `ln c_i` (`FR-67`) maintains strict `c_i > 0` across a `0 → +200 mV` voltage step (`10⁻¹⁰` to `10⁻¹ s`) and satisfies `NUM-26` dual-route conservation including Maxwell displacement current (`NUM-24`) within `< 10⁻⁴`. *(Tighter than `NUM-26`'s steady `10⁻³` floor because capacitive charging introduces an additional conservation check.)* |
| **VER-155** | Tier 2 | Online `POD-DEIM` ROM (`FR-68`) certifies its `< 2 ms` precomputed Riesz $H^{-1}$ residual bound within `1.5×` of the true full-mesh dual norm and never writes to the `FEM ✓` store. |
| **VAL-18** | Tier 3 | 3D `v1.5` ePNP-NS reproduces validated 2D-axisymmetric ClyA-AS conductance, selectivity, and EOF within `< 1 %` using asymptotic Robin reservoirs (`QR-01`, `FR-64`). |
| **VAL-19** | Tier 4 | 3D standalone enzyme steering (`FR-65`) reproduces experimental ionic-strength scaling of Smoluchowski association rate `k_on([salt])` on a published benchmark pair (for example, barnase–barstar or Cu,Zn-SOD) within a documented band. |
| **VAL-20** | Tier 3 | 3D off-axis and orientation-resolved analyte blockade (`FR-64`) quantifies orientational `I_res / I₀` spread against published ClyA/DHFR `L1`/`L2` levels. |
| **VAL-21** | Tier 3 | Transient voltage-step capacitive charging and ion-concentration-polarisation hysteresis (`FR-67`) match published continuum reference traces. |
| **VAL-22** | Tier 4 *(companion)* | Companion `nanopnp-biofet` reproduces experimental Debye-length scaling of threshold shift `ΔV_th([salt])` on a published SiNW Bio-FET benchmark (verified inside `nanopnp-biofet` CI, `N1`). |

### 2.5 Risk register updates (`specification/09-risks.md`)

- **Updated `RSK-15` (GUI scope creep):** Note that mounting Monograph as `web/plugins/monograph/` eliminates two-GUI duplication and touches zero solver code prior to Phase-12 validation; `v1.5` and `v2.0` features remain strictly post-`v1.0`.
- **Updated `RSK-16` (sole-maintainer bus factor):** Note that Bio-FETs, electrochemistry, HPC, and neural surrogates are isolated in `nanopnp.extensions` companion packages so core `nanopnp` stays compact and maintainable.
- **Updated `RSK-24` (assistant wrong numbers or lab liability):** Note that the two-layer `⌘K` separation (`FR-56`, `FR-57`) is strictly enforced and faux-quantitative `"SAFE"` mutation badges are prohibited in favour of factual PDB contact counts.
- **Proposed new risk rows (`RSK-25` to `RSK-28`):**

| ID | Risk | Severity | Likelihood | Mitigation | Detection phase |
|---|---|---|---|---|---|
| **RSK-25** | 3D FEM DOF or VRAM explosion, or `SplitGmres` stall on `1000:1` anisotropic boundary layers, blocks laptop usability | High | Med | Asymptotic Robin reservoir BCs (`3–5×` fewer DOFs), `PyAMG` vertex coarse solve with wall-normal line-implicit smoother (`VER-151`), and server-side volumetric DOFs streaming only boundary/slice tiles (`≤ 160 MB` WebGL2 VRAM); pre-gated by Spike S1 | Phase 18 (`v1.5`) |
| **RSK-26** | Transient DAE stiffness (`10⁻¹⁰ s` EDL versus `10⁰ s` scans) causes time-step collapse or violates current conservation | High | Med | Adaptive L-stable `TR-BDF2` or `ESDIRK3(2)` on `ln c_i` (`NUM-02`) with frozen-Jacobian reuse; mandatory Maxwell displacement current in `NUM-24`/`NUM-26` (`VER-154`); pre-gated by Spike S3 | Phase 19 (`v2.0`) |
| **RSK-27** | Users misinterpret `v1.5` 3D standalone enzyme continuum fields (`ε_p = 20`) as catalytic vibrational Stark fields (`MV/cm`) | Med | Med | Hard normative scope exclusion in `N1`, `FR-65`, and `PHY-20` NOTE; UI exposes `φ(r)`, `PMF(s)`, and `k_on([salt])` while explicitly excluding Stark-field readouts | Phase 18 (`v1.5`) |
| **RSK-28** | Neural-surrogate OOD hallucination, `NUM-17` `P2` overshoot causing cold-ladder fallback, or `CON-07`/`CON-15` wheel bloat | High | High | Excluded from core `nanopnp`; isolated in `/np-spike` (`willemsk/nanopnp-spikes`, Spike S4) behind four hard pass/fail gates (zero `NUM-17` fallbacks, `≥ 3×` faster than cold continuation (`NUM-18` ladder) and `≥ 1.5×` faster than coarse-to-fine mesh continuation, `≥ 95 %` OOD recall via `SplitGmres` residual norm, `< 250 ms` CPU-only laptop latency) before any `nanopnp-surrogate` companion ships | Spike S4 (pre-`v2.5`) |

---

## 3. Proposed phase and work-package roadmap (`v1.0 → v2.5+`)

Under `RUL-p1150-10`, post-`v1.0` phases (`18+`) remain provisional backlog items until the author's post-`v1.0` project round assigns final numbers and estimates. `v1.0` phases (`12, 13, 11, 14, 9, 10, 17` plus side lane `15, 16`) retain the order fixed by `RUL-p1150-2` to `RUL-p1150-9`.

### 3.1 Pre-phase spikes in `willemsk/nanopnp-spikes` (`/np-spike`)

| Spike | Target gate | Core question and hard pass criterion |
|---|---|---|
| **Spike S1** *(pre-`v1.5`)* | `NUM-22`, `RSK-25` | `SplitGmres + PyAMG` with wall-normal line-implicit smoother and asymptotic Robin BCs on 3D ClyA: `≤ 45` GMRES iterations on `1000:1` layers and `< 0.5 %` access-conductance error versus `R = 250 nm`. |
| **Spike S2** *(pre-`v1.5`)* | `FR-64`, `RSK-04` | `ngsxfem` unfitted 3D rigid analyte with Nitsche and ghost-penalty stabilisation: matches body-fitted `VER-22` forces within `< 0.1 pN` with smooth pose derivatives. |
| **Spike S3** *(pre-`v2.0`)* | `FR-67`, `RSK-26` | Adaptive `TR-BDF2` on `ln c_i` with displacement current across a `0 → +200 mV` step (`10⁻¹⁰` to `10⁻¹ s`): zero negativity aborts and `NUM-26` agreement `< 10⁻⁴`. |
| **Spike S4** *(pre-`v2.5`)* | `RSK-28` | Neural-surrogate preconditioner charter (see [neural-surrogate research report](./neural-surrogate-sota-report.md)): zero `NUM-17` fallbacks, `≥ 3×` faster than cold continuation (`NUM-18` ladder) and `≥ 1.5×` faster than coarse-to-fine mesh continuation, `≥ 95 %` OOD recall, `< 250 ms` CPU-only laptop inference. |

### 3.2 Consolidated work-package plan

| Release / phase | Work packages | Key deliverables | Hard dependencies and acceptance criteria |
|---|---|---|---|
| **`v1.0` additions** *(folded into Phases 13, 15, 16)* | `WP13.x` (Adjoint persistence + seams), `WP15.x` (Two-layer `⌘K`), `WP16.x` (Monograph plugin + Clampfit import) | `.solve_transpose()` + Stage-11 `FR-47` artefact + `ln c_i` interpolation (`FR-63`); `web/plugins/monograph/` with 3D world-plane GLSL clipping, detachable mini-widgets, `Presentation`, real `NUM-24` term attribution, `np://` deep links (`FR-61`), validated Clampfit CSV importer (`FR-62`); two-layer `⌘K` and factual structural descriptors (`FR-56`, `FR-57`) | Zero change to Phase-12 validation order (`RUL-p1150-3`); `VER-147`, `VER-148`, `VER-149` pass; Playwright passes dark and light themes at `1280 × 800` and `1440 × 900` |
| **`v1.5` — Phase 18** *(provisional: core 3D, standalone proteins, and `EIS`)* | `WP18.1` (3D meshing + asymptotic Robin BCs), `WP18.2` (`SplitGmres + PyAMG` + line smoother), `WP18.3` (`ngsxfem` unfitted 3D analytes), `WP18.4` (subdomain-restricted `PHY-21` + 3D proteins `FR-65`), `WP18.5` (harmonic `EIS` `FR-66`), `WP18.6` (Monograph 3D volume/path UI + WebGPU Debye–Hückel preview) | Production 3D asymmetric pores and tumbling analytes (`FR-64`); core 3D standalone protein and enzyme steering `PMF(s)` and `k_on` (`FR-65`); Nyquist/Bode `EIS` (`FR-66`); WebGPU `< 15 ms` Debye–Hückel onboarding preview | Spikes S1 and S2 passed; `VER-150` to `VER-153` and `VAL-18` to `VAL-20` pass; `60 fps` 3D world-plane split-wipe; zero `ε_p = 20` Stark claims |
| **`v2.0` — Phase 19** *(provisional: time-domain DAE and `POD-DEIM` ROM)* | `WP19.1` (`TR-BDF2` / `ESDIRK` on `ln c_i` + `NUM-24` displacement current), `WP19.2` (`VTKHDF` + chunked `Zarr v3` 4D store), `WP19.3` (online `POD-DEIM` ROM with `< 2 ms` certified $H^{-1}$ residual), `WP19.4` (Monograph 4D `Timeline` tape) | Transient voltage steps, ICP hysteresis, dynamic translocation (`FR-67`); `< 15 ms` certified live scrubbing (`FR-68`); `Timeline` tape (`FR-63`) | Spike S3 passed; `VER-154`, `VER-155`, and `VAL-21` pass; browser 4D VRAM `≤ 160 MB` |
| **`v2.5+` — Phase 20+** *(provisional: companion ecosystem via `nanopnp.extensions`)* | External repos and extras: `nanopnp-biofet`, `nanopnp-electrochem`, `nanopnp[hpc]`, `nanopnp-surrogate` *(if Spike S4 passes)* | Quasi-Fermi and 3D `EAFE`/`HDG` Bio-FETs; mediated redox CV/EIS; `ngsPETSc` cluster offload; optional log-variable neural preconditioner | Core `nanopnp` unchanged (`N1`, `QR-14`); each package ships its own `VAL-` suite (for example, `VAL-22`) and passes `CON-07`, `CON-09`, and `CON-15` |

---

## 4. Author checklist for applying this amendment

When adopting this proposal, apply it in one prose-only commit (or dedicated ruling PR) following [`SPECIFICATION.md`](../SPECIFICATION.md) (*Changing the specification*) and [`CLAUDE.md`](../CLAUDE.md):

1. **Record the dated author ruling verbatim:**
   - Create `specification/history/<next-number>-<date>-monograph-3d-transient-scope.md` with `type`, `title`, and `description` YAML frontmatter.
   - Add the new file to `specification/history/index.md` and map every new `RUL-` identifier in `specification/history/holds-now.yaml`.
2. **Amend the normative section files in place:**
   - `specification/02-product-overview.md` (§2.7 release scope and `v1.5` / `v2.0` / `v2.5+` backlog).
   - `specification/03-requirements.md` (`N1`, `N3`, `N4`, `N5`, `CON-01`, `FR-47`, `FR-56`, `FR-57` NOTEs, and new `FR-61` to `FR-68`).
   - `specification/04-physics.md` (`PHY-20` and `PHY-21` NOTEs).
   - `specification/06-numerics.md` (`NUM-02`, `NUM-22`, `NUM-24`, `NUM-26`).
   - `specification/07-verification/{02-tier-1,03-tier-2,04-tier-3,05-tier-4}.md` (new `VER-147` to `VER-155`, `VAL-18` to `VAL-22`).
   - `specification/08-implementation-plan/01-phases-and-gates.md` (Monograph increments in Phases 13, 15, and 16 plus provisional post-`v1.0` rows) and `records/plans/current.md`.
   - `specification/09-risks.md` (`RSK-15`, `RSK-16`, `RSK-24` updates plus new `RSK-25` to `RSK-28`) and `specification/a-traceability-matrix.md`.
   - `docs/design/workbench.md` (add `WB-` rows recording the `web/plugins/monograph/` perspective and `np://` deep-link contract, preserving `<!-- glossary: nanopnp.gui.web.glossary -->` and the `| WB-NN |` table structure).
3. **Run the repository verification gates (`.claude/rules/internal-docs.md`):**
   ```bash
   uv run just docs
   uv run .claude/scripts/decisions.py
   uv run .claude/scripts/duplicates.py
   uv run ruff check .
   uv run pytest -m records
   git diff --name-only origin/main | .github/scripts/prose-only.sh
   ```
4. **Commit with a conventional message via a single-quoted heredoc (`CLAUDE.md`):** cite the new ruling IDs alongside `FR-61` to `FR-68`, `VER-147` to `VER-155`, `VAL-18` to `VAL-22`, and `RSK-25` to `RSK-28` in the commit body.
