# Spike 5c — the cost of further species, of the buffer's two equations and of assembly: brief

**Status:** approved by the author on 22 December 2026, as written, after an independent review
of the first draft and that reviewer's second pass and final read (Opus 5.6 at high effort, the same
day). This commit precedes every measured solve of the spike, and the file is not edited afterwards;
the spike's report records every departure from it. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

This is the third of three parts of Spike 5 of [00-overview.md](../../00-overview.md): the cost of
one and two further species under the direct solver and under `NUM-22`'s `SplitGmres`, the
two-equation reduction of a buffer that step 2 of Phase A rests on, and the cost of assembling the
consistent model. It feeds steps 1 and 2 of
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md) and Rung 5
of its ladder. Spike 5a's [brief](../spike-5a-consistent-pair/brief.md) defines models A, B and C,
cases K1 and K2 and the working mesh, and they are used here as defined there; its verdict of
*sound* stands after its [independent check](../spike-5a-consistent-pair/check.md). This spike does
not depend on Spike 5b.

## The question

What does the Newton step cost with a third and a fourth solved species? Is the buffer's reduction
to total buffer and pH formulated soundly: does it hold the acid–base equilibrium at rest, converge
under bias and under a wall charge regulated by the local pH, and agree with the four reacting
species it replaces as their reaction is made fast? Is that reaction fast enough, at its published
rate, in a pore of this length? And what does the consistent model cost to assemble once it builds
its own terms? The spike does not validate a pH series: no pKa, site density or buffer datum here
is compared with an experiment.

## Part I — further species

**The models.** `epnp-ns` (model A) with every correction on and `numerics.stabilisation: none`,
solved for two, three and four species, the further species of two kinds.

| Model | Species beside Na⁺ and Cl⁻ | Reservoirs |
|---|---|---|
| A₂ | None | 0.15 M NaCl |
| A₃, A₄ (tracers) | A neutral species; then also a cation of valence 1; 15 mM each | 0.15 M Na⁺, with Cl⁻ raised by the cation's 15 mM in A₄ |
| A₃ᵐ, A₄ᵐ (ions of a mixture) | A second cation; then also a second anion; 15 mM each | 0.15 M Na⁺, with the counter-ion raised to keep each reservoir neutral |

- **A tracer** is an ordinary non-reacting species with the Einstein relation exact: a diffusivity
  of 0.8 × 10⁻⁹ m²/s at infinite dilution scaled by the ion wall function of `PHY-10`, no steric
  size, and no part in the packing fraction or in the corrections' driver. A charged one enters
  Poisson's charge and the body force. Buffer species are of this kind.
- **An ion of a mixture** takes Na⁺'s or Cl⁻'s fits and steric size under a name of its own, and
  enters the packing fraction and the driver with the main salt. Step 1's further salts are of
  this kind, and they couple every row to every other. The driver for more than one salt is an
  open point of step 1; here it is half the sum of the ions' concentrations, which is the mean for
  the one salt. The review's prototype took the mean over all the ions, which has as many terms
  and so the same cost.
- The case file states one concentration for every species, and the corrections file one
  electrolyte. The session supplies each reservoir's composition and each species through the
  library, as the review's prototype did by subclassing `Electrolyte` and `CoupledModel`, or
  through a listed patch on its own branch. What the two schemas and `pipeline/reservoirs.py`
  refused is a result.
- No case can select `SplitGmres`: `numerics.linear.solver` builds a solver without the space it
  needs. It is reached through the library, by `CoupledModel.solve` with a solver built on the
  space.

**The measures**, on K1 at 0.15 M on the working mesh and on K1's finest level, over the path 0,
+50, +100 mV: the unknowns and the Newton iterations of the path; under the direct solver
(`umfpack`), the time of one Newton step, split into the residual's assembly, the Jacobian's and
the factorisation and solve; under `SplitGmres`, the GMRES iterations of each Newton step, whether
each solve passes the true-residual gate, the time of a step, and each field's converged state
against the direct solver's.

