# Reverse nanopore design — Tier A (lumen-charge and residue-perturbation ranking)

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

Tier A solves discrete lumen-charge and residue-perturbation ranking on an **existing biological
nanopore scaffold** (ClyA,[^mueller2009][^soskine2013] FraC, MspA, PlyAB[^huang2020][^huang2022]):
given an electrokinetic or analyte-sensing target, rank candidate point or multi-point lumen
substitutions by predicted conductance, selectivity, and flow.

## Physics-guided three-stage screening funnel

Restricting substitutions to ~40 lumen-facing residues on a $C_n$ monomer still gives
$\binom{40}{3} \times 19^3 \approx 6.8 \times 10^7$ triple variants, while a full `FR-41` structural
rebuild takes minutes per candidate. Tier A therefore uses a staged funnel with a **composable,
fidelity-selectable evaluation pipeline**:

1. **Stage 1 — Adjoint hotspot discovery (1 linear solve on wild-type):**
   - **Electrostatic hotspots (`FR-47`):** Because `src/nanopnp/charge/deposit.py` projects atomic
     charges linearly onto the mesh, one adjoint solve gives exact $\partial Q / \partial q_a$ for
     every atom, aggregated per residue and $C_n$ ring ($\partial Q / \partial Q_{\text{ring}}$).
   - **Scope limit on linearised screening:** First-order additive screening
     ($\Delta Q \approx \sum_k (\partial Q / \partial Q_k)\,\Delta Q_k$) is reliable **only for
     fixed-backbone, near-isosteric charge swaps** (e.g. `Asp ↔ Asn`, `Glu ↔ Gln`). Bulky or
     side-chain-repacking substitutions shift the `0.25` density isolevel (`FR-07`)[^willems2020]—a $\pm 0.1\text{ nm}$
     constriction shift alters $G \propto R^2$ more than local $q_a$ edits—and ring-coupled
     2–4 pH-unit $pK_a$ shifts cause discontinuous protonation jumps (`0 ↔ ±1 e`), so steric and
     titratable substitutions must be repacked and re-titrated (PROPKA[^olsson2011][^sondergaard2011] / `FR-43`) before final ranking.
   - **Steric/size hotspot map (qualitative guide):** Projecting Tier B's `DiffShape`[^gangl2021]
     $\partial Q / \partial r_{\text{wall}}(z)$ onto nearby lumen-facing residues (`Meso`,
     `WB-49`/`AT1`) highlights steric leverage zones, recognising that projection across `FR-07`'s
     density grid, Taubin smoothing,[^taubin1995] `simplify_tol_nm`, and `exclusion_offset_nm` is qualitative.
   - **Handoff contract (`SensitivityMap`):** Define one typed artefact schema carrying per-atom
     and per-residue electrostatic and wall-radius sensitivities so Mol*,[^sehnal2021] `Meso`, and `nanopnp-mcp`
     consume the same data without shell physics.
2. **Stage 2 — Tiered structural feasibility filtering and fast fixed-mesh charge pre-screening:**
   - **Built-in lightweight guards (`CON-07` compliant):** lumen-exposure mask (excluding exterior
     transmembrane and inter-subunit interfaces), `FR-41` rotamer steric-clash gate, and structural
     heuristics (Pro/Gly-kink/unpaired-Cys/dense like-charge ring warnings).
   - **Plugin stability scorers (`stability_scorer`):** Wrap established external stability
     predictors[^dieckhaus2024][^dauparas2022][^meier2021][^schymkowitz2005][^delgado2019] with explicit **licence/commercial-use metadata** (`CON-09`)
     rather than reinventing folding predictors. *Review, 18 December 2026:*
     on membrane proteins, stability predictors correlated with measured $\Delta\Delta G$ at $r < 0.4$
     in the one systematic test,[^kroncke2016] and these pores are oligomeric membrane proteins. Chosen
     (author, 18 December 2026), "Rank and warn": a stability score is shown beside each candidate, breaks ties
     and raises a warning, and never removes a candidate on its own. The built-in guards alone reject.
   - **Fast fixed-mesh nonlinear pre-screen (`FR-38`):** Evaluate charge edits on the wild-type mesh
     (skipping stages 1–6 and warm-starting Newton) to capture nonlinear EDL reorganisation at the
     cost of one warm-started solve, which runs from seconds on a coarse case to minutes on a ClyA
     reference case.
