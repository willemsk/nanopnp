# Spike 5c — the cost of further species, of the buffer's two equations and of assembly: brief

**Status:** first draft, awaiting an independent review and the author's approval. No solve of the
spike is measured before the approval is recorded here. Its third part builds on Spike 5a's model
C, whose verdict of *sound* is under an independent check; if that check overturns the verdict,
the third part is withdrawn. Planning only, not normative requirements: `SPECIFICATION.md` always
governs.

This is the third of three parts of Spike 5 of [00-overview.md](../../00-overview.md): the cost of
one and two further species under the direct solver and under `NUM-22`'s `SplitGmres`, the
two-equation reduction of a buffer that step 2 of Phase A rests on, and the cost of assembling the
consistent model. It feeds steps 1 and 2 of
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md) and Rung 5
of its ladder. Spike 5a's [brief](../spike-5a-consistent-pair/brief.md) defines models A, B and C,
case K1 and the working mesh, and they are used here as defined there. It does not depend on
Spike 5b.

## The question

What does the Newton step cost with a third and a fourth solved species? Does the buffer's
reduction to total buffer and pH hold the acid–base equilibrium, converge under bias and under a
wall charge regulated by the local pH, and at what cost beside four ordinary species? And what does
the consistent model cost to assemble once it builds its own terms? The spike measures costs and
the soundness of one reduction. It does not validate a pH series: no pKa, site density or buffer
datum here is compared with an experiment.

## Part I — further species

**The models.** `epnp-ns` (model A) with every correction on and `numerics.stabilisation: none`,
solved for two, three and four species.

| Model | Species beside Na⁺ and Cl⁻ | Reservoirs |
|---|---|---|
| A₂ | None | 0.15 M NaCl |
| A₃ | A neutral species, 15 mM | 0.15 M NaCl |
| A₄ | The neutral species and a cation of valence 1, 15 mM each | 0.15 M Na⁺, 15 mM of the cation, 0.165 M Cl⁻ |

- The further species are ordinary non-reacting species with the Einstein relation exact: a
  diffusivity of 0.8 × 10⁻⁹ m²/s at infinite dilution scaled by the ion wall function of `PHY-10`,
  no steric size and no part in the packing fraction or in the corrections' driver, which stays
  the mean of Na⁺ and Cl⁻. The charged one enters Poisson's charge and the body force.
- The case file states one concentration for every species, and the corrections file one
  electrolyte. The session supplies each reservoir's composition through the library or through a
  listed patch on its own branch, and a corrections file of its own in the spike's folder. What the
  schema and `pipeline/reservoirs.py` refused is a result.

**The measures**, on K1 at 0.15 M on the working mesh and on K1's finest level, over the path 0,
+50, +100 mV, each on one thread:

- the unknowns, and the Newton iterations of the path;
- under the direct solver (`umfpack`), the median wall time of one Newton step, split into the
  assembly of the residual and the Jacobian and the factorisation and solve;
- under `SplitGmres`, whether the layout is accepted, the GMRES iterations of each Newton step,
  whether each solve passes the true-residual gate, the wall time of a step, and each field's
  converged state against the direct solver's.

| Mark | Measure | Passes at |
|---|---|---|
| X1 | Direct: the time of one Newton step of A₃ and of A₄ against A₂'s, on each mesh | At most 1.6 and 2.2 times |
| X2 | `SplitGmres`: every solve of the path converges within its iteration cap and passes its true-residual gate; the mean GMRES iterations of A₃ and of A₄ against A₂'s; the Newton iterations against the direct solver's | Converges and passes; at most 1.3 and 1.6 times; equal to within one a step |
| X3 | `SplitGmres`: each field's converged state against the direct solver's, relative to the field's norm | Within 10⁻⁸, `NUM-22`'s own holding |

## Part II — the buffer's two equations

**The model, Bf.** Model A with two further solved fields, the total buffer `T = c_HB + c_B` and
the pH, for one monoprotic buffer beside Na⁺ and Cl⁻. With `a_H = 10^−pH` on a standard state of
1 M, the equilibria are algebraic at every point: `c_H = a_H`, `c_OH = K_w/a_H`,
`c_HB = T a_H/(a_H + K_a)` and `c_B = T K_a/(a_H + K_a)`. Each of the four trace species has the
dilute flux `J_s = −D_s(∇c_s + z_s c_s ∇φ̃)` with the flow's part as v1 writes it, the Einstein
relation exact, the ion wall function on `D_s`, and no steric or decrement part. The two
conservation laws are