| Mark | Measure | Passes at |
|---|---|---|
| X1 | Direct: every solve of the path converges by `NUM-16`'s criterion with no gate abort; the time of one Newton step against A₂'s, on each mesh | Converges; tracers at most 1.4 (A₃) and 1.8 (A₄) times; ions of a mixture at most 1.8 (A₃ᵐ) and 2.6 (A₄ᵐ) times |
| X2 | `SplitGmres`, all four models: every solve of the path converges within its iteration cap and passes its true-residual gate; the mean GMRES iterations against A₂'s; the Newton iterations against the direct solver's | Converges and passes; at most 1.15 times; equal to within one a step |
| X3 | `SplitGmres`: each field's converged state against the direct solver's, relative to the field's norm | Within 10⁻⁸, `NUM-22`'s own holding |

## Part II — the buffer's two equations

**The model, Bf.** Model A with two further solved fields, the total buffer `T = c_HB + c_B` and
the pH, for one monoprotic buffer beside Na⁺ and Cl⁻. With `a_H = 10^−pH` on a standard state of
1 M, the equilibria are algebraic at every point: `c_H = a_H`, `c_OH = K_w/a_H`,
`c_HB = T a_H/(a_H + K_a)` and `c_B = T K_a/(a_H + K_a)`. Each of the four trace species is a
tracer as Part I defines it, with the dilute flux `J_s = −D_s(∇c_s + z_s c_s ∇φ̃)` and the flow's
part as v1 writes it. The two conservation laws are

```
∇·(J_HB + J_B) = 0                      (total buffer)
∇·(J_H − J_OH + J_HB) = 0               (labile proton excess)
```

and every charged trace species enters Poisson's charge and the body force.

| Buffer | Acid and base | pKa | Total | Reservoir pH |
|---|---|---|---|---|
| Tris-like | HB⁺ and B⁰ | 8.07 | 15 mM | 7.5 |
| Acetate-like | HB⁰ and B⁻ | 4.76 | 10 mM | 4.0 |

- Both reservoirs hold 0.15 M of the main salt, with Na⁺ or Cl⁻ raised so that each reservoir is
  electroneutral with the buffer's charged form, H⁺ and OH⁻ counted: Cl⁻ by 11.8 mM for the
  Tris-like buffer and Na⁺ by 1.4 mM for the acetate-like one.
- Each trace species' diffusivity at infinite dilution, `K_w`, each pKa and each rate constant sit
  in a data file in the spike's folder with the source of each. Nothing is fitted.
- The session chooses the scaling of the two unknowns and of each row, and records each choice. It
  does not exponentiate the pH into a solved concentration. A weight on a row's test function that
  varies in space destroys the row's conservation, which Q2's balance shows; a constant scale does
  not. `T` is gated at −10⁻¹² of the salt's concentration or above, so that a reservoir without
  buffer is allowed and rounding about zero does not abort.
- **Bf's current** is the main ions' and the trace species' together; a mark that compares with
  A₂ names which it takes.
- **Bf-R, the regulated wall.** K1's wall charge becomes `σ = σ₀ / (1 + 10^(pK_s − pH_loc))`, with
  `σ₀` = −0.05 C/m², the sites' `pK_s` = 4.5 and `pH_loc` the solved pH at the wall. It runs with
  the acetate-like buffer.
- **F4, the four reacting species.** H⁺, OH⁻, HB and B solved as four tracers with the two
  reactions as finite sources: the buffer's dissociation and recombination, and water's. For each
  reaction one published rate constant is taken, the buffer's dissociation and water's
  recombination. The other follows from `K_a` or `K_w` as Bf uses them, so that F4 and Bf share
  their equilibria exactly. Both reactions are multiplied by one factor `s`: `s` = 0 is the
  uncoupled model, `s` = 1 the published rate, and `s → ∞` the reduction. `s` = 1 is solved first
  and then raised by at most ten times a step, each step warm-started from the last; `s` = 0 is
  solved on its own. Each species is scaled by its reservoir value, because `NUM-16`'s test does
  not see an unscaled OH⁻. F4's pH is `−log₁₀ c_H`; the one from the ratio of B to HB is reported
  beside it. The two reactions leave out the direct transfer `HB + OH⁻ → B + H₂O`, which matters
  for the Tris-like buffer at `s` = 1 and cannot move a mark.

**Checks before any measurement:**

