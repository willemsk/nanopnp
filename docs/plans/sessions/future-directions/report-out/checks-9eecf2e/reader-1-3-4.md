# The test reader of Spikes 1, 3 and 4: the report in full, storyboard at `9eecf2e`

**Status:** the report of an independent agent of 23 December 2026, as it was handed back, with its
lines rewrapped, its headings set one level lower and nothing else changed. [check.md](../check.md)
records what the parent session took from it, and [ruling-12.md](../ruling-12.md) what follows.
Where this report and the ruling differ, the ruling governs. Planning only, not normative
requirements.

Test reader report: Spikes 1, 3 and 4. I read the whole extract once, in order, and opened no file
other than the brief and the extract. B is skipped because the closing is not mine.

## A. The spikes in my own words

### Spike 1: gradients for design
1. **Problem.** A future tool should reshape a pore's wall and its charge automatically, with 20 to
   200 or more adjustable numbers. For that it must know how the current responds to each number.
   The model does not supply this. The distance to the wall, which the model uses, also changes when
   the wall moves.
2. **Proposal and test.** Use an adjoint: one extra solve, run backwards through the whole chain
   (equations, wall distance, mesh, parameters), which yields all the slopes at once. It was tested
   in three ways:
   - against nudging each parameter up and down (117 cases);
   - with a control that leaves out the wall-distance step;
   - against a curve fitted through nine freshly meshed pores with slightly changed radius or
     thickness.
3. **Main result.** The slopes agree with the nudging to 1 × 10⁻⁷ at worst, against a limit of 10⁻⁶.
   The control is wrong by about 2 %, so the wall-distance step matters. On fresh meshes the radius
   slope agrees to 0.019 %, and the thickness slope can only be tested to about 1 %. About half of
   the shape sensitivity sits within 0.5 nm of the rims, but the values there depend on the mesh.
4. **Verdict.** Feasible; the gradient-based design tool ("Level 2") may be planned. One adjoint
   costs about 0.67 of a solve. The author said "Confirm both". I think this confirms the approval
   of the brief and the reading of one diagnostic, but I cannot tell what that diagnostic was.
5. **Main limit.** Only one pore was tried. There was no curved or realistic wall, no rim that is
   free to move, and no real design loop with re-meshing. I would add that only 11 parameters were
   used, not 20 to 200.

### Spike 3: the force on an analyte from the empty pore
1. **Problem.** To follow a molecule through the pore, one needs the force on it and the current at
   every position. Each full solve gives only one position, one voltage and one analyte charge, so
   this is expensive.
2. **Proposal and test.** Solve the pore once without the molecule. Estimate the force from the
   water flow and electric field averaged over the space the molecule would fill, and the current
   from the volume it blocks (with or without a factor of 3/2). The test was 360 full solves: 15
   positions on the axis, five size ratios from 0.1 to 0.7, and five voltage/charge conditions. The
   summed-up force (an energy landscape) had to agree within 0.5 to 1 kT.
3. **Main result.** The force estimate is within its limit in every case at ratios 0.1 and 0.2, just
   misses in one case at 0.3, and fails in some cases at 0.5 and 0.7. The water-drag part is
   accurate up to 0.3; the charge part is 6 to 10 % too large. The current estimate works for an
   uncharged sphere inside the pore. It misses that a charged sphere raises the current on one side
   and lowers it on the other.
4. **Verdict.** Force: yes up to a ratio of 0.2, undecided at 0.3. Current: no, at any ratio. The
   plan uses the estimate within those limits and full solves elsewhere, provisionally. No ruling by
   the author is shown.
5. **Main limit.** The 0.2 holds only for this one pore, salt and wall charge, so it is not a
   general size rule. The model's own forces are also not yet validated, so the reference itself is
   provisional.

### Spike 4: a salt solution by molecular dynamics
1. **Problem.** The next plan wants a salt solution's bulk properties from atom-by-atom simulation.
   Nobody knows the GPU cost, or whether the simulation reproduces the bulk values the validated
   model was fitted to.
2. **Proposal and test.** A pilot on rented GPUs, run unattended: NaCl at 0.1 and 1 mol/kg with two
   force fields, one with reduced ion charges. A charged slab checks whether reduced-charge ions
   behave properly against full wall charges. Four questions have criteria fixed in advance: does
   the job survive and restart, what does it cost, do the bulk values match, and is the ion layer at
   the wall distorted?
3. **Main result.** None is given. The slide says "not yet checked".
4. **Verdict.** None; the plan can take nothing from it yet. The author chose the reduced-charge
   model (Madrid-Transport), set a budget of 110 T4-hours, later raised it to "240 units", and
   confirmed three operating rulings.
5. **Main limit.** There is no checked result at all. The slides name no other limit.

## C. Unexplained terms (my parts)

**Must look up**