3. **Stage 3 — Sequential adjoint-guided beam search (`FR-41`) and outer-loop relaxation:**
   - Promote top 10–30 candidates to full `FR-41` 3D side-chain packing, mandatory **PROPKA (`FR-12`)[^olsson2011][^sondergaard2011]
     + fractional protonation (`FR-43`, built as our own implementation first, amending §8.2.51 BA9
     at `/np-plan phase 9`, with the author's customised `PDB2PQR`[^jurrus2018] as a cross-check;
     see step 0 of the [electrolyte note](first-principles-electrolyte-models.md))**, and full density → contour →
     mesh → ePNP-NS rebuilds with `FR-25` provenance.
   - Recompute `FR-47` adjoints on the best single variant $M_1$ before selecting $M_2$ (capturing
     nonlinear epistasis across 2–4 simultaneous substitutions in ~15–40 full evaluations).
   - **Outer-loop `MD-1` relaxation only:** Keep OpenMM[^eastman2024] local minimisation / short membrane
     equilibration strictly as an **outer-loop verification step** for the top 3–5 winners (running
     MD inside the inner search loop turns second-scale evaluations into GPU-hours).

## Tier B → Tier A bridge (continuum-guided residue mapping)

Given a Tier B continuum optimum $(R^*(z), \rho^*(r, z))$, differencing against the wild-type pore's
$(R_{\text{WT}}(z), \rho_{\text{WT}}(r, z))$ maps target $\Delta R(z)$ and $\Delta \rho(r, z)$ onto
the nearest lumen-facing residues to propose targeted steric-volume and charge substitutions.

## Heteromeric ($m$-of-$n$) stoichiometry — [Settled; see 00-overview.md]

Generalise `src/nanopnp/charge/edits.py`, `FR-38` (which places a charge change "on every chain")
and `FR-41` from all-chain edits to chain-subset ($m$-of-$n$)
specifications so Tier A supports heteromeric optimisation in 2D from day one—enabling finer-grained
net-charge tuning in high-oligomer pores (e.g. ClyA $C_{12}$,[^mueller2009] where all-chain substitutions jump in
$\pm 12 e$ steps). Three mandatory safeguards apply:

1. **Exact 3D oligomeric protonation & stability checks:** Run PROPKA (`FR-12`/`FR-43`) and
   stability/interface scoring on the exact asymmetric 3D oligomer so neighbouring-chain $pK_a$
   coupling and interface stability are realistic.
2. **Explicit 2D accuracy warning:** Whenever heteromeric stoichiometry is used in the 2D optimiser,
   display a prominent accuracy warning in the workbench, CLI, manifest, and agent `trust` envelope
   naming `FR-06`'s residual azimuthal variance and stating plainly that `CON-04` azimuthal averaging
   smears localised steric and binding asymmetry until verified in 3D (`N4`) or MD.
3. **A mixed design is a population mean (author, 18 December 2026), "As a population mean":** 2D tells how
   many chains carry a substitution and not which, and co-expressing two chain variants yields a mixture
   of stoichiometries and arrangements unless the chains are linked or purified. Tier A therefore
   reports a fractional ring charge as the mean of a mixed population, with the spread of
   stoichiometries the expression ratio gives (binomial, which assumes assembly without preference)
   and one solve for each stoichiometry the spread spans. It never presents one specific $m$-of-$n$
   pore, and says that 2D cannot rank arrangements.

