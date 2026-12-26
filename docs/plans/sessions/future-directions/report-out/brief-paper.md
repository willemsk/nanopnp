# Report-out — the report rewritten as a paper: brief

**Status:** approved by the author on 25 December 2026, with "Approve and launch once the review is
in". The review (Opus 5.6 at high effort, the same day) found eight errors and made two suggestions,
all applied here; none changed a decision of the author. This commit precedes the work, and the
file is not edited afterwards: later rulings go in `ruling-N.md` beside it. Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

The author read [report.md](https://github.com/willemsk/nanopnp/blob/98ec6da03dc9b0b67adad15023eac582acad7b6e/docs/plans/sessions/future-directions/report-out/report.md) and asked on 25 December 2026 for a new version: "The
report's language should reworded to a more natural, scientific English. […] The report could also
use more detail on the technical implementation, including the equations used. More figures showing
the simulation setups themselves are also welcome, such as the actual molecular dynamics system.
[…] You may drop the wordcap for now."

This brief replaces [brief.md](brief.md) for the new report. The science does not change: no spike
is run again, no verdict is touched and nothing is judged anew.

## What the author decided

| Question | The author's answer |
|---|---|
| Voice | "Explanatory, reason first" |
| How results read | "Meaning first, then numbers" |
| The spikes' codes | "Plain names, code in brackets" |
| Checks and caveats | "Woven into a discussion" |
| Equations | "With the derivation", with "Key steps in the text" and the algebra in an appendix |
| What Methods hold | All four offered: numerics, how it was built in the code, the MD protocol, parameter tables |
| Set-up figures | All four offered: rendered MD systems, pore geometry and mesh, solved fields, concept drawings |
| Structure | "Paper-like, one per spike" |
| A pilot chapter | "No pilot": the author reviews the whole report once |
| Who writes | "The existing writer" |
| The slides | "Report first, slides after": the deck stays as it is until the report is approved |

## The reader

The reader is the author, a PhD in biochemistry and physics who works on nanopore electrokinetics.
The text is pitched at a master's student of physics, chemistry or biophysics who knows Poisson's
equation and Newton's method and has read none of the spikes, briefs or notes. Such a reader should
follow every chapter without opening another file.

## How the text should sound

The author chose these passages from alternatives. They are the standard for the whole report. The
review corrected facts in the first, third and fourth, and their style is as chosen.

**A model is introduced from the physical problem,** and each change follows from it:

> At zero bias, a pore between two identical reservoirs should be at rest: no ion flux and no flow.
> ePNP-NS does not quite achieve this. Its diffusivities and mobilities change with concentration
> according to two different sets of data, self-diffusion and conductivity, so the Einstein
> relation, D = μRT with μ the molar mobility, holds only at infinite dilution. We therefore took
> the diffusivity from the mobility. The permittivity raises a similar issue. It decreases with salt
> concentration, so an ion in a strong field pays an energy cost that ePNP-NS leaves out. We added
> this cost to the chemical potential of each ion, and to the body force on the fluid, so that the
> two remain in balance.

**A result says what physics leads one to expect,** then what was found, then what it means:

> At equilibrium, the electrochemical potential of each ion should be uniform throughout the pore.
> In ePNP-NS it is not: at 0.1 M NaCl, that of Na⁺ varies by 0.32 RT (root mean square) across the
> lumen. Restoring the Einstein relation reduces this variation to 0.022 RT, and adding the
> dielectric term reduces it further, to 0.005–0.007 RT. The consistent model is therefore close to
> true equilibrium.

**Names are plain, and a code stands in brackets at its first use in a chapter:**

> The corrected mouth term with separate ion pathways (W2) ranked the pores by conductance nearly as
> the 2D model does (median rank correlation 0.95, criterion M1). We also asked it for the most
> cation-selective pores among those with at least the median conductance. For radii of 1 nm and
> above it recovered only 9 of the 12 best, below the 90% required (criterion M4).

**A caveat is explained where it matters,** in the discussion:

> The residual flow at zero bias decreases with mesh refinement in both models, but more slowly in
> the consistent one. At 0.1 M, its ratio to the flow in ePNP-NS is 1.79 on the finest mesh we had
> planned and 2.63 on a still finer one, so our limit of 3 would probably be exceeded on further
> refinement. The cause lies at the sharp rims of the pore mouths, where the permittivity term
> produces a very localised force. Smoothing the permittivity across the wall removes the trend.

From these follow a few rules.

- Write "we", in the active voice, with the past tense for what was done and found. Paragraphs
  carry the argument; a list is for things that really are a list.
- Write ordinary sentences of varied length, with the connecting words that show the reasoning.
  Avoid the old report's habits: a clause with its verb left out, a colon in place of a verb, a
  definition packed into a subordinate clause, and an invented label where a plain phrase serves.
- Use a field's own terms (electro-osmotic flow, Debye length, transport number, mean-square
  displacement) and explain a term at first use where a master's student may not know it.
