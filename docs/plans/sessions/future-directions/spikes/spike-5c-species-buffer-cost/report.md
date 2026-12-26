# Spike 5c — the cost of further species, of the buffer's two equations and of assembly: report

| Part | Verdict | Why |
|---|---|---|
| I, further species | **Scales** | X1, X2 and X3 hold on both meshes |
| II, the buffer's two equations | **Not sound, by the brief's rule** | Q3 fails at its last total, and at that total alone. Q1, Q2, Q4, Q5 and Q6 hold |
| III, assembling the consistent model | **Bounded** | Y2 holds on all three meshes, and so does Y1 |

**Part II's verdict needs the author's ruling, and this report does not soften it.** The
[brief](brief.md) makes the part *not sound* where Q3 fails. Q3 fails because one Newton iterate, on the
step from 0.1 mM of buffer to none, takes the total to −2.5 × 10⁻⁹ of the salt, and the brief's gate stops
a solve below −10⁻¹². The two equations have a solution there, and a cold start reaches it. *Where Q3
fails*, below, has the evidence.

**Equilibrium is not reached in a pore of this length.** At acetic acid's published rate and ±100 mV, four
reacting species in K1's 6 nm pore carry conserved fluxes 16 and 19 % away from the reduction's, and lie
within 1.4 % of the model with no reaction at all.

Every solve ran on 22 and 23 December 2026 on `nanopnp` at `56d4aed`, with no change to `src/`. The checks
of each part passed and were committed before any mark of it was measured: Part I at `383891e`, Part III at
`2e86884` and Part II at `39382ff`. No model changed after a mark was seen.

## The marks

Each bound is the brief's. [marks-species.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/marks-species.csv),
[marks-buffer.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/marks-buffer.csv) and [marks-consistent.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/marks-consistent.csv) hold
every comparison, and the table gives the value closest to its bound.

| Mark | What it holds | Closest to its bound | Bound | Outcome |
|---|---|---|---|---|
| X1 | Every direct solve converges, no gate aborts | 30 of 30 | All | Holds |
| X1 | A₃'s step over A₂'s | 1.26 (finest) | 1.4 | Holds |
| X1 | A₄'s | 1.56 (finest) | 1.8 | Holds |
| X1 | A₃ᵐ's | 1.55 (finest) | 1.8 | Holds |
| X1 | A₄ᵐ's | 2.33 (working) | 2.6 | Holds |
| X2 | Every `SplitGmres` solve converges and passes its gate | 30 of 30 | All | Holds |
| X2 | Mean GMRES iterations over A₂'s | 1.006 (A₄, finest) | 1.15 | Holds |
| X2 | Newton iterations against the direct solver's | Equal everywhere | Within 1 | Holds |
| X3 | Fields against the direct solver's | 5.0 × 10⁻¹³ (velocity, A₄, finest) | 10⁻⁸ | Holds |
| Y1 | C⁺'s step over B's | 1.02 (ClyA) | 1.25 | Holds |
| Y2 | C⁺'s step over A's | 2.70 (K1, both meshes) | 3 | Holds |
| Q1 | pH against equilibrium | 1.7 × 10⁻⁴ (Tris-like, working) | 2 × 10⁻³ | Holds |
| Q1 | Total buffer against equilibrium | 0.22 % (Tris-like, working, at a rim) | 0.5 % | Holds |
| Q2 | Converges, no abort beyond A₂'s | 14 of 14, none | All, none | Holds |
| Q2 | Newton iterations over A₂'s 42 | 1.07 (Tris-like, 45) | 1.5 | Holds |
| Q2 | Balance of each conserved flux | 7.3 × 10⁻¹⁴ | 10⁻⁸ | Holds |
| **Q3** | **Converges at each total** | **Aborts at 0 mM** | Converges | **Fails** |
| Q3 | Newton iterations at 10, 1 and 0.1 mM | 6 at each | 12 | Holds |
| Q4 | Converges at each pH, and its Newton iterations | 6 at each; 9 for the cold start at pH 7 | 12 | Holds |
| Q6 | The highest `s` reached | 10⁶ | At least 10⁵ | Holds |
| Q6 | Conserved fluxes at that `s` | 3.3 × 10⁻⁵ (proton excess, −100 mV) | 2 × 10⁻³ | Holds |
| Q6 | pH along the axis at that `s` | 4.2 × 10⁻⁴ (−100 mV) | 2 × 10⁻³ | Holds |
| Q6 | A flux at `s` = 0 differs | 19.7 % (total buffer) | More than 5 % | Holds |
| Q5 | Bf's direct step over A₄'s | 1.11 (finest) | 1.3 | Holds |
| Q5 | `SplitGmres` converges; mean GMRES iterations over A₄'s | 4 of 4; 0.97 (working) | All; 1.2 | Holds |
| Q5 | Fields against the direct solver's | 2.4 × 10⁻¹³ (velocity, finest) | 10⁻⁸ | Holds |

### The registered expectations

[results/expectations.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/expectations.csv) holds each. **All three held.**

| Expectation | Measured | Registered |
|---|---|---|
| The lumen's mean pH lies below the reservoir's at rest | 0.60 (Tris-like) and 0.65 (acetate-like), on both meshes | 0.4 to 0.9 |
| Bf-R's wall at pH 4.5 and +50 mV | 0.31 of `σ₀` | 0.25 to 0.4 |
| At `s` = 1 and ±100 mV, the total buffer's and the proton excess's fluxes against Bf's | +19.0 % and −15.9 % | More than 10 % |
| At `s` = 1 and ±100 mV, the pH along the axis against Bf's | 0.152 | More than 0.1 |