```
∇·(J_HB + J_B) = 0                      (total buffer)
∇·(J_H − J_OH + J_HB) = 0               (labile proton excess)
```

and every charged trace species enters Poisson's charge and the body force. The trace species take
no part in the packing fraction or in the corrections' driver.

| Buffer | Acid and base | pKa | Total | Reservoir pH |
|---|---|---|---|---|
| Tris-like | HB⁺ and B⁰ | 8.07 | 15 mM | 7.5 |
| Acetate-like | HB⁰ and B⁻ | 4.76 | 10 mM | 4.0 |

- Both reservoirs hold 0.15 M of the main salt, with Na⁺ or Cl⁻ raised so that each reservoir is
  electroneutral with the buffer's charged form, H⁺ and OH⁻ counted.
- Each trace species' diffusivity at infinite dilution, `K_w` and each pKa sit in a data file in the
  spike's folder with the source of each. They are nominal: nothing is fitted, and no mark depends
  on their accuracy.
- The session chooses the scaling of the two unknowns, the test function of each row, and whether a
  row is weighted by the buffer capacity, and records each choice. It does not exponentiate the pH
  into a solved concentration.
- **Bf-R, the regulated wall.** K1's wall charge becomes `σ = σ₀ / (1 + 10^(pK_s − pH_loc))`, with
  `σ₀` = −0.05 C/m², the sites' `pK_s` = 4.5 and `pH_loc` the solved pH at the wall. It runs with the
  acetate-like buffer.

**Checks before any measurement:** Bf with `T` = 0 in both reservoirs and the reservoir pH at 7
returns A₂'s current, transport number and flow at +50 mV to 10⁻⁶; and with the wall charge at zero
and zero bias it returns a uniform pH and a uniform `T` to 10⁻⁸.

| Mark | Case | Measure | Passes at |
|---|---|---|---|
| Q1 | K1 at zero bias, both buffers, the working mesh and K1's third level | Over the fluid's nodes, `pH_loc − pH_res − φ̃/ln 10`; and `T` against `T_res [f_HB e^(−z_HB φ̃) + f_B e^(−z_B φ̃)]`, with `f` the reservoir's fractions | At most 2 × 10⁻³ in size; within 0.5 % |
| Q2 | K1, both buffers, the working mesh, the path 0, ±50, ±100, ±150 mV | Convergence by `NUM-16`'s criterion; Newton iterations in total against A₂'s on the same path; gate aborts; the total-buffer flux and the proton-excess flux through `cis` against those through `trans` | Converges; at most 1.5 times A₂'s; none that A₂ does not have; equal to 10⁻⁶ of the larger |
| Q3 | K1 at +50 mV, the acetate-like buffer at totals of 10, 1, 0.1 and 0 mM, each warm-started from the last | Convergence; Newton iterations at each total | Converges at each; at most 12 at each |
| Q4 | Bf-R on K1 at +50 mV, the reservoir pH stepped through 7, 6, 5, 4.5, 4 and 3.5 | Convergence at each step; Newton iterations at each; at the wall's nodes, the charge against the formula at the solved pH | Converges at each; at most 12 at each; equal to 10⁻⁸ |
| Q5 | K1 on the working mesh and the finest level, the Tris-like buffer, +50 mV | Direct: the time of one Newton step against A₄'s. `SplitGmres`: accepted, converges and passes its gate; mean GMRES iterations against A₄'s | At most 1.3 times; at most 1.5 times |

At a total of zero the buffer's row is empty; the session may drop it there and solve the proton
excess alone, as the note foresees.

**Registered expectations, outside the verdict:** at zero bias on K1 the lumen's pH lies 0.3 to 1
unit below the reservoir's; and in Bf-R at a reservoir pH of 4.5 the wall carries less than half
of `σ₀`, because the lumen's pH is below the reservoir's.

