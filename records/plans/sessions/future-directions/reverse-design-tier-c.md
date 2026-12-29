# Reverse nanopore design — Tier C (continuum blueprint export and batch transport scoring)

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

**Scope.** The objective throughout the tier is a pore's ion conductance and selectivity (Berhanu et
al. measured conductances of 110 to 430 pS in their pores), with the electro-osmotic flow,
rectification and trapping depth $\Delta U(z)$ that decide whether a pore resolves one analyte from
another in an artificial bilayer. `nanopnp` owns the continuum electrokinetics side: it exports a
continuum target blueprint, dispatches to external structure-modelling tools through the
`pore_generator` plugin contract, and batch-scores returned PDB structures for transport physics;
`CON-07` and `CON-09` deliberately keep external structure models outside the library. Nothing in
Tier C is implemented yet. Stage 1 follows Tiers B and A in the ordering settled on 18 December
2026, and the project re-plan of 28 December 2026 (pull request 1144, awaiting merge) places it in
Phase 16 as a companion package installed beside `nanopnp` and found through `nanopnp.extensions`
(`QR-14`): it lands before v1.0, but outside the core library and outside the stability promise.
Stage 2 sits in Wave 4, past v1.0 and behind production 3D (`N4`). A second, independent re-plan of the same day
(pull request 1150, `RUL-p1150-10`) leaves the whole tier after v1.0, with the companion packages and with no phase
number; the author merges one of the two pull requests.

Tier C connects continuum electrokinetic targets from Tier B to external transmembrane pore
structures, supplying fast quantitative ePNP-NS transport physics[^willems2020] for candidate
evaluation and ranking.

## Literature context (2024–2026) and the missing physics link

Recent work has produced experimentally characterised synthetic transmembrane pores across both
monomeric asymmetric $\beta$-barrels (0.5 to 1.1 nm in Berhanu et al., 0.7 to 1.5 nm in Philomin et
al., with hydrophobic belts of 23 to 32 Å, the thicker ones for synthetic membranes of about 40 Å)
and oligomeric $\alpha$-helical bundles:[^xu2020]

- **Tailored conductance in synthetic $\beta$-barrels** (Berhanu et al., *Science* 2024)[^berhanu2024]
  demonstrated stably folded transmembrane $\beta$-barrels with tailored diameters (0.5 to 1.1 nm)
  and conductances spanning 110–430 pS.
- **Parametric barrel geometry control** (Kim et al., *PNAS* 2025)[^pnas2025] showed how idealised
  parametric barrel geometries can be refined while preserving a target lumen radius, building on
  diffusion-based backbone methods.[^watson2023]
- **Asymmetric transmembrane $\beta$-barrels** (Philomin et al., bioRxiv 2026)[^tmb2026] conditioned
  barrel architecture on strand count, hydrophobic thickness, and structural motifs with a
  96-nearest-neighbour barrel-tuned inverse-folding model, verified with structure-prediction
  models[^abramson2024] (`pLDDT`, barrel H-bond closure). See also Vorobieva, Samanta & Van Thillo
  (*Chem. Rev.* 2026)[^chemrev2026] for a comprehensive review of synthetic nanopore architectures.
- **What the continuum oracle can judge (author, at the review of 18 December 2026):** the pores above
  are 0.5 to 1.5 nm wide, below ClyA-AS's 3.3 nm constriction, the only size validation has measured
  (`FR-49`), and in the range where a continuum of ions and water fails. Tier C therefore has two
  stages. First, larger pores, with shapes tailored to proteins of different sizes, which the 2D
  oracle can rank: this is the main avenue. Later, constrictions tailored for selective analyte
  recognition, only together with 3D solves, BD or MD: the continuum model
  supplies delivery and residence, and MD supplies recognition. Chosen (author, 18 December 2026), "Rank, but in
  a separate list": the batch oracle still computes a candidate narrower than the validated range
  and lists it apart, labelled extrapolated or outside (`FR-49`), never in the main ranking. Below a
  hard floor it refuses; the review suggests about 1 nm until the FraC series of the electrolyte
  note's Rung 4 measures where the model fails.
- **The missing link:** External structure pipelines evaluate geometry, folding, and membrane
  compatibility but lack fast, quantitative coupled electrokinetics (EOF, selectivity,
  rectification, steric crowding, and analyte trapping $\Delta U(z)$) because all-atom MD is too
  slow to score 50–200 candidate PDBs in batch.

## `nanopnp`'s model-agnostic role

Because external structure-modelling tools turn over every 6–12 months, core `nanopnp` does not
bundle or maintain them (`CON-07`, `CON-09`). Instead, `nanopnp` owns three durable roles:

1. **Continuum blueprint exporter (`BlueprintManifest`, Tier B → Tier C):**
   Exports a Tier B optimum $(R^*(z), \rho^*(r, z), H_{\text{mem}})$ with **physical continuum
   priors** (bounded lumen charge density compatible with realistic residue packing and `FR-43`
   protonation, hydrophobic membrane thickness $H_{\text{mem}}$, and symmetry hints) plus
   per-residue amino-acid logit bias maps (`bias_by_res` for external inverse-folding plugins,[^dauparas2022][^tmb2026]
   leaving the lipid-facing belt and structural core unconstrained for folding stability).