## What the runs show

### Part I: a third and a fourth species

**The cost follows the kind of species, and hardly the mesh.** Each ratio is a step's time over A₂'s.

| Model | Unknowns, finest | Direct, working | Direct, finest | `SplitGmres`, working | `SplitGmres`, finest |
|---|---|---|---|---|---|
| A₂, seconds a step | 109,007 | 0.52 | 3.31 | 0.61 | 4.33 |
| A₃ | 128,581 | 1.24 | 1.26 | 1.25 | 1.30 |
| A₄ | 148,155 | 1.49 | 1.56 | 1.59 | 1.71 |
| A₃ᵐ | 128,581 | 1.51 | 1.55 | 1.53 | 1.58 |
| A₄ᵐ | 148,155 | 2.33 | 2.24 | 2.25 | 2.27 |
| Null: a second A₂ | 109,007 | 1.01 | 1.02 | 1.02 | 1.00 |

- **A tracer costs a quarter of a step, and most of it is the linear solve.** On the working mesh under the
  direct solver two tracers add 0.25 s, of which the factorisation and solve take 0.18 s.
- **An ion of a mixture costs in assembly.** Every row reads every ion through the driver, so A₄ᵐ's
  Jacobian takes 2.7 times A₂'s on the working mesh against A₄'s 1.2 times. Their linear solves take the
  same time.
- **`SplitGmres` does not see the further species.** Its iterations average 42 on the working mesh and 43 on
  the finest for every model. In 2D it is the slower solver, by 14 to 44 % a step.
- **Newton takes six iterations at each of the three biases**, for every model, mesh and solver.

### Part II: what the reduction gets right

- **It holds rest.** The worst error in pH is 1.7 × 10⁻⁴, beside a rim, and falls on the finer mesh.
- **It conserves, and it converges.** The largest imbalance is a main ion's, at 7 × 10⁻¹⁴ of its flux. The
  Tris-like buffer takes nine iterations from a cold start and six at every other point.
- **It is the limit of the reacting species.** As `s` rises from 1 to 10⁶ the largest difference in a
  conserved flux falls from 19 % to 3 × 10⁻⁵. Each decade above `s` = 10³ takes nearly a decade from the
  fluxes. The gap in pH levels off near 4 × 10⁻⁴ from `s` = 10⁵. The two models discretise the pH
  differently, which may be the reason; no finer mesh was run to test it.
- **The regulated wall adds no iteration.** Bf-R takes six at each step of pH.

| Reservoir pH | Wall over `σ₀`, +50 mV | ±100 mV | Free proton's share of the proton excess's flux, +50 mV |
|---|---|---|---|
| 7 | 0.968 | 0.969 | 0.31 |
| 6 | 0.813 | 0.816 | 0.30 |
| 5 | 0.483 | 0.485 | 0.37 |
| 4.5 | 0.309 | 0.309 | 0.55 |
| 4 | 0.168 | 0.165 | 0.81 |
| 3.5 | 0.076 | 0.075 | 0.95 |

With K1's fixed charge at pH 4 the free proton's share is 0.70 to 0.75. In the Tris-like buffer it is below
10⁻⁴.

### Where Q3 fails

The acetate-like buffer converges at 10, 1 and 0.1 mM in six iterations each. The step to zero, started
from the state at 0.1 mM, aborts: *The total buffer gate fails: T over the salt = −2.49809e−09 at r = 2 nm,
z = −2.33456 nm.* A second run repeats every digit.

[results/buffer/dilute-diagnosis.json](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/buffer/dilute-diagnosis.json) locates it. **It was run after
the mark and no mark reads it.** The model, the gate and the path of Q3 are as they were.

| Diagnosis | Outcome |
|---|---|
| The same step, its gate replaced by a record | Converges in 5 iterations |
| The total's minimum over the salt at each iterate | 2.2 × 10⁻⁸ at the start, then 1.8 × 10⁻⁸, 1.1 × 10⁻⁸, 2.1 × 10⁻⁹, **−2.5 × 10⁻⁹**, −1.0 × 10⁻¹⁷ |
| Its current, transport number and flow against a cold start at zero | Within 4 × 10⁻¹⁶ |
| Its pH against the cold start's, over the fluid | Within 6 × 10⁻¹⁴ |
| The cold start at zero, its gate in place | Converges at 0 and +50 mV |
| The gate in place, one more total at 0.01 mM | Aborts at −2.5 × 10⁻¹¹ |
| The gate in place, one more total at 0.001 mM | Converges in 5 iterations at each |

- **The gate stops an iterate, not a solution.** The first undamped Newton step overshoots zero at the wall,
  the next one lands on it, and the converged total is inside the brief's floor. The positive minima before
  it are read beside the reservoirs, where the new value of zero is already imposed.
- **The overshoot is Newton's own error.** It falls a hundredfold when the last total falls tenfold, which
  is quadratic. The product of the total and the pH in the fluxes is what Newton linearises.
- **The floor allows for rounding, as the brief says, and an overshoot is not rounding.** A path to exactly
  zero meets the gate unless its last total is near 0.001 mM or below.

This session changed neither the floor nor the path, because either would have turned a failed mark after it
was seen. The author can rule in one of three ways: that Part II stands as *not sound*; that the gate should
read the converged state, or an iterate at a wider floor, with Q3 measured again; or that a reservoir
without buffer is reached cold or through one more total.

### Is the reaction fast enough?

**No, for the acetate-like buffer in K1.** F4 at `s` = 1 sits beside the uncoupled model and not beside the
reduction, at both signs of the bias.