**Reported, outside the verdict:** the pH along the axis and along the wall at ±100 mV for each
buffer; the free proton's share of the proton-excess flux; the mean wall charge of Bf-R at each
reservoir pH and each of ±100 mV; and, as far as the budget carries, the same case solved with HB
and B as two ordinary species (the error the note names) and with a finite reaction rate raised
until the answer stops moving.

## Part III — the cost of assembling the consistent model

**The models.** A, B and C as Spike 5a ran them, with C taken unchanged from
`origin/claude/spike-5a-consistent-pair` at `aa1c4f6`; and **C⁺**, the same model built to assemble
each flux once with `m_i` and the force once from the composition, with nothing assembled and then
cancelled. C⁺ is a model of its own or a variant made with `coupled.variant`'s `without`, as the
session judges best.

**Check before any measurement:** C⁺ returns C's current, transport number, flow and rest norm on
K1 at 0.1 M, at zero bias and +50 mV, to 10⁻⁸.

**The measures**, on K1 at 0.1 M on the working mesh and the finest level, and on the mesh of
`examples/05-clya-reference` at one state reached from A's ladder solution as Spike 5a reached it:
the median wall time of one Newton step, split into the residual's assembly, the Jacobian's
assembly and the linear solve; the wall time of the cell Péclet diagnostic and of the quantities
after the solve; and the number of steps in each compiled integrand.

| Mark | Measure | Passes at |
|---|---|---|
| Y1 | The time of one Newton step of C⁺ against B's, on each mesh | At most 1.25 times |
| Y2 | The time of one Newton step of C⁺, and of a whole run of C⁺ on K1's working mesh at +50 mV, against A's | At most 3 times, each |

B is v1 with its own dielectric pair, whose drift needs the potential's second derivatives. Y1 asks
that a clean build adds little to it; Y2 asks whether that term's cost is itself bounded. Spike 5a
measured B's step at 2.2 to 4.1 times A's and C's at 3.2 to 6.3 times, so Y2 may fail where Y1
holds.

**Reported, outside the verdict:** the same times with the integrands left uncompiled; where a C++
compiler is at hand, with `realcompile=True`, as a ceiling that `CON-07` keeps off the end-user
path; and the share of C⁺'s assembly that the decrement's drift and its force take.

## The verdicts

Each part has its own, and the report gives the three.

- **Part I.** *Scales:* X1, X2 and X3 hold. *Scales under the direct solver alone:* X1 holds and X2
  or X3 fails; 2D work goes on, and 3D with further species waits for work on the preconditioner.
  *Does not scale:* X1 fails.
- **Part II.** *Sound:* Q1, Q2, Q3 and Q5 hold; the verdict adds whether Q4 held, failed or was not
  reached. *Sound, over cost:* Q1, Q2 and Q3 hold and Q5 fails. *Not sound:* Q1, Q2 or Q3 fails;
  the report locates the failure, and step 2 needs another formulation.
- **Part III.** *Bounded:* Y1 and Y2 hold. *Bounded, with a remedy to plan:* Y1 holds and Y2 fails;
  Wave 1 weighs the recovered field that the decision log's row on Phase A's transport defers.
  *Not bounded:* Y1 fails.

A part is *inconclusive* where a check of it fails and cannot be repaired as a bug, or where A
aborts on a case a mark of it needs.

## Rules of the spike

- Every model beyond A and B is an extension in the spike's folder, run without a change to
  `pyproject.toml` or `uv.lock`. Where the extension interface, the case schema or the corrections
  schema cannot express something a model here needs, the session may patch `src/` on the spike's
  own branch, which is never merged; each patch is minimal and the report lists it with the
  shortcoming it works around. A₂'s numbers come from unpatched source, or the report shows that
  the patch leaves them unchanged.
- Every solve runs on one thread and alone on the machine while a time is taken. A time is the
  median of at least five Newton steps, and a ratio compares times taken in the same session.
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

The extensions; the data file; the cases and the scripts that run and score them; `results/` with
each run's manifest hash; and `report.md`, which gives the nanopnp commit, the checks' output, each
mark's number and verdict, each expectation's outcome, the reported measures, every patch, and what
the result means for steps 1 and 2 of Phase A, for `NUM-22` and for Rung 5. It commits on its own
branch, opens no pull request, and messages the parent session with the three verdicts and every
departure from this brief. The parent session has the result checked independently before
`00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
