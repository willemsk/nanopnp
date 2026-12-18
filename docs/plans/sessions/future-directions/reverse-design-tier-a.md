# Reverse nanopore design — Tier A (rational mutant engineering)

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

Tier A solves discrete protein engineering on an **existing biological nanopore scaffold** (ClyA,
FraC, MspA, αHL, aerolysin, PlyAB): given an electrokinetic or analyte-sensing target, propose a
small set of experimentally viable point or multi-point mutations.

## Physics-guided three-stage mutagenesis funnel

Restricting mutations to ~40 lumen-facing residues on a $C_n$ monomer still gives
$\binom{40}{3} \times 19^3 \approx 6.8 \times 10^7$ triple mutants, while a full `FR-41` structural
rebuild takes minutes per candidate. Tier A therefore uses a staged funnel with a **composable,
fidelity-selectable evaluation pipeline**:

1. **Stage 1 — Adjoint hotspot discovery (1 linear solve on wild-type):**
   - **Electrostatic hotspots (`FR-47`):** Because `src/nanopnp/charge/deposit.py` projects atomic
     charges linearly onto the mesh, one adjoint solve gives exact $\partial Q / \partial q_a$ for
     every atom, aggregated per residue and $C_n$ ring ($\partial Q / \partial Q_{\text{ring}}$).
   - **Scope limit on linearised screening:** First-order additive screening
     ($\Delta Q \approx \sum_k (\partial Q / \partial Q_k)\,\Delta Q_k$) is reliable **only for
     fixed-backbone, near-isosteric charge swaps** (e.g. `Asp ↔ Asn`, `Glu ↔ Gln`). Bulky or
     side-chain-repacking mutations shift the `0.25` density isolevel (`FR-07`)—a $\pm 0.1\text{ nm}$
     constriction shift alters $G \propto R^2$ more than local $q_a$ edits—and ring-coupled
     2–4 pH-unit $pK_a$ shifts cause discontinuous protonation jumps (`0 ↔ ±1 e`), so steric and
     titratable mutations must be repacked and re-titrated (PROPKA / `FR-43`) before final ranking.
   - **Steric/size hotspot map (qualitative guide):** Projecting Tier B's `DiffShape`
     $\partial Q / \partial r_{\text{wall}}(z)$ onto nearby lumen-facing residues (`Meso`,
     `WB-49`/`AT1`) highlights steric leverage zones, recognising that projection across `FR-07`'s
     density grid, Taubin smoothing, `simplify_tol_nm`, and `exclusion_offset_nm` is qualitative.
   - **Handoff contract (`SensitivityMap`):** Define one typed artefact schema carrying per-atom
     and per-residue electrostatic and wall-radius sensitivities so Mol*, `Meso`, and `nanopnp-mcp`
     consume the same data without shell physics (`QR-13`).
2. **Stage 2 — Tiered biological feasibility filtering and fast fixed-mesh charge pre-screening:**
   - **Built-in lightweight guards (`CON-07` compliant):** lumen-exposure mask (excluding exterior
     transmembrane and inter-subunit interfaces), `FR-41` rotamer steric-clash gate, and biochemical
     heuristics (Pro/Gly-kink/unpaired-Cys/dense like-charge ring warnings).
   - **Plugin stability scorers (`stability_scorer`):** Wrap established models (ThermoMPNN,
     ProteinMPNN, ESM, FoldX) with explicit **licence/commercial-use metadata** (`CON-09`) as hard
     cutoffs or Pareto objectives rather than reinventing folding predictors.
   - **Fast fixed-mesh nonlinear pre-screen (`FR-38`):** Evaluate charge edits on the wild-type mesh
     (skipping stages 1–6 and warm-starting Newton) to capture nonlinear EDL reorganisation in
     seconds.
3. **Stage 3 — Sequential adjoint-guided beam search (`FR-41`) and outer-loop relaxation:**
   - Promote top 10–30 candidates to full `FR-41` 3D side-chain packing, mandatory **PROPKA (`FR-12`)
     + fractional protonation (`FR-43`, gated on custom `PDB2PQR`)**, and full density → contour →
     mesh → ePNP-NS rebuilds with `FR-25` provenance.
   - Recompute `FR-47` adjoints on the best single mutant $M_1$ before selecting $M_2$ (capturing
     nonlinear epistasis across 2–4 simultaneous mutations in ~15–40 full evaluations).
   - **Outer-loop `MD-1` relaxation only:** Keep OpenMM local minimisation / short membrane
     equilibration strictly as an **outer-loop verification step** for the top 3–5 winners (running
     MD inside the inner search loop turns second-scale evaluations into GPU-hours).

## Tier B → Tier A bridge (continuum-guided mutagenesis)

Given a Tier B continuum optimum $(R^*(z), \rho^*(r, z))$, differencing against the wild-type pore's
$(R_{\text{WT}}(z), \rho_{\text{WT}}(r, z))$ maps target $\Delta R(z)$ and $\Delta \rho(r, z)$ onto
the nearest lumen-facing residues to propose targeted steric-volume and charge substitutions.

## Heteromeric ($m$-of-$n$) stoichiometry — [Settled; see 00-overview.md]

Generalise `src/nanopnp/charge/edits.py` and `FR-41` from all-chain edits to chain-subset ($m$-of-$n$)
specifications so Tier A supports heteromeric optimisation in 2D from day one—enabling finer-grained
net-charge tuning in high-oligomer pores (e.g. ClyA $C_{12}$, where all-chain mutations jump in
$\pm 12 e$ steps). Two mandatory safeguards apply:

1. **Exact 3D oligomeric protonation & stability checks:** Run PROPKA (`FR-12`/`FR-43`) and
   stability/interface scoring on the exact asymmetric 3D oligomer so neighbouring-chain $pK_a$
   coupling and interface stability are realistic.
2. **Explicit 2D accuracy warning:** Whenever heteromeric stoichiometry is used in the 2D optimiser,
   display a prominent accuracy warning in the workbench, CLI, manifest, and agent `trust` envelope
   naming `FR-06`'s residual azimuthal variance and stating plainly that `CON-04` azimuthal averaging
   smears localised steric and binding asymmetry until verified in 3D (`N4`) or MD.