| Acetate-like, +100 mV | Reduction (Bf) | F4, published rate | F4, uncoupled |
|---|---|---|---|
| Total buffer's flux, mol/s | 5.31 × 10⁻¹⁸ | 6.32 × 10⁻¹⁸ | 6.36 × 10⁻¹⁸ |
| Proton excess's flux, mol/s | 2.20 × 10⁻¹⁷ | 1.85 × 10⁻¹⁷ | 1.83 × 10⁻¹⁷ |
| The lumen's mean pH | 3.304 | 3.407 | 3.415 |
| Largest gap in pH from Bf, axis and wall | | 0.152 and 0.152 | 0.165 and 0.165 |
| Whole current against Bf's | | −0.23 % | −0.24 % |

![The pH along the axis at +100 and −100 mV, for the reduction, the published rate and no reaction](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/axis-pH.png)

- **The Tris-like buffer hides the question.** Its conserved fluxes at `s` = 1 lie within 1.2 × 10⁻⁴ of Bf's
  with or without a reaction. Its free protons do lag: `−log₁₀ c_H` on the axis is 0.052 from Bf's at
  `s` = 1, while the pH from the ratio of B to HB is within 4 × 10⁻⁴. Its rate constant is assumed and the
  direct path through OH⁻ is left out, so the 0.052 is an indication only.
- **F4 is affordable.** It takes six Newton iterations a step after a cold start of 18 to 20, five or six for
  each decade of `s`, and 1.4 to 1.6 times A₄'s direct step.

**A longer membrane helps slowly.** The largest gap in pH along the axis at `s` = 1, and the total buffer's
and the proton excess's fluxes at +100 mV against Bf's:

| Membrane | +25 mV | +50 mV | +100 mV | +150 mV | Crosses 0.1 near | Fluxes at +100 mV |
|---|---|---|---|---|---|---|
| 6 nm | 0.031 | 0.070 | 0.152 | 0.223 | 70 mV | +19.0 %, −15.9 % |
| 13 nm | 0.028 | 0.062 | 0.131 | 0.191 | 80 mV | +9.6 %, −14.2 % |
| 30 nm | 0.019 | 0.041 | 0.085 | 0.126 | 120 mV | +3.9 %, −9.6 % |

The crossings are read between the points. No thickness here brings F4 within 0.1 of Bf's pH at 150 mV, and
at 30 nm the fluxes still differ by up to 14 %.

![The largest pH difference on the axis against the bias, for three membranes](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/length.png)

### Part III: the cost of the consistent model

| Mesh | Elements | A, seconds a step | B over A | **C⁺ over B (Y1)** | **C⁺ over A (Y2)** | C over A | Nulls, A and B |
|---|---|---|---|---|---|---|---|
| K1, working | 2,890 | 0.485 | 2.67 | **1.01** | **2.70** | 4.01 | 1.00, 1.00 |
| K1, finest | 12,145 | 3.43 | 2.72 | **0.99** | **2.70** | 4.26 | 1.03, 1.02 |
| ClyA | 44,316 | 21.6 | 2.08 | **1.02** | **2.24** | Not timed | 0.97, 1.02 |

- **A clean build costs what B costs.** On K1 C⁺ compiles to 1,234 steps, against B's 1,228, C's 1,916 and
  A's 696.
- **The cost is the decrement's drift**, whose integrand reads the potential's second derivatives in each
  ion's row. Without that drift C⁺'s assembly on the working mesh falls from 1.60 s to 0.59 s, near A's
  0.44 s. Without its force it stays at 1.59 s.
- **The ratio to A falls on ClyA**, because the linear solve costs every model the same and is 59 % of A's
  step there, against 39 % on K1's working mesh.
- **Compiling the integrands is what makes the model affordable.** Uncompiled, C⁺'s assembly takes 23 s
  against 1.7 s as shipped. With a C++ compiler it takes 0.41 s, which is 2.5 times faster than as
  shipped in the same process, and A gains 2.4 times. Building the three models took 160 s. That is a
  ceiling, because `CON-07` keeps a compiler off the end user's path.

One whole run of the program at +50 mV on K1's working mesh, warm-started from rest, once each:

| Model | Newton, s | Run, diagnostic as shipped, s | Run, diagnostic compiled, s |
|---|---|---|---|
| A | 3.0 to 3.1 | 4.3 | 3.6 |
| B | 8.2 to 8.4 | 20.0 | 12.3 |
| C⁺ | 8.3 to 10.1 | 20.1 | 15.1 |
| C | 11.0 to 16.0 | 35.6 | 25.8 |

The shipped Péclet diagnostic costs B 7.7 s, near the 8.4 s of its six Newton steps. The review's finding
holds: `species_cell_peclet` is evaluated without `Compile`.

## Against the review's prototype

