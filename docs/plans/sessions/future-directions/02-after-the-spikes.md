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
| A15 | The reading study on force fields recommends three short runs and no calibration (27 December 2026). What follows? | "Go for a calibration" | One full spike, `fd-11`: the three runs, and then the fit of the binding between the ions and the charged groups of a protein, on a published set of ions. The author approved its brief on the same day. |

The author also named the buffer families of the PlyAB and FraC pH series and the ClyA
measurements: Tris or Bis-Tris propane; citrate or acetate; HEPES, MES or phosphate. The
concentrations were not given.

## Where the eleven open decisions stand

| Decision | Stands as |
|---|---|
| 1, a species near zero | Answered (A5); the buffer study exercises the rule |
| 2, the rims at equilibrium | Answered (A3), and `fd-6` confirms it on a cylinder, provided that the wall's charge fades out along the rounded rim. On the crystal fragment of ClyA the new models come to rest as the mesh is cut, but how large the flow at rest is depends on how the pore's outline is drawn, and its cause is open (`fd-8`). A treatment of the rims of a protein pore is untested, and until then a flow of a new model needs its own solve at rest |
| 3, buffer by equilibrium or by reactions | Informed by `fd-7`: the two equations serve Tris, and HEPES from 25 mM, and explicit reactions are needed for MES and acetate. The author decides at the re-plan |
| 4, the concentration that sets the properties of a mixture | Open; the author decides it with Wave 1's plan (27 December 2026, "Decide in Wave 1"). `fd-9` informs it and advises the ionic strength: the mean over all ions of `PHY-01` is wrong for a mixture, for the viscosity and the conductivity alike (*The mixture rule*, below) |
| 5, the range of the empty-pore force | Answered (A6): no range has to be stated, because the estimate is a preview only |
| 6, how the design tool deforms a pore | The rims are answered (A3), subject to a test with an optimiser in Wave 2b. The continuation of a displacement and the rule for meshing again stay with the plan of Wave 2b |
| 7, a measured quantity that tells the models apart | Open; `fd-8` informs it. On the crystal fragment of ClyA the current separates both planned models from ePNP-NS at 0.05 M and positive bias, by 14 to 16% or about 1.5 standard deviations of one measured pore, so it takes the mean of several. An error of about 15% in the pore's charge hides that at positive bias alone, so the ratio of the currents at +100 and −100 mV is a candidate too: it is 18% lower in the consistent model, and that error of the charge alone lowers it by 13%. The reversal potential separates nothing there until the activities are right. By `fd-6` a single reversal potential with a fitted charge is not enough: it needs the charge from elsewhere, or several salts fitted together, which is untested. The other candidates are the reversal potential of a charged pore, the conductance at low salt, where the coupled-flux model carried 6.4% more current at 0.1 M (Spike 5b), and a measured flow |
| 8, the cost limit | Answered (A5) |
| 9, the wall distance on coarse meshes | Answered (A4) |
| 10, the source of viscosity and friction | Answered (A5) where measurements exist. The 19% missing from the simulated viscosity and the friction inside a double layer stay open; [the reading study](03-force-fields.md) names a run that could settle the first, and `fd-11` makes it (A15) |
| 11, the charges of a simulated wall | Open. By [the reading study](03-force-fields.md) the ions and the charged groups have to be scaled together, and an applied field has to be corrected for the scaling. The factor is not settled. `fd-11` tests one consistent set and calibrates it (A15) |

## Follow-up work

The work has three parts, in this order: the full-text check (A14), five spikes in pairs (A9),
and, beside the last spike, a reading study on force fields (A13).

**The full-text check.** It ran on 26 December 2026 in four batches, and its result is the
section *The paper, and what the full-text check found* below. Three claims were dropped as
worded and a fourth for a theory, the others stand, most in a narrower wording, and none stays
open on an unread work. The topic of
A10 was left out. The first brief is put to the author with this result, and the author decides
whether a spike waits for an unread work.