| Slide | Term | Where |
|---|---|---|
| 1-03 | the "three quantities" and "three states" (which ones?) | figure legend |
| 1-03 | the 13 rows; 1-02 announces 5 + 6 = 11 parameters | figure rows |
| 1-04 | "at one state" (which?) | words |
| 1-06 | "parent session" | ruling |
| 1-06 | "one diagnostic as holding"; "both" | ruling |
| 3-02, 3-06 | the factor of 3/2 (where it comes from, what it means) | words, curve label |
| 3-04, 3-05 | "first force route", "second force route" (the difference is never stated; 3-02 presents one estimate) | words, panel headings, curve labels |
| 4-03 | "0.15" (of what, in what unit, relative to what?) | words |
| 4-04 | "units" and "the GPU's unit rate" (budget first in T4-hours, then in units) | rulings |
| 4-04 | "parent session", "under the author's delegation" | ruling |

**Could work out**

| Slide | Term | Where |
|---|---|---|
| 1-01 | "distance to the wall, used by the model" (I see that it is used, not why) | label |
| 1-02 | "ring of fixed charge" (presumably one of the charge parameters) | label |
| 1-03, 1-04, 3-04 to 3-06, 4-03 | "registered" as a status word (from 0-02) | status line |
| 1-03 | "distance step", "control" | words |
| 1-04 | "resolves it to about 1 %" | words |
| 1-05 | "the shape's slope" | words |
| 1-05 | "slope per nm of wall moved" | label |
| 1-05 | "Illustration solved for the report" | label |
| 1-06 | "free rim"; "re-meshing in a loop"; "0.67 of a solve" | words |
| 3-03 | "energy landscape" (half explained) | words |
| 3-04 | "undecided" (apparently within ±0.1 kT of the limit); "the case's own limit, ± 0.1 kT" | words, legend |
| 3-04 | "The ratio also moves the analyte's surface potential and its screening" | note |
| 3-05 | "its step across the pore" (the total change of the landscape from side to side?) | words |
| 3-06 | "blocked volume × 3/2" as a current drop; "a position that the test does not judge" | labels |
| 3-08 | "its flow's part widely"; "weak charge and low voltage" (no numbers) | words |
| 4-02 | "scaled-charge ions", "whole-charge ions", "whole wall charges" (what they are is clear, why one scales is not) | words, labels |
| 4-02 | "cloud session" | words |
| 4-03 | "plumbing"; "T4"; "T4-hours"; "distorts" | words, labels |
| 4-04 | "Madrid-Transport"; "third survival try"; "production"; "polling" | rulings |

**Standard:** relative error, logarithmic axis, quadratic and cubic fit, tangent, gradient, M,
mol/kg, mV, pA, pN, kT, e, NaCl, electric field, drag, surface potential, screening, diffusivity,
conductivity, density, permittivity, molecular dynamics, GPU, convergence, median.

Explained well enough on the slides: spike, brief, v1, adjoint, mesh, rim, Level 2, analyte, force
field, the cost classes.

## D. Slide by slide

- **1-01.** Clear. The row of arrows and plus/minus signs explains "parameter" well. Why the model
  needs the wall distance is never said, although the spike turns on it.
- **1-02.** Very clear. "Runs back through the mesh" is abstract, but the chain of boxes rescues it.
  The ring of charge is drawn without a reason.
- **1-03.** The message is clear and the limit stands beside the number.
  - 117 is not broken down, and I cannot get 13 rows from 11 parameters.
  - "Wrong by 2.1 × 10⁻² along the radius, as it should" can be misread as "2.1 × 10⁻² is the right
    value". It means that the control is supposed to fail. The figure description does not mention
    the control, so I do not know whether it is drawn.
- **1-04.**
  - "Nine pores … radius or thickness" can mean nine in all or nine per panel. The figure says nine
    in each.
  - 0.019 % comes with no limit, so I cannot say whether it passes.
  - "The test resolves it to about 1 %" can mean "they agree to 1 %" or "we cannot see anything
    finer than 1 %".
- **1-05.** The title and the third sentence pull against each other: the title states a physical
  fact, and then the values there are "the mesh's as much as the pore's". Half of what (an integral
  of absolute values?) is unclear. The animation changes voltage and then also salt on its last
  frame, which is easy to miss.
- **1-06.**
  - 0.67 of a solve appears here for the first time, with no result slide. I must work out for
    myself that nudging would cost about two solves per parameter.
  - The ruling is opaque.
  - The deck switches from "slope" to "gradient".
- **3-01.** Clear.
- **3-02.** The idea is clear. The two arrows are "both along the axis", but the description does
  not say whether they point the same way or oppose each other. For a negative analyte I would
  expect them to oppose. The current estimate is in the words and absent from the picture. That
  there are two force estimates is not said.
