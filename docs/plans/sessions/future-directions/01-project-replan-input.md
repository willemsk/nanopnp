# Post-v1 sequencing and `/np-plan project` handoff

**Status:** input note for the post-Phase-8 project re-plan (`/np-plan project`, `RUL-P8.4-13`),
written 19 December 2026 from the author's sequencing rulings (`1A`, `2A`, `3B`). Companion to
[beyond-v1-the-audits-platform-vision.md](../beyond-v1-the-audits-platform-vision.md) (which holds
the five Phase 8 audit items deferred from v1) and [00-overview.md](00-overview.md) (which holds
the canonical technical decision log and five pre-implementation spikes). Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

---

## Sequencing principles (settled 19 December 2026)

1. **Strict physics-first order after v1.0 (`1A`):** Finish the new multi-salt, buffer/local-pH,
   consistent-transport, and Brownian-dynamics sensing suite (Wave 1) *before* starting automated
   curve fitting and reverse pore design (Wave 2). This serves the author's PlyAB and FraC pH
   datasets first and ensures every reverse-design campaign starts on the upgraded forward physics.
2. **Two-stage Rung 3 confined-MD verification (`2A`):** Do not block Wave 1 on the Wave 3 MD
   companion package. Benchmark Wave 1 against published explicit-water MD and fast 1D cDFT/fMSA
   profiles first (Rung 3a), and reserve custom protein-wall MD-2 Mode B trajectories (Rung 3b,
   Wave 3) for graduating optional research closures or replacing `PHY-10`.
3. **Zero-kernel leverage ahead of Wave 1:** Ship the CLI Agent Skill (`SKILL.md`), `nanopnp[mcp]`
   (operating *"Like the console"* via `nanopnp.api`), and Technical Spikes 1–5 alongside Phases
   9–12 without touching the FEM kernel.

---

## Provisional wave and phase map (Turn 1 input for `.claude/skills/np-plan/project.md`)

*(Final phase numbers, release versions, and cost estimates are assigned by `/np-plan project` once
Phase 8's measured costs under `§8.3` are recorded. Up to three concurrent phases are permitted by
`§8.4.4`; waves below keep core kernel work strictly serial.)*

