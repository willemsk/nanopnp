*Generated from [report.md](report.md) by `scripts/build.py`; edit that file, not this one.*
# Report-out of the future-directions spikes

**Status:** stage 1, written on 23 December 2026 from the [brief](brief.md) and its rulings 1 to 3.
A block quote stands for each figure of [figures.md](figures.md), and [sources.md](sources.md)
traces every number. The author approved this report at `ed83736`. Five statements were corrected
after that: Spike 2b's *Why W2* (rulings 11 and 13), S1-2's caption, Spike 5a's salt and Spike 5c's
pores (ruling 12), and Spike 2b's measured errors (the deck's last check). Spike 4's slot was filled
on 25 December 2026 (ruling 15). Planning only, not normative requirements: `SPECIFICATION.md`
always governs.

## In brief

Each verdict is quoted as registered, Spike 3's from the overview. *v1* is `epnp-ns` as validated.
The *consistent model* is v1's closures in one free-energy structure, with the Einstein relation
exact. Its *diagonal law* drives each ion by its own potential, and the *coupled flux* adds the
ions' mutual friction. The *reduction* is the buffer's two equations, the limit of its kinetic
model, the *reacting species*. A *ratio* is an analyte's radius over the pore's. *Q3* is Spike 5c's
mark on a path to no buffer.

The *1D model* of Spikes 2 and 2b puts a pore's lumen in series with its two mouths. *V3* is Spike
2's best variant of it. *W1* and *W2* are the two terms that Spike 2b registered in place of V3's
mouth term: W1 is one series for the total current, and W2 keeps a series for each ion, adds the
mouths' conduction by the counter-ion's cloud and takes the flow's charge out of the series. *M1*
marks how well a model ranks the conductance, and *M1's floor* is its limit of 0.50 on the rank
agreement in every scored cell of designs. *M4* marks a filter's recall of the best designs. A
filter *admits* the designs whose conductance is at least the median, and *M4's fourth objective* is
the largest transport number among them. *Outside the ranges* means that a term also held on a block
of designs beyond Spike 2's ranges of thickness and wall charge. The *nominal* reference errors are
those the brief registered, 1 % of the conductance and 0.005 of the transport number; the *measured*
ones are several times smaller.

For Spike 4, *cheap* is up to 50 hours of a T4 GPU, *rentable* up to 500; a *state point* is the
ions' transport and the permittivity at one concentration, the *friction share* the ions' friction.

| Item of the replan | Spike | Verdict as registered | The author's ruling | What the replan may now plan | The caveat that matters most | Decision open |
|---|---|---|---|---|---|---|
| Wave 1, Phase A: the free-energy model | 5a | **"sound"** | none | Phase A's free-energy model on the kernel's present formulation | Its bound on the flow at rest, 3 times v1's, holds on the brief's meshes and would probably fail one or two levels finer, because of the permittivity's decrement at the mouths' sharp rims | 2, 7 |
| Wave 1, step 3: the coupled flux | 5b | **"stabilised per species"** | 23 December 2026: "Acceptable, plan a cost item" | The coupled flux on v1's per-species operators, with the streamline term as the rescue to rely on and a work item to cut its cost | The rescue is registered at one under-resolved configuration; two more, run after the check, are exploratory. All rest on an exact wall distance that the program does not have. The friction is a stand-in, so no parameterisation is tested | 9 |
| Wave 1, step 1: further species | 5c, Part I | **"Scales"** | none | Further species, planned by their kind: about a quarter of a step more for a dilute species that no correction reads, about half for a further ion of a salt | The case and the corrections file cannot state them | 4 |
| Wave 1, step 2: the buffer | 5c, Part II | **"Not sound, by the brief's rule"**; after the check, **"not sound, as registered, on Q3 alone"** | 23 December 2026: "Sound for planning" | The buffer's two equations, with a rule for the gate on a trace species at or near zero | In the case run the buffer does not reach equilibrium: the reacting species lie within 1.4 % of no reaction at all | 1, 3 |
| Wave 1, Rung 5: assembling the consistent model | 5c, Part III | **"Bounded"** | none | Its assembly, counted at about three times v1's | Medians of 2.70 (the session) and 2.83 (the checker) against a bound of 3; the checker's ratio of minima is 3.04 | 8 |
| Wave 1, BD-1: the open pore's fields | 3 | **"Force: up to a ratio of 0.2, undecided at 0.3. Current: at no ratio"** | none | The force from the open pore up to a ratio of 0.2, by the simpler of the two routes tested: the flow's part widely, the charge's part for weakly charged analytes at low bias. Beyond that, and for a charged analyte's current, blocked-pore tables from Phase 11's sweep | Provisional until Phase 11 validates the forces; the 0.2 belongs to this pore, salt and wall charge and is not a size limit; the wall's charge was not varied, so a trend with pH is untested. "At no ratio" is the lower end of the current routes' range, none to 0.1: undecided at 0.1, failing at 0.2 | 5 |
| Wave 2, Level 1: the 1D pre-filter | 2 | **"fail"** on both ranges, **"the whole set and the radii of 1 nm and above"** | none | Level 1 without the pre-filter, on this evidence; the row below supersedes it | The failure lies in V3's mouth term, a series for each ion that lacks the double layer's conduction near the mouths, and not in 1D models in general | None |
| Wave 2, Level 1: the pre-filter with a repaired mouth term | 2b | W1: **"pass"**, **"and outside the ranges"**, on both ranges. W2: **"pass"**, **"and outside the ranges"**, on the whole set, and **"fail"**, **"on M4's fourth objective"**, on radii of 1 nm and above. V3, the control: **"fail"** on both. "The passes hold at the registered nominal reference error; at the measured error W1 misses M1's floor and W2 misses M4." | 23 December 2026: "W2, tolerant threshold" | The pre-filter with W2, for ranking and for a value with a stated tolerance, with no hard threshold on a conductance | Uniformly charged cylinders up to 0.6 M; a new check when the filter first meets shaped pores; neither term has earned an unqualified pass. W1's conductance is not a prediction, and W2's is more than 20 % off for 9 % of the whole set | None |
| Wave 2b, Level 2: the adjoint gradient | 1 | **"feasible. Level 2 may be planned"** | none | Level 2, for the wall's shape and its charge, in the default mode, `none`; a gradient costs an optimiser about 0.67 of a solve | Shown on one pore, in that mode, with affine elements; not shown: a curved or real wall, a free contour's rims, meshing within a loop | 6 |
| Wave 3, MD-2: bulk electrolyte MD | 4 | **"Colab is usable unattended (G0 passes), held by a kernel call at each poll"**. **"A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed"**. **"Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with unscaled ions: *not calibrated*"**. Wall: **"*distorts*"**. All *held by a kernel call at each poll* | none | Bulk boxes on rented GPUs under a supervisor; v1's fits stay NaCl's reference | Narrow classes: model M fails at 1 mol/kg only with 2 ns blocks, the wall *distorts* only with ions counted to about 0.8 nm | 10, 11 |
| *v1's own phases* | 1, 3 | As in their rows | none | Phase 9: `FR-47`'s state adjoint took no change to the kernel. Phase 11: its sweep supplies BD-1's blocked-pore tables | No atom's charge was differentiated | None |

### The author's rulings

The table's three bear on a verdict and change none; the others set up or confirm a spike.

- **Spike 5b, 23 December 2026: "Acceptable, plan a cost item".** A step of the coupled flux costs 2
  to 4 times v1's without stabilisation and about 6 times with the crosswind term. Wave 1 carries a
  work item to cut it.
- **Spike 5c, 23 December 2026: "Sound for planning".** Part II counts as sound for planning Wave 1.
- **Spike 2b, 23 December 2026: "W2, tolerant threshold".** Wave 2 plans its pre-filter with W2 on
  the terms of its row. Admission at 0.8 of the median, in place of the median, counts as tested
  once on cylinders not seen before. At the brief's approval the author had answered "Keep Spike 2's
  mark", so that admission stands outside the verdict.
- **Spike 5b, 22 December 2026: "Exact wall distance (Recommended)".** The spike's long pore uses
  the analytic wall distance, because the program's gate refuses it on coarse meshes.
- **Spike 1, 23 December 2026: "Confirm both".** The parent session's approval of the brief's marks
  and its reading of one diagnostic as holding stand.
- **Spike 4, 22 December 2026:** the brief approved, with Madrid-Transport as its model.
  **23 December: "Confirm all"** for the parent session's three rulings on how the runs are made,
  and **"Raise to 240 units"** for the budget.

The coupled flux's 2 to 4 times and the consistent model's about three times are both against v1's
step and do not multiply: by Spike 5b's report the coupled law takes about 1.2 to 1.4 times the
consistent model's step.

### Decisions open

Wave 1's plan decides 1 to 5, Wave 2b's 6, and Mode B's 11; for 7 to 10 the sources name no one.

1. **The gate's rule for a trace species at or near zero.** The step to no buffer aborts on an
   iterate at −2.5 × 10⁻⁹ of the salt, and converges without the gate. Spike 5c.
2. **A blend of the permittivity, a rounded rim or a mesh refined at the rims,** for the consistent
   model's rest. On a fifth mesh level the flow at rest reaches 2.63 times v1's; the blend removes
   the trend, and the other two are untested. Spike 5a.
3. **The reduction or reacting species, by buffer and pore.** In the case run their conserved fluxes
   lie 16 and 19 % apart. Spike 5c.
4. **The corrections' driver for more than one salt.** The driver is the one concentration that v1's
   fitted corrections read at each point: for one salt, the mean of its two ions' concentrations.
   Step 1 has to say what it is for a mixture; cost does not decide it. Spike 5c.
5. **The open route's range in charge, bias and pore.** The error grows with the bias and the
   charge: at a ratio of 0.2 with −8 e it passes 1 kT near +70 mV, by extrapolation. Spike 3.
6. **Level 2's extension of a displacement into the membrane, its step between meshes and its rim.**
   The extension moved the gradient by 0.17 %, and a sculpted rim needs a smoothing metric or a
   rounded rim. Spike 1.
7. **Whether a measured flow joins Rung 4.** The consistent model lowers the flow by 4 to 12 %, on
   one charged cylinder. On ClyA with its fixed charge the shift is unmeasured. The conductance and
   the transport number, which Rung 4 lists for ClyA-AS, move on the cylinder by less than 1 % and
   about 0.01. Spike 5a.
8. **Rung 5's bound on assembly.** Its session withdrew a suggested 3 times v1's step and kept 1.25
   times the step of v1 with its own dielectric forces switched on. Spike 5c.
9. **Whether v1's wall-distance field should hold on coarser walls,** a limit of v1 below. Spike 5b.
10. **The source of a viscosity and the friction's size.** Spike 4.
11. **A simulated wall's charges beside scaled ions** (Mode B), on a more protein-like wall.
    Spike 4.

### What no spike tested

- **Asked by the overview and not run.** Spike 4's pilot leaves out KCl, 2 M, Madrid-2019 in bulk, a
  salt solution's viscosity and a protein wall. The coupled flux ran neither across the
  permittivity's blend band nor in log-concentration variables, and no 3D mesh was solved.
- **Never run together.** Further species, the buffer and the adjoint ran on v1 alone in the mode
  `none`, and the references of Spikes 2, 2b and 3 on v1 alone, not on the consistent model or the
  coupled flux. The coupled flux's cost mark, T4, left out the streamline term alone.
- **Which builds on which.** Spikes 5b and 5c build on Spike 5a's model, and Spike 2b on Spike 2's.
  Spike 4 tested Spike 5b's friction.

## Spike 5a — the variational pair of v1's closures

**Verdict: "sound".**

**The question.** Can v1's fitted laws, its sterics and its permittivity fit be placed in one
free-energy structure on the kernel as it stands, so that the model rests at zero bias, at what cost
to the Newton solve and with what shift of the quantities v1 was validated on? Phase A of Wave 1
depends on it.

