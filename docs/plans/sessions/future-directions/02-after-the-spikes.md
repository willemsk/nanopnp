# After the spikes: rulings and follow-up experiments

**Status:** planning note, written 26 December 2026 from the author's answers of that day, with
the result of the full-text literature check of the same day. It is input for the project
re-plan after Phase 8 (`/np-plan project`, `RUL-P8.4-13`) and adds to
[01-project-replan-input.md](01-project-replan-input.md), which stays as written. The results it
rests on are in [the spikes' report](report-out/paper/report.md); *decision 1* to *decision 11*
below are that report's eleven open decisions. Planning only, not normative requirements:
`SPECIFICATION.md` always governs. The answers recorded here are proposed for promotion to
`specification/history/` as each wave enters formal planning, as open ruling 5 of the replan
input proposes for the rows of [00-overview.md](00-overview.md).

---

## What the spikes changed

1. **Wave 1's electrolyte model is two steps.** The consistent model alone carries about a
   quarter less salt between unequal reservoirs than ePNP-NS (Spike 5a). The friction between the
   ions restores the flux (Spike 5b), so the two belong in one release.
2. **A buffer cannot be assumed to be in equilibrium inside the pore.** The reaction length of
   10 mM of an acetate-like buffer at pH 4 is 7 to 9 nm, longer than the pore of 6 nm, and the
   two-equation reduction misses the fluxes by 16 to 19% there (Spike 5c).
3. **The analyte simulation needs tables.** The empty pore gives the force only for spheres up to
   0.2 of the pore's radius, weakly charged and at low bias, and never the current (Spike 3).
4. **Both levels of the design tool work on today's model:** the one-dimensional filter with the
   corrected mouth term (Spikes 2 and 2b) and the adjoint gradient at 0.67 of a solve (Spike 1).
   The filter is tested on uniformly charged cylinders up to 0.6 M alone, and with the nominal
   errors it fails for radii of 1 nm and above.
5. **Molecular dynamics does not supply parameters at 10%.** Neither force field reproduced the
   measured transport of NaCl, and scaled ions beside whole wall charges hold a third more
   counter-ions (Spike 4).

The salt was always NaCl. Four spikes used one base cylinder, and Spikes 2 and 2b used 450 and
360 uniformly charged cylinders. ClyA was solved without its fixed charge alone, so its flow says
little about the pore as published. The consistent model and the friction were run together
(Spike 5b), but the further species, the buffer and the adjoint were built on ePNP-NS, and no
result was compared with a measured pore. The follow-up work below addresses the measured pore.
No experiment below combines the new model with the buffer, the further species or the adjoint,
so that gap stays open.

## The author's answers of 26 December 2026

Each question was put with its options and a recommendation; the answer is quoted as given.

| # | Question | Answer | What follows |
|---|---|---|---|
| A1 | Is a scientific paper a goal of the follow-up work? | "Yes, plan toward one" | The experiments are chosen and written so that they can serve as its results, and a literature check on novelty comes first (A14). The candidate is a successor to the 2020 paper: the consistent model with ion friction, tested on ClyA. |
| A2 | Does the order *physics before the design tool* (ruling `1A`) stand? | "Order stands" | Wave 1 stays ahead of Wave 2. The first design aid, the sensitivity to each atomic charge, arrives in Phase 9 anyway (`FR-47`). |
| A3 | How are the pore's sharp rims treated (decisions 2 and 6)? | "Round them, test it first" | The rims are rounded in the geometry, which is meant to serve both the residual flow at zero bias and the later shape optimiser. It is untested, so `fd-6` tests its effect on the residual flow before any plan relies on it, and its effect on an optimiser is tested in Wave 2b. If it fails, the smoothed permittivity is the fallback, which Spike 5a tested. |
| A4 | Should the wall distance work on coarse meshes (decision 9)? | "Make it robust" | A work item before Wave 1 computes the distance reliably there. A coarse-mesh result is then marked approximate instead of refused. |
| A5 | Three small decisions: the cost limit (8), a species near zero (1), the source of friction and viscosity (10) | "Confirm all three" | The consistent model may cost at most 1.25 times a step of ePNP-NS with its own dielectric forces on. Negativity is tested against a species' own scale, so that a buffer can go to zero. The friction between ions and the viscosity come from measurements wherever these exist. The limit covers the consistent model; the coupled-flux model, 1.2 to 1.4 times slower again, stays under the ruling of 23 December 2026, "Acceptable, plan a cost item". |
| A6 | How does the analyte simulation (BD-1) get its force and current (decision 5)? | "Tables from explicit solves" | It always reads them from the series of solves over the analyte's positions, which Phase 11 builds. The empty-pore estimate is a quick preview with a warning. |
| A7 | Which experiments does the plan contain? | All four offered, and the author added "Newly calibrated MD force field" | The five spikes and the reading study below. |
| A8 | What does the force-field item mean? | "2+4": "Scout first, then decide", with the scope "Walls as well as ions" | A scouting study covers the ions and the charged groups of a protein together. The author decides on a calibration afterwards. |
| A9 | In which order do they run? | "Two at a time" | The pairs below, after the full-text check (A14). |
| A10 | The literature check on adjoint sensitivity maps was stopped by an automated safety check before any search ran. How is it treated? | "Mark it open" | The novelty of the sensitivity map is unchecked. The author looks into it, or says how it should be done, before that experiment's brief. |
| A11 | Spike 5b found the reversal potentials of the three models within 0.8 mV on an uncharged pore, and reciprocity needs a pressure difference that the program does not model. How is `fd-6` scoped? | "Charged pore, full matrix" | The reversal potential on a charged pore, and the full matrix of responses, for which the prototype adds a pressure difference. It is a full spike. |
| A12 | The author's citrate, phosphate and Bis-Tris propane carry several protons, which Spike 5c's equations do not cover. How is `fd-7` scoped? | "One-proton buffers first" | Acetate, Tris, HEPES and MES. Whether the equations are extended to several protons is decided on its result. |
| A13 | The force-field scouting is a reading study, and `/np-spike` is for questions that a run settles. How is it done? | "Reading study, then decide" | A sourced note from full-text reading, outside the spike workflow. It names the runs that could follow, and the author decides on them. |
| A14 | The first literature check read abstracts only. Is it enough to start the first spikes? | "Full-text check first" | No spike starts until the nearest works have been read in full and each claim of novelty is confirmed or dropped. |

The author also named the buffer families of the PlyAB and FraC pH series and the ClyA
measurements: Tris or Bis-Tris propane; citrate or acetate; HEPES, MES or phosphate. The
concentrations were not given.

## Where the eleven open decisions stand

| Decision | Stands as |
|---|---|
| 1, a species near zero | Answered (A5); the buffer study exercises the rule |
| 2, the rims at equilibrium | Answered (A3), subject to the test in `fd-6`; the fallback is the smoothed permittivity |
| 3, buffer by equilibrium or by reactions | Open; `fd-7` informs it |
| 4, the concentration that sets the properties of a mixture | Open; `fd-9` informs it |
| 5, the range of the empty-pore force | Answered (A6): no range has to be stated, because the estimate is a preview only |
| 6, how the design tool deforms a pore | The rims are answered (A3), subject to a test with an optimiser in Wave 2b. The continuation of a displacement and the rule for meshing again stay with the plan of Wave 2b |
| 7, a measured quantity that tells the models apart | Open; `fd-6` and `fd-8` inform it. The candidates are the reversal potential of a charged pore, the conductance at low salt, where the coupled-flux model carried 6.4% more current at 0.1 M (Spike 5b), and a measured flow |
| 8, the cost limit | Answered (A5) |
| 9, the wall distance on coarse meshes | Answered (A4) |
| 10, the source of viscosity and friction | Answered (A5) where measurements exist. The 19% missing from the simulated viscosity and the friction inside a double layer stay open; the reading study names the runs that could settle them |
| 11, the charges of a simulated wall | Open. The reading study informs it, and the test on a wall that resembles a protein remains to be run |

## Follow-up work

The work has three parts, in this order: the full-text check (A14), five spikes in pairs (A9),
and, beside the last spike, a reading study on force fields (A13).

**The full-text check.** It ran on 26 December 2026, and its result is the section *The paper,
and what the full-text check found* below. Two claims were dropped as worded, the others stand,
some in a narrower wording, and three stay open on works that could not be read. The topic of
A10 was left out. The first brief is put to the author with this result, and the author decides
whether a spike waits for an unread work.

**The spikes.** Each is a spike under `/np-spike`, in the group `fd` of
[willemsk/nanopnp-spikes](https://github.com/willemsk/nanopnp-spikes), with a brief that the
author approves and models that the author chooses for it (`RUL-p1090-1` to `RUL-p1090-7`). The
identifiers and sizes below are suggestions for those briefs. The pairs are `fd-6` beside `fd-7`,
then `fd-8` beside `fd-9`, then `fd-10` beside the reading study. `fd-8` needs the result of
`fd-6`; the others are independent.

| Spike | Question | Suggested size | What its answer decides |
|---|---|---|---|
| `fd-6`, reversal potential and reciprocity | On a charged, selective cylinder between unequal reservoirs: by how much do the reversal potentials of ePNP-NS, the consistent model and the coupled-flux model differ, and is the difference larger than the error of a few millivolts that comes from using concentrations for activities (`specification/04-physics.md`, the NOTE on the electrodes' term)? For small perturbations about one equilibrium: is the matrix of the responses of current, flow and salt flux to a bias, a pressure difference and a salt difference symmetric, and by how much does ePNP-NS break the symmetry? Does a rounded rim remove the trend of the residual flow? | Full (A11) | Decision 7: which of the reversal potential, the conductance at low salt and the flow can tell the models apart. The test of A3 for the residual flow. The symmetry is expected to hold by construction in the two new models, where it then serves as a verification test for Wave 1; the size of its violation in ePNP-NS is a result for the paper. |
| `fd-7`, the buffer's regime | For acetate, Tris, HEPES and MES (A12), over concentration, pH, bias and the pore's length: where do solves with explicit reactions and with the two-equation reduction agree, and where not? | Light | Decision 3 for one-proton buffers, and whether the equations are extended to several protons for citrate, phosphate and Bis-Tris propane. Whether a buffer out of equilibrium belongs in the paper. |
| `fd-8`, ClyA with the coupled-flux model | Does the coupled-flux model converge on ClyA with its fixed charge, and at what cost? How do its conductance and its selectivity compare with ePNP-NS and with the measured values, and how much does its flow differ from that of ePNP-NS? | Full | Decision 7 on a real pore. The first run of the coupled-flux model on the charged pore, and the first comparison with measurement. The paper's main results. |
| `fd-9`, the mixture rule | Which single concentration (the ionic strength or another) best predicts the measured conductivity and viscosity of mixed salts from the fits of the single salts? No solve is needed. | Light | Decision 4. |
| `fd-10`, the charge-sensitivity map | Does one adjoint solve per quantity on ClyA give the sensitivity of current, selectivity and flow to every atomic charge, in agreement with finite differences for a sample of residues? | Light | The cost and form of `FR-47` for Phase 9's plan, and the first step of the mutagenesis funnel. Its novelty is unchecked (A10). |

Five points belong in the briefs.

- **`fd-6` starts from a known number.** On the uncharged cylinder between 1 M and 0.15 M the
  current vanishes at 33.71 mV in ePNP-NS, 32.87 mV in the consistent model and 32.91 mV in the
  coupled-flux model (Spike 5b), a spread of 0.8 mV. That a charged pore separates the models by
  several millivolts is a hypothesis. The 0.32 $RT$ by which the electrochemical potential of Na⁺
  varies in the lumen of ePNP-NS is a variation at zero bias between equal reservoirs, not a
  driving force along the pore, and does not predict the shift.
- **`fd-6` goes beyond the program in one point.** The program models no pressure difference
  between the reservoirs, so the prototype adds one. The forces of the matrix have to be the
  conjugate ones of each model, with the model's own chemical potential of the salt.
- **`fd-7` cannot rest on the reaction length.** A Tris-like buffer gave the same conserved
  fluxes with and without reactions (Spike 5c), and a strong field carries the ions further
  before they react. The map therefore comes from solves, and the formula is a first estimate.
- **`fd-8` has no measured flow to compare with.** The knowledge base holds the measured
  conductance of ClyA and a selectivity from the reversal potential, $t_\mathrm{Na}$ = 0.66
  (Franceschini *et al.*, 2016), and a simulated flow alone. The cost is judged against the
  accepted 2 to 4 times a step of ePNP-NS.
- **`fd-9` first needs fits.** The repository holds the fit of NaCl alone
  (`data/corrections/willems2020_nacl.yaml`), so the spike fits the single salts of its mixtures
  from literature data before it can compare rules. Miller's rule of 1967 is one of the rules it
  compares (the full-text check, below).

**The reading study on force fields (A8, A13).** It is no spike. From full texts it reports what
the published models fitted to transport, the polarisable ones and the machine-learned ones reach
for NaCl and KCl, and what a calibration of ions and charged protein groups together would need
in simulations and in data. It cannot explain the 19% missing from Spike 4's viscosity, nor
replace the test on a wall that resembles a protein. It names these as the runs that could
follow: the viscosity method on a liquid of known viscosity, and a protein-like wall with whole
and with scaled charges. The author then decides on a calibration and on those runs.

Each spike's outcome is added here as one row once its verdict is confirmed (step 11 of
`/np-spike`).

| Spike | Verdict and date | Main number, its limit and its caveat | Folder |
|---|---|---|---|
|  |  |  |  |

## What this adds to the replan input

These are suggestions to `/np-plan project`, except where an answer above already settles them.

- **Wave 1, the transport law.** For NaCl the fallback to an exact-Einstein diagonal law is not
  needed, because the coupled flux can be stabilised ion by ion (Spike 5b). It stays open for
  salts such as CaCl₂, which Wave 1 includes: there the fitted friction may become negative and
  the matrix of coefficients lose its positive definiteness, which no spike tested. The
  consistent model and the friction ship together. Wave 1 carries the work item that reduces the
  time of assembly (the ruling of 23 December 2026, "Acceptable, plan a cost item"). The
  validation adds the quantity that `fd-6` and `fd-8` find to tell the models apart.
- **Wave 1, the buffer.** Whether the two-equation reduction is the default, an option beside
  explicit reactions, or dropped is chosen after `fd-7`.
- **Wave 1, BD-1.** It reads tables (A6), so its entry prerequisite is Phase 11's series of
  solves and no longer a crossover between two routes.
- **Wave 2.** The filter uses the corrected ion-specific mouth term with a margin at every
  threshold (the author's ruling of 23 December 2026, "W2, tolerant threshold"). Its plan records
  the limits, uniformly charged cylinders and at most 0.6 M, and checks the filter again when it
  first meets shaped pores. Wave 2b may be planned, since the gradient is feasible (Spike 1).
- **Wave 3.** Molecular dynamics checks trends and closures, and measured data stay the reference
  for the salts' parameters (A5). The reading study comes before any plan of a companion package
  for calibration.

## The paper, and what the full-text check found

The check of A14 ran on 26 December 2026 and replaces the first look at abstracts of the same
day. It covered the 34 works that the first look named or that the author supplied, with their
supporting information where it was at hand, and the works that cite the 2020 paper. An open
citation index lists 49 of these, and thirteen were selected from their titles and abstracts as
works that might bear on a claim: one was among the 34, five more had a copy that could be
fetched, and seven had none. One further work came from a lead. A reading agent read each work
in full and wrote a note that gives a verdict on each claim with the page and a quotation; two
long works, the review of DeCoursey and the thesis of Agnew, were read in the parts that concern
the project. The passages that change a claim were then compared with the source by the main
session. The texts, their extracts and the
notes are in the author's private store and not in this repository, because most of the texts are
under copyright. Page numbers below count the pages of the copy read, which for a preprint or
an author's manuscript differ from the journal's; for Decker and Levitt they are the journal's
printed pages. The topic of A10 was left out.

*Stands* below means that no work read does the thing. It is no proof that nobody has, and the
works that were not read, which could still change a verdict, are listed after the table.

| Claim | Stands as | The nearest works |
|---|---|---|
| A model that is thermodynamically consistent and has electro-osmotic flow on a real pore is new | **Dropped as worded.** Keller, Münch and Wagner solve one on the contour of ClyA, taken from the 2020 paper's supplementary data ([arXiv:2603.08214](https://arxiv.org/abs/2603.08214), pp. 25 to 27) | Their model is a reduction for narrow channels with an ideal and volume-exclusion chemical potential, a uniform wall charge, and a constant permittivity, diffusivity and mobility. They compare with the 2020 paper's selectivity and flow and with no measurement. The classical model that the 2020 paper ran beside ePNP-NS, with constant coefficients, is consistent in the same sense. |
| The combination of measured, concentration-dependent coefficients with consistent driving forces and flow, on a real pore with its fixed charge and compared with measurement, is new | **Stands, narrowed to this wording.** No work read has it. Open on Saurabh and Solovchuk (2022, 2023, 2025), unread | Consistent with flow, with constant coefficients and on ideal channels: Fuhrmann *et al.* (2019), Peters *et al.* (2016), Werkhoven and van Roij (2020), Xu *et al.* (2014), and Hoffmann and Gillespie (2013) in a slit. Keller *et al.* (2025) write down the flow and set it to zero in every computation. Coefficients that depend on the state, with flow, in bulk cells without a double layer: Baier-Reinio *et al.* (2025). A real pore without flow: Noskov *et al.* (2004), Queralt-Martín *et al.* (2016). Constant coefficients with flow on the outline of MspA, beside the authors' own measurement: Eriksson *et al.* (2026). |
| A resolved continuum model of a pore with friction between cation and anion and electro-osmotic flow is new | **Stands**, with *continuum* added: a simulation of explicit ions holds the friction implicitly | Tedesco *et al.* (2017) combine that friction with water flow across an ion-exchange membrane, in one dimension and without a resolved pore; the friction is one constant fitted to membrane data. Baier-Reinio *et al.* have it in bulk. Keller *et al.* (2025) write a full mobility matrix and set its off-diagonal terms to zero. |
| A test of whether separately fitted diffusivity and mobility break the symmetry of a pore's responses is new | **Stands** | The symmetric matrix is derived for constant coefficients that obey the Einstein relation: Peters *et al.*, Werkhoven and van Roij, Malgaretti *et al.* (2019) for three fluxes, Xu *et al.* for two. A molecular simulation finds it within 6% for two fluxes (Yoshida *et al.*, 2014). No work read tests it against a resolved solve: Werkhoven and van Roij's finite-element comparison imposes salt differences alone. None of these considers a model that breaks the Einstein relation. Tedesco *et al.* use separately fitted coefficients for diffusion and migration in a channel and make no such test. |
| The reversal potential as the quantity that tells these three models apart is new | **Stands, as an application of a known method** | Mofidi and Liu (2020) use the reversal potential to separate the Poisson–Nernst–Planck result from the constant-field equation, and equal from unequal diffusivities, in one dimension. Noskov *et al.* compare the reversal potential of a continuum and a particle model of α-haemolysin with measurement. For OmpF between pH 2 and pH 12 the continuum model gives −6.9 mV against a measured −15.4 mV in KCl (Queralt-Martín *et al.*, p. 4). Tedesco *et al.* separate two variants of a membrane stack by the voltage at zero current. |
| A pore model with a buffer that reacts at finite rate is new | **Dropped.** Butt, Padding and Hartkamp (2024) solve the carbonate reactions at finite rate in a cylinder of 1 to 10 nm radius with a resolved double layer, without flow ([doi:10.1149/1945-7111/ad1cb4](https://doi.org/10.1149/1945-7111/ad1cb4), pp. 3 and 4). Andersen *et al.* (2014) do so for phosphate in a membrane treated as a uniform medium | Butt *et al.* model the pore of an electrode, closed by a gas at one end, and their main text discusses neither a reaction length nor a departure from equilibrium; their supporting information, which holds the rate constants, was not read. |
| A pH buffer at finite rate in a biological pore between two reservoirs, a comparison of its reaction length with the pore's length, and a test of the equilibrium reduction against explicit reactions are new | **Stands, in this wording.** Open on Nunogaki and Kasai (1988), unread | Decker and Levitt (1988) compare a reaction length with the capture radius outside the mouth of gramicidin and solve nothing inside the channel. DeCoursey (2003) estimates how far a proton travels before a buffer takes it, 2.3 to 8.3 nm in cytoplasm, and compares it with the distance between proteins. Andersen *et al.* conclude that equilibrium fails for the dynamics and can hold at steady state. They show runs in which the rate constant of water was varied, state without data that the buffer's constant matters little, and solve no equilibrium model. Queralt-Martín *et al.* transport H⁺ and OH⁻ at the local equilibrium of water. |
| A model of aqueous NaCl fitted to diffusivity, conductivity and transport number together is new | **Stands.** Open on three unread parametrisations | Madrid-Transport chose its charge of 0.75 against viscosity and diffusion and predicted the conductivity afterwards, within −11 to +3% for NaCl (Blazquez *et al.*, 2023, both papers). The force field that Su *et al.* (2025) use was fitted to self-diffusion. Miller (1967) and Woolf and Harris (1978) turn conductance, transport number and diffusion into coefficients at each concentration, Miller (1981) gives the relations between them, and none fits a model. |

The candidate claims of a paper on the continuum model are therefore the second, third, fourth,
fifth and seventh rows; the eighth concerns the reading study on force fields. Such a paper has
to cite Keller, Münch and Wagner for a consistent model with volume exclusion and flow on the
contour of ClyA, and to state what it adds to it.

**Unread, and what rests on it.** These works had no copy that could be fetched, and their
verdicts above rest on an abstract or on another work's description.

- Saurabh *et al.* ([doi:10.1039/d2nr01385a](https://doi.org/10.1039/d2nr01385a)) and Saurabh and
  Solovchuk ([doi:10.1063/5.0131073](https://doi.org/10.1063/5.0131073),
  [doi:10.1063/5.0274994](https://doi.org/10.1063/5.0274994)). Their abstracts describe a
  fourth-order Poisson–Nernst–Planck–Bikerman model with steric and correlation terms, applied
  in 2022 to a biological channel, coupled to the Navier–Stokes equations in 2023 for a
  nanochannel, and in 2025 for a biological pore. The second row rests on them.
- Li and Muthukumar ([doi:10.1063/5.0185574](https://doi.org/10.1063/5.0185574)): electro-osmotic
  flow by Poisson–Nernst–Planck and Navier–Stokes in α-haemolysin, MspA and CsgG, by its
  abstract. It bears on the second row.
- Nunogaki and Kasai, *J. Theor. Biol.* 134, 403 (1988), a model of the buffer's effect on the
  supply of protons at the mouth of a channel, and its use by DeCoursey and Cherny, *Biophys. J.*
  71, 182 (1996). The seventh row rests on them.
- Butt *et al.* ([doi:10.1039/d2se01262f](https://doi.org/10.1039/d2se01262f)), the predecessor
  of the 2024 paper, and Bohra *et al.* (ChemRxiv, 2020), an earlier model of a catalytic pore.
- Baldelli *et al.* ([doi:10.1002/adma.202401761](https://doi.org/10.1002/adma.202401761)) and
  Queralt-Martín *et al.*
  ([doi:10.1016/j.jcis.2025.139266](https://doi.org/10.1016/j.jcis.2025.139266)), which cite the
  2020 paper; their abstracts concern the control of electro-osmosis and the selectivity of
  OmpF and VDAC.
- Leads from the works read: Balu and Khair, *Soft Matter* 14, 8267 (2018), on Stefan–Maxwell
  fluxes, for the third row; Brunet and Ajdari (2004), Allaire *et al.* (2013) and Obliger *et
  al.* (2013) on reciprocity, for the fourth; Deublein *et al.* (2012), Reiser *et al.* (2014)
  and Mamatkulov and Schwierz (2018) on force fields fitted to transport, for the eighth.
- Miller's first paper (*J. Phys. Chem.* 70, 2639, 1966) and Eigen's review (*Angew. Chem. Int.
  Ed.* 3, 1, 1964) were not available. The substitutes that the author supplied are cited as
  themselves below.

**What the check found for the spikes.**

- **`fd-6`.** Its two questions stand as new. No work read tests the symmetry against a resolved
  solve, even for a consistent model, so the test would be a result in both models; three works
  on reciprocity are unread.
- **`fd-7`.** Sourced constants: acetic acid dissociates at 7.8 × 10⁵ s⁻¹ and formic acid at
  8.6 × 10⁶ s⁻¹ (Decker and Levitt, p. 29); H⁺ and OH⁻ recombine at 1.4 × 10¹¹ M⁻¹ s⁻¹
  (Eigen's Nobel lecture of 1967, p. 24; DeCoursey attributes the same value to the 1964
  review); the diffusivity of protonated Tris is 0.778 × 10⁻⁹ m² s⁻¹ (Mei *et al.*, 2015,
  p. 3). No work read gives rate constants for Tris, HEPES or MES, so the brief still has to
  source them. Andersen *et al.* print their buffer's rate constant with two units that
  differ by a factor of 1000 and are no source for it. Three effects of a buffer other than its reaction rate bear on the author's
  conditions: 5 mM HEPES lowers the conductance of NanC by 38% against a control without
  buffer at another pH, which its authors put down to HEPES bound in the pore (Giri *et al.*,
  2012, pp. 8 and 9); the same paper states, without data, that Tris reacts with Ag/AgCl
  electrodes; and a lower current through gramicidin in 1 and 2 M Tris suggests that Tris binds
  and blocks it (Decker and Levitt, p. 27).
- **`fd-8`.** No measured flow of ClyA was found. Eriksson *et al.* (2026,
  [doi:10.64898/2026.11.10.765596](https://doi.org/10.64898/2026.11.10.765596)) measure the work
  that the flow does on a trapped peptide in five charge mutants of MspA, 5.6 to 12.5
  $k_\mathrm{B}T$ at 80 mV in 0.9 M KCl relative to a reference pore, with selectivities from
  reversal potentials. It is a measured quantity that follows the flow and a series of charge
  mutants, in another pore. Keller, Münch and Wagner report a largest flow of
  7.5 nm³ ns⁻¹ V⁻¹ at 0.5 M against the 11.5 of the 2020 paper (p. 27), so `fd-8` has a
  published number from a consistent model to compare with; their table of parameters gives
  another wall charge than their text.
- **`fd-9`.** A mixture rule for the transport coefficients exists. Miller (1967) estimates the
  coefficients of NaCl–KCl and other mixtures from those of the single salts: the term between
  like cations is taken at that cation's own concentration and every other term at the total
  normality, and the estimates lie within 0.003 for the transport numbers (pp. 11 to 13). The
  conductances and transport numbers that he compares with were not measured: he computed them
  from rules for single salts that had been checked against data on mixtures (p. 6). For these
  two quantities the agreement is therefore no independent test; the mixtures' diffusion
  coefficients were measured. `fd-9` tests this rule
  beside the ionic strength. The coefficients of NaCl and KCl from 0.01 to 3.0 M are tabulated by
  Woolf and Harris (1978) as velocity correlation coefficients, with a correction in Miller (1981,
  footnote 27). Agnew's thesis (1975) holds no table of transport coefficients for NaCl or KCl in
  the parts read and does not replace Miller's first paper.
- **The reading study on force fields.** The check read its sources, and these findings go into
  its note. Three published viscosities of TIP4P/2005 water, 0.83 ± 0.05 mPa s at 300 K (Tazi *et
  al.*, 2012, Table II) and 0.85 ± 0.05 and 0.82 ± 0.01 mPa s at 298.15 K (Blazquez *et al.*,
  2023, the conductivity paper, p. 4). Spike 4's 0.691 lies 16 to 19% below them, which points
  to our run and not to the water model. Madrid-Transport's authors compare the ions'
  diffusivities with measurement at infinite dilution alone, so their claim of accuracy and
  Spike 4's deviation of 7 to 13% at finite concentration do not contradict each other; their
  water diffusivity is 4 to 8% low and their viscosity of NaCl within 7%. They compute the
  conductivity with whole charges on trajectories run with scaled ones, as Spike 4 did. For
  decision 11: prosECCo75 scales every charged group of proteins, lipids and ions by 0.75
  and states that scaled biomolecules need compatible ions (Nencini *et al.*, 2024, p. 9); Duboué-Dijon *et al.* (2020, pp. 20, 22 and 23)
  find that scaling the ions alone is not enough; the factor is tied to the water model, 0.81 in
  Fan *et al.* (2025). The rule of prosECCo75 covers the charged groups of a protein pore; no
  work read tests ions beside a wall that is scaled differently, or gives a rule for a wall
  that is not a protein.

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| The works that the full-text check could not fetch, listed under *Unread, and what rests on it* (A14) | The three claims that stay open on them, and through these the briefs of `fd-7` and `fd-8` | The claims that rest on an unread text are dropped from the paper's scope, and the spikes wait on the author's word. |
| The buffers and their concentrations in the PlyAB and FraC pH series and the ClyA measurements | The brief of `fd-7` | The map covers the four one-proton buffers generically, and the author's conditions are added later. |
| Prior work on adjoint sensitivity maps of pores, and published series of charge mutants to test a map against (A10) | The brief of `fd-10` | The spike still serves `FR-47`'s plan, and the paper does not rest on the map. |
| A measured flow in ClyA, or a quantity that follows it, and any measured conductance or selectivity beyond the 2020 paper | The brief of `fd-8` | The comparison uses the conductance and the selectivity of the knowledge base, and the flow is compared between the models alone. |