| Wave / provisional phase | Scope and deliverables | v1 exclusions & clauses touched | Entry prerequisites & spikes | Concurrency lane (`§8.4.4`) | Exit gate |
|---|---|---|---|---|---|
| **Wave 0** *(beside Phases 9–12)* | Agentic Layer 1 (`SKILL.md`) + Layer 2 (`nanopnp[mcp]` server over `nanopnp.api`, JSONL action log, Marimo distillation); Technical Spikes 1–5 as standalone verification scripts. | None (no v1 exclusion lifted; `WB-109`'s opt-in *Network* section and `WP8.25`'s same-page server rule respected). | `WP8.24` (merged, PR #904), `WP8.25` (merged, PR #911). | Auxiliary lane beside v1 Phases 9–12 (zero core-kernel overlap). | All MCP tools delegate 100 % to `nanopnp.api`; Spikes 1–5 deliver pass/fail measurements before Waves 1–3 plan. |
| **Wave 1** *(Provisional Phase 13 — Experimentalist's pH, Multi-Salt & Sensing Suite)* | **Topic 4 Phase A (Steps 1–3):** `nanopnp/corrections/v0.6` (KCl, LiCl, CsCl, $\text{CaCl}_2$, temperatures, buffers), `nanopnp/case/v0.9+` (per-reservoir composition, Cl⁻ activity + salt-bridge option), Step 2's 2-PDE total-buffer + labile-proton-excess local-pH charge regulation (pore + analyte), Step 3's closed-form 2×2 Stefan–Maxwell main-salt transport (exact-Einstein diagonal fallback if Spike 5 fails stabilisation). **BD-1 (`nanopnp[bd]`):** NumPy reference + optional Numba overdamped Smoluchowski kernel with unit-velocity Stokes $\gamma(z)$ and optional Bessel/thermal noise, reporting voltage/pH trends + barrier-error bands. **Platform (`beyond-v1` §6.2):** `Study` cross-scale workflow graph + `TrajectoryDataset`. | Lifts `N3` (BD traces) post-v1; adds a NOTE to `CON-07` for Numba as an optional accelerator, where the pure-NumPy fallback does not already satisfy the clause (pure-NumPy fallback + seed-parity test); schema bumps `case/v0.9+`, `corrections/v0.6+`, `results` trajectory section; `VER-61`/`VER-79`. *(Phase 9's `/np-plan phase 9` already amends `§8.2.51 BA9` so `FR-43` ships as our own implementation first.)* | Phase 9 (`FR-43`), Phase 11 (`FR-21`/`FR-22`, `VAL-12`–`VAL-14`), Phase 12 (`VAL-07`–`VAL-10`, `FR-49`); **Spike 3** (BD-1 open vs. blocked crossover) & **Spike 5** (Stefan–Maxwell + blend-band + 2-PDE buffer cost). | Single primary core lane (strictly ahead of Wave 2 per Ruling `1A`). | Topic 4 clears **Rungs 1, 2, 3a (literature MD + 1D cDFT), 4 (ClyA-AS, plus PlyAB & FraC pH series as supplied — falling back to ClyA + synthetic tests if delayed per table below), and 5**; BD-1 passes Boltzmann equilibrium + NumPy/Numba seed-parity + PlyAB pH/voltage trend checks (once `OPN-03` arrives). |
| **Wave 2** *(Provisional Phase 14 — Reverse Engineering, Rational Mutants & In-Page Assistant)* | **Tier B Level 1 (`nanopnp[optimise]`):** unified calibration/design/analyte objective grammar over `Exposed values` + `WP8.24` CSV overlays, parametric `PoreShape` + $\sigma(z)$/$\rho(r,z)$ `ChargeForm`, `scipy`/`optuna`/`cma` (+ optional `botorch`), Spike 2's 1D radial-PB + Hall ROM pre-filter. **Tier A Mutagenesis Funnel:** `FR-47` `SensitivityMap` contract + `FR-38` warm-started fixed-mesh pre-screen + built-in structural guards + plugin `stability_scorer` (*"Rank and warn"*) + heteromeric $m$-of-$n$ binomial population mean + Tier B → Tier A projection. **Agentic Layer 3 (`web/plugins/assistant/`):** opt-in in-page assistant (sole source of `WP8.22`-undoable agent edits, local/enterprise LLMs, artefact-backed value chips). **Wave 2b (conditional on Spike 1):** Tier B Level 2 smooth B-spline `DiffShape`/`SetDeformation` + 3-stage `wall_distance` adjoints. | `beyond-v1` §6.3 (`optimise/` package & registry); `Case` schema additions for spatial $\sigma(z)$ and separate `protein` face; `WB-109` (opt-in plugin only); `VER-61`/`VER-79`. | Wave 1 complete (`1A`), Phase 9 (`FR-41`, `FR-43`, `FR-47`), Phase 10 (`FR-42` / `BC14` parametric shapes), `WP8.29`; **Spike 2** (1D ROM rank correlation); **Spike 1** (gates Wave 2b Level 2 adjoints only). | Primary lane: `optimise/` + Tier A; optional concurrent UI lane (`§8.4.4`): Layer 3 workbench plugin. | Calibration recovers synthetic & experimental ClyA/PlyAB parameters with uncertainty bands; Tier A funnel reproduces known functional ClyA/FraC mutant trends with `FR-25` manifests; Layer 3 passes offline-by-default (`WB-109`'s *Network* section) and `WP8.22` undo tests. |
| **Wave 3** *(Provisional Phase 15 — Heavy Multiscale Companion Packages & Tier C Screening)* | Separate companion packages via `nanopnp.extensions` (Linux/WSL2/macOS + HPC connectors): **`nanopnp-electrolyte-fit` (MD-2 Modes A & B)** closing **Topic 4 Rung 3b** (protein-wall confined MD vetting optional research closures) and bulk Green–Kubo $L_{ij}$ for mixtures; **`nanopnp-md` (MD-1 & MD-3)** outer-loop top-$K$ Tier A mutant relaxation + HPC short-range PMFs for BD-1; **`nanopnp-qc` (QC-1 & QC-2)** AM1-BCC/RESP analyte/PTM charges + non-standard ligand $pK_a$; **`nanopnp-denovo` (Tier C Milestone 1)** `BlueprintManifest`/MPNN-bias exporter + batch physics oracle (hard folding gate, `FR-49` separate extrapolated list + ~1 nm refusal floor, large protein-sensing $C_n$ pores first) + Tier A polisher. | Lifts `N2` (MD production) and `N6` (MD correction fitting) via companion extensions (core `nanopnp` stays `CON-07`/`CON-09`/`CON-13`/`QR-09` compliant); explicit licence metadata for non-BSD models (`MACE-OFF23`, AlphaFold 3, FoldX, Rosetta). | Wave 2 complete; **Spike 4** (MD-2 Green–Kubo trajectory lengths & ECC wall distortion). | Up to 3 independent companion-package lanes (`nanopnp-electrolyte-fit` + `nanopnp-md`, `nanopnp-qc`, `nanopnp-denovo`) sharing `nanopnp.extensions` doors. | **Rung 3b** quantifies `PHY-10` vs. Stefan–Maxwell & research closures on protein-like walls; QC-1 emits valid `PHY-16` PQR artefacts; Tier C Milestone 1 batch-ranks published $C_n$ pore PDBs and enforces the `FR-49` ~1 nm floor. |
| **Wave 4** *(Horizon — 3D Production, Mixtures & Active-Site Sensing)* | Production **3D (`N4`)** solves unlocking asymmetric monomeric ($C_1$) *de novo* barrels, exact heteromeric chain arrangements, off-axis analytes, and **Tier C Stage 2** (enzyme-like active-site constrictions pairing continuum delivery with 3D/BD-2/MD recognition); **Topic 4 Phase B/C** (multi-salt Onsager $L_{ij}$, multi-buffer mixtures, $\text{Ca}^{2+}$–carboxylate ligand regulation or BSK research plugin); **BD-2** flexible polymers (`N5`) and **QC-3** electric-field nanoreactor CTMC/BD traces. | Lifts `N4` (production 3D) and `N5` (flexible/off-axis analytes) post-v1. | Wave 3 complete + 3D solver performance/preconditioning benchmarks (`WP6.16` follow-up). | Scoped at a later `/np-plan project` round once Wave 3 closes. | 3D production benchmarks pass memory/wall-time marks; Tier C Stage 2 demonstrates coupled continuum + MD/BD recognition. |