**What was done.** The prototype, C, is v1 with three changes: the Einstein relation exact on the
mobility, the permittivity's decrement in each ion's chemical potential, and a body force taken from
the composition alone. It ran beside v1 and its controls on a cylinder of radius 2 nm through a 6 nm
membrane with a wall charge of −0.05 C/m², in NaCl at 0.1 and 1 M. The cases are K1, with a sharp
wall, which Spikes 5b and 5c take over; K2, with the permittivity blended across the wall; K3,
uncharged between unequal reservoirs; and K4, the ClyA example. The *spread* is the root mean square
over the lumen's core of an ion's electrochemical potential less its reservoir value, in units of
RT. The *rest norm* is the norm of the velocity at zero bias. The marks, registered before any
solve, ask for a spread of at most 0.01 and a tenth of v1's (S1 on K1, S2 on K2); a rest norm that
falls with the mesh and is at most 3 times v1's (S3); two guards, on the size of rest and on the
pressure (G2, G3); and Newton iterations of at most 1.5 times v1's (N1). The check notes that commit
order cannot show that no mark was looked at earlier.

**The result.** **"sound"**: S1, S2, S3, G2, G3 and N1 hold.

- The spread of Na⁺ on K1 at 0.1 M falls from 0.32 in v1 to 0.022 with the Einstein relation exact
  alone, and to between 0.005 and 0.007 in C.
- C's rest norm is at most 1.79 times v1's on the brief's four mesh levels.
- C takes v1's Newton iterations: 45 at 0.1 M and 42 at 1 M.
- C keeps v1's current within 0.8 % and moves the transport number by about 0.01. It lowers the flow
  by 4 to 6 % at 0.1 M and by 12 % at 1 M.
- On K3, at zero applied bias, the diagonal law carries 24 % less salt flux than v1. Spike 5b gives
  the same loss at the reversal bias, as 21.9 %.

![S5a-1](figures/S5a-1.png)
> **S5a-1.** The rest norm of v1 and of the prototype C on case K1, against the wall's element size,
> with their ratio and the registered bound of 3. The four levels of the brief are registered; the
> fifth was run after the verdict and lies outside every mark.

![S5a-2](figures/S5a-2.png)
> **S5a-2.** The spread of the Na⁺ potential on case K1 against the wall's element size, for v1, for
> the control with the Einstein relation exact alone, and for C, with the registered ceiling of
> 0.01.

**What the independent check found.** The verdict stands, with four caveats. The checker recomputed
77 comparisons without the spike's scorer and solved a sample again.

1. **S3's factor of 3 depends on the mesh.** C's rest norm itself falls at every refinement. What
   rises is its ratio to v1's: at 0.1 M it is 1.79 on the brief's finest level and 2.63 on a fifth
   level that the checker added. The bound holds on the brief's meshes and would probably fail one
   or two levels finer.
2. **The cause is the decrement at the mouths' sharp rims.** At the finest wall size run, 99.7 % of
   the squared force out of equilibrium lies within 0.05 nm of a rim. K2's blend removes it. The
   spike's report had said that the flow at rest is not concentrated at the rims; that is true of
   the velocity and not of the force that drives it.
3. **The 24 % is a loss against v1, not against a measurement.** On K3 the total current also falls,
   by 4.4 %, so the report's remark that the diagonal law "leaves the conduction alone" holds for K1
   and not for K3.
4. **S1 tests the Einstein relation more sharply than the decrement.** C's spread is 20 to 30 % of
   the decrement's whole contribution by the check and 22 to 30 % by the report; the overview quotes
   neither. S2 is the stronger evidence.

The spike's session reproduced the fifth level. It estimated that a reduced-pressure form, which it
did not solve, would make the flow at rest 12 to 19 % smaller at 0.1 M and 5 to 6 times larger at
1 M. *Not checked:* K3, K4, the log branch, N1's path and every bias other than zero, which were
recomputed from stored records.

**Limits and caveats.**

- It covers one radius, one wall charge, one salt, NaCl, at two concentrations, and biases up to
  150 mV, with no stabilisation.
- No order of convergence is claimed, because the levels refine the wall alone.
- K4 is one point on a pore without its fixed charge, so the shift of the published ClyA flow is
  unmeasured.

**What it means for the replan.** These statements are the spike's report's.

- Wave 1 can plan the free-energy model on the kernel's mechanical pressure and present element
  pair. The reduced-pressure form is not needed for rest at the working mesh, where the flow at rest
  is at most 8 × 10⁻⁴ of the flow at +50 mV.
- At a sharp rim rest is limited by the decrement, not by the pressure's formulation. The report
  names two candidates, a blend of the permittivity across the wall and a finer mesh at the rims,
  and measured the first alone. After the check, in which refining the wall made the ratio worse, it
  says that the remedy to weigh first is the blend, or a rounded rim, which it did not try.
- The diagonal law is sound as a structure. A Phase A that stops at step 2 has to state its price:
  the salt flux above, and a flow 4 to 12 % below v1's.
- Rung 4 as written cannot settle the flow: for ClyA-AS it lists the conductance and the transport
  number, which hardly tell C from v1. A measured flow, or a quantity that follows it, would have to
  join the rung.

## Spike 5b — the coupled two-ion flux and its stabilisation

**Verdict: "stabilised per species".**

**The question.** Can a symmetric two-ion Onsager flux be assembled on the kernel as it stands, keep
the diagonal law's state of rest and Newton solve, and take a stabilised mode that vanishes with the
mesh and rescues an under-resolved double layer, at what cost to the Newton step? Step 3 of Phase A
in Wave 1 is conditional on it.

**What was done.** Three models ran: v1; C⁺, Spike 5a's diagonal law with each flux assembled once;
and S, which is C⁺ with the coupled law. S's friction between the ions is a stand-in taken from v1's
own fits. Three modes ran: `none`; `sl`, the streamline term alone; and `slcw`, streamline and
crosswind. The cases are Spike 5a's charged cylinder, K1; the same uncharged, with equal and with
unequal reservoirs; and P, a pore of radius 2 nm through 13 nm at 0.5 M. The registered marks:

- R1, rest; R2 and R3, the bulk's conduction and salt transport against v1's; N1, as in Spike 5a a
  bound on Newton's iterations, here of at most 1.5 times C⁺'s;
- T1: the bias that a mode adds to the current falls with the mesh and is at most 1.5 times v1's;
- T2: where v1 aborts under `none`, S converges under `slcw` in at most 1.5 times v1's iterations
  and 1.2 times C⁺'s;
- T4, this spike's mark on cost and not the GPU of Spike 4: a step of at most 2.5 times C⁺'s under
  `none` and 3 times under `slcw`.

The check records that S had run on K1, and not on P, when the scorer gained T1's uncertainties.

**The result.** **"stabilised per species"**: v1's per-species operators serve the coupled flux when
they are fed its own diffusivity and wind. R1, R2, R3, N1, T1, T2 and T4 hold.

- S rests as C⁺ does and takes its Newton path: 45 iterations at 0.1 M and 42 at 1 M.
- In a neutral bulk S returns v1's current within 7 × 10⁻⁵, and v1's salt flux at the reversal bias
  within 1 × 10⁻⁴, where C⁺ loses 21.9 %. Spike 5a's 24 % is the same loss at zero applied bias.
- T1: at the coarsest wall, 0.8 nm, S's bias under `sl` is 1.355 ± 0.091 times v1's.
- T2: at a wall size of 1.0 nm and −0.12 C/m² all three models abort under `none`. S converges in
  121 iterations under `slcw`, against v1's 86 and C⁺'s 122, and in 92 under `sl`.
- On K1 at 0.1 M and +50 mV S's current is 6.4 % above v1's, as surface conduction: a property of
  the stand-in friction.

![S5b-1](figures/S5b-1.png)
> **S5b-1.** The bias that the streamline term adds to the current on pore P, against the wall's
> element size, for v1, the diagonal law C⁺ and the coupled law S, with the disagreement of the two
> current routes as the uncertainty. Every solve took the exact wall distance.

![S5b-2](figures/S5b-2.png)
> **S5b-2.** Newton iterations on the path to three under-resolved configurations of pore P, for v1,
> C⁺ and S, under the streamline term alone and with the crosswind term; a stalled path is marked.
> The first configuration is the registered mark T2; the other two were run after the independent
> check and are exploratory.

![A5b-1](figures/A5b-1.png)
> **A5b-1.** Stabilisation rescue. The wall charge of pore P rises at a wall size of 1.0 nm, for the
> coupled law S without stabilisation and with the per-species streamline term, as far as each
> converges. An illustration solved for the report, not the spike's own data. The exact wall
> distance was supplied, and the rescued currents are not accurate: the mode buys convergence on
> such a mesh, not a result.

**What the independent check found.** The verdict and every mark stand. Three of the check's five
caveats follow.

1. **The rescue is one configuration, and `slcw` is erratic near its limit.** T2 counts Newton's
   iterations over the whole path on which the wall charge is raised. Over that path S takes 1.41
   times v1's, inside T2's bound of 1.5. On the last three solves, at the full charge, S takes 67
   iterations against v1's 41, a ratio of 1.63: the total hides the harder steps. C⁺ takes 67 too,
   so the excess is the diagonal law's. Two further configurations were run after the check and are
   exploratory. At a stronger charge, −0.16 C/m², all three models converge under `slcw`. At a
   coarser wall, 1.2 nm, S and v1 stall under `slcw`. Under `sl` all three converge at both. The
   streamline term alone is therefore the more robust rescue, for v1 as for S.
2. **The cost is a range.** The report first gave S's step as 1.66 and 1.92 times C⁺'s. Timed again
   alone on the machine it is about 1.2 to 1.4 times, and the first two numbers are withdrawn.
   Against v1's step S takes 2.1 to 3.7 times under `none` and 5.6 to 6.4 times under `slcw`. The
   diagonal law, which C⁺ already has, brings about two thirds of that excess; the report's first
   share, 39 to 88 %, is withdrawn.
3. **A manifest of P does not record the substituted wall distance,** which matters under `FR-25`.

*Not checked:* N1's path beyond +50 mV, K1 at 1 M away from rest, T1 at 0.2 nm and under `slcw` at
0.4 nm, and R1 at the third level, all recomputed from stored records; and the machine's load during
the timing runs, which is not recorded.

**Limits and caveats.**

- It tests the law's form and not its values: R2 and R3 compare S with v1, never with a measurement.
- It covers one radius for each pore, one 1:1 salt, biases up to 150 mV and the sharp wall alone. A
  salt with a negative fitted pair diffusivity is untested.
- P's results rest on an exact wall distance that the program does not have, so a user cannot reach
  this rescue today.
- The rescued currents are not accurate: the crosswind changes S's by 23 % from `sl`'s.
- Two caveats, two items not checked and one limit are left out here. They bear on the record and on
  no number or advice of this section, and [sources.md](sources.md) lists them.

**What it means for the replan.** These statements are the spike's report's; the qualification on
the streamline term is the check's, and the session agrees.

- The decision log's condition for step 3 is met on the spike's cases, and no composite
  stabilisation slot is needed. Step 3 can plan on `NUM-14`'s operators, with the streamline term as
  the rescue to rely on.
- The friction's size still needs measured data, and Rung 3 tests it inside a double layer.

**Rulings.**

- **22 December 2026, the author:** "Exact wall distance (Recommended)". Every solve on P takes the
  analytic distance to the pore wall, because the program's gate refuses P at the wall sizes that T1
  and T2 need.
- **23 December 2026, the author,** on a step's cost of 2 to 4 times v1's without stabilisation and
  about 6 times with the crosswind term: **"Acceptable, plan a cost item"**. Wave 1's plan carries a
  work item to cut the cost of assembly.

## Spike 5c — further species, the buffer's two equations and assembly

**Verdicts: Part I, "Scales". Part II, "Not sound, by the brief's rule"; after the check, "not
sound, as registered, on Q3 alone". Part III, "Bounded".** The author's ruling of 23 December 2026
on Part II: **"Sound for planning"**.

**The question.** The spike has three parts, each with a question of its own.

