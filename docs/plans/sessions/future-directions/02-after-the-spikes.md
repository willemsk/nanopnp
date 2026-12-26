# After the spikes: rulings and follow-up experiments

**Status:** planning note, written 26 December 2026 from the author's answers of that day. It is
input for the project re-plan after Phase 8 (`/np-plan project`, `RUL-P8.4-13`) and adds to
[01-project-replan-input.md](01-project-replan-input.md), which stays as written. The results it
rests on are in [the spikes' report](report-out/paper/report.md); *decision 1* to *decision 11*
below are that report's eleven open decisions. Planning only, not normative requirements:
`SPECIFICATION.md` always governs. The answers recorded here are promoted to
`specification/history/` as each wave enters formal planning (open ruling 5 of the replan input).

---

## What the spikes changed

1. **Wave 1's electrolyte model is two steps.** The consistent model alone carries about a
   quarter less salt between unequal reservoirs than ePNP-NS (Spike 5a). The friction between the
   ions restores the flux (Spike 5b), so the two belong in one release.
2. **A buffer cannot be assumed to be in equilibrium inside the pore.** The reaction length of
   10 mM of an acetate-like buffer is 7 to 9 nm, about the length of the pore, and the
   two-equation reduction misses the fluxes by 16 to 19% (Spike 5c).
3. **The analyte simulation needs tables.** The empty pore gives the force only for spheres up to
   0.2 of the pore's radius, weakly charged and at low bias, and never the current (Spike 3).
4. **Both levels of the design tool work on today's model:** the one-dimensional filter with the
   corrected mouth term (Spikes 2 and 2b) and the adjoint gradient at 0.67 of a solve (Spike 1).
5. **Molecular dynamics does not supply parameters at 10%.** Neither force field reproduced the
   measured transport of NaCl, and scaled ions beside whole wall charges hold a third more
   counter-ions (Spike 4).

Every spike ran on one uniformly charged cylinder in NaCl. The new parts were never run together,
and none was compared with a measured pore. The follow-up experiments below close that gap first.

## The author's answers of 26 December 2026

Each question was put with its options and a recommendation; the answer is quoted as given.

| # | Question | Answer | What follows |
|---|---|---|---|
| A1 | Is a scientific paper a goal of the follow-up work? | "Yes, plan toward one" | The experiments are chosen and written so that they can serve as its results. The candidate is a successor to the 2020 paper: the consistent model with ion friction, tested on ClyA. |
| A2 | Does the order *physics before the design tool* (ruling `1A`) stand? | "Order stands" | Wave 1 stays ahead of Wave 2. The first design aid, the sensitivity to each atomic charge, arrives in Phase 9 anyway (`FR-47`). |
| A3 | How are the pore's sharp rims treated (decisions 2 and 6)? | "Round them, test it first" | The rims are rounded in the geometry, which is meant to serve both the residual flow at zero bias and the later shape optimiser. It is untested, so the first experiment tests it before any plan relies on it. |
| A4 | Should the wall distance work on coarse meshes (decision 9)? | "Make it robust" | A work item, placed by the re-plan no later than Wave 1's first package, computes the distance reliably there. A coarse-mesh result is then marked approximate instead of refused. |
| A5 | Three small decisions: the cost limit (8), a species near zero (1), the source of friction and viscosity (10) | "Confirm all three" | The consistent model may cost at most 1.25 times a step of ePNP-NS with its own dielectric forces on. Negativity is tested against a species' own scale, so that a buffer can go to zero. The friction between ions and the viscosity come from measurements wherever these exist. |
| A6 | How does the analyte simulation (BD-1) get its force and current (decision 5)? | "Tables from explicit solves" | It always reads them from the series of solves over the analyte's positions, which Phase 11 builds. The empty-pore estimate is a quick preview with a warning. |
| A7 | Which experiments does the plan contain? | All four offered, and the author added "Newly calibrated MD force field" | The six experiments below. |
| A8 | What does the force-field item mean? | "2+4": "Scout first, then decide", with the scope "Walls as well as ions" | A scouting study covers the ions and the charged groups of a protein together. The author decides on a calibration afterwards. |
| A9 | In which order do they run? | "Two at a time" | The pairs in the table below. |
| A10 | The literature check on adjoint sensitivity maps was stopped by an automated safety check before any search ran. How is it treated? | "Mark it open" | The novelty of the sensitivity map is unchecked. The author looks into it, or says how it should be done, before that experiment's brief. |

The author also named the buffer families of the PlyAB and FraC pH series and the ClyA
measurements: Tris or Bis-Tris propane; citrate or acetate; HEPES, MES or phosphate. The
concentrations were not given.

## Where the eleven open decisions stand

| Decision | Stands as |
|---|---|
| 1, a species near zero | Answered (A5); the buffer study exercises the rule |
| 2, the rims at equilibrium | Answered (A3), subject to the test in `fd-6` |
| 3, buffer by equilibrium or by reactions | Open; `fd-7` informs it |
| 4, the concentration that sets the properties of a mixture | Open; `fd-9` informs it |
| 5, the range of the empty-pore force | Answered (A6): the estimate bounds nothing, because it is a preview only |
| 6, how the design tool deforms a pore | The rims are answered (A3). The continuation of a displacement and the rule for meshing again stay with the plan of Wave 2b |
| 7, a measured quantity that tells the models apart | Open; `fd-6` and `fd-8` inform it |
| 8, the cost limit | Answered (A5) |
| 9, the wall distance on coarse meshes | Answered (A4) |
| 10, the source of viscosity and friction | Answered (A5) where measurements exist; `fd-11` covers the rest |
| 11, the charges of a simulated wall | Open; `fd-11` informs it |

## Follow-up experiments

Each is a spike under `/np-spike`, in the group `fd` of
[willemsk/nanopnp-spikes](https://github.com/willemsk/nanopnp-spikes), with a brief that the
author approves and models that the author chooses for it (`RUL-p1090-1` to `RUL-p1090-7`). The
identifiers and sizes below are suggestions for those briefs. They run in pairs (A9): `fd-6`
beside `fd-7`, then `fd-8` beside `fd-9`, then `fd-10` beside `fd-11`. `fd-8` needs the result of
`fd-6`; the others are independent.

| Spike | Question | Suggested size | What its answer decides |
|---|---|---|---|
| `fd-6`, reversal potential and reciprocity | On the cylinder under a salt gradient: does the Einstein error of ePNP-NS (0.32 $RT$, about 8 mV) shift the reversal potential by an amount that can be measured? Is the pore's response matrix of current, flow and salt flux symmetric in each of the three models? Does a rounded rim remove the residual flow's trend? | Light | Decision 7: if the reversal potential tells the models apart, Wave 1's validation adds it; if not, only a measured flow can. The test of A3. The paper's central test. |
| `fd-7`, the buffer's regime | Over the author's buffers, their concentrations, pH and the pore's length: where is the reaction length short enough for the two-equation reduction, and where are explicit reactions needed? A few solves confirm the map. | Light | Decision 3. Whether a buffer out of equilibrium belongs in the paper. |
| `fd-8`, ClyA with the combined model | Do the consistent model and the ion friction, run together on ClyA, converge at the planned cost, and how do conductance, selectivity and flow compare with ePNP-NS and with the published measurements? | Full | Decision 7 on a real pore. The first run of the parts together, and the first comparison with measurement. The paper's main results. |
| `fd-9`, the mixture rule | Which single concentration (the ionic strength or another) best predicts the measured conductivity and viscosity of mixed salts from the fits of the single salts? No solve is needed. | Light | Decision 4. |
| `fd-10`, the charge-sensitivity map | Does one adjoint solve on ClyA give the sensitivity of current, selectivity and flow to every atomic charge, in agreement with finite differences for a sample of residues? | Light | The cost and form of `FR-47` for Phase 9's plan, and the first step of the mutagenesis funnel. Its novelty is unchecked (A10). |
| `fd-11`, scouting a force field | What do the published models that were fitted to transport, the polarisable ones and the machine-learned ones reach for NaCl and KCl? What would a calibration of ions and charged protein groups together need in simulations and in data? | Light | Whether the author starts a calibration (A8). The rest of decision 10, and decision 11. |

Each spike's outcome is added here as one row once its verdict is confirmed (step 11 of
`/np-spike`).

| Spike | Verdict and date | Main number, its limit and its caveat | Folder |
|---|---|---|---|
|  |  |  |  |

## What this adds to the replan input

These are suggestions to `/np-plan project`, except where an answer above already settles them.

- **Wave 1, the transport law.** The fallback to an exact-Einstein diagonal law is not needed,
  because the coupled flux can be stabilised ion by ion (Spike 5b). The consistent model and the
  friction ship together. The validation adds the quantity that `fd-6` and `fd-8` find to tell the
  models apart.
- **Wave 1, the buffer.** Whether the two-equation reduction is the default, an option beside
  explicit reactions, or dropped is chosen after `fd-7`.
- **Wave 1, BD-1.** It reads tables (A6), so its entry prerequisite is Phase 11's series of
  solves and no longer a crossover between two routes.
- **Wave 2.** The filter uses the corrected ion-specific mouth term with a margin at every
  threshold (the author's ruling of 23 December 2026, "W2, tolerant threshold"). Wave 2b may be
  planned, since the gradient is feasible (Spike 1).
- **Wave 3.** Molecular dynamics checks trends and closures, and measured data stay the reference
  for the salts' parameters (A5). `fd-11` comes before any plan of a companion package for
  calibration.

## The paper, and what a first look at the literature found

Four questions went to a literature search on 26 December 2026. It read abstracts and search
summaries, not full texts, and it is not a clearance: *found nothing* means nothing in those
searches. Each finding has to be checked at its source before it is cited.

- **The consistent model with ion friction.** The search found no model that combines
  concentration-dependent coefficients, driving forces from one free energy and flow on the
  geometry of a real biological pore, and no resolved nanopore model with friction between cation
  and anion and electro-osmotic flow. The nearest relatives are the thermodynamically consistent
  Nernst–Planck–Poisson–Navier–Stokes scheme of Fuhrmann *et al.*
  ([arXiv:1901.06941](https://arxiv.org/abs/1901.06941)), applied to a nanochannel, and its use
  on an idealised calcium channel without flow (Keller *et al.*, 2025,
  [doi:10.3390/e27090981](https://doi.org/10.3390/e27090981)).
- **Reciprocity and the reversal potential.** The symmetric matrix of a long pore's responses is
  known analytically (Peters *et al.*, 2016, *Phys. Rev. E*; Werkhoven and van Roij, 2020,
  [arXiv:1911.13156](https://arxiv.org/abs/1911.13156)). The search found no test of whether a
  model with separately fitted diffusivity and mobility violates it, and no work that uses the
  reversal potential to tell such models apart. `fd-6` would be that test.
- **The buffer.** The search found no nanopore or nanochannel model with finite-rate buffer
  reactions, and none that compares a buffer's reaction length with the pore. The nearest are a
  one-dimensional model of a buffered electrolyte at an ion-selective membrane (Andersen *et
  al.*, 2014, [doi:10.1021/la5014297](https://doi.org/10.1021/la5014297)) and the supply of
  protons to gramicidin by a buffer (Decker and Levitt, 1988,
  [doi:10.1016/S0006-3495(88)83062-5](https://doi.org/10.1016/S0006-3495(88)83062-5)). Measured
  effects of the buffer's concentration at fixed pH exist for the porin NanC (Giri *et al.*,
  2012, [doi:10.1007/s00249-011-0781-5](https://doi.org/10.1007/s00249-011-0781-5)) and for
  proton channels. Sourced rate constants and diffusivities of the author's buffers were not
  found, so the brief of `fd-7` has to source them.
- **The sensitivity map.** Not searched (A10).
- **Force fields, for `fd-11`.** Madrid-Transport's authors compute the conductivity with whole
  charges, as Spike 4 did (Blazquez *et al.*, 2023,
  [doi:10.1021/acs.jctc.3c00562](https://doi.org/10.1021/acs.jctc.3c00562)). The force field
  prosECCo75 scales the charged groups of proteins and lipids to 0.75 and states that the ions
  must be scaled alike ([doi:10.1021/acs.jctc.4c00743](https://doi.org/10.1021/acs.jctc.4c00743)),
  which bears on decision 11. A published Green–Kubo viscosity of TIP4P/2005 water is 0.83 ± 0.05
  mPa s at 300 K ([arXiv:1204.2501](https://arxiv.org/abs/1204.2501)), against Spike 4's 0.691 at
  298 K, which points to our method and not to the water model. Measured cross-coefficients
  between the ions of ten aqueous electrolytes exist (Woolf and Harris, 1978; Miller, 1981), and
  their numbers were not retrieved. The search found no fit of aqueous NaCl to diffusivity,
  conductivity and transport number together.

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| The buffers and their concentrations in the PlyAB and FraC pH series and the ClyA measurements | The brief of `fd-7` | The map covers the three families generically, and the author's conditions are added later. |
| Prior work on adjoint sensitivity maps of pores, and published series of charge mutants to test a map against (A10) | The brief of `fd-10` | The spike still serves `FR-47`'s plan, and the paper does not rest on the map. |
| The measured conductance, selectivity and flow of ClyA that the comparison should use, where they go beyond the 2020 paper | The brief of `fd-8` | The comparison uses the values of the 2020 paper alone. |