| Measure | Prototype | This session |
|---|---|---|
| X1, tracers, working and finest | 1.26 and 1.55; 1.26 and 1.64 | 1.24 and 1.49; 1.26 and 1.56 |
| X1, a mixture's ions, working and finest | 1.5 to 1.6 and 2.3; 1.52 and 2.24 | 1.51 and 2.33; 1.55 and 2.24 |
| X2, mean GMRES iterations | 41 to 43 | 42 to 43 |
| X3, fields | Within 5 × 10⁻¹³ | Within 5 × 10⁻¹³, the mixture's ions included |
| Q1 | 1.7 × 10⁻⁴; 0.22 % | 1.7 × 10⁻⁴; 0.22 % |
| Q2, iterations | 43 and 42 against 42 | 45 and 42 against 42 |
| **Q3** | **5 to 6 iterations** | **6 at 10, 1 and 0.1 mM; aborts at 0** |
| Q4 | 6 to 8, and 10 cold | 6, and 9 cold |
| Q5, step over A₄'s, working mesh | 1.12 | 1.09; 1.11 on the finest |
| Q5, GMRES iterations | 40 to 41 | 40 |
| Q6, uncoupled, +100 mV | +20 %, −17 %, 0.16 | +19.7 %, −17.1 %, 0.165 |
| Q6, `s` near 10⁵ | 0.015 %, 3 × 10⁻⁴ | 0.016 %, 3.6 × 10⁻⁴ |
| Q6, published rate | +19 %, −16 %, 0.15 | +19.0 %, −15.9 %, 0.152 |
| Expectations | 0.60 to 0.65; 0.31 | 0.60 to 0.65; 0.31 |
| Y1, Y2 | 1.05 to 1.2; about 2.6 | 0.99 to 1.02; 2.24 to 2.70 |
| Compiled steps, printed lines | C⁺ 2,172, B 2,160, C 3,398 | The same, counted the same way |

Two builds made apart agree, and Q3 is the one difference. The brief does not record the gate the prototype
ran with.

## The checks

[checks-species.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/checks-species.txt), [checks-consistent.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/checks-consistent.txt) and
[checks-buffer.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/checks-buffer.txt) are the scripts' own output. Every check passes.

| Part | Check | Outcome | Bound |
|---|---|---|---|
| I | Na⁺, or both ions, split into two of a mixture is A₂ at +50 mV | 2 × 10⁻¹⁶ | 10⁻⁸ |
| I | A neutral tracer at 50 mM leaves A₂ unchanged | 4 × 10⁻¹⁶ | 10⁻⁸ |
| I | A cation tracer at rest is at Boltzmann's distribution | 2.3 × 10⁻³ | 5 × 10⁻³ |
| III | **C⁺ is C on K1, +50 mV and 0 mV** | 3 × 10⁻¹⁶ and 5 × 10⁻¹² | 10⁻⁸ |
| III | **C⁺ is C on K2 at rest** | 3 × 10⁻¹⁴ | 10⁻⁸ |
| III | C through the library is Spike 5a's record | 2.9 × 10⁻⁶ | 5 × 10⁻⁶ |
| II | **Bf without buffer at pH 7 is A₂'s main ions, +50 mV** | 2.5 × 10⁻⁷ | 5 × 10⁻⁶ |
| II | **Bf beside an uncharged wall returns to uniform** | 8 × 10⁻¹⁵ | 10⁻⁸ |
| II | **Bf-R with `pK_s` = −10 is Bf** | 2.7 × 10⁻¹⁴ | 10⁻⁸ |
| II | **Bf with Bf-R's charge frozen is Bf-R** | The same double-precision numbers | 10⁻⁸ |
| II | F4 at `s` = 0 is four tracers in v1's rows | 3.4 × 10⁻¹¹ | 10⁻⁶ |
| II | Bf's gradients against central differences | 4.7 × 10⁻⁷ | 10⁻⁶ |

The brief's checks are in bold, and it lists none for Part I. The transport number is undefined at rest, so
C⁺'s check at 0 mV reads the Na⁺ current instead. In the frozen-charge check the two solves took different
Newton paths, and their fields differ by 2 × 10⁻¹⁶.

**The session's own F4 check was set twice more before it passed.** v1's rows solve every species over one
concentration, and from a cold start the positivity gate aborted on OH⁻ at 10⁻⁹ M and again at 1 mM. The
check now holds all four species at 50 mM. The models did not change.

## How the models were built

No file of `src/` changed. Every model is a subclass or a term's replacement in
[extension/nanopnp_spike5c.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/extension/nanopnp_spike5c.py), and C is Spike 5a's own file, byte for
byte from `aa1c4f6` (git blob `effdb285`).

| Model | How it is built | Rows |
|---|---|---|
| A₂ | The object the program builds for the case | v1's |
| A₃, A₄ | `Electrolyte` subclassed: each tracer takes the file's ion wall function alone | v1's own, one per species |
| A₃ᵐ, A₄ᵐ | The same subclass: each further ion holds Na⁺'s or Cl⁻'s correction models under its own name | v1's own, one per species |
| C⁺ | `CoupledModel` with each `D_i` read as `μ_i RT`, and v1's dielectric force replaced by the composition's | v1's |
| Bf | `CoupledModel` with two further fields and two further slots | v1's for the main ions, two composite ones |
| F4 | The same base with four further fields, each with a flux and a source | v1's for the main ions, four scaled ones |

- **A tracer has no part in the steric flux.** v1's steric term loops over every species, so a tracer
  of zero size would still cost a gradient in every ion's row. One replaced term leaves it out.
- **C⁺ is what the brief says it is.** On the sharp split it is B with each `D_i` set to `m_i`. The
  force is `−½|∇φ|² (1 − χ) Σ_i (∂ε_r,f/∂c_i) ∇c_i`, so nothing of the blend is assembled.
- **Bf's charge enters once.** The trace species are added to the mobile charge that Poisson's row and
  the body force already read, so neither term was rewritten.

### What a case could not state

[results/refusals.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/refusals.txt) holds the program's own words, from
[scripts/refusals.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/scripts/refusals.py).

| Asked for | What the program does |
|---|---|
| A further species, charged or neutral | **The schema accepts it, and the run then fails with an uncaught `KeyError`** |
| A concentration for each species | Refused by the case schema |
| A composition for each reservoir | Refused by the case schema |
| `SplitGmres` | Refused: only `umfpack` and `superlu` are registered |
| A species without its own fits, in a corrections file | Refused: the mobility and the steric diameter are required |
| An acid–base pair, in a corrections file | Refused: no such key |