- **Part I.** What does a Newton step cost with a third and a fourth species? It feeds step 1 of
  Phase A.
- **Part II.** Is the buffer's reduction to total buffer and pH formulated soundly, and is the
  reaction fast enough in a pore of this length? It feeds step 2.
- **Part III.** What does the consistent model cost to assemble once it builds its own terms? It
  feeds Rung 5.

**What was done.** Parts I and II ran on Spike 5a's charged cylinder, the case K1, and Part III
there and on ClyA, all with no stabilisation.

*Part I* solved v1 with two species, A₂, and with further species of two kinds.

- A *tracer* is a dilute species that no correction reads. One and two tracers were added, A₃ and
  A₄. Buffer species are of this kind.
- An *ion of a mixture* takes Na⁺'s or Cl⁻'s fits and enters the corrections with the main salt. One
  and two were added, A₃ᵐ and A₄ᵐ. Step 1's further salts are of this kind.
- The *corrections' driver* is the one concentration that v1's fitted corrections read at each
  point. For one salt it is the mean of the two ions' concentrations. What it should be for more
  than one salt is an open point of step 1; the brief took half the sum of all the ions'
  concentrations.

The mark X1 bounds the step under the direct solver at 1.4 times A₂'s for one tracer and 1.8 for
two, and at 1.8 and 2.6 times for one and two ions of a mixture. X2 and X3 bound the split iterative
solver's iterations and its fields.

*Part II* solved the reduction for a Tris-like buffer at pH 7.5 and an acetate-like one at pH 4,
with a fixed wall charge and with one regulated by the local pH. It also solved four reacting
species, whose reactions carry one factor *s*: 0 is no reaction, 1 the published rate, and a large
*s* approaches the reduction. Its marks are Q1 to Q6.

- Q1, equilibrium at rest; Q2, a path in bias; Q4, the regulated wall; Q5, the cost.
- Q3, a path in the total buffer: convergence at totals of 10, 1, 0.1 and 0 mM. The brief also set a
  *gate*: a solve stops where the total falls below −10⁻¹² of the salt's concentration. The floor
  lets a reservoir hold no buffer and allows for rounding.
- Q6 asks the reacting species to agree with the reduction at an *s* of at least 10⁵.

The brief's rule makes the part *not sound* where Q3 fails.

*Part III* timed C⁺, the consistent model built to assemble each term once, against v1 and against
B, which is v1 with its own dielectric pair, on K1 and on ClyA's mesh. Y1 bounds its step at 1.25
times B's and Y2 at 3 times v1's.

**The result.**

*Part I: "Scales".* X1, X2 and X3 hold. Each ratio is a step's time over the two-ion step's, under
the direct solver.

| Further species | Working mesh | Finest mesh | X1's bound |
|---|---|---|---|
| One tracer | 1.24 | 1.26 | 1.4 |
| Two tracers | 1.49 | 1.56 | 1.8 |
| One ion of a mixture | 1.51 | 1.55 | 1.8 |
| Two ions of a mixture | 2.33 | 2.24 | 2.6 |

- A tracer costs about a quarter of a step, most of it in the linear solve. An ion of a mixture
  costs about half a step, in assembly, because every row reads every ion through the driver.
- The split solver's iterations do not grow: they average 42 to 43 for every model. Newton takes six
  iterations at each bias, for every model, mesh and solver.

*Part II: "Not sound, by the brief's rule"*; after the check, *"not sound, as registered, on Q3
alone"*. Q1, Q2, Q4, Q5 and Q6 hold, and Q3 fails at its last total alone.

- **Where Q3 fails.** Totals of 10, 1 and 0.1 mM converge in 6 iterations each. On the step from
  0.1 mM to a reservoir with no buffer, one Newton iterate takes the total to −2.5 × 10⁻⁹ of the
  salt, and the solve aborts on the gate. In a diagnosis run after the mark, with the gate replaced
  by a record, the step converges in 5 iterations, to a cold start's state.
- **What holds.** At rest the worst error in pH is 1.7 × 10⁻⁴, against a bound of 2 × 10⁻³. The
  regulated wall converges at each pH, and the reduction's step costs 1.11 times that of v1 with two
  tracers, against a bound of 1.3.
- **The reduction is the limit of the reacting species.** As *s* rises from 1 to 10⁶ the largest
  difference in a conserved flux falls from 19 % to 3 × 10⁻⁵. Each decade above an *s* of 10³ takes
  nearly a decade from the fluxes.
- **Equilibrium is not reached in the case tested:** 10 mM of the acetate-like buffer at pH 4 and
  ±100 mV in the 6 nm pore. At the published rate the conserved fluxes lie +19.0 % and −15.9 % from
  the reduction's, and within 1.4 % of no reaction at all. The pH along the axis lies up to 0.152
  from the reduction's. The whole current differs by 0.23 % at +100 mV.
- **The Tris-like buffer hides the question.** Its conserved fluxes at the published rate lie within
  1.2 × 10⁻⁴ of the reduction's, with or without a reaction. Its rate constant is assumed.
- **The reacting species are affordable.** They take six Newton iterations a step after a cold start
  of 18 to 20, and 1.4 to 1.6 times the step of v1 with two tracers.

*Part III: "Bounded".* Y1 and Y2 hold. Each ratio is of the time of one Newton step.

| Mesh | B over v1 | C⁺ over B, bound 1.25 | C⁺ over v1, bound 3 |
|---|---|---|---|
| K1, working | 2.67 | 1.01 | 2.70 |
| K1, finest | 2.72 | 0.99 | 2.70 |
| ClyA | 2.08 | 1.02 | 2.24 |

- A clean build costs what B costs. The cost is the drift from the permittivity's decrement, whose
  integrand reads the potential's second derivatives in each ion's row.
- The ratio to v1 falls on ClyA, because the linear solve costs every model the same and is a larger
  share of the step there.

![S5c-1](figures/S5c-1.png)
> **S5c-1.** The time of one Newton step against its reference, with each registered bound: with one
> and two tracers and one and two further ions against the two-ion step, under both solvers, and for
> the clean build of the consistent model against v1 and against v1 with its dielectric pair.

![S5c-2](figures/S5c-2.png)
> **S5c-2.** The pH along the axis of the 6 nm pore at +100 and −100 mV, with 10 mM of the
> acetate-like buffer at pH 4, for the reduction, for four reacting species at the published rate
> and for no reaction.

![A5c-1](figures/A5c-1.png)
> **A5c-1.** pH through the pore. The pH along the axis as the bias changes, for the reduction,
> which is the model judged, for the reacting species at the published rate and for no reaction. An
> illustration solved for the report, not the spike's own data.

**What the independent check found.** The check has seven caveats; six are given here under their
parts, and [sources.md](sources.md) lists the one left out.

*Part I* stands. X2 and X3 were not checked.

*Part II* stands as the outcome of the registered rule. The evidence puts the failure in where the
brief's gate sits and in the path to a total of exactly zero, not in the two equations.

- The abort reproduces. The gate reads each iterate, as production's gate does.
- A negative total is harmless to the equations, which are linear in it, and the state at zero is
  the state without buffer.
- The overshoot is not the reduction's. A charged tracer in v1's rows overshoots the same way, to
  −1.58 × 10⁻⁹; a neutral one stays within rounding. A charged species stepped to zero overshoots
  under Newton whatever the model. The checker tested K1 at +50 mV alone.
- Production's own gate is strict, so v1 cannot state a concentration of zero at all.
- **"Equilibrium is not reached" holds for the case run,** and not in general. Another acid, total,
  pH or pore needs its own solve.
- **The scan over membrane thickness does not show equilibrium being approached.** From 6 to 30 nm
  the gap in pH between the reacting species and the reduction falls by 0.067 at the published rate
  and by 0.066 with no reaction. The report's "a longer membrane helps slowly" is withdrawn. What
  remains at +100 mV and the published rate is a gap of 0.131 at 13 nm and of 0.085 at 30 nm, with
  conserved fluxes off by +9.6 and −14.2 % at 13 nm and by +3.9 and −9.6 % at 30 nm.
- **A plateau stays open.** At large *s* the gap in pH between the two models levels off near
  4 × 10⁻⁴, under Q6's bound of 2 × 10⁻³. Its cause is open: the session points to the mesh along
  the axis, which the third mesh level does not refine inside the membrane.
- **Two departures were unlisted.** A development run was made on Part II before that part's checks;
  the models did not change after it. And the reacting species' source terms had no check before the
  marks.

*Part III* stands, with a thin margin.

- **Y2's margin is thin:** the checker's median is 2.83 against 3, and its ratio of minima 3.04. A
  plan should count assembly at about three times v1's. For Rung 5 the session withdraws the bound
  of 3 that it had suggested, and keeps 1.25 times B's step.
- **Void timing sets were taken again,** and the repeat counts rose three times, not once as the
  report first said. No retake turned a verdict.

*Not checked:* Q4, the solver part of Q5, X2, X3, ClyA, the sources in the literature, and Q2's
acetate points at positive bias.

**Limits and caveats.**

- It covers one radius, one wall charge, one salt and biases up to 150 mV, with no stabilisation.
  ClyA was timed at one state, for Part III alone.
- It holds no unequal reservoirs, no polyprotic buffer and no comparison with a measured pH series.
- The thicker membranes of the scan ran on the working mesh, at positive bias, with the acetate-like
  buffer alone.
- One caveat, on how the timing sets are stored, is left out here; it bears on the record and on no
  result, and [sources.md](sources.md) lists it.

**What it means for the replan.** These statements are the spike's report's, except where one names
the check or the electrolyte note.

- **Step 1, from Part I.** Plan by the kind of species: about a quarter of a step for a dilute
  species that no correction reads, about half a step for one further ion of a salt, and a step 2.2
  to 2.3 times as long for a cation and an anion together. The driver's open point is not a point of
  cost, because any driver that reads every ion couples every row. A dilute species needs a scale of
  its own: v1's update test and damping do not see one far below the salt. The case and the
  corrections file cannot state any of it.
- **Step 2, from Part II.** The formulation passes every test of its physics. What failed is how a
  solve gets to exactly no buffer, and the plan carries a rule for the gate on a trace species at or
  near zero: the check suggests reading the converged state, or allowing an iterate a floor scaled
  to the last total.
- **The reduction or reacting species.** The choice has to be made by buffer and pore. The sources
  give a comparison for it and no threshold. By the electrolyte note's correction the reduction is
  the limit of a reaction that is fast against transit. It holds in the reservoirs and over lengths
  well beyond the reaction length; inside a short pore the species taken with no reaction are the
  nearer limit. The two bracket the truth, and a model at a finite rate lies between them. For the
  case run the check gives the scale: transit takes about 1 ns for H⁺ and 8 ns for the buffer's
  species, the reactions take 15 to 1,280 ns, and the reaction length is 7 to 9 nm, against a
  membrane of 6 nm. Another acid, total, pH or pore needs its own solve.
- **What an error in pH costs.** By the report's own estimate from the titration curve, which is not
  a solve, a regulated group changes by at most 0.58 of a charge for each unit of pH, so 0.15 is up
  to 0.09 of a charge.
- **The reacting species** are a candidate and not a fallback: once warm they converge at the
  published rate in as many iterations as the reduction. Their price is two more fields, the cold
  start above and a rate constant for each buffer, and as built they cannot state a reservoir
  without buffer.
- **Rung 5, from Part III.** Count assembly at about three times v1's, by the check. The step ratios
  time the residual's assembly, the Jacobian's and the linear solve, so the cell-Péclet diagnostic
  is not in them; it shows in the time of a whole run. Two costs are v1's own to remove: the
  cell-Péclet diagnostic, which was evaluated uncompiled and has since been fixed on `main`, and the
  decrement's drift, for which the decision log names a recovered field for the second derivatives.
  Y2 holds, so that remedy is not required.
- **`NUM-22`.** On this evidence further species do not wait for work on the preconditioner. No 3D
  mesh was solved, and in 2D the direct solver stays the faster.