- Bf with `T` = 0 in both reservoirs and the reservoir pH at 7 returns the main ions' current,
  their transport number and the flow of A₂ at +50 mV to 5 × 10⁻⁶. H⁺ and OH⁻ carry about
  6 × 10⁻⁶ of the current there, so the main ions' alone is compared.
- With the wall charge at zero and zero bias, started from a pH 0.5 above the reservoirs' and a
  `T` 20 % above, Bf returns a uniform pH and a uniform `T` to 10⁻⁸.
- Bf-R with `pK_s` = −10 returns Bf's current and mean lumen pH at `σ₀` to 10⁻⁸; and Bf with
  Bf-R's converged charge frozen on the wall returns Bf-R's to 10⁻⁸.

| Mark | Case | Measure | Passes at |
|---|---|---|---|
| Q1 | K1 at zero bias, both buffers, the working mesh and K1's third level | Over the fluid's vertices and edge midpoints, the reservoirs and the rims included: `pH_loc − pH_res − φ̃/ln 10`; and `T` against `T_res [f_HB e^(−z_HB φ̃) + f_B e^(−z_B φ̃)]`, with `f` the reservoir's fractions | At most 2 × 10⁻³ in size; within 0.5 % |
| Q2 | K1, both buffers, the working mesh, the path 0, ±50, ±100, ±150 mV | Convergence by `NUM-16`'s criterion; Newton iterations in total against A₂'s on the same path; gate aborts; at each bias but zero, each conserved flux as its row's reaction at `cis` against that at `trans`, summed over the vertex unknowns | Converges; at most 1.5 times A₂'s; none that A₂ does not have; equal to 10⁻⁸ of the larger |
| Q3 | K1 at +50 mV, the acetate-like buffer at totals of 10, 1, 0.1 and 0 mM, each warm-started from the last | Convergence; Newton iterations at each total | Converges at each; at most 12 at each |
| Q4 | Bf-R on K1 at +50 mV, the reservoir pH stepped through 7, 6, 5, 4.5, 4 and 3.5 | Convergence at each step; Newton iterations at each | Converges at each; at most 12 at each |
| Q6 | K1, the acetate-like buffer, +100 mV and −100 mV, the working mesh: F4 against Bf | At the highest `s` reached, which is at least 10⁵: each conserved flux, and the largest difference in pH along the axis for z from −6 to +6 nm. At `s` = 0: the conserved fluxes | Within 0.2 % and 0.002; at `s` = 0 at least one flux differs by more than 5 % |
| Q5 | K1 on the working mesh and the finest level, the Tris-like buffer, +50 mV | Direct: the time of one Newton step against A₄'s. `SplitGmres`: converges and passes its gate; mean GMRES iterations against A₄'s; each field against the direct solver's | At most 1.3 times; at most 1.2 times; within 10⁻⁸ |

Q6 is the mark that tells the reduction from a wrong one under bias: Q1 holds for two uncoupled
species too, and Q2's balance holds for any row in divergence form. It takes the acetate-like
buffer because the Tris-like one cannot fail it: at a neutral pH free H⁺ and OH⁻ carry almost
nothing, the two buffer species are conserved separately, and the uncoupled model agrees with the
reduction to 10⁻⁴. The note's statement that uncoupled species break under bias holds for a weak
or acidic buffer and not for a well-buffered neutral one. Q6 is measured before Q5.

**Registered expectations, outside the verdict.**

- At zero bias on K1 the pH, as its area mean over the lumen with `|z| ≤ 2.5 nm`, lies 0.4 to 0.9
  below the reservoir's.
- In Bf-R at a reservoir pH of 4.5 and +50 mV the wall carries 0.25 to 0.4 of `σ₀`.
- **At the published rate, `s` = 1, the reduction is not reached in this pore.** At ±100 mV the
  acetate-like buffer's conserved fluxes differ from Bf's by more than 10 %, and the largest
  difference in pH along the axis for z from −6 to +6 nm exceeds 0.1. Acetic acid dissociates at
  about 8 × 10⁵ s⁻¹ and recombines at about 4 × 10¹⁰ M⁻¹ s⁻¹, which gives the buffer a reaction
  length near 14 nm at pH 4, against a membrane of 6 nm.