The first row is a defect of v1 beside this spike. `nanopnp run` ends with *The error KeyError is
unexpected*, where a refusal should name the species and the corrections file.

## Gates

Every solve here but ClyA's ladder and Part III's eight whole runs calls `CoupledModel.solve` itself, so the
warning from Spike 5b applies. This is what each gate of the pipeline did.

| Gate | How it was applied |
|---|---|
| Mesh quality and names | By the program's `deployed_mesh`, on every mesh |
| Wall distance (`NUM-34`) | By the program's `check_wall_distance`, on every mesh. The smallest sample is above zero on each |
| Positivity, packing, the potential's increment (`NUM-17`) | By the model's own `gates`, at every iterate |
| The two current routes (`NUM-26`) | By the program's `qoi.extract`, on the main ions at every bias but zero |
| Charge conservation | Not applicable: no case deposits a charge |

**The program accepts every mesh of the spike.** `nanopnp run` with `epnp-ns` ends with exit code 0 on K1's
three meshes, on its 13 and 30 nm membranes and on K2's third level, each at rest, and the mesh's hash in
each run is that of the library's solves ([results/accepted-meshes.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/accepted-meshes.csv)). On
ClyA it ends with exit code 0 at +50 mV. A cold start at +50 mV in the 13 nm pore stops at v1's positivity gate,
so the spike's paths all start at rest.

On a trace model the packing gate reads the main ions, which are the only species with a size. F4 adds
v1's positivity gate on its four species. Bf adds the brief's gate on the total buffer, and its pH keeps
every trace concentration positive.

## Choices the brief leaves open

| Choice | Reason |
|---|---|
| The total buffer's unknown is over the case's nominal total; the pH is solved as itself | Both are of order one, and a path of totals or of pH carries its state over unchanged |
| The total's row is over the same constant. The proton row is over `ln 10 (D_H c_H + D_OH c_OH + D_HB T f_HB f_B)` at the reservoirs | It makes the pH's diffusive coefficient 1 there. It is a constant of each solve, so the row stays conservative |
| F4's unknowns and rows are each over the reservoir's value | The brief asks it of the unknowns |
| F4's sources are written as a reservoir value times one less a product of scaled unknowns | The reservoirs satisfy `K_a` and `K_w`, so no constant is rounded twice |
| `s` climbs to 10⁶ | One decade past the brief's least, fixed before any solve |
| A step is timed at the converged state at +50 mV, on the residual of the step to +100 mV; on ClyA, on a fixed random vector | At a converged state the residual is rounding, and GMRES would be timed on noise. A direct solve's time does not depend on the vector |
| Each entry keeps its factorisation's analysis between repeats, but on ClyA | Newton does so after its first step. Five factors of ClyA's do not fit in memory, so each solve there is a whole factorisation |
| Q1 samples the program's gate points | They are each element's vertices, edge midpoints and centroid, moved 10⁻⁴ of the way to the centroid so that a wall's sample is the fluid's |
| A mean over the lumen is weighted by `r` | It is the mean over the cross-section's area |
| F4 is timed under the direct solver alone | The brief asks nothing of its split |
| Q3's and Q4's paths start from their own state of rest | The brief starts both at +50 mV |
| Q4's count at pH 7 includes the cold solve at zero bias | It is the stricter reading |

## The constants

[data/buffers.yaml](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/data/buffers.yaml) holds every constant with its source and how far this session
could check it. **One stands in its primary paper's own abstract, and none was read in a primary
paper's text.** No constant was fitted.

| Constant | Value | How far it was checked |
|---|---|---|
| Acetic acid's dissociation | 7.8 × 10⁵ s⁻¹ | In the abstract of Jackopin and Yeager (1972), with 4.4 × 10¹⁰ M⁻¹ s⁻¹ for the recombination |
| TrisH⁺'s diffusivity | 7.91 × 10⁻¹⁰ m²/s | Derived here from the limiting conductivity of Tris·HCl in the abstract of Klein and Bates (1980) |
| H⁺, OH⁻ and acetate's diffusivities | 9.311, 5.273 and 1.089 × 10⁻⁹ m²/s | Handbook values (Vanýsek, *CRC Handbook*), consistent with tabulated limiting conductivities. The handbook was not opened |
| Acetic acid's diffusivity | 1.21 × 10⁻⁹ m²/s | A secondary table. Vitagliano and Lyons (1956) could not be opened |
| Water's recombination | 1.09 × 10¹¹ M⁻¹ s⁻¹ | From the Arrhenius parameters of Natzle and Moore (1985) as a university text quotes them. The paper could not be opened |
| Both pKa and pK_w | 8.07, 4.76 and 14.0 | Both pKa are the brief's. Secondary quotations of Bates and Hetzer (1961), Goldberg *et al.* (2002) and Bandura and Lvov (2006) agree to 0.01 |
| **Neutral Tris's diffusivity** | 7.91 × 10⁻¹⁰ m²/s | **Assumed** equal to TrisH⁺'s. It enters Q1, Q2 and Q5 |
| **TrisH⁺'s dissociation** | 340 s⁻¹ | **Assumed**, from `K_a` and a diffusion-controlled recombination. It enters reported numbers alone |

No mark depends on an assumed value in a way that could turn it: Q1's equilibrium and Q2's balance
hold for any diffusivity, and Q5 times a step.

## Patches and departures

**No patch.** No file of `src/` changed, so A₂'s numbers, and A's and B's, come from unpatched source.