**Rulings.**

- **23 December 2026, the author,** asked how Part II should count for the planning of Wave 1:
  **"Sound for planning"**. The registered verdict is unchanged. Wave 1's plan may take up the
  buffer's two equations, and it carries a rule for the gate on a trace species at or near zero.

## Spike 3 — the open pore's fields for BD-1

**Verdict: "Force: up to a ratio of 0.2, undecided at 0.3. Current: at no ratio".**

**The question.** BD-1 needs the force on an analyte at each axial position, and the current with
the analyte there, for every bias and analyte charge a user asks for. One blocked-pore solve, with
the analyte embedded, gives one position at one bias and one charge. Up to what ratio of the
analyte's radius to the pore's can both be had instead from the open pore's fields and one linear
Stokes solve for each position? The multiscale note guesses 0.3 and says that no source gives the
ratio. BD-1 in Wave 1 depends on it.

**What was done.** The reference is 360 blocked-pore solves of v1: a sphere at fifteen positions on
the axis, from −14 to +14 nm, of a cylinder of radius 4.5 nm through a 13 nm membrane, with a wall
charge of −0.02 C/m², in 0.3 M NaCl. The mouths are at ±6.5 nm. Five ratios were run, 0.1, 0.2, 0.3,
0.5 and 0.7, each in five *conditions* of bias and analyte charge: +50 mV with 0, −4 and −8 e, and
−4 e at +25 and at +100 mV. At 0.1 the condition with −8 e was left out. No other combination was
solved.

Four *routes* were compared with the reference. Each uses the open pore's solution and a unit Stokes
solve that gives the sphere's drag at each position. The labels are this spike's: its C1 and C2 are
routes, and not the marks that Spike 1 calls C1.

- **O1, the drift route to the force:** the drag times the sum of two averages over the volume that
  the sphere would occupy, the open pore's axial velocity and the sphere's free mobility times the
  open pore's axial field. The mobility is Henry's.
- **O2, the reciprocal route to the force:** O1 with its flow's part replaced by an integral of the
  open pore's body force over the fluid around the sphere. Its charge's part is O1's.
- **C1, for the current:** the lumen's resistance raised by the volume that the sphere excludes.
- **C2, the slice formula:** C1 with the added resistance multiplied by 3/2, the factor by which a
  small insulating sphere distorts a uniform field.

Three quantities are compared. The *landscape* is the energy found by integrating the force along
the axis from −14 nm, in kT. Its *step* is its change across the whole pore. The *blockade* is one
less the current over the open pore's. The marks were registered before any reference solve.

- **L1, the landscape.** In every condition a force route's landscape must lie within a mark of the
  reference's at every position. The mark is half the largest size of the reference's landscape in
  that condition, and never less than 0.5 kT or more than 1 kT. A nearly flat landscape therefore
  gets the strictest mark.
- **L2, the trends.** The route's step must have the reference's sign wherever the reference's step
  exceeds 0.5 kT in size. The route must also order the steps as the reference does, across the
  charges at +50 mV and across the biases at −4 e, wherever two of the reference's steps differ by
  more than 0.5 kT.
- **L3, the current.** A current route's blockade must lie within a fifth of the reference's where
  that exceeds 2 % of the open current, and within 0.4 % of the open current elsewhere, at every
  position at which the whole sphere lies inside the lumen. The mouths and the reservoirs are left
  out of the mark and reported apart.

A verdict is a *crossover* for each route, and it follows in three steps.

1. A measure of L1 within 0.1 kT of its mark is *undecided*, and L2 and L3 have bands of their own.
   A ratio fails where a measure fails outside its band, is undecided where none fails and one is
   undecided, and holds otherwise.
2. The crossover is the largest ratio at which the route holds, and holds at every smaller ratio.
3. Where a ratio is undecided the crossover is a range. Its lower end counts each undecided ratio as
   failing and its upper end as holding, and the plan takes the lower end.

The brief says what was seen before its marks were set. Its reviewer had solved the reference at the
centre of the lumen at the five ratios at +50 mV, and at a few positions at and beyond a mouth, and
had computed all four routes there. Those probes shaped L1's allowance, L3 and the route C2, whose
factor of 3/2 they suggested. No landscape of a route had been compared with the reference's.

**The result.** **"Force: up to a ratio of 0.2, undecided at 0.3. Current: at no ratio"**, in the
overview's words. The spike's report gives no class in words. It gives each route a crossover:

| Route | Crossover | The plan takes |
|---|---|---|
| O1 | 0.2 to 0.3 | 0.2 |
| O2 | 0.2 to 0.3 | 0.2 |
| C1 | none to 0.1 | none |
| C2 | none to 0.1 | none |

*The force.* The table gives, for O1, the largest difference of its landscape from the reference's,
in kT, with L1's mark for that condition. An entry without a word holds.

| Ratio | +50 mV, 0 e | +25 mV, −4 e | +50 mV, −4 e | +100 mV, −4 e | +50 mV, −8 e | The ratio |
|---|---|---|---|---|---|---|
| 0.1 | 0.000 of 0.50 | 0.192 of 0.95 | 0.383 of 1.00 | 0.761 of 1.00 | not run | holds |
| 0.2 | 0.007 of 1.00 | 0.107 of 0.50 | 0.213 of 0.98 | 0.425 of 1.00 | 0.735 of 1.00 | holds |
| 0.3 | 0.033 of 1.00 | 0.127 of 0.50 | 0.254 of 0.50 | **0.511 of 0.50, undecided** | 0.640 of 1.00 | undecided |
| 0.5 | 0.204 of 1.00 | 0.250 of 1.00 | 0.503 of 1.00 | 1.036 of 1.00, undecided | **1.225 of 0.84, fails** | fails |
| 0.7 | 0.618 of 1.00 | 0.482 of 1.00 | 0.978 of 1.00, undecided | **2.070 of 1.00, fails** | **2.546 of 1.00, fails** | fails |

- **O2 does no better.** It differs from O1 in the flow's part alone, and its states are O1's except
  in three entries at 0.5 and 0.7, where it is worse. At 0.3 its undecided measure is 0.525 kT.
- **At 0.3 one measure decides.** The reference's landscape there is almost flat, 0.61 kT at most,
  because the flow's part and the charge's nearly cancel. That sets the mark at its floor of 0.5 kT,
  and O1 stands 0.011 kT above it.
- **What fails is the charge's part.** The flow's part, which is the uncharged sphere's force, is
  right within 0.034 kT up to 0.3 and within 0.20 kT at 0.5. The charge's part is 6 to 10 % too
  large in its step up to 0.3, 20 % at 0.5 and 40 % at 0.7.
- **The error grows with the bias and the charge,** as the row at 0.2 shows: it is proportional to
  the bias.
- **The trends survive, and their sizes do not.** Every sign and every order that L2 reads holds,
  for both routes, at all five ratios. A trend with charge comes out 6 to 14 % too large up to 0.3,
  20 % at 0.5 and 41 % at 0.7.

*The current.*

- **C2 is right about the volume.** For the uncharged sphere at the centre it gives 1.33 % at 0.3
  and 6.75 % at 0.5, against the reference's 1.41 and 6.74 %. C1 gives 0.60 to 0.68 of the reference
  up to 0.5. Inside the lumen C2 holds for the uncharged sphere at every ratio.
- **Neither route knows the sphere's charge.** A charged sphere changes the current as no excluded
  volume describes: at 0.1 it raises the current on one side of the membrane and lowers it on the
  other. With −4 e at +50 mV this part is 0.21 to 0.33 % of the open current over the five ratios.
  Up to 0.3 it is proportional to the bias and hardly depends on the sphere's size, so it exceeds
  the volume's part at 0.1 and about equals it at 0.2 and +100 mV.
- **Why the crossover is "none to 0.1".** At 0.1 no measure of either route fails and a few are
  undecided, and at 0.2 both routes fail. The upper end says little: at 0.1 the reference's blockade
  never exceeds 0.49 %, so a route that predicts no blockade at all would also be undecided there.
- **Outside the mouths both routes give nothing.** They count only the part of the sphere inside the
  lumen. At 10 nm, beyond the mouth, the reference still shows a blockade of 2.7 % at 0.7 and of
  0.9 % at 0.5.

![S3-1](figures/S3-1.png)
> **S3-1.** The largest difference between each force route's energy landscape and the reference's,
> against the ratio, for each condition of bias and analyte charge, with the mark of each condition
> and its band of 0.1 kT.

![S3-2](figures/S3-2.png)
> **S3-2.** The current blockade against the sphere's axial position at the ratios 0.1 and 0.3, for
> the uncharged and the charged sphere at +50 mV: the blocked-pore reference, the excluded section
> C1 and the slice formula C2.

**What the independent check found.** The result stands. The spike's solves had skipped three of the
pipeline's gates, which the report did not say; run afterwards on all 76 meshes, they pass. The
pilot's halved meshes and its doubled reservoirs were not gated. The check has four caveats.

1. **0.3 is undecided because its mark is lower there, not because the error jumps.** O1's error at
   +100 mV and −4 e is larger at 0.1, at 0.76 kT, than at 0.2 and 0.3. "Small analytes are safe"
   does not follow. By the report's own scaling with the bias, O1 at 0.1 with −4 e passes 1 kT near
   +130 mV, and −8 e was never posed there.
2. **The ratio is mixed with the sphere's surface potential, its screening and the pore's length.**
   The pore's radius, the salt and the charge in elementary charges were fixed, so with −4 e a ratio
   of 0.1 is also a surface potential of −100 mV on the sphere, and 0.7 one of −3.9 mV. The error
   also accumulates along the lumen. The crossover of 0.2 belongs to this pore, salt and wall charge
   and to the biases and charges tested, and is not a size limit.
3. **The quoted errors of the charge's part are those of the step.** Point by point it is off by up
   to +16 % at 0.3, +45 % at 0.5 and +190 % at 0.7, the worst near the `cis` mouth. That matters
   where BD-1 uses the force itself and not the step.
4. **The charge's blockade is not odd in the position alone.** It also has an even part: 0.03 to
   0.36 % of the open current at the centre with −4 e over the five ratios, and 0.68 % at 0.7 with
   −8 e. A remedy that adds an odd term alone would not suffice.

The spike's session reproduced the four caveats from its own tables. It also withdrew one sentence
as too strong, that the current needs the blocked pore "at every ratio for a charged analyte":
inside the lumen C2 holds in every condition solved at 0.7. What stands is that no current route has
a crossover a plan can use, that both miss the charge's effect where it weighs most, at 0.1 to 0.3,
and that both miss the blockade outside the mouths at every ratio.

*Not checked:* 350 of the 360 reference solves on an independent mesh; the diagnostic route's
integral; four checks of the spike's, read and not run; and the forces against any experiment.

**Limits and caveats.**

- The result is provisional until Phase 11 validates the forces: both sides of the comparison are
  nanopnp's own model.
- The error grows in proportion to the bias and at least in proportion to the charge. By
  extrapolation, O1 at 0.2 with −8 e passes 1 kT near +70 mV; the brief solved −8 e at +50 mV alone.
- From −4 e to −8 e the routes overstate the change by 11 to 41 %, so a difference between two
  analytes does not cancel their error. The report gives the same fault twice: this figure is for
  −4 e to −8 e alone, and the 6 to 41 % of *The result* takes in every pair of charges.
- An error of 0.7 kT, the size at 0.2 with −8 e, is a factor of 2 in a dwell time.
- Bias and analyte charge were varied. The wall's charge was not, so a trend with pH is untested.
- The uncharged sphere was solved at +50 mV alone, so C2's result for it is known at that bias only.
- Two smaller points of the session's answer are left out here. Neither changes a reading or bears
  on the plan, and [sources.md](sources.md) lists them.

**What it means for the replan.** These statements are the spike's report's, from *What the result
means* and its section after the check; those on the force and the current are also the check's.