---

## Cross-reference to `beyond-v1-the-audits-platform-vision.md`

| Audit platform-vision item (`beyond-v1` §6) | Mapped wave above | Notes |
|---|---|---|
| Physics models tagged by modality (FEM, BD, MD) sharing `Exposed values` | Wave 1 (FEM + BD) → Wave 3 (MD) | Starts with BD-1 modality in Wave 1; MD modalities join via `nanopnp.extensions` in Wave 3. |
| `Study` as a typed workflow graph across scales | Wave 1 | Built above `Case`/`STAGES` (not `Registrar.stage`, which runs post-`report`). |
| Trajectory datasets in `results.yaml` (`I(t)`, dwell times, PSD, `W(z)`) | Wave 1 | Scoped MVP (`I(t)`, dwell/amplitude summaries, optional Bessel/thermal noise); complex $1/f$ / event picking external. |
| Inverse design and calibration (`optimise/` package) | Wave 2 (`1A`) | Strictly after Wave 1's pH/multi-salt/BD-1 suite so design runs on upgraded physics. |
| Trial of Dockview in Lumino's place (`RSK-20`) | Independent UI decision at `/np-plan project` | Uncoupled from the four scientific tracks; ruled on `RSK-20` maintenance evidence at Phase 8 close. |

---

## What the author supplies