**Void sets.** Four comparisons failed the brief's null ratio. Every set is kept in `results/`.

| Set | Repeats | Null ratio | Retaken with | Null ratio |
|---|---|---|---|---|
| Part I, K1's finest, direct | 13 | 0.910 | 61 | 1.019 |
| Part III, K1's finest | 25 | 0.935 (A), 1.001 (B) | 61 | 1.033 (A), 1.020 (B) |
| Part III, ClyA, Y1 | 25 | 1.075 (B) | 35 | 1.020 |
| Part II, K1's working mesh, `SplitGmres` | 25 | 1.076 | Not retaken: no mark reads it, and this report does not quote it | |

The repeats were raised once, before any retake was read, because the quartiles of a step lay up to 44 %
apart. The machine is a virtual one, and its speed drifts over minutes. On ClyA the second A lay at 0.973 of
the first, so Y2's comparison stands and was not measured twice; Y1's three entries were timed again in a
process of their own. In the first set there C⁺ took 1.08 of B's step.

**Departures from the brief**

- A first timing run of Part I was stopped for a push after some minutes, before any of its times was
  read, and was started again.
- A restart of the container lost ClyA's first set at round 11 of 25, before any of its times was read.
  It was taken again from its start.
- On ClyA each linear solve is a whole factorisation, its analysis included, for every model alike.
  Newton's own steps after the first keep the analysis. Five models' factors do not fit in 15 GiB.
- The remaining reported runs of Part III were stopped once for a push and started again.
- Q3's script ended at the abort without keeping its record. It now records the abort, and the same solves
  were run again. They repeat the first run's iterations and its failing value to every digit printed.
- The diagnosis of Q3 was added after the mark, and no mark reads it.
- The runs that show the program accepts K1's and K2's meshes were made after the marks, not before. The
  library had put each mesh through the program's own mesh and wall-distance gates before its first solve.
- A few short reads of files ran beside the void set of Part III on K1's finest mesh, and none beside its
  retake but two looks at a log.

## What the result means

### For step 1 of Phase A

- **Plan by the kind of species.** A dilute species that no correction reads costs about a quarter of a step.
  One further ion of a salt costs half a step, and a cation and an anion together make a step 2.2 to 2.3
  times as long.
- **The driver's open point is not a point of cost.** Any driver that reads every ion couples every row.
- **A dilute species needs a scale of its own.** v1's update test and its damping do not see one far below
  the salt, and the cold start then aborts. Step 1 should scale each species by its reservoir's value.
- **The schemas are the work.** The library solved three and four species, each at a concentration of its
  own, without a patch. The case and the corrections file cannot state any of it, and a species missing from
  the corrections file fails with an uncaught `KeyError`, which is a defect of v1 to fix now.

### For step 2 of Phase A

- **The formulation passes every test of its physics**: rest, conservation, a regulated wall, and the limit of
  fast reactions. What failed is how a solve gets to exactly no buffer.
- **The choice between the reduction and reacting species has to be made by buffer and pore.** The note calls
  the interconversion fast enough to treat as instant. For a weak acid near pH 4 in a 6 or 13 nm membrane
  at 100 mV it is not: the reduction misses the conserved fluxes by 10 to 19 % and the pH by 0.13 to 0.15.
- **The note's claim about uncoupled species does not hold here either.** At acetate's published rate the
  uncoupled model is within 1.4 % of F4's fluxes and 0.014 of its pH.
- **F4 is a candidate and not a fallback.** Once warm it converges at the published rate in as many
  iterations as Bf, and it contains the reduction as its limit. Its price is two more fields, a cold start of
  18 to 20 iterations, and a rate constant for each buffer, which for Tris this session could not find. As
  built here it scales each species by its reservoir's value, so it cannot state a reservoir without buffer.
- **What a pH error costs a regulated group** is at most 0.58 of a charge for each unit of pH, so 0.15 is up
  to 0.09 of a charge. That is this report's estimate from the titration curve and not a solve.

### For `NUM-22`

`SplitGmres` took further species, composite rows and a coupled pH field without a change, at the iteration
count of two species. On this evidence further species do not wait for work on the preconditioner. No 3D
mesh was solved, and in 2D the direct solver stays the faster.

### For Rung 5

- **Bounds that these runs support:** a clean build at no more than 1.25 times B and 3 times v1 a step. The
  measured values are 0.99 to 1.02 and 2.24 to 2.70.
- **No continuation regression** appeared on K1 beyond Q3's: at every other warm-started point each model took
  six Newton iterations or fewer, as v1 does.
- **Two costs are v1's own to remove.** The cell Péclet diagnostic should be compiled, which takes 25 to
  40 % off a whole run of B, C⁺ or C. The decrement's drift is the rest, and a recovered field for the
  second derivatives is the remedy the decision log already names. Y2 holds, so it is not required.

### What the spike does not show

- One radius, one wall charge, one salt and biases up to 150 mV, with no stabilisation. ClyA was timed at one
  state, for Part III alone.
- No unequal reservoirs, no polyprotic buffer and no comparison with a measured pH series.
- K1's thicker membranes ran on the working mesh, at positive bias, with the acetate-like buffer alone.

## Reproducing it

Each script puts the spike's `extension/` on its own path, so nothing is installed. From the repository's
root, with `$WORK` a folder outside it:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
SPIKE=docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost
run() { script=$1; shift; uv run --frozen python $SPIKE/scripts/$script.py "$@"; }

run species checks --work $WORK/species
for mesh in working level4; do
    for model in A2 A3 A4 A3m A4m; do run species path --work $WORK/species --mesh $mesh --model $model; done
    run species time --work $WORK/species --mesh $mesh --repeats 61