- **The force.** The open pore gives the flow's part widely, and the charge's part only for weakly
  charged analytes at low bias. The sources put no number on "weakly" or "low". They give the table
  above, and each bias taken alone, which is outside the verdict. At +25 mV O1's crossover is 0.7,
  with 0.2 and 0.3 untested by L1 because their landscapes are flat; at +50 mV it is 0.3; and at
  +100 mV it is 0.3 to 0.5, with 0.3 untested by L1. Only −4 e is judged at +25 and +100 mV. On this
  pore the force routes hold up to a ratio of 0.2. Above it the plan rests on blocked-pore tables,
  which Phase 11's sweep over positions supplies (`FR-22`). By the report the multiscale note's
  guess of 0.3 is close, and the plan should take 0.2.
- **The route.** O1 is the simpler and does as well, by the report.
- **The range.** A plan should bound the open route by the charge, the bias and the pore as well as
  by the ratio, and check it against blocked-pore solves for the pore it is used on.
- **The trends.** Signs and orders hold up to 0.7, so the open route serves trends more widely than
  its crossover suggests, within the limits above on their sizes and on pH.
- **A higher crossover.** The place to work is the charge's part. The report's diagnostic route,
  which takes the sphere's own cloud, is not by itself the answer: its step is within 1.2 % at 0.1
  and 26 % short at 0.7.
- **The current.** A charged analyte's blockade needs the blocked pore's current. For an uncharged
  sphere at +50 mV the slice formula with its factor of 3/2 holds at every ratio inside the lumen. A
  trace from either route would start every event late and end it early, because both vanish outside
  the mouths. C2's agreement at the centre is not independent evidence, because the probes there
  suggested its factor.

## Spike 2 — the 1D reduced model's ranking

**Verdict: "fail" on both ranges, "the whole set and the radii of 1 nm and above".**

**The question.** Does a 1D model, a radial Poisson–Boltzmann double layer with a Maxwell–Hall
access resistance at each mouth, rank cylindrical pore designs as 2D ePNP-NS ranks them, closely
enough that a Level 1 optimiser may discard candidates on it alone, and better than a one-line
*index* of the wall charge, the concentration and the radius does? The pre-filter of Level 1 in Wave
2 depends on it.

**What was done.** The reference is v1 on a full factorial of 450 uniformly charged cylinders at
+50 mV: NaCl from 0.01 to 1 M, radii from 0.5 to 5 nm, wall charges from −0.1 to +0.03 C/m², and
thicknesses of 4, 6 and 12 nm. Three observables are ranked: the conductance G over its bulk
Maxwell–Hall value, the cation's transport number and the electro-osmotic flow. Three variants of
the 1D model, V1 to V3 in capitals, were scored, and none was fitted. V1 takes properties at
infinite dilution, V2 the corrections file's bulk properties, and V3 also v1's local factors on the
mobility and the viscosity. Each puts each ion's lumen conductance in series with that ion's own
mouth resistance. A *cell* is one concentration and one radius, 15 designs, and it is *scored* where
the reference's values span at least five reference errors. The marks M1 to M6 were registered
before any reference solve. Spike 2b takes them over, and they are not the marks that Spike 1 gives
the same letters:

- M1: Spearman's ρ of G, pooled, of at least 0.90, with a median over cells of at least 0.80 and no
  cell below 0.50;
- M2 and M3: ρ of the transport number and of the flow, each with limits of its own; M3 enters no
  class;
- M4: a filter that keeps three tenths of the designs recalls the best tenth, with a mean recall of
  at least 0.90 and a regret of at most 0.05, on three of four *objectives*: the largest G, the
  largest transport number and, as the fourth, the largest transport number among the designs
  *admitted*, whose G is at least the median. The third, the largest flow, is reported and does not
  count. Spike 2b's section sets the fourth out in steps;
- M5: a pooled ρ at least 0.03 above the index's, on an interval that excludes zero;
- M6: a cost of at most 50 ms an evaluation.

A pass needs M1, M2, M4, M5 and M6. A pilot of 12 designs set the reference error at 1 % of G. The
check could not confirm from the repository that the marks ran once.

**The result.** **"fail"** on both ranges, **"the whole set and the radii of 1 nm and above"**. None
of V1, V2 and V3 reaches a passing class. V3 comes closest; a failed number is in bold.

| V3 | M1: pooled, median, lowest cell | M4, fourth objective: recall | M5 |
|---|---|---|---|
| The limit | 0.90, 0.80, 0.50 | 0.90 | +0.03 |
| The whole set | 0.938, 0.864, **0.093** | **0.76** | +0.163 |
| Radii of 1 nm and above | **0.874**, **0.705**, **0.093** | **0.80** | +0.138 |

- V3 ranks the transport number and the flow almost perfectly, with a pooled ρ of 0.996 and 0.997 on
  the whole set, and it costs 0.46 ms.
- 5 of its 28 scored cells fall under M1's floor of 0.50, all at radii of 3.5 and 5 nm.
- In a strongly charged pore at low salt most of the resistance sits at the two mouths, and V3 makes
  it up to 2.7 times too large. Charging a wide, short pore then lowers the predicted G.
- All 450 designs solved, and coverage is met on both ranges.

![S2-1](figures/S2-1.png)
> **S2-1.** Spearman's ρ of V3 against the 2D reference in each cell of concentration and radius,
> for the conductance over its bulk value, with the registered floor of 0.50 and the cells that are
> not scored.

![S2-2](figures/S2-2.png)
> **S2-2.** The conductance over its bulk value by V3 against the 2D reference's, on logarithmic
> axes, coloured by concentration, with the designs at the strongest wall charge marked.

![A2-1](figures/A2-1.png)
> **A2-1.** Ion cloud at the mouth. The counter-ion's concentration at a mouth as the wall charge
> rises at low salt, beside what each 1D model assumes there: bulk electrolyte in Spike 2's, and a
> raised concentration in Spike 2b's term W2. An illustration solved for the report, not the spikes'
> own data.

**What the independent check found.** The fail stands on both ranges. The checker's own models and
scorer reproduce every mark and class, and no error of the reference that it could find or simulate
brings V3 near passing M1. Four caveats follow.

1. **The failure is the mouth term's, and the report misnamed its cause.** Its name, "the access
   term of an uncharged pore", is withdrawn. V3 gives each ion a series of its own, with bulk
   electrolyte at the mouths, so a pore that carries Na⁺ alone gets 2.55 times the uncharged mouth
   resistance. The check calls this a fault of the brief. The session reads it as a choice that is
   right far from the pore and lacks the double layer's conduction close to the mouths; the check
   says that the counter-ion's cloud at the mouths supports that reading and does not prove it. The
   parent session takes the wording "a term that lacks the double layer's conduction near the
   mouths". Spike 2b's brief names a second fault of the same series: it sets the charge that the
   flow carries against each ion's mouths. Its W2 keeps a series for each ion, adds the mouths'
   conduction and takes the flow's charge out of the series.
2. **One series for the total current would have met every mark, which cannot carry a verdict:** it
   lies outside the brief and was tried after the reference was seen. Its M1 on the whole set is
   0.975, 0.907 and 0.629. It ranks better and predicts worse, with a G too high for 98 % of
   designs. The fail is therefore of the three variants that the brief defined, and not of 1D
   filters. Spike 2b registers this series as W1.
3. **The pilot understates the reference's reservoir error.** "A reference error of 1 %" is not a
   bound over the set: by an estimate, 35 designs lie beyond 1 % against an infinite reservoir, the
   worst at −2.75 %. No class changes. Spike 2b corrects its reference to an unbounded reservoir,
   and the 0.16 % that it then measures is the mesh's.
4. **The two ranges fail with different strength.** On the whole set V3 fails M1 on the floor alone,
   and M4. Above 1 nm it fails all three parts of M1, and M4.

The mechanism the check found is the counter-ion's cloud spilling out of the pore: on the axis at
the mouths Na⁺ is 20 to 29 times its bulk value at a radius of 1 nm, and 3 to 4 times at 5 nm. It
does not show that a published correction would repair the ranking. *Not checked:* any 2D solve of
the checker's in the failing cells at 0.03 and 0.3 M; the stored meshes and manifests, which are not
in the repository; the total-current variant on designs outside this set, and any published access
correction; and one paper, read in its abstract alone.

**Limits and caveats.**

- The verdict covers uniformly charged straight cylinders at +50 mV in NaCl. It says nothing about
  shaped pores, a charge that varies along the axis, or rectification.
- V3 carries no steric term and no local permittivity.
- The split into lumen and mouths is a diagnosis from three thicknesses, written after the scores
  were seen. It shows where V3's resistance is wrong, and not that a corrected access term would
  pass.
- M4's admission has a second reading, on G over its bulk value. V3's fourth objective then passes
  on the whole set and fails above 1 nm, and no class changes, because V3 fails M1 either way.
- One sentence of the report's limits, which its later section supersedes, is left out here;
  [sources.md](sources.md) lists it.

**What it means for the replan.** These statements are the spike's report's, with the ruling that
supersedes the first.

- Under the brief Wave 2 plans Level 1 without the 1D pre-filter. That consequence is superseded:
  Spike 2b tested two repaired terms, and by the author's ruling of 23 December 2026 Wave 2 plans
  the pre-filter with W2. The order of Level 1 before Level 2 is not affected.
- Spike 2b, the next section, is the second brief that the overview's row and this spike's session
  ask for.
- For the largest transport number in a cylinder no 1D model is needed: the one-line index ranks it
  with a pooled ρ of 0.98.
- For the largest G or flow alone V3 filters well, with a recall of at least 0.97. It fails in
  ranking wide pores and in constraints on G, which a design problem usually has.

## Spike 2b — two repaired mouth terms, on designs not yet seen

**Verdicts: W1, "pass", "and outside the ranges", on both ranges. W2, "pass", "and outside the
ranges", on the whole set, and "fail", "on M4's fourth objective", on radii of 1 nm and above. V3,
the control, "fail" on both ranges.** "The passes hold at the registered nominal reference error; at
the measured error W1 misses M1's floor and W2 misses M4."

**The question.** With one of two mouth terms registered in place of Spike 2's, does the 1D model
rank cylinders as 2D ePNP-NS ranks them, on designs whose reference no session has seen, closely
enough that Level 1 may discard candidates on it alone? It gates the same pre-filter of Wave 2.

**What was done.** By the brief, Spike 2 left two things wrong with the mouth term of V3, its best
variant, which is a series for each ion. It lacks the double layer's conduction near the mouths,
where the counter-ion's cloud spills out. And it sets the charge that the flow carries, which in a
wide pore is bulk salt, against each ion's mouths.

Two terms replace V3's mouth term, and V3 is scored again as a control.

- **W1, one series for the total current.** The lumen stands in one series with mouths that conduct
  as bulk electrolyte does, with both ions together. It is the series that Spike 2's check tried
  after the fact, and that Spike 2's session asked a second brief to register. Its transport number
  is V3's.
- **W2** keeps a series for each ion, adds the mouths' conduction and takes the flow's charge out of
  the series. For the conduction, each ion's concentration at a mouth is taken as the geometric mean
  of its mean in the lumen and its bulk value, so the mouths conduct the counter-ion better and the
  co-ion worse. The charge that the flow carries is treated as bulk salt moved through the mouths.

Both terms were chosen with Spike 2's 450 reference values in view, so on those designs their scores
are a fit and not a test. The reference is therefore new: 360 uniformly charged cylinders at +50 mV,
at 0.02, 0.06, 0.2 and 0.6 M, radii of 0.6 to 5 nm, wall charges of −0.1 to +0.02 C/m² and
thicknesses of 5, 8 and 12 nm. No concentration is one of Spike 2's, so every design is new; the
strongest charge and the widest pore, which carried Spike 2's failure, are kept. Every level lies at
or between levels that Spike 2 solved, so by the brief the set tests mainly that the terms' scores
are smooth between the levels already seen. The brief's reviewer had interpolated Spike 2's
reference onto the new designs and forecast the three outcomes: W1 passing on both ranges, V3
failing on both and W2 at the limit of M4. The reviewer had also solved 28 designs of the new set
and of the block in 2D, compared with no model. A *block* of 48 designs with a membrane of 20 nm or
a wall charge of −0.15 C/m², beyond Spike 2's ranges, is scored apart and tests more. The reference
is v1, as in Spike 2, and is corrected to an unbounded reservoir, ion by ion; every mark is also
scored against the uncorrected reference.