- "Mark", "rest", "the check", "the session", "registered" and "parent session" are words of our
  workflow. The text says "criterion", "zero-bias equilibrium", "an independent check" and "we".
- Each chapter says once that its criteria were fixed before the runs they judge. A result obtained
  or read after that is called exploratory where it appears.
- After its first use a model goes by its plain name and not by its code. The table below fixes the
  main names, and the writer adds the others and may improve these.
- Use British spelling, SI units, a sensible number of digits, and an uncertainty where there is
  one.

| Plain name | Code |
|---|---|
| ePNP-NS | v1, A |
| The consistent model | C |
| ePNP-NS with its own dielectric forces switched on | B |
| ePNP-NS with the Einstein relation restored | E |
| The consistent model with each flux assembled once (5b, 5c) | C⁺ |
| The coupled-flux model | S |
| The two-equation buffer model; the model with explicit buffer reactions | Bf; F4 |
| The 1D model with the original mouth term (a series for each ion, bulk electrolyte at the mouths); with a single series for the total current; with the corrected ion-specific mouth term | V3; W1; W2 |
| The drift and the reciprocal estimate of the force | O1, O2 |
| The excluded-volume and the slice estimate of the current | C1, C2 |
| Madrid-Transport ions in TIP4P/2005 water; unscaled ions in OPC water | M; O |

## The structure

1. **Summary.** What we learned about each item of the replan, in a page or two of prose; one
   compact table with the conclusion, what the replan may now plan and the main reservation; and
   the open decisions, each explained so that it can be decided from the text.
2. **Common ground.** The ePNP-NS equations and their corrections, the boundary conditions, the
   finite-element discretisation and the Newton solver, the base pore that several spikes share,
   and the notation.