done
run species score --work $WORK/species

run consistent checks --work $WORK/consistent
for mesh in working level4; do run consistent time --work $WORK/consistent --mesh $mesh; done
# A's ladder through the program, from a copy of examples/05-clya-reference's case in $WORK/clya:
uv run --frozen nanopnp mesh reference --out $WORK/clya/clya-reference.msh
uv run --frozen nanopnp run $WORK/clya/clya-0.5M-plus50mV.case.yaml \
    --store $WORK/clya/store --run-dir $WORK/clya/run-A
run consistent clya --work $WORK/clya
run consistent clya-Y1 --work $WORK/clya
for job in steps share uncompiled realcompile score; do run consistent $job --work $WORK/consistent; done
for model in A B C C+; do for how in shipped compiled; do
    run consistent whole --work $WORK/whole-$model-$how --model $model --diagnostic $how
done; done

run buffer checks --work $WORK/buffer
for model in A2 tris-like acetate-like; do run buffer path --work $WORK/buffer --model $model; done
for job in dilute diagnose regulated; do run buffer $job --work $WORK/buffer; done
for model in tris-like acetate-like; do
    for mesh in working level3; do run buffer rest --work $WORK/buffer --mesh $mesh --model $model; done
    for bias in 0.1 -0.1; do run buffer limit --work $WORK/buffer --model $model --bias=$bias; done
done
for nm in 6 13 30; do run buffer length --work $WORK/buffer --length $nm; done
for mesh in working level4; do
    run buffer split --work $WORK/buffer --mesh $mesh
    run buffer time --work $WORK/buffer --mesh $mesh