**The spikes.** Each is a spike under `/np-spike`, in the group `fd` of
[willemsk/nanopnp-spikes](https://github.com/willemsk/nanopnp-spikes), with a brief that the
author approves and models that the author chooses for it (`RUL-p1090-1` to `RUL-p1090-7`). The
identifiers and sizes below are suggestions for those briefs. The pairs are `fd-6` beside `fd-7`,
then `fd-8` beside `fd-9`, then `fd-10` beside the reading study. `fd-6` to `fd-10` are
done, `fd-11` is running, and the first version of the reading study was written beside `fd-8`. `fd-8` needed the result
of `fd-6`; the others are independent. The author added `fd-11` on 27 December 2026 (A15).

| Spike | Question | Suggested size | What its answer decides |
|---|---|---|---|
| `fd-6`, reversal potential and reciprocity | On a charged, selective cylinder between unequal reservoirs: by how much do the reversal potentials of ePNP-NS, the consistent model and the coupled-flux model differ, and is the difference larger than the error of a few millivolts that comes from using concentrations for activities (`specification/04-physics.md`, the NOTE on the electrodes' term)? For small perturbations about one equilibrium: is the matrix of the responses of current, flow and salt flux to a bias, a pressure difference and a salt difference symmetric, and by how much does ePNP-NS break the symmetry? Does a rounded rim remove the trend of the residual flow? | Full (A11) | Decision 7: which of the reversal potential, the conductance at low salt and the flow can tell the models apart. The test of A3 for the residual flow. The symmetry is expected to hold by construction in the two new models, where it then serves as a verification test for Wave 1; the size of its violation in ePNP-NS is a result for the paper. |
| `fd-7`, the buffer's regime | For acetate, Tris, HEPES and MES (A12), over concentration, pH, bias and the pore's length: where do solves with explicit reactions and with the two-equation reduction agree, and where not? | Light | Decision 3 for one-proton buffers, and whether the equations are extended to several protons for citrate, phosphate and Bis-Tris propane. Whether a buffer out of equilibrium belongs in the paper. |
| `fd-8`, ClyA with the coupled-flux model | Does the coupled-flux model converge on the crystal structure of ClyA (2WCD) with its fixed charge, and at what cost? By how much do its current, its reversal potential and its flow differ from those of ePNP-NS, and is that more than the errors of the solves? | Full | Decision 7 on a real pore. The first run of the coupled-flux model on the charged pore. It compares the models with each other alone; the comparison with measurement follows once the reference data are there. |
| `fd-9`, the mixture rule | Which single concentration (the ionic strength or another) best predicts the measured viscosity and conductivity of mixed salts from the single salts? No solve is needed. | Light | Decision 4. |
| `fd-10`, the charge-sensitivity map | Does one adjoint solve per quantity on ClyA give the sensitivity of current, selectivity and flow to every atomic charge, in agreement with finite differences for a sample of residues, and does that map rank the residues in the same order on a finer mesh? | Full | The cost and form of `FR-47` for Phase 9's plan, and the first step of the mutagenesis funnel. Its novelty is unchecked (A10), and no mutant series tests the ranking. The author approved the brief on 27 December 2026, and confirmed its verdict the same day. |
| `fd-11`, the binding of ions to charged groups | Does one consistent model, with the ions and the groups scaled together, give the measured osmotic coefficients of salts that stand for a protein's carboxylate, ammonium and guanidinium groups, with or without one fitted contact distance for each pair? Does the choice change the current and the flow along a wall that resembles a protein? | Full (A15) | Decision 11, and whether the friction at a protein's wall (Mode B) can be planned on such simulations. It takes the viscosity method of decision 10 with it. It needs rented GPUs and the author's credential for them. The author approved the brief on 27 December 2026, and it is running. |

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
- **`fd-9` needed no fits.** It read the single salts from measured tables. It did not compare
  Miller's rule of 1967, which combines each ion's own transport coefficients and gives no single
  concentration (the full-text check, below).

**The reading study on force fields (A8, A13).** It is no spike. Its second version, of 27 December
2026, is [03-force-fields.md](03-force-fields.md): what published force fields reach for NaCl and KCl,
what they do in a protein pore, and what a calibration of ions and charged protein groups together would
need. It recommends no calibration and three short runs, of about 90 compute units together: on the
viscosity method, on the charge of a carboxylate group against measured osmotic coefficients, and on the
current and the flow along a wall that resembles a protein. The author chose to go on to a calibration
of the binding after them (A15), which is `fd-11`.

Each spike's outcome is added here as one row once its verdict is confirmed (step 11 of
`/np-spike`).

| Spike | Verdict and date | Main number, its limit and its caveat | Folder |
|---|---|---|---|
| `fd-6`, reversal potential and reciprocity | **The reversal potential tells the consistent model from the other two, given the pore's charge. The two planned models are symmetric and ePNP-NS is not. A rounded rim removes the trend, with a charge that fades out along it.** Confirmed 27 December 2026 | The clear differences are 1.5 to 7.1 mV, against a limit of 1 mV and the shared error in the activities, and a change of the wall charge by 12 to 32% would hide any of them. ePNP-NS and the coupled-flux model are told apart on no pore tried. The asymmetry of ePNP-NS is 0.097 at 0.1 M between the two ions' fluxes, against 0.0015 for the planned models, and flow and current are symmetric in it to 0.0002. The friction is a stand-in. | [spike 6](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-6-reversal-reciprocity) |
| `fd-7`, the buffer's regime | **A regime that a rule predicts.** Confirmed 27 December 2026 | The two equations hold where the free protons carry little beside the buffer's acid: `χ = D_H c_H / (D_HB c_HB)` below 6.8 × 10⁻⁴ in the reservoir, wrong at 5 of 72 points against a limit of 7.2. Up to +100 mV they describe Tris, HEPES from 25 mM upwards, and neither MES nor acetate. The threshold depends on the bias and on assumed rates at the wall's sites. HEPES at 10 mM is within 4% of its limit and turns with the salt's effect on its pKa. | [spike 7](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-7-buffer-regime) |
| `fd-8`, ClyA with the coupled-flux model | **Both planned models can be solved, the current separates them from ePNP-NS, and the flow comes to rest with the mesh.** Confirmed 27 December 2026 | All 28 states are reached, and a step of the coupled-flux model costs 1.9 to 2.5 times one of ePNP-NS, against a limit of 4. Both carry 14 to 16% less current than ePNP-NS at 0.05 M and positive bias, against limits of 10% for a measurement and 5% for the outline, and do not differ from each other. The reversal bias differs by 1.7 and 2.4 mV, against 6 mV for the shared error in the activities. At 0.05 M the flow at rest is as large as what the models change, and on another outline within the usual error it is smaller there, or too large at 0.15 and 0.5 M as well. The pore is a fragment, nothing is compared with a measurement, and the friction is a stand-in. | [spike 8](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-8-clya-coupled-flux) |
| `fd-9`, the mixture rule | **Several rules serve both properties, and the ionic strength is advised. The mean over all ions fails.** Confirmed 27 December 2026 | The largest error of the ionic strength is 1.5% for the viscosity (175 mixtures, limit 2%) and 0.4% for the conductance (18 mixtures, limit 1%). The equivalents per litre reach 1.7% and 0.5% and cannot be told apart from it. The mean reaches 9.2% and 7.3%. The result holds for chlorides up to an ionic strength of 3 mol/L, and no mixture with a divalent ion was tested for both properties. Each salt needs its own fits: with those of NaCl alone, the viscosity of NaCl–KCl is up to 24% off. | [spike 9](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-9-mixture-rule) |
| `fd-10`, the charge-sensitivity map | **One adjoint solve per quantity gives every atom's number, and the ranking of the residues holds. One mark fails as the brief wrote it.** Confirmed 27 December 2026 | The map agrees with the program's own central differences to 1.8 × 10⁻⁸ in 52 of the 54 directions, against a limit of 10⁻⁶, and to about 5 × 10⁻⁷ at the two residues where the current's derivative nearly vanishes, once the quotient is extrapolated to zero step. Read as the brief wrote it, at the step that moves least, those two reach 5.14 × 10⁻⁶ and the mark fails; the author ruled for the extrapolation after every mark had been scored and knowing what it gives (`ruling-1.md`), so the brief's own verdict, *not exact as built*, stands beside this one. The maps of current, transport number and flow together cost 0.83 of one warm Newton solve on the working mesh and 0.52 on the fine one, against a limit of 1 for the single map the brief times (0.37); the indicator route's map adds 0.24. Between two meshes of 14,011 and 44,989 elements no resolved pair of the top twenty residues or atoms is ordered differently, and no number of the top twenty moves by more than 5.7 × 10⁻⁴ of the largest, against 0.10. No mark perturbs one atom and solves: the check's three single atoms, agreeing with the map to 4 × 10⁻⁸, are the only ones. The pore is the crystal fragment 2WCD on one outline, with today's model; nothing is compared with a measurement, no mutant series tests the ranking (A10), and the two routes to the current differ by only 1.7 × 10⁻⁶, so the two mesh marks carry the ranking and the two route marks test little. | [spike 10](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-10-charge-sensitivity) |

### The charge-sensitivity map

`fd-10` settles the cost and the form of `FR-47`, and two of its findings change what Phase 9 can
plan.

- **A map costs about one solve, not a third of one.** The brief's mark `K1` times one adjoint solve
  and one pass over the atoms for one quantity, which is 0.37 of a warm Newton solve on the working
  mesh. The Jacobian, its factorisation and the derivative of the deposited charge are built once
  and shared, so each further quantity adds only its own adjoint solve and pass: `t` 10.1 s, `Q`
  2.8 s and the indicator current 7.0 s beside `I`'s 7.0 s, on a solve of 28.4 s. A planner who
  wants current, transport number and flow should budget **0.8 of a solve** on the working mesh, and
  about 1.1 if the indicator route is wanted too. The fine mesh is cheaper in these terms (0.52 and
  0.68), because the solve grows faster than the adjoint.
- **The program offers a user no way to check such a map against a finite difference.** A central
  difference of one residue's charge needs a fractional net charge, and the charge pipeline refuses
  one (`Q_NET_TOLERANCE_E` of `src/nanopnp/charge/protonation.py`, 10⁻⁶ e). The spike raised that
  tolerance at run time from a script of its own, which no case file can do. `FR-47`'s plan should
  decide whether the verification of a map is a supported path (a tolerance in the case file, or a
  mode that accepts a perturbed structure) or stays a developer's patch, and the clause's tests then
  need it one way or the other.

### The mixture rule

`fd-9` asked which single concentration predicts the measured conductivity of a mixture from the
fits of the single salts. Durand-Vidal, Turq and Bernard (1996, Figs. 4 to 7) plot measured
conductances of NaCl–KCl at 0.1, 0.5 and 0.75 mol/kg (Quint; Urban *et al.*, 1983) and of
NaCl–MgCl₂ at 0.5 mol/L (Bianchi *et al.*, 1989). Read from the figures to about 0.1%, 18 of the
points are mixtures, and a short calculation answers the question for the conductivity. Each salt's
conductance is taken from its own table, Miller (1966) for NaCl and KCl and the paper's Fig. 3 for
MgCl₂, at the value that the rule gives the mixture, and the salts are added by their share.

| Rule | Largest error, NaCl–KCl | Largest error, NaCl–MgCl₂ |
|---|---|---|
| The mean over all ions (`PHY-01` today) | +4.6% | +7.4% |
| Half the sum of the ions' concentrations | +0.4% | +0.4% |
| The ionic strength | +0.4% | +0.6% |
| The equivalents per litre | +0.4% | +0.7% |

- **The mean over all ions is wrong for a mixture.** It divides by the number of ions, so a trace
  of a third ion lowers it by a third and raises the conductance of 0.15 M NaCl by about 3%. For one
  salt of two ions it equals the ionic strength, so no result with NaCl alone changes.
- **The other three cannot be told apart.** For pure MgCl₂ the two figures of the paper already
  differ by 0.8%.
- **An ion's coefficient also depends on its partner, and that matters more.** One fit of Cl⁻,
  taken from NaCl, is 1.3% low for the conductance of pure KCl at 0.5 M and 2.8% at 1 M. Adding
  whole salts, as above, avoids this, and is in effect a Cl⁻ fit weighted by the cations' shares.
- **`fd-9` repeated this and added the viscosity**, against the tables of Zhang and Han (1996) for
  NaCl–KCl and of Zhang, Chen and Han (1997) for NaCl–CaCl₂ and KCl–CaCl₂. Its independent check
  recomputed every error. The three rules' errors for NaCl–MgCl₂ came out up to 0.2 points smaller
  than in the table above. Half the sum misses the limit of the viscosity at one point of 175.
- **Not covered:** the split of the current between the ions, buffers and ions of higher charge,
  and any double layer. The sources that the figures of the conductance quote were not read.

## What this adds to the replan input

These are suggestions to `/np-plan project`, except where an answer above already settles them.

- **Wave 1, the transport law.** For NaCl the fallback to an exact-Einstein diagonal law is not
  needed, because the coupled flux can be stabilised ion by ion (Spike 5b). It stays open for
  salts such as CaCl₂, which Wave 1 includes: there the fitted friction may become negative and
  the matrix of coefficients lose its positive definiteness, which no spike tested. The
  consistent model and the friction ship together. Wave 1 carries the work item that reduces the
  time of assembly (the ruling of 23 December 2026, "Acceptable, plan a cost item"). The
  validation adds the quantity that tells the models apart (decision 7). On a protein pore each flow
  of a consistent model is given beside the same model's flow at zero bias, which `fd-8` found to be
  as large as the effect of the model at 0.05 M.
- **Wave 1, the buffer.** `fd-7` supports the two-equation reduction as an option beside explicit
  reactions, with a guard that warns by `χ` and the bias, and not as the default for every buffer.
  Its thresholds hold for one pore and one set of assumed site rates, so the guard's own have to be
  found again.
- **Wave 1, mixtures.** `fd-9` advises the ionic strength, which the program has as an option. Each
  further salt also needs its own fits. The two papers of Zhang hold the viscosity and the density
  of KCl and CaCl₂ to high concentrations.
- **Wave 1, the tests.** `fd-6` gives the consistent models a verification test: the symmetry of
  the matrix of responses, on a pore with rounded rims at 0.1 M. On a sharp rim or at 1 M the test
  can miss a wrong force. A test of the flow at rest has to refine every triangle evenly, because a
  graded series of meshes hides the rate.
- **Wave 1, the frame of reference.** The coupled law gives each ion's flux relative to a velocity,
  and a measured salt diffusivity belongs to the frame without volume flow (Dufrêche *et al.*,
  2002, p. 3 and Eq. 48). With `∇·u = 0`, the default of `PHY-07`, the solved velocity plays that
  part and the measured value needs no correction. With `density_continuity` on, it is the velocity
  of the centre of mass, and the value has to be lowered by about 2% at 0.5 M and 4% at 1 M of NaCl
  (our derivation).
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
session. A second batch on the same day covered copies that the author supplied after the first:
fifteen further works and four supplements, among them five of the seven citing works that had
had no copy and the leads that the first batch named. Two leads of the second batch had an open
copy and were read in the same way. A third batch on the same day covered twelve further
copies from the author: eight works that the second batch had listed as unread, the supplement
of Baldelli *et al.*, and three works that the author added (Monroe *et al.*, 2015; Siegel *et
al.*, 2021; von Bülow *et al.*, 2020). A fourth batch covered seven more: a smaller file of
Saurabh and Solovchuk (2025), which the third batch had read from its text layer alone and which
was now read again against its pages, four supplements, and a comment with its reply on a source
of Dufrêche *et al.* (2005). A fifth batch, on 27 December 2026, covered four more: two papers of
Durand-Vidal *et al.* (1996, 1997) on the conductivity of mixtures, and two of Dufrêche *et al.*
(2002, 2024). The texts, their extracts and the notes are in the author's private store and not in
this repository, because most of the texts are under copyright. Page numbers below count the pages of the copy read, which for a preprint or
an author's manuscript differ from the journal's; for Decker and Levitt they are the journal's
printed pages. The topic of A10 was left out.

*Stands* below means that no work read does the thing. It is no proof that nobody has, and the
works that were not read, which could still change a verdict, are listed after the table.

| Claim | Stands as | The nearest works |
|---|---|---|
| A model that is thermodynamically consistent and has electro-osmotic flow on a real pore is new | **Dropped as worded.** Keller, Münch and Wagner solve one on the contour of ClyA, taken from the 2020 paper's supplementary data ([arXiv:2603.08214](https://arxiv.org/abs/2603.08214), pp. 25 to 27) | Their model is a reduction for narrow channels with an ideal and volume-exclusion chemical potential, a uniform wall charge, and a constant permittivity, diffusivity and mobility. They compare with the 2020 paper's selectivity and flow and with no measurement. The classical model that the 2020 paper ran beside ePNP-NS, with constant coefficients, is consistent in the same sense. |
| The combination of measured, concentration-dependent coefficients with consistent driving forces and flow, on a real pore with its fixed charge and compared with measurement, is new | **Stands, narrowed to this wording.** No work read has it, and the two works that it was open on are now read | On a real pore with flow the nearest are two. Saurabh and Solovchuk (2025, [doi:10.1063/5.0274994](https://doi.org/10.1063/5.0274994), pp. 3, 4 and 11, Eqs. 8 to 11) solve a steric Poisson–Nernst–Planck model of fourth order with Navier–Stokes on the structure of ClyA (2WCD) in three dimensions by a lattice Boltzmann method. Their fluxes keep the Einstein relation, their viscosity depends on the electric field, and they give no law for the diffusivity, no ionic current and no measurement; they call their profiles of velocity and concentration "qualitatively similar" to those of the 2020 paper. Li and Muthukumar (2024, [doi:10.1063/5.0185574](https://doi.org/10.1063/5.0185574), p. 5) follow the 2020 paper's framework on α-haemolysin, MspA and CsgG with charges from the structures, and state that they "ignored the concentration dependencies of ion diffusion coefficients, electrophoretic mobilities, electrolyte viscosity, density, and relative permittivity". For the coefficients the nearest is Allaire *et al.* (2014, [arXiv:1309.3679](https://arxiv.org/abs/1309.3679), pp. 5 to 8, 42 and 43). They drive every flux by the gradient of an electrochemical potential with activity terms, take the transport coefficients from the mean spherical approximation, a theory of concentrated electrolytes, as functions of the local concentrations, and couple Stokes flow. They solve this for NaCl in periodic two-dimensional cells of 3 to 50 nm with a uniform wall charge, in linear response about equilibrium, with a constant viscosity and permittivity, and compare with their own ideal model and with no measurement. Consistent with flow, with constant coefficients and on ideal channels: Fuhrmann *et al.* (2019), Peters *et al.* (2016), Werkhoven and van Roij (2020), Xu *et al.* (2014), Hoffmann and Gillespie (2013) in a slit, and Baldelli *et al.* (2024) on cylinders and cones. Keller *et al.* (2025) write down the flow and set it to zero in every computation. Coefficients that depend on the state, with flow, in bulk cells without a double layer: Baier-Reinio *et al.* (2025). Coefficients that depend on the electric field, with steric and correlation terms and flow, in a flat channel: Saurabh and Solovchuk (2023). A real pore without flow: Noskov *et al.* (2004), Queralt-Martín *et al.* (2016, 2025), and Saurabh *et al.* (2022) on the E protein of two coronaviruses, with steric and correlation terms and a diffusivity that depends on position. Constant coefficients with flow on the outline of MspA, beside the authors' own measurement: Eriksson *et al.* (2026). |
| A resolved continuum model of a pore with friction between cation and anion and electro-osmotic flow is new | **Dropped as worded.** Allaire *et al.* (2014) solve a full matrix of transport coefficients, with terms between cation and anion, together with Stokes flow under the electric body force, in the resolved pore space of a charged porous medium (Eqs. 2, 6 and 14, pp. 5 and 7; the computation, p. 42). What no work read has is narrower: such a model on a single pore between two reservoirs at a finite voltage, with the friction fitted to measurement, and a run that shows what the friction alone changes | Allaire *et al.* work in linear response on periodic cells, take the cross terms from theory, and compare the whole non-ideal model with the ideal one, so their results do not show the effect of the cross terms alone. Tedesco *et al.* (2017) combine that friction with water flow across an ion-exchange membrane, in one dimension and without a resolved pore; the friction is one constant fitted to membrane data. Baier-Reinio *et al.* have it in bulk. Balu and Khair (2018) have it between two blocking electrodes in one dimension, with the solvent at rest (p. 3). Marini Bettolo Marconi and Melchionna (2012, [arXiv:1209.2500](https://arxiv.org/abs/1209.2500), pp. 6 and 7) write the friction between the ions in a kinetic model of a slit with flow and neglect it as small in dilute solution. Keller *et al.* (2025) write a full mobility matrix and set its off-diagonal terms to zero. A simulation of explicit ions holds the friction implicitly. |
| A test of whether separately fitted diffusivity and mobility break the symmetry of a pore's responses is new | **Stands** | The symmetric matrix is derived for coefficients that obey the Einstein relation: for dilute ions in a periodic medium of any geometry, wall charge and thickness of the double layer by Brunet and Ajdari (2004, Eqs. 30 to 32), and between ports where these are smooth cylinders or long inlets (p. 5); for a homogenised periodic medium by Allaire *et al.* (2014, with cross terms, for ions of equal diameter; their paper of 2013 states it for the ideal case); and by Peters *et al.*, Werkhoven and van Roij, Malgaretti *et al.* (2019) for three fluxes, Xu *et al.* for two. Obliger *et al.* (2013) compute the matrix of a charged cylinder and leave the symmetry on the scale of a network of pores to later work (p. 11). A molecular simulation finds the symmetry within 6% for two fluxes (Yoshida *et al.*, 2014). Against a resolved solve it is tested once, for a consistent model: Marino *et al.* (2001, pp. 7, 10 and 11) take the symmetry from Onsager's theorem, with the pressure less the osmotic pressure as the force of the flow, and check it as a test of their numerics for dilute ions with constant coefficients in a reconstructed sandstone and a fracture, where paired coefficients differ by up to a few per cent in their Table 5 (the reader's arithmetic). Werkhoven and van Roij's finite-element comparison imposes salt differences alone. Monroe, Wheeler and Newman (2015, pp. 5 to 7) show that the Stefan–Maxwell coefficients of a non-ideal solution are symmetric too, and that a matrix is symmetric only where each flux is paired with its own force. None of these considers a model that breaks the Einstein relation. Tedesco *et al.* use separately fitted coefficients for diffusion and migration in a channel and make no such test. |
| The reversal potential as the quantity that tells these three models apart is new | **Stands, as an application of a known method** | Mofidi and Liu (2020) use the reversal potential to separate the Poisson–Nernst–Planck result from the constant-field equation, and equal from unequal diffusivities, in one dimension. Noskov *et al.* compare the reversal potential of a continuum and a particle model of α-haemolysin with measurement. For OmpF between pH 2 and pH 12 the continuum model gives −6.9 mV against a measured −15.4 mV in KCl (Queralt-Martín *et al.*, p. 4). Tedesco *et al.* separate two variants of a membrane stack by the voltage at zero current. Baldelli *et al.* conclude from continuum runs on cones that the flow cannot be quantified directly from the reversal potential (p. 8). Their supplement computes reversal potentials between 2 M and 0.5 M KCl from the continuum model, on cones and on an outline shaped like MspA (Figs. S16 and S17), with one model, and does not set them beside the measured ones of its Table S1. |
| A pore model with a buffer that reacts at finite rate is new | **Dropped.** Bohra *et al.* (2020, a preprint on ChemRxiv, p. 12) and Butt, Padding and Hartkamp (2024, [doi:10.1149/1945-7111/ad1cb4](https://doi.org/10.1149/1945-7111/ad1cb4), pp. 3 and 4, and p. 2 of the supporting information) solve the carbonate reactions at finite rate in a cylinder of 5 nm radius and of 1 to 10 nm radius, with a resolved double layer and without flow. Andersen *et al.* (2014) do so for phosphate in a membrane treated as a uniform medium | Both model the pore of an electrode, and neither discusses a reaction length or a departure from equilibrium, in the article or, for Butt *et al.*, in the supporting information. Bohra *et al.* find a pore length beyond which the buffer fails, and explain it by diffusion along the pore against the exchange at its end (p. 16). The predecessor of the 2024 paper, Butt *et al.* (2023), is a model of a planar electrode. |
| A pH buffer that is transported and reacts at finite rate inside a biological pore between two reservoirs, a comparison of its reaction length with the pore's length, and a test of the equilibrium reduction against explicit reactions inside the pore are new | **Stands, narrowed to the inside of the pore** | Nunogaki and Kasai (1988) solve the capture and release of protons by a buffer at finite rate in the solution outside the mouth of a channel, analytically, with a uniform buffer, no field and no interior of the pore. They give the distance that a proton diffuses before capture, 44, 14 and 4.4 nm in 1, 10 and 100 mM of the buffer's base (p. 2), compare the decay length of the proton's profile with the radius of the mouth (pp. 6 and 7) and the distance over which the flux falls to 5% with the size of a vesicle (p. 7), and state that the assumption of local equilibrium gives a wrong steady profile there (p. 8). DeCoursey and Cherny (1996) measure that 1 mM external buffer in place of 100 mM lowers the current of a proton channel by typically 10 to 30% (p. 1), and internal buffer by up to 50%, in part through depletion in the bulk (p. 8); they apply that model at the mouth. Decker and Levitt (1988) compare a reaction length with the capture radius outside the mouth of gramicidin and solve nothing inside the channel. DeCoursey (2003) estimates how far a proton travels before a buffer takes it, 2.3 to 8.3 nm in cytoplasm, and compares it with the distance between proteins. Andersen *et al.* conclude that equilibrium fails for the dynamics and can hold at steady state. They show runs in which the rate constant of water was varied, state without data that the buffer's constant matters little, and solve no equilibrium model. Queralt-Martín *et al.* transport H⁺ and OH⁻ at the local equilibrium of water. |
| A model of aqueous NaCl fitted to diffusivity, conductivity and transport number together is new | **Stands for a force field fitted to all three; dropped for a theory.** Dufrêche *et al.* (2005, pp. 1, 3 and 9) show that the mean spherical approximation reproduces the conductivity and the self and mutual diffusion of NaCl and KCl up to 1 to 2 M. They say that the ions' diameters come from equilibrium data; their paper of 2002 (p. 10) says that the cations' were chosen to match the diffusion, the conductivity and the osmotic coefficient together. They state the same agreement for the transport number and show no comparison for it. Wheeler and Newman (2004, part 1, p. 6) adjusted their ions to the density and to the cation's transport number at 1 mol/kg. Their conductivity of NaCl still falls short, by more at higher concentration (their Fig. 5), they report no computed transport number or salt diffusivity, and they know of no simple model of NaCl or KCl that overcomes the too strong association of the ions (part 2, p. 5). Felderhof (2003) disputes the reference frame of the mutual diffusion in the theory's source of 2002; its authors concede one term and maintain the result (Dufrêche *et al.*, 2003), and neither letter gives numbers | Madrid-Transport chose its charge of 0.75 against viscosity and diffusion and predicted the conductivity afterwards, within −11 to +3% for NaCl (Blazquez *et al.*, 2023, both papers). The force field that Su *et al.* (2025) use was fitted to self-diffusion. Reiser *et al.* (2014) fit one energy parameter, shared by all ions, to self-diffusion and to the structure of the hydration shell, take the ions' sizes from the fit to density of Deublein *et al.*, and predict the conductivity of NaCl; for Na⁺ the diffusion could not fix the parameter, and Na⁺ stays about 20% slow (pp. 9 and 11). Deublein *et al.* (2012) fit to the density alone, and Mamatkulov and Schwierz (2018) to solvation free energies and activities. None of these three reports a transport number. Miller (1966, 1967) and Woolf and Harris (1978) turn conductance, transport number and diffusion into coefficients at each concentration, Miller (1981) gives the relations between them, and none fits a model. |

The candidate claims of a paper on the continuum model are therefore the second, fourth, fifth
and seventh rows, and what is left of the third belongs with the second; the eighth concerns the
reading study on force fields. Such a paper has to cite Keller, Münch and Wagner for a
consistent model with volume exclusion and flow on the contour of ClyA, and Allaire *et al.*
(2014) for coefficients that depend on the concentration, with cross terms and flow, in a porous
medium, and Saurabh and Solovchuk (2025) for a steric model with flow on the structure of ClyA,
and to state what it adds to each.

**Unread, and what rests on it.** After the fifth batch no verdict above rests on an unread
work. The supporting information of Keller *et al.* (2025) remains unread.

The fifth batch changes no verdict. It corrects one statement in the last row: in their source of
2002, Dufrêche *et al.* chose the cations' diameters "to reproduce the three quantities
simultaneously", the mutual diffusion, the conductivity and the osmotic coefficient (p. 10), so
the theory is fitted to transport in part. Their paper of 2024 on chemical models bears on none of
the claims.

The supplements read in the fourth batch change no verdict. That of Bohra *et al.* lists three
reactions with finite rates and holds no reaction length and no equilibrium model. That of
Queralt-Martín *et al.* (2025) holds a circuit model of the access resistance and a table of
published conductances and permeability ratios, and neither the model's equations nor a computed
reversal potential beside a measured one. Those of Mamatkulov and Schwierz and of von Bülow *et
al.* hold no table of a transport property.

**What the check found for the spikes.**

- **`fd-6`.** Its two questions stand as new, and the second batch sharpens the second. For
  dilute ions that obey the Einstein relation the symmetry is proved in linear response for a
  periodic medium of any geometry, wall charge and thickness of the double layer, and between
  ports where these are smooth cylinders or long inlets (Brunet and Ajdari, 2004, Eqs. 30 to
  32 and p. 5); with cross terms and activity terms it is proved for a periodic medium and ions
  of equal diameter (Allaire *et al.*, 2014, pp. 31 and 32). Neither proof covers our consistent
  model as it stands, with its steric term and its permittivity, between two reservoirs. There
  the symmetry is expected, and the test checks both that and our solve; Brunet and Ajdari
  propose this use (p. 8), and Marino *et al.* (2001, pp. 7, 10 and 11) made it of a dilute
  model in periodic porous media, with the force that the brief of `fd-6` takes for the flow,
  the pressure less the osmotic pressure. The result that no work read has is the size of the
  violation in ePNP-NS. Obliger *et
  al.* (2013) give closed forms for the whole matrix of an infinite charged cylinder in the
  ideal model, with added salt for the linearised Poisson–Boltzmann equation alone (p. 5): a
  reference for that check at low wall charge. The reader found that their Eq. 27 lacks a sign
  for the anion.
- **`fd-7`.** Sourced constants: acetic acid dissociates at 7.8 × 10⁵ s⁻¹ and formic acid at
  8.6 × 10⁶ s⁻¹ (Decker and Levitt, p. 29); H⁺ and OH⁻ recombine at 1.4 × 10¹¹ M⁻¹ s⁻¹
  (Eigen's Nobel lecture of 1967, p. 24; DeCoursey attributes the same value to the 1964
  review); the diffusivity of protonated Tris is 0.778 × 10⁻⁹ m² s⁻¹ (Mei *et al.*, 2015,
  p. 3). Eigen's review of 1964, read in the third batch, tabulates the constants at zero ionic
  strength (Table 4, pp. 8 and 9): H⁺ binds OH⁻ at 1.4 × 10¹¹, acetate at 4.5 × 10¹⁰ and
  imidazole at 1.5 × 10¹⁰ M⁻¹ s⁻¹; OH⁻ takes a proton from ammonium at 3.4 × 10¹⁰, from
  imidazolium at 2.5 × 10¹⁰ and from HPO₄²⁻ at about 2 × 10⁹ M⁻¹ s⁻¹. Between two buffers the
  transfer runs at the diffusion limit down in pK and falls tenfold for each unit up (pp. 13
  and 14). The rates that the approved brief of `fd-7` assumes lie within these: 3 × 10¹⁰ for
  binding a proton and 1 × 10¹⁰ for the transfer to OH⁻. Its low value of 3 × 10⁸ for that
  transfer is reached in the table only by acids of high negative charge or with an internal
  hydrogen bond, and its 10⁸ for the exchange with a site is below the 3 to 9 × 10⁸ that the
  reader took from Eigen's Fig. 9 for bulk pairs of equal pK, inside the range that the brief
  scans. No work read gives measured rate constants for Tris, HEPES or MES. Nunogaki and Kasai
  (1988, p. 2) give a rule for a buffer of simple structure: it binds a proton at the diffusion
  limit, about 3 × 10¹⁰ M⁻¹ s⁻¹ whatever the buffer, and the rate of release follows from the
  pKa, 3 × 10³ s⁻¹ at pKa 7. By this rule a free proton lives 33, 3.3 and 0.33 ns in 1, 10 and
  100 mM of the buffer's base. The decay length $\sqrt{D\tau}$ that follows, which is what the
  report calls the reaction length, is about 18, 5.7 and 1.8 nm (our arithmetic from their
  numbers; they print $\sqrt{6D\tau}$, 44, 14 and 4.4 nm). Between 1 and 10 mM of base it is of
  the order of the pore's length: the regime that `fd-7` maps. The brief can start from this rule and still has to source
  measured constants. Andersen *et al.* print their buffer's rate constant with two units that
  differ by a factor of 1000 and are no source for it. Butt *et al.* tabulate the constants of
  the carbonate reactions (supporting information, Table 2); their constant for the
  recombination of H⁺ and OH⁻, 2.4 × 10⁹ M⁻¹ s⁻¹, is about 60 times below Eigen's, so it is no
  source for water; the supplement of Bohra *et al.* uses the same value (pp. 3 and 6). Three effects of a buffer other than its reaction rate bear on the author's
  conditions: 5 mM HEPES lowers the conductance of NanC by 38% against a control without
  buffer at another pH, which its authors put down to HEPES bound in the pore (Giri *et al.*,
  2012, pp. 8 and 9); the same paper states, without data, that Tris reacts with Ag/AgCl
  electrodes; and a lower current through gramicidin in 1 and 2 M Tris suggests that Tris binds
  and blocks it (Decker and Levitt, p. 27).
- **`fd-8`.** No measured flow of ClyA was found. Eriksson *et al.* (2026,
  [doi:10.64898/2026.11.10.765596](https://doi.org/10.64898/2026.11.10.765596)) measure the work
  that the flow does on a trapped peptide in five charge mutants of MspA, 5.6 to 12.5
  $k_\mathrm{B}T$ at 80 mV in 0.9 M KCl relative to a reference pore, with selectivities from
  reversal potentials (supplement, Tables S5 and S6). It is a measured quantity that follows the
  flow and a series of charge mutants, in another pore. Their water flux is estimated from the
  selectivity and not measured (Table S7), and their continuum model with constant coefficients
  underestimates the measured work, more so the farther the charge lies from the constriction
  (supplement, Fig. S10). Baldelli *et al.* (2024) measure the reversal potentials of MspA with
  one and two rings of lysines at several depths, and take the flow from molecular dynamics and
  from an estimate based on the selectivity; their supplement lists the reversal potentials of
  ten variants between 2 M and 0.5 M KCl, −2.6 to −19.1 mV over three repeats each (Table S1).
  Saurabh and Solovchuk (2025) give profiles of velocity and concentration for the wild-type
  structure of ClyA in three dimensions, without a current.
  Queralt-Martín *et al.* (2025) name the 2020 paper as a refined method that they set aside
  for its computing cost and for structural detail lost in averaging (p. 7). Keller, Münch and Wagner report a largest flow of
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
  coefficients were measured. A second rule comes from theory: the mean spherical approximation
  gives the whole matrix of a mixture from the ions' diameters and their diffusivities at
  infinite dilution, with a relaxation term that is weighted by those diffusivities and not by
  the plain ionic strength (Allaire *et al.*, 2014, Eqs. 14 to 19). Its source, Dufrêche *et al.*
  (2005), gives the formulas for a single salt and one comparison for a mixture, the
  conductivity of NaCl–KCl (Fig. 7, p. 9), and refers the mixture's formulas to the paper of
  Durand-Vidal, Turq and Bernard (1996). That paper has them for three simple ions, with misprints
  that the reader's note corrects, and compares them with measured conductances (its Figs. 4 to 7). By the reader's
  derivation it also settles a difference between the later two: the relaxation term of Dufrêche
  *et al.* is right, and that of Allaire *et al.* (Eq. 18) is too large by 8π in dilute solution.
  The main session did not repeat that derivation. Miller's first paper
  (1966, Tables III and IV, p. 9) tabulates the three coefficients of NaCl and of KCl at sixteen
  concentrations from 0 to 3 M in the solvent's frame, computed from conductance, transport
  number and diffusion (Eq. 41). The cross coefficient is positive throughout and reaches a
  quarter of the cation's own at 3 M NaCl. One entry is a misprint: for NaCl at 1.0 M the
  anion's coefficient is printed 6.772 and has to be 6.722, as the transport number printed
  beside it, 0.3691, requires. Woolf and Harris (1978) tabulate the same from 0.01 to 3.0 M as
  velocity correlation coefficients, with a correction in Miller (1981, footnote 27). Agnew's
  thesis (1975) holds no such table for NaCl or KCl in the parts read.
- **The reading study on force fields.** The check read most of its sources. The findings are in
  [03-force-fields.md](03-force-fields.md).

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| The 50 charge frames of ClyA-AS and the table of measured currents of the 2020 paper | The comparison with measurement that follows `fd-8` | `fd-8` ran on the crystal structure 2WCD and compared nothing with a measurement. |
| The buffers and their concentrations in the PlyAB and FraC pH series and the ClyA measurements | The brief of `fd-7` | The map covers the four one-proton buffers generically, and the author's conditions are added later. |
| Prior work on adjoint sensitivity maps of pores, and published series of charge mutants to test a map against (A10) | A later step on `fd-10`'s programs | `fd-10` ran without them: it claimed no novelty, and it tested the map against the program's own solves and not against a measurement. |
| A measured flow in ClyA, or a quantity that follows it, and any measured conductance or selectivity beyond the 2020 paper | The same comparison | It uses the conductance and the selectivity of the knowledge base, and the flow is compared between the models alone. |