| Item | Needed by | If it does not arrive on time |
|---|---|---|
| PlyAB model files & SI (`OPN-03`) | `/np-plan phase 11` (gates Wave 1 BD-1) | `VAL-12`–`VAL-14` stay unmet; BD-1 trends cannot graduate on PlyAB. |
| PlyAB and FraC pH-series experimental datasets & structures (`§8.2.53 BC19`) | `/np-plan phase 12` & Wave 1 Rung 4 | Phase 12 `FR-49` size floor stays uncalibrated below ClyA's 3.3 nm; Wave 1 Step 2 relies on ClyA + synthetic tests. |
| Customised `PDB2PQR` reference (`REV-183`) | Optional cross-check during Phase 9 (`FR-43`) | Does **not** block Phase 9 or Wave 1 (`FR-43` builds our own implementation first; `§8.2.51 BA9` amended). |
| GPU / HPC cluster allocation | Wave 3 (Spike 4 & `nanopnp-electrolyte-fit` Rung 3b / MD-3) | Wave 1 is **unaffected** (`2A` Rung 3a uses published MD + 1D cDFT); Wave 3 Rung 3b waits for HPC runs. |

---

## What the re-plan of 28 December 2026 ruled

The round read this note, [00-overview.md](00-overview.md) and the note of 26 December (pull request 1097), and ruled
as [its record](../../../../specification/history/pr1144-the-project-rescoped-to-v1-0.md) states. Against the sequencing
this note proposed, the author postponed v1.0 and put the waves **inside** v1 rather than after it (`RUL-p1144-1`):

| This note's wave | The phase it became | Release |
|---|---|---|
| Wave 0, the agentic layers 1 and 2 | Phase 13, in the auxiliary stream beside the core line (`RUL-p1144-6`) | v0.14 |
| Wave 1, the pH, multi-salt and sensing suite | Phase 14, with the general reaction term and the regulated charge the author added (`RUL-p1144-8`, `RUL-p1144-9`) | v0.15 |
| Wave 2, reverse design and the in-page assistant | Phase 15 | v0.16 |
| Wave 3, the heavy companion packages | Phase 16, gated on the packages and not on their rented runs (`RUL-p1144-7`) | v0.17 |
| Wave 4, the horizon | Unchanged: `§2.7`'s post-1.0 backlog, `N4` and `N5` untouched | — |

Validation runs twice: Phase 12 gates the reference model against the published results and takes v0.13, and a new
Phase 17 measures the platform and gates v1.0 (`RUL-p1144-3`, `RUL-p1144-4`). The five open rulings below are answered:
1 by `RUL-p1144-1`, `RUL-p1144-2` and `RUL-p1144-5`; 2 by `RUL-p1144-1` and `RUL-p1144-7`, with `CON-07`'s NOTE on an
optional accelerator written; 3 unchanged, still `/np-plan phase 10`'s; 4 by `RUL-p1144-13`; and 5 by this round for
the rows the rulings above name, the rest promoted as each phase enters planning.

## Open rulings for `/np-plan project` (`RUL-P8.4-13`)

1. **Formal phase numbering, release tags, and estimates:** Convert Waves 0–3 into official phases (`Phase 13+`) using Phase 8's measured build costs (`§8.3`) and confirm Wave 0's concurrency alongside Phases 9–12.
2. **Formal specification amendments (`specification/history/`):** Record rulings lifting v1 exclusions `N3` (Wave 1) and `N2`/`N6` (Wave 3), plus a NOTE on `CON-07` for optional Numba in BD-1 where the pure-NumPy reference fallback does not already satisfy the clause. `N4`/`N5` wait for the later round that scopes Wave 4, so this round lifts neither. *(Note: amending `§8.2.51 BA9` for `FR-43` happens at `/np-plan phase 9`.)*
3. **Phase 10 `BC14` alignment:** Confirm at `/np-plan phase 10` whether registered parametric shapes (`PoreShape`, prescribed wall charge) ship alongside or ahead of the 2D sketcher — directly feeding Wave 2's Tier B Level 1.
4. **Dockview trial (`RSK-20`):** Rule independently from `beyond-v1-the-audits-platform-vision.md` on Lumino maintenance evidence at Phase 8's close.
5. **Formal promotion of settled exploratory decisions:** Promote the settled rows of [00-overview.md](00-overview.md) into `specification/history/` as each wave enters formal planning.