done
run buffer score --work $WORK/buffer
run accept --work $WORK/accept
run figures
```

Each record of a solve holds the commit, the script, the mesh's hash and the solve's own record, and the
eight whole runs hold their manifests' hashes. The settings are those of
[cases/k1.case.yaml](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/cases/k1.case.yaml) and of `examples/05-clya-reference`.

**Core-hours:** 10.0 of the 24 allowed, by [results/core-hours.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5c-species-buffer-cost/results/core-hours.csv), with the
void, lost and stopped runs counted.

## After the independent check

Added on 23 December 2026. The parent session's check is `check.md` in this folder, at `c65fe7a` on the
branch `claude/festive-allen-gqh2w1`. No model was solved and nothing was timed for this section. It reads the
committed results, this session's own log and K1's three meshes, built again from the case with the same
hashes. **No mark, verdict or result file changed.** Where this section contradicts the text above, this
section holds.

**The three verdicts stand**, and Part II stays *not sound*, as registered, on Q3 alone. The session accepts
every finding of the check but one part of the last: the third level could not have shown Q6's plateau
falling, because it does not refine the axis inside the pore.

### Q3: the overshoot belongs to any charged species

The report says that Newton linearises the product of the total and the pH. **That is incomplete.** In
v1's rows, with no pH field, the checker's acetate tracer overshoots to −1.58 × 10⁻⁹ on the same step and
its cation to −5.0 × 10⁻¹⁰, against Bf's −2.5 × 10⁻⁹. Its neutral tracer stays within rounding.

The explanation that fits all four is that Newton linearises the product of a concentration and every field
that the concentration itself moves. A charged species moves the potential, and in Bf the total moves the pH
as well. A neutral tracer moves neither, so its step is linear and exact. The checker's overshoots fall a
hundredfold when the last total falls tenfold, as Bf's do, which is what a neglected product gives. No run
separates the potential's share of Bf's overshoot from the pH's.

The report also offers the author a ruling "with Q3 measured again". **No further run is needed.** The solves
without the gate, this session's and the checker's, already show what a gate on the converged state would
give: five iterations, to the cold start's state. Whether Part II counts as sound for planning is the
author's ruling.

### Part III: Y2 holds with a thin margin

| C⁺'s step over A's | Ratio of medians | Ratio of minima | Middle 95 % of a bootstrap over rounds |
|---|---|---|---|
| K1, working | 2.70 | 2.72 | No repeats kept |
| K1, finest | 2.70 | 2.49 | 2.27 to 2.99 |
| ClyA | 2.24 | 2.07 | 2.04 to 2.47 |
| The checker's run | 2.83 | 3.04 | Not given |

The bootstrap draws whole rounds from the committed repeats, 20,000 times.

- *Bounded* stands because the brief scores medians. On K1's finest mesh 2 % of the bootstrap's draws lie
  above 3, so a plan should count about three times A's step, as the checker says.
- **The bound of 3 times v1 suggested for Rung 5 is withdrawn.** A test at 3 could fail by noise alone. The
  suggested 1.25 times B keeps its margin: the bootstrap gives 0.87 to 1.09 on K1's finest mesh and 0.96 to
  1.14 on ClyA, and the checker measures 1.015.

### The scan over thickness does not show equilibrium being approached

This session ran F4 without reaction in the 6 nm membrane alone. With the checker's two runs beside it, the
largest gap in pH along the axis at +100 mV is:

| Membrane | No reaction | Published rate | What the reaction closes |
|---|---|---|---|
| 6 nm | 0.165 | 0.152 | 0.013, or 8 % |
| 13 nm | 0.145 (the checker's) | 0.131 | 0.014, or 10 % |
| 30 nm | 0.099 (the checker's) | 0.085 | 0.014, or 14 % |

- **"A longer membrane helps slowly" is withdrawn as a statement about the reaction.** From 6 to 30 nm the
  gap falls by 0.067 at the published rate and by 0.066 with no reaction.
- The column *Crosses 0.1 near* says where the two models' pH agree to 0.1. It does not say where the
  reaction becomes fast enough.
- The check records no fluxes without reaction at 13 or 30 nm, so how much of the fluxes' gain with length is
  the reaction's is not known.
- **"Equilibrium is not reached in a pore of this length" holds for the case run**: 10 mM of acetate at pH 4,
  in K1's pore, at ±100 mV. The same limit applies to the sentence on "a weak acid near pH 4" under *For step
  2 of Phase A*. Another acid, total, pH or pore needs its own solve.

### The record of the times

**Not every set is kept in full.** These are kept as medians, minima and quartiles alone:

- Part I on K1's working mesh, under both solvers, and on the finest mesh under `SplitGmres`;
- Part III on K1's working mesh;
- the two void sets on K1's finest mesh;
- the reported assembly times: the decrement's share, the uncompiled forms and the C++ build.

The scripts began to write every repeat at `fc7c41b`, after those sets were taken, and the reported assembly
times never did. The container holds no other copy, so none is added here. Each ratio of medians can still be
recomputed from the medians in the files, but its spread cannot.

**The repeats were raised three times, not once.** Each rise followed a void null ratio, and came before any
set that used it was timed. The marks of each void set had been seen by then, and all of them held.

| When, UTC | The void set just read | What was raised |
|---|---|---|
| 22 December, 21:45 | Part I, K1's finest (0.910) | K1's finest mesh from 13 to 25 for Part III, and from 13 to 31 for Part II, a count never used |
| 22 December, 22:26 | Part III, K1's finest (0.935) | K1's finest mesh to 61, for both retakes and for Part II; ClyA from 11 to 25 |
| 23 December, 02:59 | Part III, ClyA, Y1 (1.075) | The retake of Y1 on ClyA to 35 |

### Departures the report did not list

**A development run of Part II came before that part's checks.** It is the row `development-part-II` of
`core-hours.csv`: 136 s from 20:46 on 22 December. It took a composition that no mark uses, 30 mM of the
Tris-like buffer at pH 7.8 and +25 mV, on K1's working mesh. It showed this session that:

- Bf converges in nine iterations from cold and six at +25 mV, with its conserved fluxes balanced;
- `SplitGmres` takes 39 to 43 iterations on it, with every field within 4 × 10⁻¹⁵ of the direct solver's;
- F4 converges in 17 iterations from cold and in five or six at each `s` from 0 to 10⁴, with its conserved
  fluxes within 7 × 10⁻⁵ of Bf's at every `s`.

The models did not change after it. The record of Part I's checks, written just before it started, holds the
hash of the extension as committed. **One statement above is wrong because of it:** the ladder of `s` was not "fixed before
any solve". It was written at 20:53, after this session had seen F4 converge to `s` = 10⁴ on that
composition, and before any check or mark of Part II.

Two smaller runs belong here too. The 22 s of `development-part-I` included the acetate-like half of Part II's
second check, which gave the same numbers as the check later did. A short probe of check 3b, made before the
checks were committed, is missing from `core-hours.csv`.

**F4's sources had no check before the marks.** The brief asks for none. This session's own check ran at
`s` = 0, where the sources vanish, and at altered values of `K_a` and `K_w`. Q6 does not close that gap: it
tests the equilibrium that the sources hold, and a source wrong by a constant factor would reach the same
limit. The results at `s` = 1, the third expectation among them, therefore rested on the code alone until the
checker compared the sources with an integral of its own, to 3 × 10⁻⁶.

### The third level is not a finer mesh where these errors sit

The plateau near 4 × 10⁻⁴ is Q6's gap in pH between F4 and Bf, and not Q1's error. **This session disagrees
that its value on the third level, 4.27 × 10⁻⁴, tests its cause.** Inside the membrane the third level has the
working mesh's own nodes on the axis, 0.52 to 0.66 nm apart, so nothing there was refined. The finest mesh
has 0.45 to 0.48 nm.

The committed profiles point to the mesh, without proving it:

- For the acetate-like buffer the largest gap sits at z = +2.47 nm at `s` = 10⁵ and at 10⁶, for both signs of
  the bias. It sits there at `s` = 10⁶ for the Tris-like buffer too. Up to `s` = 100 it changes side with
  the bias.
- It rises slightly from `s` = 10⁵ to 10⁶, from 4.0 to 4.2 × 10⁻⁴ at −100 mV. A lag of the reaction would fall.
- Averaged along the axis at `s` = 10⁶ the gap is 8 × 10⁻⁵.

The cause stays open until a mesh refined along the axis is run. Q6's bound is 2 × 10⁻³, so the mark does not
depend on it.

**The finding on Q1's error is right, and has the same reason.** For the Tris-like buffer the pH's error falls
by 4 % and the total's by 10 %. The worst points lie at the upper rim, where the two meshes have the same nodes
on the wall, about 0.05 nm apart. "Falls on the finer mesh" therefore says nothing about convergence, and Q1's
second mesh is a weak test of refinement. Q1 holds on both meshes, with the pH's error 11 times below its
bound and the total's 2.3 times.

### The author's ruling on Part II

On 23 December 2026 this session asked the author "Does Part II count as sound for planning Wave 1?" The
author answered: "Sound." **Part II therefore counts as sound for planning Wave 1.** Its registered verdict
stays *not sound*, on Q3 alone, and no mark, gate or floor changes.

With the question this session recommended that the plan include a rule for how the gate treats a species at
or near zero concentration. The parent session's reading in `check.md` asks for the same rule. The ruling
does not say what that rule should be.