[^mueller2009]: M. Mueller, U. Grauschopf, T. Maier, R. Glockshuber, and N. Ban, *The structure of a
cytolytic alpha-helical toxin pore reveals its assembly mechanism*, *Nature* **459**(7247), 726–730
(2009), `https://doi.org/10.1038/nature08026`.
[^soskine2013]: M. Soskine, A. Biesemans, M. De Maeyer, and G. Maglia, *Tuning the Size and
Properties of ClyA Nanopores Assisted by Directed Evolution*, *J. Am. Chem. Soc.* **135**(36),
13456–13463 (2013), `https://doi.org/10.1021/ja4053398`.
[^huang2020]: G. Huang, K. Willems, M. Bartelds, P. van Dorpe, M. Soskine, and G. Maglia,
*Electro-Osmotic Vortices Promote the Capture of Folded Proteins by PlyAB Nanopores*, *Nano Lett.*
**20**(5), 3819–3827 (2020), `https://doi.org/10.1021/acs.nanolett.0c00877`.
[^huang2022]: G. Huang *et al.*, *PlyAB Nanopores Detect Single Amino Acid Differences in Folded
Haemoglobin from Blood*, *Angew. Chem. Int. Ed.* **61**(34), e202206227 (2022),
`https://doi.org/10.1002/anie.202206227`.
[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^olsson2011]: M. H. M. Olsson, C. R. Søndergaard, M. Rostkowski, and J. H. Jensen, *PROPKA3:
Consistent Treatment of Internal and Surface Residues in Empirical pKa Predictions*, *J. Chem. Theory
Comput.* **7**(2), 525–537 (2011), `https://doi.org/10.1021/ct100578z`.
[^sondergaard2011]: C. R. Søndergaard, M. H. M. Olsson, M. Rostkowski, and J. H. Jensen, *Improved
Treatment of Ligands and Coupling Effects in Empirical Calculation and Rationalization of pKa
Values*, *J. Chem. Theory Comput.* **7**(7), 2284–2295 (2011), `https://doi.org/10.1021/ct200133y`.
[^gangl2021]: P. Gangl, K. Sturm, M. Neunteufel, and J. Schöberl, *Fully and semi-automated shape
differentiation in NGSolve*, *Struct. Multidisc. Optim.* **63**(3), 1579–1607 (2021),
`https://doi.org/10.1007/s00158-020-02742-w`.
[^taubin1995]: G. Taubin, *A signal processing approach to fair surface design*, *Proc. 22nd Annu.
Conf. Comput. Graph. Interact. Tech. (SIGGRAPH '95)*, 351–358 (1995),
`https://doi.org/10.1145/218380.218473`.
[^sehnal2021]: D. Sehnal *et al.*, *Mol\* Viewer: modern web app for 3D visualization and analysis
of large biomolecular structures*, *Nucleic Acids Res.* **49**(W1), W431–W437 (2021),
`https://doi.org/10.1093/nar/gkab314`.
[^dieckhaus2024]: H. Dieckhaus, M. Brocidiacono, N. Z. Randolph, and B. Kuhlman, *Transfer learning
to leverage larger datasets for improved prediction of protein stability changes*, *Proc. Natl. Acad.
Sci. U.S.A.* **121**(6), e2314853121 (2024), `https://doi.org/10.1073/pnas.2314853121`.
[^dauparas2022]: J. Dauparas *et al.*, *Robust deep learning–based protein sequence design using
ProteinMPNN*, *Science* **378**(6615), 49–56 (2022), `https://doi.org/10.1126/science.add2187`.
[^kroncke2016]: B. M. Kroncke, A. M. Duran, J. L. Mendenhall, J. Meiler, J. D. Blume, and C. R. Sanders,
*Documentation of an Imperative To Improve Methods for Predicting Membrane Protein Stability*,
*Biochemistry* **55**(36), 5002–5009 (2016), `https://doi.org/10.1021/acs.biochem.6b00537`.
[^meier2021]: J. Meier *et al.*, *Language models enable zero-shot prediction of the effects of
mutations on protein function*, *Adv. Neural Inf. Process. Syst.* **34** (NeurIPS 2021),
`https://doi.org/10.1101/2021.07.09.450648`.
[^schymkowitz2005]: J. Schymkowitz *et al.*, *The FoldX web server: an online force field*,
*Nucleic Acids Res.* **33**(suppl. 2), W382–W388 (2005), `https://doi.org/10.1093/nar/gki387`.
[^delgado2019]: J. Delgado, L. G. Radusky, D. Cianferoni, and L. Serrano, *FoldX 5.0: working with
RNA, small molecules and a new graphical interface*, *Bioinformatics* **35**(20), 4168–4169 (2019),
`https://doi.org/10.1093/bioinformatics/btz184`.
[^jurrus2018]: E. Jurrus *et al.*, *Improvements to the APBS biomolecular solvation software suite*,
*Protein Sci.* **27**(1), 112–128 (2018), `https://doi.org/10.1002/pro.3280`.
[^eastman2024]: P. Eastman *et al.*, *OpenMM 8: Molecular Dynamics Simulation with Machine Learning
Potentials*, *J. Phys. Chem. B* **128**(1), 109–116 (2024),
`https://doi.org/10.1021/acs.jpcb.3c06662`.