2. **Thin, remote-capable plugin contract (`pore_generator`):**
   Provides an optional extension interface for dispatching external structure-modelling and
   structure-prediction tools[^wohlwend2024][^passaro2025][^abramson2024][^lin2023] to local GPUs,
   HPC clusters, or external services. Every plugin must declare **explicit licence and
   commercial-use metadata** (`CON-09`; flagging non-commercial restrictions on external weights or
   energy functions[^abramson2024][^alford2017][^schymkowitz2005][^delgado2019]) and record
   model/weight digests in provenance (`FR-25`).
3. **Batch physics oracle and Tier A polisher (Milestone 1):**
   - **Hard structural feasibility gate first:** Reject candidates failing structural checks
     (`scRMSD >= 2 Å`, a threshold of this note and not of the cited preprint; broken barrel H-bond
     closure; bad membrane orientation) *before* electrokinetic
     ranking—structural feasibility is a hard gate, not a Pareto trade-off against conductance.
   - **Electrokinetic ranking & polishing:** Batch-evaluate passing PDBs through `nanopnp` (exposing
     the batch scorer via `nanopnp.api` and `nanopnp-mcp` for external batch workflows), rank on the
     **electrokinetic Pareto front** (e.g. conductance vs. selectivity/EOF/trapping), and hand the
     top 2–3 structures straight to **Tier A (`FR-47` adjoint lumen-charge ranking)** for lumen fine-tuning.

## Oligomer priority vs. asymmetric monomeric barrels

$C_n$ oligomers take priority because they match 2D-axisymmetric ePNP-NS (`CON-01`, `CON-04`) and
Tier B blueprints directly. Note, however, that recent synthetic $\beta$-barrel work
(bioRxiv 2026[^tmb2026]) specifically targets **asymmetric monomeric ($C_1$) barrels**,
so production 3D (`N4`) will be a key unlock for external Tier C adoption. Avoid hard-coding
`n >= 2` in Milestone 1's batch scorer so $C_1$ monomers can still run with prominent `FR-06`
azimuthal-variance warnings until 3D verification lands.

[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^xu2020]: C. Xu *et al.*, *Computational design of transmembrane pores*, *Nature* **585**(7823),
129–134 (2020), `https://doi.org/10.1038/s41586-020-2646-5`.
[^berhanu2024]: S. Berhanu *et al.*, *Sculpting conducting nanopore size and shape through de novo
protein design*, *Science* **385**(6706), 282–288 (2024), `https://doi.org/10.1126/science.adn3796`.
[^pnas2025]: D. E. Kim *et al.*, *Parametrically guided design of beta barrels and transmembrane
nanopores using deep learning*, *Proc. Natl. Acad. Sci. U.S.A.* **122**(38), e2425459122 (2025),
`https://doi.org/10.1073/pnas.2425459122`.
[^watson2023]: J. L. Watson *et al.*, *De novo design of protein structure and function with
RFdiffusion*, *Nature* **620**(7976), 1089–1100 (2023), `https://doi.org/10.1038/s41586-023-06415-8`.
[^tmb2026]: A. Philomin *et al.*, *Generative design of programmable asymmetric β-barrel nanopores*,
bioRxiv preprint (2026), `https://doi.org/10.64898/2026.06.04.729630` (`PMC13252360`).
[^abramson2024]: J. Abramson *et al.*, *Accurate structure prediction of biomolecular interactions
with AlphaFold 3*, *Nature* **630**(8016), 493–500 (2024),
`https://doi.org/10.1038/s41586-024-07487-w`.
[^wohlwend2024]: J. Wohlwend *et al.*, *Boltz-1: Democratizing Biomolecular Interaction Modeling*,
bioRxiv preprint (2024), `https://doi.org/10.1101/2024.11.19.624167`.
[^passaro2025]: S. Passaro *et al.*, *Boltz-2: Towards Accurate and Efficient Binding Affinity
Prediction*, bioRxiv preprint (2025), `https://doi.org/10.1101/2025.06.14.659707`.
[^chemrev2026]: A. A. Vorobieva, R. Samanta, and T. Van Thillo, *De Novo Design of Protein
Nanopores: From Minimal Peptides to AI-Driven Design*, *Chem. Rev.* **126**(15), 8284–8305 (2026),
`https://doi.org/10.1021/acs.chemrev.5c00990`.
[^dauparas2022]: J. Dauparas *et al.*, *Robust deep learning–based protein sequence design using
ProteinMPNN*, *Science* **378**(6615), 49–56 (2022), `https://doi.org/10.1126/science.add2187`.
[^lin2023]: Z. Lin *et al.*, *Evolutionary-scale prediction of atomic-level protein structure with
a language model*, *Science* **379**(6637), 1123–1130 (2023),
`https://doi.org/10.1126/science.ade2574`.
[^alford2017]: R. F. Alford *et al.*, *The Rosetta All-Atom Energy Function for Macromolecular
Modeling and Design*, *J. Chem. Theory Comput.* **13**(6), 3031–3048 (2017),
`https://doi.org/10.1021/acs.jctc.7b00125`.
[^schymkowitz2005]: J. Schymkowitz *et al.*, *The FoldX web server: an online force field*,
*Nucleic Acids Res.* **33**(suppl. 2), W382–W388 (2005), `https://doi.org/10.1093/nar/gki387`.
[^delgado2019]: J. Delgado, L. G. Radusky, D. Cianferoni, and L. Serrano, *FoldX 5.0: working with
RNA, small molecules and a new graphical interface*, *Bioinformatics* **35**(20), 4168–4169 (2019),
`https://doi.org/10.1093/bioinformatics/btz184`.