The marks M1 to M6, their limits and the two ranges are Spike 2's. A pass needs M1, M2, M4, M5 and
M6. Two rules decide the classes here.

*Which cells count for M1.*

1. A *cell* is one concentration and one radius: 15 designs.
2. The *reference error* of the conductance G in a cell is 1 % of the cell's median.
3. A cell is *scored* where its reference values span at least five reference errors. In a narrower
   cell the order of the designs could be the reference's own noise.
4. M1 asks a rank agreement ρ of G, over its bulk value, of at least 0.90 pooled and 0.80 in the
   median scored cell, and of at least 0.50 in every scored cell. That last limit is *M1's floor*.

*What M4's fourth objective asks.* M4 has four objectives, each read within one concentration: the
largest G over its bulk value, the largest transport number, the largest flow, which is reported and
does not count, and the largest transport number among the designs *admitted*. The fourth runs in
four steps.

1. The reference admits the designs whose G is at least the median of its own values. The *best* are
   the first tenth of those by transport number: five at each concentration on the whole set, 20 in
   all, and 12 at 1 nm and above.
2. The model admits on its own G and its own median, and *keeps* the first three tenths of what it
   admits, by its own transport number.
3. The *recall* is the number of kept designs that are best or *near-best*, over the number of the
   best, and is capped at 1. A near-best design is one the reference admits whose transport number
   is no more than one reference error, 0.005, below the last of the best.
4. M4 asks a mean recall over the concentrations of at least 0.90, which is 18 of 20 on the whole
   set, and a regret of at most 0.05.

The brief registered Spike 2's reference errors, 1 % of G and 0.005 of the transport number. These
are the *nominal* errors, and the brief says that the rule of five reference errors, as registered,
gives the verdict. It also fixed, outside the verdict, the fourth objective with a *tolerant
admission*: the model admits every design whose G is at least 0.8 of its own median. That level was
chosen with Spike 2's scores in view.

**The result.** The table gives each class in its registered words. "The passes hold at the
registered nominal reference error; at the measured error W1 misses M1's floor and W2 misses M4."

| Model and range | M1: pooled, median, lowest cell | M4, fourth objective: recall | Class |
|---|---|---|---|
| The limit | 0.90, 0.80, 0.50 | 0.90 | |
| W1, the whole set | 0.980, 0.898, 0.718 | 1.00 | **"pass"**, **"and outside the ranges"** |
| W1, 1 nm and above | 0.973, 0.868, 0.718 | 1.00 | **"pass"**, **"and outside the ranges"** |
| W2, the whole set | 0.991, 0.952, 0.854 | 0.90 | **"pass"**, **"and outside the ranges"** |
| W2, 1 nm and above | 0.992, 0.948, 0.854 | **0.75** | **"fail"**, **"on M4's fourth objective"** |
| V3, the control, both ranges | A lowest cell of **−0.146** | **0.80** and **0.75** | **"fail"** |

- **Each class is the same against the uncorrected reference.** The correction lowers G by a median
  of 0.36 % and by more than 1 % in 40 designs.
- **V3 fails again,** so the new set reproduces Spike 2's failure and the passes are evidence for
  the repair. Charging a pore from 0 to −0.1 C/m² raises G in 71 of the reference's 72 pores; V3
  lowers it in 28 of those, W2 in one and W1 in none.
- **Two cells are not scored:** at 0.6 M the cells at 4 and 5 nm span 4.09 and 3.13 nominal errors.
- **W2 sits on M4's limit on the whole set.** It keeps 17 of the 20 best designs and one near-best
  design, a recall of 0.90. At 1 nm and above it keeps 9 of 12. The designs it loses all carry
  −0.1 C/m² at 0.02 or 0.06 M, with a G just above the reference's median: within 14 % of it on the
  whole set and within 6 % at 1 nm and above. W2 puts them just below its own median, so a hard
  threshold drops them.
- **With the tolerant admission,** outside the verdict, W1 and W2 keep every best design on both
  ranges.
- **The block is resolved,** and W1 and W2 hold there. So does V3, so the block does not separate
  the terms from the control.
- **W2 predicts G, and W1 does not.** These errors enter no mark. On the whole set W2's G is more
  than 20 % off for 9 % of the designs, and its largest error is a factor of 1.68, at a radius of
  0.6 nm with a weak charge at low salt. At 1 nm and above it is more than 20 % off for 2 % of the
  designs, and in the block for none. On the transport number the 95th percentile of its error is
  0.051 on the whole set. W1's G is too high for all 360 designs, by a median of 15 % and by up to a
  factor of 2.1.

![S2b-1](figures/S2b-1.png)
> **S2b-1.** Spearman's ρ of W1, W2 and the control V3 against the 2D reference in each cell of
> concentration and radius, for the conductance over its bulk value, with the registered floor of
> 0.50. The two cells at 0.6 M and radii of 4 and 5 nm are not scored at the registered reference
> error; their values are shown apart.

![S2b-2](figures/S2b-2.png)
> **S2b-2.** The class of W1 and of W2 on each range, by the reference errors put in the scoring
> rule: the registered nominal errors, which give the verdict, and the errors the spike measured.

**What the independent check found.** Every class stands as registered, and all three passes rest on
the brief's nominal reference errors.

*The two reference errors.* The nominal errors are Spike 2's, whose reference was not corrected for
its finite reservoir: by an estimate, 35 of its designs lay beyond 1 % against an infinite
reservoir. This spike corrects the reference for the reservoir, and doubling the corrected reservoir
moved G by at most 0.05 % and the transport number by 0.00005 or less on the pilot. The mesh's error
is at most 0.16 % of G on two mesh ladders. The errors as measured are taken as 0.16 % and 0.0002.
The table gives the classes by the errors put in the same rules; its first row is the verdict.

| Errors in the rule, G and transport number | W1, the whole set | W1, 1 nm and above | W2, the whole set | W2, 1 nm and above |
|---|---|---|---|---|
| 1 %, 0.005, as registered | pass | pass | pass | fail, M4 at 0.75 |
| 0.16 %, 0.005 | fail, M1 at 0.454 | fail, M1 at 0.454 | pass | fail, M4 at 0.75 |
| 1 %, 0.0002 | pass | pass | fail, M4 at 0.85 | fail, M4 at 0.75 |
| 0.16 %, 0.0002, both as measured | fail, M1 at 0.454 | fail, M1 at 0.454 | fail, M4 at 0.85 | fail, M4 at 0.75 |

W1 fails through the error on G alone, at 0.627 % or less, and W2 fails on the whole set through the
tolerance on the transport number alone, below 0.0031.

*Which to believe.* The parent session's reading is in the check. The registered classes stand,
because the brief fixed the errors before any solve. The nominal error was there to keep a cell out
of the score where its spread could be the reference's own noise. This spike shows that the spread
in the two unscored cells is not noise, so those cells hold a real, if small, failure of W1 to rank.
The same holds for the tolerance that carries W2 over M4. Neither term has earned an unqualified
pass.

Five of the check's seven findings follow; [sources.md](sources.md) lists the two left out.

1. **At the measured error W1 fails M1 on both ranges,** through one cell. Scored, the two cells at
   0.6 M give W1 a ρ of 0.561 at 4 nm, above the floor, and of 0.454 at 5 nm, under it. The second
   stayed at 0.454 on a mesh 1.5 times finer. The differences that W1 misranks there are 3 to 4 % in
   all, and the reference resolves them. W2 has 0.74 and 0.64 in the same cells. The fault is
   systematic: on Spike 2's designs W1 gives 0.454 and 0.111 in the cells at 1 M and 3.5 and 5 nm,
   which were unscored there too.
2. **W2's pass on the whole set rests on the tolerance of 0.005 on the transport number.** Its
   eighteenth design is the near-best one, whose transport number lies 0.0031 below the last of the
   best. The report's "18 of the 20 best designs" is withdrawn. The designs it loses include the one
   of highest transport number at 0.02 M and at 0.06 M.
3. **Admission has a second reading,** on G over its bulk value, under which W2 would reach 1.00 on
   both ranges. The brief says G, so the session's reading is the brief's. Spike 2's section gives
   the same second reading for V3.
4. **The measured 0.16 % comes from two designs of the block, and neither mesh ladder is
   asymptotic.** It is a cautious bar: the estimate was widened by a factor of 3.
5. **"And outside the ranges" is narrow.** The block extends the thickness and the charge alone; its
   concentrations and radii lie inside the ranges.

The session accepted every finding and corrected the check on one point, rightly: the brief fixed
the level of 0.8 before any solve, so the 360 designs are one test of it. It added two things that
are its own and that the check has not verified. On Spike 2's designs W2 too is under M1's floor at
1 M and 5 nm, with ρ of 0.314, and V3 has 0.407, so none of the three ranks G there; that cell lies
above this spike's 0.6 M. In an exploratory scan, every admission level from 0.30 to 0.90 of W2's
median keeps all the best designs, and at 0.95 W2 keeps 19 of 20 and 9 of 12.

*Not checked:* the reference's physics, because the checker's solves use the same code; the stored
solutions, meshes and manifests, which are not in the repository; that the marks ran once; the mesh
ladders and the pilot, which were not solved again; the tables of the mouths' resistances,
re-derived at 0.02 M alone; and the figures.

**Limits and caveats.**

- The verdict covers uniformly charged straight cylinders in NaCl at +50 mV, within the set's
  ranges. It says nothing about a shaped pore, a charge that varies along the axis, charged membrane
  faces or rectification.
- The flow ranks poorly within wide cells at 0.02 M, with ρ of 0.26 to 0.46, though M3 passes. The
  three models share one flow.
- Two findings and five further points are left out here. None bears on which term to plan with or
  on its limits, and [sources.md](sources.md) lists them.

**What it means for the replan.** These statements are the brief's and the spike's report's, except
where one names the check or the parent session.

- **The brief's table names two models.** It gives W2 on the whole set and W1 on radii of 1 nm and
  above, for nested ranges, and does not say which a planner should take. The author has chosen,
  under *Rulings*.
- **Why W2, though it fails where W1 passes.** By the parent session's reading in the check, as
  corrected on 23 December 2026, W2 is the better model for the conductance: it ranks G over its
  bulk value better pooled, in the median cell and in the lowest scored cell, and it predicts G
  where W1 does not. On the other marks W1 leads or ties. At the hard threshold its recall is 1.00
  on both ranges, where W2 has its one failed mark. It ranks the transport number better by 0.001 to
  0.004, with both models far above the limits, and it costs 0.74 ms against 0.80 ms, for a limit of
  50 ms. The two rank the flow alike. W2's one failure has a known mechanism, a hard threshold at
  the median, and the brief registered the remedy outside the verdict: admission at 0.8 of the
  median, which kept every best design here.
- **No hard threshold on a conductance is put on W2:** it drops strongly charged pores just above
  the threshold, the best design at 0.02 and at 0.06 M among them.
- **A value needs a stated tolerance.** No mark tests a model's values, so by the brief a constraint
  on a value is filtered with a tolerance drawn from the errors the report gives, or not at all. For
  W2 those are the errors above: on the whole set, a G within 20 % for all but 9 % of the designs,
  with a worst factor of 1.68, and an error of 0.051 on the transport number at the 95th percentile;
  at 1 nm and above, a G within 20 % for 98 % of the designs, by the check.
- **For the largest transport number alone** the one-line index loses nothing, as in Spike 2.
- **A shaped-pore comparison remains the condition for more.**

**Rulings.**

- **23 December 2026, the author,** at the brief's approval, on M4's fourth objective: "Keep Spike
  2's mark". The tolerant admission therefore stands outside the verdict.
