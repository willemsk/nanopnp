# Reverse nanopore design — Tier C (*de novo* protein nanopore generation)

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

Tier C closes the loop from a continuum electrokinetic target (or target analyte) to **novel,
foldable transmembrane protein backbones and sequences**—pairing modern generative protein design
with quantitative ePNP-NS transport physics.

## State of the art (2024–2026) and the missing physics link

Recent transmembrane design pipelines have made *de novo* protein nanopores experimentally viable
across both monomeric asymmetric $\beta$-barrels (0.5–1.5 nm diameter, including thicker 30–40 Å
hydrophobic belts for synthetic block-copolymer membranes) and oligomeric $\alpha$-helical bundles:

- **Sculpting TMB size and shape** (Berhanu et al., *Science* 2024)[^berhanu2024] demonstrated
  stably folded *de novo* transmembrane $\beta$-barrels with tailored diameters and conductances
  (110–430 pS).
- **Parametrically guided diffusion** (*PNAS* 2025)[^pnas2025] starts from an idealised parametric
  barrel and applies partial-noising RFdiffusion to introduce folding-critical glycine kinks and
  $\beta$-bulges while preserving target radius.
- **Programmable asymmetric TMB generation** (`TMB_RFD2` + `TMB_MPNN`, bioRxiv 2026)[^tmb2026]
  combines backbone generation conditioned on strand count, hydrophobic thickness, and structural
  motifs with a 96-nearest-neighbour TMB-tuned inverse-folding model, verified via AlphaFold/Boltz
  self-consistency (`pLDDT`, `scRMSD < 2 Å`, barrel H-bond closure). See also Vorobieva (*Chem.
  Rev.* 2026)[^chemrev2026] for a comprehensive review of *de novo* nanopore design.
- **The missing link:** Current generative pipelines design for geometry, folding, and membrane
  compatibility but lack fast, quantitative coupled electrokinetics (EOF, selectivity,
  rectification, steric crowding, and analyte trapping $\Delta U(z)$) because all-atom MD is too
  slow to score 50–200 generated candidates in the loop.

## `nanopnp`'s model-agnostic role

Because generative protein models turn over every 6–12 months, core `nanopnp` does not bundle or
maintain them (`CON-07`, `CON-09`). Instead, `nanopnp` owns three durable roles:

1. **Continuum blueprint exporter (`BlueprintManifest`, Tier B → Tier C):**
   Exports a Tier B optimum $(R^*(z), \rho^*(r, z), H_{\text{mem}})$ with **physical protein-design
   priors** (bounded lumen charge density compatible with realistic residue packing and `FR-43`
   protonation, hydrophobic membrane thickness $H_{\text{mem}}$, and symmetry hints) plus
   per-residue amino-acid logit bias maps (`bias_by_res` for `ProteinMPNN`/`TMB_MPNN`, leaving the
   lipid-facing belt and structural core free for folding stability).
2. **Thin, remote-capable generator plugin contract (`pore_generator`):**
   Dispatches backbone generation, inverse folding, and structure prediction (Boltz / AF3 / ESMFold)
   to local GPUs, HPC clusters, or external APIs/MCP servers. Every plugin must declare **explicit
   licence and commercial-use metadata** (`CON-09`; flagging non-commercial restrictions such as
   AlphaFold3 weights or Rosetta/FoldX) and record model/weight digests in provenance (`FR-25`).
3. **Batch physics oracle and Tier A polisher (Milestone 1):**
   - **Hard structural feasibility gate first:** Reject candidates failing folding/structural checks
     (`scRMSD >= 2 Å`, broken barrel H-bond closure, bad membrane orientation) *before* electrokinetic
     ranking—foldability is a hard feasibility gate, not a Pareto trade-off against conductance.
   - **Electrokinetic ranking & polishing:** Batch-evaluate passing PDBs through `nanopnp` (exposing
     the batch scorer via `nanopnp.api` and `nanopnp-mcp` for external closed loops), rank on the
     **electrokinetic Pareto front** (e.g. conductance vs. selectivity/EOF/trapping), and hand the
     top 2–3 backbones straight to **Tier A (`FR-47` adjoint mutagenesis)** for lumen fine-tuning.

## Oligomer priority vs. asymmetric monomeric barrels

$C_n$ oligomers take priority because they match 2D-axisymmetric ePNP-NS (`CON-01`, `CON-04`) and
Tier B blueprints directly. Note, however, that recent SOTA *de novo* $\beta$-barrel work
(`TMB_RFD2`/`TMB_MPNN`, bioRxiv 2026[^tmb2026]) specifically targets **asymmetric monomeric ($C_1$) barrels**,
so production 3D (`N4`) will be a key unlock for external Tier C adoption. Avoid hard-coding
`n >= 2` in Milestone 1's batch scorer so $C_1$ monomers can still run with prominent `FR-06`
azimuthal-variance warnings until 3D verification lands.

[^berhanu2024]: S. Berhanu *et al.*, *Sculpting conducting nanopore size and shape through de novo
protein design*, *Science* **385**(6706), 282–288 (2024), `https://doi.org/10.1126/science.adn3796`.
[^pnas2025]: *Parametrically guided design of beta barrels and transmembrane nanopores using deep
learning*, *PNAS* (2025), `https://doi.org/10.1073/pnas.2425459122`.
[^tmb2026]: *Generative design of programmable asymmetric β-barrel nanopores* (`TMB_RFD2` /
`TMB_MPNN`), bioRxiv preprint (June/July 2026), `https://doi.org/10.64898/2026.06.04.729630`
(`PMC13252360`).
[^chemrev2026]: A. A. Vorobieva *et al.*, *De Novo Design of Protein Nanopores: From Minimal
Peptides to AI-Driven Design*, *Chem. Rev.* **126**(15), 8284–8305 (2026),
`https://doi.org/10.1021/acs.chemrev.5c00990`.