- **3-03.**
  - Good to-scale picture.
  - Salt concentration and wall charge are missing, yet 3-07 makes them the main limit.
  - 5 sizes × 5 conditions × 15 positions is 375, not 360. The missing combination is only explained
    by "not run" on the next slides, and never with a reason.
  - "0.5 to 1 kT" does not say which case gets which limit.
  - The definition of kT sits with the position ticks, where it does not belong.
- **3-04.** I was lost at "first route". "One case … by 0.011 kT for the first route" leaves open
  what the second route does in that case. The ±0.1 kT band is needed to understand "undecided", and
  it appears only in the legend. The legend entry also reads as if the limit itself were ±0.1 kT,
  which contradicts the 0.5 to 1 kT of 3-03.
- **3-05.**
  - "6 to 10 % too large in its step across the pore up to 0.3, and 40 % at 0.7" has to be read
    three times.
  - The errors switch from kT to per cent, so I cannot compare the two parts.
  - The title says the charge part is wrong, while 3-04 just said the force holds. The slide does
    not reconcile them.
  - The second route is plotted and never discussed.
- **3-06.**
  - "Both give nothing" has no clear subject: both spheres, or both estimates? I think both
    estimates.
  - The axis is a drop in current, so "raises the current" is a negative value. That is not pointed
    out.
  - "Matches" has no number, and no limit for the current test is given anywhere.
- **3-07.** "The current cannot, at any ratio" clashes with 3-06, where the uncharged case matches.
  "Not a size limit" is odd, because the ratio is a size. It means "do not carry it over to other
  pores".
- **3-08.** "Its flow's part widely, its charge's part for weak charge and low voltage" is too
  compressed and gives no numbers. "For a charged analyte's current: full solves" suggests the
  uncharged current may be estimated, against 3-07. That the model's forces are not validated is a
  major caveat, and it comes as the last line.
- **4-01.** Clear, with a good picture.
- **4-02.** "Tests such ions against whole wall charges" is hard on first hearing. Why anyone would
  scale charges down is not said, so the wall question seems to come from nowhere.
- **4-03.** The cost classes are good. 0.15 has no meaning. The calibration card gives bands for
  three properties, while 4-01 listed five; the cation's share and the permittivity have none. "At
  this charge": the charge is not given.
- **4-04.**
  - The title and sentence 1 are the same line.
  - The rulings are internal logistics to me. They hint at results (a "third" survival try suggests
    two failed) while the slide says there is nothing to report.
  - 110 T4-hours against 240 units cannot be compared.

**Clearest three:** 1-02, 3-01, 4-01.
**Hardest three:** 4-04, 3-06, 3-05. Close behind: 3-04 (undefined routes) and the ruling on 1-06.

## E. Claims I would doubt or want evidence for

1. **1-06, "feasible" for design.** It was shown on one pore with 11 parameters, while the need is
   20 to 200 or more. No optimisation was run.
2. **1-06, 0.67 of a solve.** No measurement is shown. I want to know which mesh and which solve,
   and whether it stays constant as parameters are added.
3. **1-05, sensitivity peaks at the rims.** If the values there depend on the mesh, how much of the
   peak, and of "about half", is numerical? I would want the same curve on two meshes.
4. **1-04, agreement on fresh meshes.** It is quoted at one state only. What happened at the others?
   The thickness check at 1 % is far weaker than the title suggests.
5. **1-03, worst error 10⁻⁷.** Nudging has its own error, so I would want to know which of the two
   methods limits the agreement.
6. **Spikes 1 and 3, the independent check.** 0-02 promises that a checker tried to break each
   result. Neither spike's slides say what the check found.
7. **3-04 and 3-07, the threshold of 0.2.** It rests on one pore with a sphere on the axis only.
   Off-axis positions and non-spherical molecules are not mentioned as limits. I would also want the
   margin at 0.2, not only "within".
8. **3-05 against 3-04.** By my own estimate, −4 e across 50 mV is about 8 kT, so a 6 to 10 % error
   is about 0.5 to 0.8 kT, and about double that for −8 e. That is close to or above a limit of 0.5
   to 1 kT. The slides should show why these cases still pass.
9. **3-06, the uncharged current "matches".** No number and no limit are given.
10. **3-08, the reference.** If the model's forces are not validated, "right" means only "agrees
    with the full solves". The title of 3-05 ("the flow's part is right") overstates this.
11. **3-08, "weak charge and low voltage".** No boundary is given, and the tested cases up to −8 e
    and +100 mV seemed to pass at 0.2. Where does this restriction come from?
12. **4-03, the choice of marks.** Why these bands, and why 0.15? Nothing on the slide lets me judge
    whether they are strict or lenient.
13. **4-04, the state of the pilot.** The rulings imply failed survival attempts and a budget
    increase. I would want that said openly, even without a checked result.