3. **One chapter for each spike,** in numerical order: 1, 2 with 2b, 3, 4, 5a, 5b, 5c. Each has
   *Motivation*, *Theory*, *Methods*, *Results*, *Discussion* and *Consequences for the replan*.
   Where a chapter needs something from another (5b and 5c build on 5a's model, and Spike 4's
   friction share comes from 5b's law), it says so, gives enough to be followed on its own, and
   points there.
4. **What we learned beside the questions,** and **what remains untested.**
5. **Appendices.** A: the verdicts word for word as registered, the author's rulings in their own
   words, and the key from plain names to codes and criteria, chapter by chapter. B: the algebra
   that the derivations leave out. C: the parameter tables. D: the independent checks' findings,
   those that changed no conclusion included, and what was not checked. E: how the spikes were run,
   with budgets, commits and paths.

In a chapter the verdict is stated in natural words that claim neither more nor less than the
registered ones, with a pointer to appendix A. Where the author ruled, the chapter says so.

## The theory and the methods

**Theory** gives the starting point, the assumptions, the two or three steps that matter and the
final equations, and says in words what every symbol and every term means. Equations are numbered.
The least each chapter covers:

| Chapter | Theory |
|---|---|
| Common ground | Poisson, the ion fluxes with the steric term, the steady Navier–Stokes equations with variable density and viscosity and their body force, the concentration and wall corrections, the electrode conditions, and how current, transport number and flow are read |
| 1 | The adjoint from the residual; the shape derivative on a moving mesh; the wall-distance chain; how a fixed charge moves with the material |
| 2, 2b | The radial Poisson–Boltzmann lumen, its conductances, the access resistance, and the three mouth terms as series circuits |
| 3 | Force on a sphere from the open pore's fields: Henry's mobility, the reciprocal theorem, the excluded-volume current with its factor 3/2; the landscape as an integral of the force |
| 4 | Self-diffusion and the finite-box correction; the Onsager coefficients and from them conductivity, transport number, salt diffusivity and friction share; the permittivity from dipole fluctuations; Green–Kubo viscosity; how a standard error becomes a cost; the share of the wall's charge that nearby ions compensate, the distortion defined from it, and the distance to which ions are counted |
| 5a | From the free energy to the electrochemical potentials, the flux and the body force; why the dissipation is positive; where the sharp rim makes trouble |
| 5b | Friction between two ions as a symmetric resistance matrix, its inverse, how its coefficients follow from the fits of ePNP-NS, and the stabilisation of each row |
| 5c | The equilibria, the two conservation laws and their limit from the reacting species; the charge-regulated wall; why cost grows with the number of fields |

**An equation is the one that was solved.** It is taken from the spike's brief, report or code. For
ePNP-NS it is taken from §4 of `SPECIFICATION.md` with its NOTEs and `NUM-04`, as the validated
default assembles it: the continuity row is `ϱ ∇·u = 0`, and not `PHY-07`'s `∇·(ϱ u) = 0`. It never
comes from memory or from a textbook alone. A derivation that no record holds may be written by the
writer, and its last line must be the recorded equation. Where the records and a derivation
disagree, the writer reports it.

**Methods** give what a reader needs to repeat the work: geometry, charges, salts and biases;
meshes, elements, the solver, the bias steps, stabilisation and tolerances; how the prototype was
attached to nanopnp, which terms it replaced and what the program cannot do yet; and the criteria,
each with its reason. For Spike 4 they give the force fields, the boxes, the equilibration and
production protocol, the sampling, the fit windows and the error estimate. Full parameter lists
stand in appendix C.

## Where the numbers come from

- The present [report.md](https://github.com/willemsk/nanopnp/blob/98ec6da03dc9b0b67adad15023eac582acad7b6e/docs/plans/sessions/future-directions/report-out/report.md) with [sources.md](sources.md) is checked. Every number and
  every qualification that it carries stays right, the corrections of rulings 11 to 13 included. A
  qualification may be reworded or moved to an appendix, and may not disappear.
- A new number, parameter or equation comes from the same sources, at the commits that the present
  report lists under *Where everything is*: for Spike 4 its report at `9d404b2` and its check at
  `5c3efe9`, which replace those of ruling 15. It may also come from `src/`, `data/`,
  `SPECIFICATION.md` and `knowledge/` at this branch. For Spike 4 the scripts under `runtime/` and
  `scripts/` are a source too.
- The new `sources.md` lists what the old one does not hold, and refers to the old one for the rest.
- Literature is cited where the records cite it. A reference that the writer adds is verified to
  exist, by its DOI, before it goes in.

## The figures

Every present static figure and animation stays, with its caption rewritten and its labels in the
plain names. The deck's modules are not changed: the paper's figures are copies or take their words
as arguments. New set-up figures, at least:

| Figure | What it shows |
|---|---|
| G1 | The axisymmetric domain of the base pore: dimensions, regions, which equations hold where, and every boundary condition |
| G2 | The real mesh of the base pore, with zooms on the mouth and on the wall beside the Debye length |
| G3 | Solved fields of the base pore at 0.1 and 1 M under bias: potential, both concentrations, axial velocity |
| 1-a | The shape and charge parameters drawn on the pore, with the fixed ring of charge and one deformed mesh |
| 2-a | The design space of both studies, with the extreme pores to scale |
| 2-b | The three mouth terms as resistor circuits on a drawing of the pore |
| 3-a | The sphere in the pore, with its positions, the five sizes to scale and a mesh around it |
| 3-b | The explicit solve beside the open-pore estimate: what each one computes, on solved fields |
| 4-a | The equilibrated bulk boxes to scale: 1 mol/kg, 0.1 mol/kg and the 8 nm box |
| 4-b | The 1 mol/kg box close up, with the ions and their first shell of water |
| 4-c | The slit between the charged walls, with the charges of the three variants seen face-on: 18 sites of −1 e, 24 of −0.75 e and 18 of −0.75 e |
| 4-d | The two water models and their ions: sites, distances and charges |
| 4-e | How a property is read from a trajectory: a mean-square displacement from the committed series with its fit window |
| 5a-a | The solid fraction and the permittivity across the wall, sharp and blended |
| 5a-b | Where the force at zero bias sits, at the rim of a mouth |
| 5b-a | The long pore's under-resolved and resolved meshes at the wall, beside the Debye length |
| 5b-b | The friction between two ions, and what it adds to the two independent fluxes |
| 5c-a | The buffer's species and reactions, and which of them become the two solved equations |

The writer may ask for more where a chapter needs one, and may merge two.

- **MD.** The coordinates are those of `results/equil/*.npz`, the end of each equilibration, from
  which production started. The caption says so. The atoms' order is that of `topology()` in
  `runtime/md.py`: waters (O, H, H, M), Na⁺, Cl⁻, then the wall's sites. Positions are wrapped into
  the box by whole molecules. The wall's box and its charged sites come from the class `Wall` and
  the function `slab()` of the same script. Model O's charges and Lennard-Jones terms are read from
  `amber14/opc.xml` of the OpenMM release that the spike used, 8.6.1, and cited as such. No new
  molecular dynamics is run, and no Google service or credential is used.
- **Continuum.** A mesh is made, and a field may be solved anew, with the spike's own scripts, case
  and settings in a worktree of the spike's commit, because `src/` on this branch has changed since
  and refuses some of them. A field's caption says that it is an illustration solved for the report.
  All of these together take at most 6 core-hours.
- **Drawing.** Figures share one style: legible at the page's width, in colours that a colour-blind
  reader can tell apart, with a scale bar or axes in nm, and Na⁺ and Cl⁻ in the same two colours
  throughout. A figure that is a schematic says so.
- A rotatable view of an MD box on the page is welcome where it comes cheaply and falls back to the
  still image. The still image is the figure.

## Who does what

| | The writer | The builder |
|---|---|---|
| Session | The report's present writer, Fable 5.2 (`session_01DnBK7gJXa4mmF5PJuxV4Jt`) | A new session, Opus 5.6 at high effort |
| Branch | `claude/report-paper`, from this branch | `claude/report-paper-figures`, from this branch |
| Files | `paper/report.md`, `paper/sources.md`, `paper/figures.md` | `paper/figures/`, `paper/scripts/`, `paper/page/` |

- All files are in a new folder, `report-out/paper/`. The present report, the deck and their
  scripts are left alone, because the deck is built and checked against them.
- **`report.md`** is Markdown with TeX between `$` signs and in `$$` blocks. A figure is an image
  link with its caption, and carries a text alternative.
- **`figures.md`** lists each figure with its purpose, what it must show, its data and its caption.
  The writer commits its first version early. The builder starts from the table above meanwhile,
  and then follows the list.
- **The page** is one HTML page from `report.md`, with its equations set at build time or by a
  vendored library, a table of contents and working links to equations, figures and appendices. It
  loads nothing from outside its own folder, and reads well at 1440 px and on a phone.
- Neither session opens a pull request, changes a file outside `paper/`, or edits this brief.

## The steps

1. The writer sends *Common ground* and the chapter on Spike 5a first. The parent session reads
   them for style and correctness and answers once. Meanwhile the writer goes on.
2. The writer hands back the whole text, and the builder the figures and the page.
3. One fresh Opus 5.6 agent at high effort checks the text: every number against its source, every
   equation against the code or the record, each derivation, and that no qualification is lost. The
   writer repairs what it finds, and the parent session confirms the repairs by its own reading.
4. The parent session looks at every figure and at the page, lands the folder, and puts the page on
   a private artifact for the author.
5. The author reviews the whole. After the approval the new report takes the old one's place, and
   the deck follows under a brief of its own.

There is no further round of readers. There is no word limit either: a chapter is as long as its
explanation needs, and repeats nothing.