- **23 December 2026, the author,** asked which 1D term Wave 2 should plan its pre-filter with:
  **"W2, tolerant threshold"**. It is the second answer of that day, given after an error in the
  first question was corrected. It has four terms.
  1. The registered classes are unchanged.
  2. Wave 2 plans the pre-filter with W2, for ranking and for a value with a stated tolerance, and
     puts no hard threshold on a conductance.
  3. Admission at 0.8 of the median counts as tested once on cylinders not seen before.
  4. The plan records the limits, which are uniformly charged cylinders and concentrations up to
     0.6 M, and a new check when the filter first meets shaped pores.

## Spike 1 — the adjoint gradient for shape and charge

**Verdict: "feasible. Level 2 may be planned".**

**The question.** Can one adjoint solve at a converged state of v1 give the exact derivative of a
quantity with respect to the wall's shape and to the fixed charge's parameters, on the kernel as it
stands, and does that derivative follow the pore when it is meshed afresh?

**What was done.** The base is Spike 5a's cylinder, of radius 2 nm through a 6 nm membrane with a
wall charge of −0.05 C/m², with a ring of fixed charge added in the membrane. It ran in the mode
`none` at three states: NaCl at 0.1 M at +100 and −100 mV, and at 1 M at +100 mV. Five shape
parameters, among them the radius and the membrane's thickness, and six charge parameters of the
wall and the ring were differentiated. A gradient is one transposed solve of the state and one
transposed pass through the wall-distance chain. The marks ask that:

- A1: the adjoint equals the tangent. These labels are this spike's: other spikes use C1, S1, M1, N1
  and K1 differently;
- C1, for charge, and S1, for shape: the Taylor remainder falls at an order of at least 1.9, and the
  gradient's error is at most 10⁻⁶;
- G1: every gate passes on the deformed meshes;
- N1, a control: with the distance chain left out, the gradient must be wrong by at least 10⁻³;
- E1 and E2: a deposited charge is carried with the material;
- M1: the gradient lies within 2 % of the slope through 9 freshly meshed pores;
- K1: a gradient costs at most one solve.

One diagnostic outside the marks matters to the record. D2 asks that a smoothed variant of the
distance chain satisfy the identity between its tangent and its transposed pass to 10⁻¹⁰. The check
records that the session added two measures of D2 after it had seen the first one's number.

**The result.** **"feasible. Level 2 may be planned"**: A1, C1, S1, G1, N1 and M1 hold, as do E1, E2
and K1.

- Over the 117 combinations of state, direction and quantity, the worst gradient error against a
  central difference is 1.0 × 10⁻⁷.
- M1: the adjoint's gradient of the current lies 0.019 % from the fitted slope along the radius and
  0.16 % along the thickness.
- K1: one gradient of the current in all 11 parameters costs 0.40 of one solve.
- N1: without the distance chain the gradient of the current along the radius is wrong by 2.1 × 10⁻²
  at 0.1 M, so the control fails as it should.

![S1-1](figures/S1-1.png)
> **S1-1.** The error of the adjoint gradient against a central difference for every direction,
> state and quantity of the marks C1 and S1, on a logarithmic axis, with the registered bound of
> 10⁻⁶.

![S1-2](figures/S1-2.png)
> **S1-2.** The current through freshly meshed pores, nine for the radius and nine for the
> membrane's thickness, 17 in all with the base shared, with M1's quadratic fit and the adjoint's
> tangent at the base.

![A1-1](figures/A1-1.png)
> **A1-1.** Sensitivity along the wall. The adjoint gradient of the current with respect to the
> wall's normal displacement and to its charge, along the wall, as the bias changes. An illustration
> solved for the report, not the spike's own data. At the rims the nodal gradient is the mesh's as
> much as the pore's.

**What the independent check found.** *Feasible* stands, with no qualifier and with caveats of
scope. The adjoint that the brief's reviewer had built beforehand agrees with the session's for all
11 parameters at two states to 1.4 × 10⁻¹². By the session's first measure D2 read 1.02 × 10⁻¹⁰,
just over its 10⁻¹⁰; by the two added measures it read 7.8 × 10⁻¹⁴ and 2.0 × 10⁻¹⁴. The session
judged D2 to hold and kept both readings. The brief names no normalisation, and the parent session
reads D2 as holding. Four of its six caveats follow; the first is under *Limits and caveats*, and
one, on a sentence of the record, is left out.

1. **M1 covers less than its name.** It compares the radius and the thickness with fresh meshes at
   one state; the other three shapes were never compared with one. Along the thickness the 0.16 %
   flatters: a cubic fit gives 0.57 % for the current and 0.96 % for the flow, so M1 resolves it to
   about 1 %.
2. **The cost depends on the solve it is set against.** Against the same solve started undamped the
   ratio is 0.67, good to about a tenth: the number for an optimiser's budget.
3. **C1's worst error is taken against a floor on the gradient's size,** used where the central
   difference is smaller. Against the derivative itself it is 2.2 × 10⁻⁷, which passes.
4. **`FR-47`.** The identity between adjoint and tangent was run along the wall's charge and the
   radius alone, and no atom's charge was differentiated.

*Not checked:* the state at −100 mV by the checker's own differences; five parameters alone; two
checks and a control, read and not run again; and every measure reported outside the verdict, the
wall's sensitivity and the second extension among them.

**Limits and caveats.** The result is shown on one pore, in the mode `none`, with affine elements.
It does not show that Level 2 works, and says nothing about:

- a curved wall or a real pore's;
- a stabilised mode, or the log-concentration branch;
- an active clamp that carries weight: only the distance's cap at 3 nm was active;
- a free contour, whose gradient would have to be independent of the mesh: the two rim nodes alone
  hold 7 to 34 % of the shape derivative here, and the stretch of wall within 0.5 nm of a rim about
  half at 0.1 M; at 1 M that stretch holds 31 % for the current and 67 % for the flow;
- a carried charge's gradient that is independent of the extension: it moved by 0.17 % here;
- the transfer of a state to another mesh, meshing afresh within a loop, or an optimiser.

**What it means for the replan.** These statements are the spike's report's.

- Wave 2b may be planned, for the wall's shape and for its charge, in the default mode.
- It inherits three questions: the extension, once a charge is carried; the step between meshes,
  whose gates have to read the moved mesh; and the rim: the wall within 0.5 nm of a rim is 17 % of
  its length and holds about half of the shape sensitivity at 0.1 M, and a sculpted rim needs a
  smoothing metric or a rounded rim.
- The state's adjoint is the one `FR-47` needs in Phase 9, and it took no change to the kernel.

**Rulings.**

- **22 and 23 December 2026, the parent session,** under the author's delegation: the brief
  approved, and D2 read as holding.
- **23 December 2026, the author,** on those two decisions: **"Confirm both"**.

## Spike 4 — bulk electrolyte MD on rented GPUs

**Verdict, in four statements,** each after the first *held by a kernel call at each poll*:

- the executor: **"Colab is usable unattended (G0 passes), held by a kernel call at each poll"**;
- the cost: **"A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share:
  *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark
  failed"**;
- the calibration: **"Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with
  unscaled ions: *not calibrated*"**;
- the wall: **"*distorts*"**.

**The question.** The brief asks four things of a pilot on NaCl at 0.1 and 1 mol/kg. Can a cloud
session run molecular dynamics unattended on rented GPUs for runs of hours? How long a trajectory
does each bulk property need for a stated standard error? Which of two force fields returns the bulk
properties that v1's corrections file was fitted to? How far does a double layer at a charged wall
change when scaled-charge ions meet unscaled wall charges? It gates Wave 3.

**What was done.** Each model ran five replicas of 40 ns at each concentration. Model M's ions carry
0.75 of a charge and model O's a whole one. A slab with a lattice of point charges on its faces, at
−0.05 C/m², ran under model M in three variants, whose labels are not Spike 2b's: W1, with 18 whole
charges on a face; W2′, with the same face charge in 24 sites of 0.75; and W2, with 18 sites of
0.75. Every production run was on an L4, a faster GPU than the T4 in whose hours the costs are
counted. The registered marks are these.

- **G0, the plumbing:** a run of 2 hours survives, restarts and is retrieved, and a watchdog
  releases a silent runtime. Where one check fails, the verdict is *Colab not usable unattended*.
- **G1 and G2, the set-up** of each model on pure water and of one model on the salt. A model that
  fails is void.
- **The cost:** the T4-hours that bring each property to a target standard error, classed as *cheap*
  at 50 or less, *rentable* up to 500 and *cluster* above, for the worse of the two models. A *state
  point* is both diffusivities, the conductivity, the transport number and the permittivity at one
  concentration. The *friction share* is what Spike 5b's law takes from v1's fits.
- **The calibration** against v1's corrections file, in bands: 0.5 % for the density and 10 % for
  each ion's diffusivity; for the conductivity, 10 % at 1 mol/kg and 15 % at 0.1 mol/kg; for the
  transport number, 0.04 at 1 mol/kg and 0.05 at 0.1 mol/kg; and 10 % for the permittivity, at
  0.1 mol/kg alone. With two standard errors either way, a value *holds* wholly inside its band,
  *fails* wholly outside it and is *undecided* across its edge.
- **The wall:** *distorts*, *does not distort at this charge* or *undecided*, on a threshold of
  0.15 for the *distortion*: how much more of its face's charge W1's nearby ions compensate than
  W2′'s do, over W2′'s share.

**The result.**

- **The executor.** Without a kernel call, two runtimes of two were lost. With one at each poll none
  was lost in 50.6 hours. The account gets one GPU runtime at a time.
- **The set-up.** Neither model fails G1, and model M, the one that G2 tests, passes it. Its water's
  viscosity, from OpenMM's stress tensor, came out 19 % low against the model's published value, for
  a band of 15 % and a cause not known.
- **The cost,** in T4-hours:

| Models M / O | 1 mol/kg | 0.1 mol/kg |
|---|---|---|
| A state point | 10.5 / 10.0 | 60 / 72 |
| The friction share | 42 / 25 | 178 / 192 |

- The transport number decides every state point's cost. The averaging blocks alone fix a cost to
  between 0.77 and 1.35 of its value at 95 %, so the friction's class at 1 mol/kg, at 32 to 57
  hours, is not certain.
- On the 8 nm box one job made 72 ns a day on the T4, 165 on the L4 and 233 on the A100. Google
  refused a G4, which is not timed.
- **The calibration.** Model M gets the conductivity right to 3 % and the split between the ions
  wrong. That conductivity is scored with whole charges, as the brief says; with the charges as
  simulated it is 4.62 ± 0.14 S/m at 1 mol/kg, for a target of 8.41. Model O is too slow. Density
  and transport number stand with their targets, the rest as differences:

| | M, 1 mol/kg | O, 1 mol/kg | M, 0.1 mol/kg | O, 0.1 mol/kg |
|---|---|---|---|---|
| Density, kg/m³ | 1033.4 for 1035.8, holds | 1032.7 for 1035.8, holds | 1001.2 for 1001.0, holds | 1000.7 for 1001.0, holds |
| `D` of Na⁺ | +7 %, holds | −26 %, **fails** | +13 %, **fails** | −21 %, **fails** |
| `D` of Cl⁻ | −10 %, undecided | −21 %, **fails** | −10 %, undecided | −11 %, undecided |
| Conductivity | −3 %, holds | −32 %, **fails** | −3 %, holds | −17 %, undecided |
| Transport number of Na⁺ | 0.432 for 0.366, **fails** | 0.332 for 0.366, undecided | 0.450 for 0.385, undecided | 0.340 for 0.385, undecided |
| Permittivity | no mark | no mark | −25 %, fails | −1 %, holds |

- **The wall.** The ions within 0.575 nm compensate 0.846 of the face's charge at W1, 0.638 at W2′
  and 0.587 at W2. The distortion is 0.326 ± 0.012: a third more at whole charges. The distance is
  the first minimum of W2′'s profile of Na⁺, by the brief's rule.