**Reported, outside the verdict:**

- F4 at `s` = 1 beside Bf and beside `s` = 0, for both buffers at ±100 mV: the conserved fluxes,
  the pH along the axis and along the wall, and F4's Newton iterations and step time. This is the
  evidence on which step 2 chooses between the reduction and reacting species.
- The membrane thickness and the bias at which F4 at `s` = 1 comes within 0.1 of Bf's pH, as far
  as the budget carries: K1's pore at 13 nm and 30 nm.
- The free proton's share of the proton-excess flux, and the mean wall charge of Bf-R at each
  reservoir pH and at each of ±100 mV.

## Part III — the cost of assembling the consistent model

**The models.** A, B and C as Spike 5a ran them, with C taken unchanged from
`origin/claude/spike-5a-consistent-pair` at `aa1c4f6`; and **C⁺**, the same model built to assemble
each flux once with `m_i` and the force once from the composition, with nothing assembled and then
cancelled. On a sharp split C⁺ is B with each `D_i` set to `m_i`.

**Checks before any measurement:** C⁺ returns C's current, transport number, flow and rest norm on
K1 at 0.1 M, at zero bias and +50 mV, to 10⁻⁸; and on K2 at its third level at zero bias, where the
blend's force is in play, it returns C's rest norm and each ion's spread to 10⁻⁸.

**The measures**, on K1 at 0.1 M on the working mesh and the finest level, and on the mesh of
`examples/05-clya-reference` at one state reached from A's ladder solution as Spike 5a reached it:
the time of one Newton step, split into the residual's assembly, the Jacobian's and the linear
solve; and the number of steps in each compiled integrand.

| Mark | Measure | Passes at |
|---|---|---|
| Y1 | The time of one Newton step of C⁺ against B's, on each mesh | At most 1.25 times |
| Y2 | The time of one Newton step of C⁺ against A's, on each mesh | At most 3 times |

B is v1 with its own dielectric pair, whose drift needs the potential's second derivatives. Y1 asks
that a clean build adds little to it; Y2 asks whether that term's cost is itself bounded. Spike 5a
measured B's step at 2.2 to 4.1 times A's, so Y2 may fail where Y1 holds.

**Reported, outside the verdict:** the time of a whole run of each model on K1's working mesh at
+50 mV, with the cell Péclet diagnostic as shipped and with its expression compiled, because the
review found that the shipped diagnostic is not compiled and takes C⁺ about as long as a six-step
solve;
the step times with the integrands left uncompiled; where a C++ compiler is at hand, with
`realcompile=True`, as a ceiling that `CON-07` keeps off the end-user path; and the share of C⁺'s
assembly that the decrement's drift and its force take.

## What the review's prototype has already measured

The reviewer built A₃, A₄, the mixture's ions, Bf, Bf-R, F4 and C⁺ at library level, with no patch
to `src/`, and ran them on K1 on a loaded machine. Its numbers set several bounds above, and the
report compares the session's with them.

| Measure | Prototype's value |
|---|---|
| X1, step against A₂'s | Tracers 1.26 and 1.55 (working mesh), 1.26 and 1.64 (finest); mixture's ions 1.5 to 1.6 and 2.3 (working mesh), 1.52 and 2.24 (finest). Null ratio 0.99 |
| X2, X3 | Mean GMRES iterations 41 to 43 for every model; fields within 5 × 10⁻¹³. The mixture's ions ran on the working mesh at 0 and +50 mV only, and were not compared with the direct solver |
| Q1 | Worst pH error 1.7 × 10⁻⁴; worst `T` error 0.22 %, at a rim |
| Q2, Q3, Q4 | Newton iterations 43 and 42 against A₂'s 42; 5 to 6; 6 to 8, and 10 from a cold start at pH 7. Q2's balance 4 × 10⁻¹⁶ to 5 × 10⁻¹⁴ at +100 mV |
| Q5 | Step 1.12 times A₄'s; mean GMRES iterations 40 to 41 over 0 and +50 mV, 43 at +50 mV; working mesh only |
| Q6, acetate-like at +100 mV | Uncoupled: fluxes +20 % and −17 %, pH from H⁺ 0.16. At `s` near 3 × 10⁴: 0.05 % and 2 × 10⁻⁴; near 10⁵: 0.015 % and 3 × 10⁻⁴. At the published rate: +19 %, −16 % and 0.15. With rate constants not tied to `K_a`, 0.6 % and 5.5 × 10⁻³ near 10⁵ |
| Expectations | Lumen's mean pH 0.60 to 0.65 below; wall at 0.31 of `σ₀`, at zero bias and at +50 mV |
| Y1, Y2 | C⁺ at 1.05 to 1.2 times B and about 2.6 times A; 2,172 compiled steps against B's 2,160 and C's 3,398 |