- **The friction share** at 1 mol/kg is 0.097 ± 0.047 in model M and 0.251 ± 0.036 in model O, where
  v1's fits give 0.255; at 0.1 mol/kg, 0.072 ± 0.055 and 0.112 ± 0.057 for 0.125.

![S4-1](figures/S4-1.png)
> **S4-1.** Each bulk property of the two models at the two concentrations, as its difference from
> v1's corrections file over the band registered for it, with two standard errors.

![S4-2](figures/S4-2.png)
> **S4-2.** The T4-hours that a state point and the friction share need, for each model and
> concentration, against the limits of the classes *cheap* and *rentable*.

![S4-3](figures/S4-3.png)
> **S4-3.** The share of its face's charge that the nearby ions compensate at the three walls, and
> the distortion against the distance to which the ions are counted, with the registered 0.575 nm
> marked. The distortion at every other distance was read after the result.

**What the independent check found.** Every registered mark and class stands, and no number of the
analysis is wrong. Ten findings qualify the spike's report, which has since been corrected on each
of them; no mark or class changed.

1. **Model M's transport number at 1 mol/kg fails only with the registered blocks of 2 ns.** After
   two standard errors it is 0.042 off, for a band of 0.040. With blocks of 4 to 40 ns that is 0.029
   to 0.038, and the mark reads *undecided*. *Not calibrated* then rests on `D` of Na⁺ at
   0.1 mol/kg, which fails at blocks of up to 20 ns. With each replica of 40 ns as one block both
   read *undecided*, and so would the class. With the scatter between replicas for the error, the
   transport number fails more firmly and `D` of Na⁺ reads *undecided*. Over lags of 5 to 50 ps,
   read after the result, the first is 0.429 ± 0.004, which fails clearly: the failure is probably
   real.
2. **The wall's class depends on how far from the wall the ions are counted.** By the same rule it
   reads *distorts* up to 0.80 nm, *undecided* from 0.85 nm and *does not distort at this charge* at
   1.0 nm. The 0.575 nm was fixed before the result.
3. **The third more is against W2′,** the same face charge in more sites. Against W2, whose own
   charges are scaled by 0.75, W1's share is 44 % higher, and the ionic charge within 0.575 nm is
   1.92 times as large.
4. **"Mode B must not put scaled ions against an unscaled wall" was too strong,** and is withdrawn.
   The spike shows that the two walls differ by a third in the first two ion layers, and not which
   is nearer to a real wall. That the ions are bound to the sites is inferred from their distance
   alone.
5. **When the two runtimes were lost is known loosely:** the first 18.7 to 63.6 minutes after its
   last call, the second 18.8 to 36.6. That the kernel call helps rests on one controlled pair of
   runs.
6. **Polling every 12 minutes is not evidenced in the repository.** The spike's own calls lie about
   100 minutes apart, and the second session's log was not committed. "Usable unattended" also
   needed that session and five scheduled tasks.
7. **The errors at 0.1 mol/kg are probably somewhat small.** The variance between replicas is 1.68
   times the blocks', with a probability of 0.006 by chance, and longer blocks do not explain it. At
   that factor the two costs there are 120 and 320 T4-hours, still *rentable*.
8. **The friction is known loosely.** At 1 mol/kg two standard errors span 0.00 to 0.19 in model M
   and 0.18 to 0.32 in model O. At 0.1 mol/kg neither model resolves it from zero in the registered
   window; over lags of 5 to 50 ps, read after the result, both do.
9. **The small dilute box is biased in one test of three:** its `D` of Cl⁻ is 2.5 % above an 8 nm
   box's, which could be chance in about one spike in seven. The box correction would have to be
   87 % too large to explain it.
10. **The cost is right, with notes.** Its speeds are from timings of 60 seconds on a T4, where no
    production ran; on the L4, production at 0.1 mol/kg ran about 5 % below its timing. The state
    point's range at 0.1 mol/kg begins at 55 T4-hours, close above the limit of 50.

*Not checked:* the simulations themselves, because no trajectory was kept; the pair terms and the
published values against their papers; the cause of the viscosity's 19 % and of the two lost
runtimes; the second session's polls, the author's readings of the balance and Google's last list of
runtimes, none of which is in the repository; and whether each analysis ran once. Three of the
check's smaller points are left out, and [sources.md](sources.md) lists them.

**Limits and caveats.**

- That a state point of another salt of small ions costs about the same, at 0.1 to 1 mol/kg, is an
  inference from two models whose lengths for it differ, at the same concentration, by at most 1.3
  times. KCl, mixtures, other temperatures and anything above 1 mol/kg were not run, and below
  0.1 mol/kg the class is not known.
- The 8 nm box ran once, for 20 ns, so its errors hold no scatter between replicas.
- The wall is a lattice of point charges, at one charge and under model M alone. It indicates the
  size of the effect and does not measure it for a protein's wall.
- A salt solution's viscosity was not measured, and water's is not trusted.

**What it means for the replan.**

- **Bulk boxes on rented GPUs, MD-2's Mode A,** need a supervisor that runs code in the kernel at
  each poll, from a process that outlives the session. A state point for one model at both
  concentrations takes 85 to 98 compute units. Runs long enough for the friction share take about
  260 in all for one model, or 280 by the worse at each concentration, and give the state points
  with it.
- **Neither force field replaces measured bulk data** at the 10 % level, so v1's fitted corrections
  stay the reference for NaCl. Model M's failure is narrow, and model O's is clear.
- **The wall.** A plan for Mode B, the simulated pores, should test the wall's charges with the
  ions' scaling on a wall closer to a protein before it fixes either.
- **The viscosity** is not to be taken from OpenMM's stress tensor until the 19 % is explained.
- **Spike 5b's friction** is supported in sign at 1 mol/kg by model O, and neither model fixes its
  size at this cost.

**Rulings.**

- **22 December 2026, the author,** at the approval: the scaled-charge model is Madrid-Transport,
  and the budget is 110 T4-hours.
- **Ruling 1, 23 December 2026, the parent session,** under the author's delegation: a third
  survival try is allowed, held by a call to the kernel at each poll, and every later verdict then
  carries the words *held by a kernel call at each poll*.
- **Ruling 2, 23 December 2026, the parent session,** under the same delegation: production runs on
  one GPU at a time, of the faster type where it passes a registered gate of speed, and a separate
  small session polls the runtime.
- **Ruling 3, 23 December 2026, the parent session,** under the same delegation: production may
  start, and the GPU's unit rate is measured and not assumed.
- **Ruling 4, 23 December 2026, the author:** "Confirm all" for rulings 1 to 3, and "Raise to 240
  units" for the budget.

## What the spikes found beside their questions

- **Faults of v1, fixed on `main` by pull requests 1031 to 1033:** a seam at a pore's mouth named as
  an electrode; an uncompiled cell-Péclet diagnostic; an uncaught error for a species missing from
  the corrections file.
- **Limits of v1 that stand.** The wall-distance gate refuses `epnp-ns` with its wall corrections on
  a coarse mesh of Spike 5b's pore. v1's gate cannot state a concentration of zero. v1's update test
  and damping do not see a species far below the salt.
- **Corrections to the notes.** The electrolyte note's correction of 23 December 2026: the reduction
  is the limit of a reaction that is fast against transit, which the case run, in a 6 nm pore, does
  not reach. The multiscale note guessed a ratio of 0.3 for the open route; Spike 3's report takes
  0.2.

## How the spikes were run

Each spike ran from a brief whose marks were registered before any solve, in a session of its own on
a branch of its own. A fresh reviewer read each brief's draft twice before its approval, and the
brief was not edited afterwards: a departure is in the spike's report or in a dated ruling. The
executor was a separate cloud session on Opus 5.6 at `xhigh` effort. Its checks and pilots were to
be committed before a mark was measured, each mark was to be measured once, and every solve ran on
one thread. Spike 5c took void timing sets again after their marks had been seen, and no retake
turned a verdict. No session changed `tests/`, `data/`, `specification/` or `knowledge/`, and the
one patch to `src/`, Spike 1's own repair of the seam for its solves, stayed on that spike's branch.
The fault was fixed on `main` separately, by pull request 1033.

The parent session then had each result checked by a fresh agent on Opus 5.6 at high effort, in a
worktree of its own, told to try to break the result. It recorded the check in the spike's
`check.md`. The spike's session answered in a dated section of its report, *After the independent
check*, which changed no mark and no stored result. The overview lists an outcome only after that
check.

| Spike | Budget | Used by the session | Used by the check |
|---|---|---|---|
| 5a | 24 core-hours | About 3.6 | About 1.1 |
| 5b | 24 core-hours | About 3.5, and about 0.4 after the check | About 1 |
| 5c | 24 core-hours | 10.0 | Under 2 |
| 3 | 30 core-hours | About 11.4 | About 1 |
| 1 | 8 core-hours | 1.56 | About 0.8 |
| 2 | 16 core-hours | 22.1 | About 2 |
| 2b | 12 core-hours | 7.00 | About 0.8 |
| 4 | 110 T4-hours at the approval; 132 compute units by rulings 2 and 3; 240 by ruling 4 | 139.1 compute units; 78.2 T4-hours, as the brief counts an L4's hours | No molecular dynamics |

Spike 4's budget is in hours of a T4, a GPU, which ruling 2 counts in compute units at the T4's
rate. Spike 2 exceeded its budget. Its report says that the user approved about 20 core-hours and
then 23, which the check could not confirm from the repository.

## Where everything is

Each spike's files are in `docs/plans/sessions/future-directions/spikes/<folder>/`. The report and
the results are on the spike's branch at the commit below. The brief, `check.md` and the rulings are
on this branch. Spike 2b's `check.md` and the report-out's `ruling-1.md` are on
`claude/festive-allen-gqh2w1` at `3c4d132`, its `ruling-2.md` and `ruling-3.md` at `2125b12` and
`5611c7b`, and Spike 4's `check.md` at `5c3efe9`.

| Spike | Folder | Branch and commit | Open first |
|---|---|---|---|
| 5a | `spike-5a-consistent-pair` | `claude/spike-5a-consistent-pair` at `b7869d9` | `report.md`; `results/marks.csv`; `results/after-check.csv` |
| 5b | `spike-5b-coupled-flux` | `claude/spike-5b-coupled-flux` at `08427d0` | `report.md`; `results/marks.csv`; `results/after-check-rescue.csv`; `ruling-1.md` |
| 5c | `spike-5c-species-buffer-cost` | `claude/spike-5c-species-buffer-cost` at `542fe70` | `report.md`; the three `results/marks-*.csv`; `results/buffer/dilute-diagnosis.json` |
| 3 | `spike-3-open-pore-route` | `claude/spike-3-open-pore-route` at `87110b6` | `report.md`; `results/verdict.json`; `results/marks-landscape.csv` |
| 2 | `spike-2-1d-rom` | `claude/spike-2-1d-rom` at `9e12d25` | `report.md`; `results/reference.csv`; `results/rom.csv`; `results/after-check.txt` |
| 2b | `spike-2b-mouth-terms` | `claude/spike-2b-mouth-terms` at `271764f` | `report.md`; `results/scores.md`; `results/recheck.txt` |
| 1 | `spike-1-adjoint` | `claude/spike-1-adjoint` at `3dbeea8` | `report.md`; `results/marks.json`; `results/tables.md` |
| 4 | `spike-4-md-calibration` | `claude/spike-4-md-calibration` at `9d404b2` | `check.md`; `report.md`; `results/analysis/` |

Four further sources are on this branch and on `main`:

- the overview, [00-overview.md](../00-overview.md), with its list of spikes and its table *Spike
  outcomes*;
- the replan's wave table, in [01-project-replan-input.md](../01-project-replan-input.md);
- the dated correction, in
  [first-principles-electrolyte-models.md](../first-principles-electrolyte-models.md);
- `docs/code_reviews/pr1031.md`, `pr1032.md` and `pr1033.md` on `main`, for the three faults of v1
  that are fixed.