## The verdicts

Each part has its own, and the report gives the three. A part is *inconclusive* where a check of
it fails and cannot be repaired as a bug, where A aborts on a case a mark of it needs, or where a
mark of it is not reached within the budget. A mark that has failed keeps its verdict, even if
another is not reached.

- **Part I.** *Scales:* X1, X2 and X3 hold. *Scales under the direct solver alone:* X1 holds and X2
  or X3 fails; 2D work goes on, and 3D with further species waits for work on the preconditioner.
  *Does not scale:* X1 fails; the report says for which kind of species.
- **Part II.** *Not sound:* Q1, Q2, Q3 or Q6 fails; the report locates the failure. *Sound:* those
  four hold. *Sound* carries every qualifier that applies: *for a fixed wall charge* where Q4
  fails, and step 2's regulated charge waits; *under the direct solver alone* where Q5's
  `SplitGmres` part fails; *over cost* where Q5's time fails. Q4 or Q5 not reached does not make
  the part inconclusive: the verdict then says *regulated wall not tested* or *cost not measured*.
  Q6 is not reached, rather than failed, where F4 itself does not converge up to `s` = 10⁵. The
  verdict concerns the reduction's formulation. Whether equilibrium is reached in a pore of this
  length is the third expectation's and the report's question, and the report states it beside
  the verdict in one sentence.
- **Part III.** *Bounded:* Y2 holds. *Bounded, with a remedy to plan:* Y2 fails and Y1 holds; Wave 1
  weighs the recovered field that the decision log's row on Phase A's transport defers. *Not
  bounded:* both fail. Where Y2 holds and Y1 fails, the report says that the build adds cost.

## Rules of the spike

- Every model beyond A and B is an extension or a library script in the spike's folder, run
  without a change to `pyproject.toml` or `uv.lock`. Where the library cannot express something a
  model here needs, the session may patch `src/` on the spike's own branch, which is never merged;
  each patch is minimal and the report lists it with the shortcoming it works around. A₂'s numbers
  come from unpatched source, or the report shows that the patch leaves them unchanged.
- **Times.** Every solve runs on one thread, and a timed run has the machine to itself. At one
  converged state the residual's assembly, the Jacobian's and the linear solve are repeated at
  least 11 times, the compared models taken in turn within one process. A ratio is of medians,
  with the minima and the quartiles beside it. A second copy of the reference model, timed the same
  way, must give a ratio within 0.05 of 1, or the times are void and are taken again. A step
  leaves out the gates and the damping's trial evaluations.
- Each part's checks pass, and their output is committed, before any mark of that part is measured.
  Each mark is measured once. A change to a model after a mark is seen is the repair of a bug or
  nothing, and the report lists each.
- The session changes nothing under `tests/`, `data/`, `specification/` or `knowledge/`, and adds
  no dependency. No fitted coefficient is written into the code.
- A choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 24 core-hours of solves. The parts run in the order I, III, II, so
  that the two cost measurements are safe if the buffer takes the budget.

## What the session hands back

The extensions and scripts; the data file; `results/` with each run's manifest hash or, for a solve
through the library, the commit, the script, the mesh's hash and the settings; and `report.md`,
which gives the nanopnp commit, the checks' output, each mark's number and verdict, each
expectation's outcome, the reported measures, every patch, and what the result means for steps 1
and 2 of Phase A, for `NUM-22` and for Rung 5. It commits on its own branch, opens no pull request,
and messages the parent session with the three verdicts and every departure from this brief. The
parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
