# Spike 5b — the coupled two-ion flux and its stabilisation: brief

**Status:** approved by the author on 22 December 2026, as written, after an independent review
of the first draft and that reviewer's second pass and final read (Opus 5.6 at high effort, the same
day). This commit precedes every measured solve of the spike, and the file is not edited afterwards;
the spike's report records every departure from it. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

This is the second of three parts of Spike 5 of [00-overview.md](../../00-overview.md): part (b), the
coupled two-ion Stefan–Maxwell flux and its `streamline` and `crosswind` stabilisation. It decides
step 3 of Phase A in
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md), *Step 3*,
which the decision log's row *Phase A re-ordered* makes conditional on it. Spike 5a's
[brief](../spike-5a-consistent-pair/brief.md) defines model C, the cases K1 and K3, the lumen's
core, the spread and the rest norm, and they are used here as defined there. Its verdict of *sound*
stands after its [independent check](../spike-5a-consistent-pair/check.md).

## The question

Can a symmetric two-ion Onsager flux be assembled on the kernel as it stands, keep the state of
rest and the Newton solve of the diagonal law, and take a stabilised mode that vanishes with the
mesh and rescues an under-resolved double layer, at what cost to the Newton step? The spike tests
the form of the law and its numerics with a friction of realistic size. It does not test a
parameterisation: its third coefficient is a stand-in taken from v1's own fits, and step 3's comes
from measured data.

## The law and its data

Each ion's flux relative to the solvent is `N_i = −Σ_j L_ij ∇μ̃_j`, with `μ̃_j` model C's potential
(the ideal, electric, steric and decrement parts), and the convective part is v1's. In the solve's
units, with the driver `⟨c⟩` and the wall distance `d` of `PHY-10` and both ions' fitted
`D_i(⟨c⟩, d)` and `m_i = μ_i RT` (`PHY-14`):

```
t_± = m_± / (m_+ + m_−)            D_s = t_− D_+ + t_+ D_−
𝒟_+ = D_s / (2 t_−)                𝒟_− = D_s / (2 t_+)
ξ   = 1/(m_+ + m_−) − 2 t_+ t_− / D_s

−c_+ ∇μ̃_+ = N_+/𝒟_+ + (ξ/⟨c⟩)(c_− N_+ − c_+ N_−)
−c_− ∇μ̃_− = N_−/𝒟_− + (ξ/⟨c⟩)(c_+ N_− − c_− N_+)
```

With `a = 1/𝒟_+`, `b = 1/𝒟_−`, `x = ξ/⟨c⟩` and `Δ = ab + x(a c_+ + b c_−)`, the inverse is closed:
`L_++ = c_+(b + x c_+)/Δ`, `L_−− = c_−(a + x c_−)/Δ` and `L_+− = L_−+ = x c_+ c_−/Δ`. It is
symmetric, and positive definite wherever `ξ ≥ 0` and both concentrations are positive.

- **What the data are, and what they are not.** In a neutral bulk at `c_± = ⟨c⟩` the three
  coefficients return v1's conductivity and transport number, from `m_±`, and at zero current the
  coefficient `D_s` on the salt's thermodynamic force that v1's two `D_i` imply. Nothing but the
  corrections file is read, and no coefficient is written into the code. `D_s` from
  `willems2020_nacl` is 1.54, 1.48 and 1.43 × 10⁻⁹ m²/s at 0.1, 0.5 and 1 M, and the diagonal
  law's value, `2 m_+ m_−/(m_+ + m_−)`, is 0.87, 0.79 and 0.74 of it. **This is not the measured
  salt diffusion.** The Fickian coefficient is `D_s` times the thermodynamic factor, which in v1,
  in C and in S alike is Borukhov's steric factor: 1.06, 1.34 and 1.74 at 0.1, 0.5 and 1 M. v1's
  Fickian value is therefore 1.6, 2.0 and 2.5 × 10⁻⁹ m²/s, against a measured value near 1.5 over
  this range (a handbook figure, not checked for this brief), and at 1 M the diagonal law's 1.8 is
  the nearer of the two. Mark R3 therefore compares S with v1, never with experiment, and step 3's
  thermodynamic factor has to come from activity data, as the note says.
- **The friction's size.** Its share of the bulk resistance, `ξ (m_+ + m_−)`, is 0.13 at 0.1 M and
  0.26 at 1 M. `ξ` is positive over the whole range of the fits, because both ions' `D_i` exceed
  `m_i` there; the session asserts it at every integration point of every scored state.
- **The wall.** `D_i` and `m_i` carry the same ion wall function, so every pair diffusivity scales
  with it and the symmetry is kept.
- **What changes against C and against v1.** With `ξ = 0` and `𝒟_i = m_i` the law is C's. In a
  neutral bulk its migration is v1's and C's; its diffusion potential follows `m_+ − m_−`, where
  v1's follows `D_+ − D_−`. Where co-ions are depleted the cross term vanishes and the counter-ion
  moves with `𝒟_i`, which exceeds `m_i` by 14 % at a local driver of 0.1 M and 34 % at 1 M: surface
  conduction rises. That is the note's hypothesis for the double layer, and the spike reports its
  size without judging it.

## The models and the stabilised modes

Every model runs on `willems2020_nacl` with every correction on.

- **A, v1.**
- **C⁺, the diagonal law:** Spike 5a's law, rebuilt through the `model` door so that each flux is
  assembled once and its stabilisation term takes `m_i`. Spike 5a's C is a `Registrar.variant`,
  which keeps v1's stabilisation term and with it `D̃_i`, so it cannot run a mode of its own.
- **S, the coupled prototype:** C⁺ with its fluxes replaced by the law above, and nothing else
  changed: C's body force and C's reservoir values. It is built through the same door.
- **S₀**, a check: S with `ξ` forced to zero and `𝒟_i` set to `m_i`.

The models are an extension in the spike's folder. A model registered through that door takes no
continuation ladder (`NUM-18`), so every model here is solved without one, as in Spike 5a. Every
case is a sharp split, so the solid blend that C⁺ carries is never exercised: the coupled flux
across `PHY-20`'s blend band is outside this spike.

Three modes are compared, each on the transport rows alone. The flow terms of `reference` are left
out: the P2/P1 pair is stable without them, they cost an order of convergence and six times the
Newton steps (`knowledge/06-numerics-fem/04-stabilisation.md`, §4.3.3), and the coupled flux does
not touch them.

| Mode | A | C⁺ and S |
|---|---|---|
| `none` | v1's | The same |
| `sl`, the streamline term alone | v1's `supg` | v1's operator, fed the model's own diffusivity and wind |
| `slcw`, streamline and crosswind | A subclass of `StreamlineStabilisation` with the crosswind on and a name of its own, registered by the extension | The same operator, fed the model's own diffusivity and wind |

- **C⁺'s own diffusivity** is `m_i`, and its wind is the sum of its drifts, as v1's is.
- **S, candidate P (per species).** Row `i` is read as a scalar advection–diffusion row,
  `N_i = −𝔻_ii ∇c̃_i − c̃_i b_i`, with `𝔻_ii = L_ii/c̃_i` and `b_i` everything else of the row over
  `c̃_i`: the other ion's whole gradient, and the flow's part `−Pe ũ` as v1 writes it. Both are
  finite as `c̃_i → 0`. v1's `τ_i`, `ν_K` and `P_b` take `(𝔻_ii, b_i)` at the iterate, with v1's
  approximate residual `b_i · ∇c̃_i`. The crosswind viscosity of this form is bounded by
  `𝔻_ii max(0, Pe_K − 1)`, so it vanishes wherever the model's own cell Péclet number is at most 1.
- **S, candidate M (composite).** Where P fails T1 or T2 the session builds one other form, of its
  own design, that treats the two rows together, and commits the form's description before
  measuring any mark on it.

**Checks before any measurement:**

- *The law, away from neutrality.* At `(c_+, c_−)` = (1, 0.01), (0.01, 1), (2, 0.5) and (0.1, 0.1) M,
  each at 0.1 nm and 3 nm from the wall, the coefficients taken from the assembled code satisfy the
  two friction equations above by substitution, not through the closed form, to a relative 10⁻¹².
  On a manufactured state with unequal concentrations the assembled flux of each ion equals
  `−Σ_j L_ij ∇μ̃_j`, with `μ̃_j` differenced as in Spike 5a's check of the operator, to a median
  relative difference of 10⁻⁷.
- *The bulk.* A bulk evaluation of S's coefficients returns v1's `m_+ + m_−`, `t_+` and `D_s` to
  10⁻¹² at 0.01, 0.1, 0.5, 1 and 3 M.
- *The models.* On K1 at 0.1 M and +50 mV, reached from zero bias: C⁺ returns the current, transport
  number and flow of Spike 5a's C, taken unchanged from `origin/claude/spike-5a-consistent-pair` at
  `aa1c4f6`, to 10⁻⁸ under `none`; S₀ returns C⁺'s to 10⁻⁸ under `none`, `sl` and `slcw`; and S's
  assembled `L` is symmetric to rounding with a positive smaller eigenvalue at every integration
  point.

## The cases, the paths and the pilot

| Case | Pore | Electrolyte | What it tests |
|---|---|---|---|
| K1 | 5a's: radius 2 nm, membrane 6 nm, wall charge −0.05 C/m² | 0.1 M and 1 M | Rest, the Newton solve, the shift |
| U | K1's pore with no wall charge | 0.1 M and 1 M, +50 mV | That the bulk's conduction is assembled as v1's |
| K3 | 5a's: uncharged, 1 M against 0.15 M | Each model at its own reversal bias | That the bulk's salt transport is assembled as v1's |
| P | The pore of `tests/tier2/numerics/test_stabilised_mode.py`: radius 2 nm, membrane 13 nm, `maxh_nm: 5` | 0.5 M, +50 mV, `epnp-ns` with every correction on | The stabilised modes |

- **Meshes.** K1, U and K3 take 5a's working mesh, and K1 also its two finest levels for rest. P
  takes wall sizes of 0.8, 0.4 and 0.2 nm at −0.05 C/m² for the vanishing of the bias, and the
  pinned configuration below for the rescue.
- **Paths.** K1 and U start at zero bias and reach a bias by warm-started steps of 50 mV. P reaches
  its state with the mode fixed: the wall charge from zero in steps of at most 0.02 C/m² at zero
  bias, then +25 mV and +50 mV, each solve handed the last one's state. Every model takes the same
  path.
- **The reversal bias** of K3 is the applied bias at which the total current is below 10⁻³ of the
  model's own at zero applied bias, found by a secant from 0 and +10 mV. The *salt flux* there is
  `(I_Na − I_Cl)/(2F)`, with each ion's current taken by the reaction flux.
- **The pilot, on A alone,** runs before C⁺ or S is solved on P. It measures A's *bias of the
  current*, `|I_mode − I_none|/|I_none|`, at the three wall sizes for `sl` and `slcw`. It then
  finds the *pinned configuration*: the first of `(wall_h_nm, σ)` = (1.0, −0.12), (1.0, −0.16),
  (1.2, −0.12), (1.2, −0.16), (1.5, −0.16) at which A under `none` aborts at a gate on the path and
  A under `slcw` converges. If none of the five serves, mark T2 is *not testable*. The knowledge
  base's tables for this pore are not comparable: they climb stages 1 to 5 of the `NUM-18` ladder,
  which is `pnp` with no flow and every correction off, under `reference`.

**What the review's rough prototype has already measured.** The reviewer built A, C⁺ and S at
library level and ran parts of every mark, on a loaded machine. Its numbers set several bounds
below, and the report compares the session's with them.

| Measure | Prototype's value |
|---|---|
| R1, K1 | Na⁺ spread 0.0068 at 0.1 M and 0.0035 at 1 M on the working mesh, lower on both finer ones. Rest norm over C⁺'s on the working mesh, the third level and the finest: 1.01, 1.00 and 1.01 at 0.1 M; 1.09, 1.08 and 1.14 at 1 M |
| R2, U | Current within 7 × 10⁻⁵ of A's at 1 M and 2 × 10⁻⁵ at 0.1 M |
| R3 | Salt flux within 1 × 10⁻⁴ of A's; C⁺'s 21.9 % below. Reversal bias: A 33.71 mV, C⁺ 32.87, S 32.91 |
| N1, K1 | Iterations equal to C⁺'s at 0.1 M for 0 to +150 mV, and at 1 M for 0 and +50 mV |
| T1, bias of the current at 0.8, 0.4, 0.2 nm | Under `sl`: A 4.07, 3.22, 0.83 %; C⁺ 5.15, 4.33, 1.11 %; S 4.94, 4.30, 1.11 %. Under `slcw` at 0.8 nm: 4.06, 5.11 and 4.92 %; S has no `slcw` result at the two finer sizes |
| T2 at (1.0, −0.12) | All three abort under `none`. Iterations under `slcw`: A 92, C⁺ 120, S 115; under `sl`: A 88, S 102; C⁺ was not run under `sl` |
| T4, mean seconds a step on K1 at 0.1 M, working mesh | `none`: A 0.7, C⁺ 2, S 3; `slcw`: A 1.2, C⁺ 7, S 17. S over C⁺ under `none` reached 1.85 on finer meshes of K1 and about 2.1 on P's coarsest |

## Marks, on the prototype S

| Mark | Kind | Case and mode | Measure | Passes at |
|---|---|---|---|---|
| R1 | Structure, rest | K1, both concentrations, the working mesh and the two finest levels, `none` | Each ion's spread; the rest norm | Spread at most 0.01; rest norm at most 1.5 times C⁺'s on the same mesh, and lower at the finest level than at the level before |
| R2 | Assembly, the bulk's conduction | U, both concentrations, `none` | The current and the transport number against A's | Within 0.1 % and 0.001 |
| R3 | Assembly, the bulk's salt transport | K3, `none` | The salt flux at the model's reversal bias against A's at A's | Within 1 % |
| N1 | The solve | K1, both concentrations, the working mesh, the path 0, ±50, ±100, ±150 mV, `none` | Convergence by `NUM-16`'s criterion; Newton iterations in total against C⁺'s; gate aborts | Converges; at most 1.5 times C⁺'s; none that C⁺ does not have |
| T1 | Stabilised, the bias vanishes | P at −0.05 C/m², wall sizes 0.8, 0.4 and 0.2 nm, `sl` and `slcw` | The bias of the current | Falls from each level to the next; at each level at most 1.5 times A's under the same mode; at 0.8 nm at least half of A's |
| T2 | Stabilised, the rescue | P at the pinned configuration, `slcw` | Convergence on the path; Newton iterations in total against A's and against C⁺'s under `slcw`; the positivity gate | Converges at every step; at most 1.5 times A's and 1.2 times C⁺'s; the gate passes |
| T4 | Cost | K1 at 0.1 M on the working mesh, and P at 0.2 nm; `none` and `slcw` | The median wall time of one Newton step against C⁺'s under the same mode, with no other solve running | At most 2.5 times under `none` and 3 times under `slcw` |

- A solve of S that aborts or does not converge fails the mark that needed it. T1 is *not testable*
  where A aborts on it. T2 is *not testable* where no configuration is pinned; where C⁺ aborts
  there under `slcw`, T2 is judged against A alone and the report says that the diagonal law
  shares whatever S shows. T4 is *not testable* where C⁺ aborts on it, and the verdict then says
  *cost untested*.
- R2 and R3 are identities of the law in a neutral bulk. They catch an error of assembly and cannot
  tell a right law from a wrong one in a double layer; the check away from neutrality does that.
- T1 allows S more bias than A because the streamline term's added diffusion is `b²h²/(4𝔻)` below
  a Péclet number of 1. For migration that is `m_i² E² h²/(4 D_i)` in v1 and `m_i E² h²/4` in C⁺,
  larger by `D_i/m_i`; in S a counter-ion's is `𝒟_i E² h²/4`, larger still. T1's lower bound at
  0.8 nm fails an operator that is nearly switched off.
- **Containment, a check of the code.** On S's converged `slcw` states of T1 and T2, the crosswind
  viscosity is zero at every sampled point whose own cell Péclet number is at most 1, and positive
  somewhere at 0.8 nm. A violation by P is a bug, repaired before the verdict. For M it is a mark,
  and M takes T1 and T2 as P does.

**Registered expectations, outside the verdict.** The report says whether each held.

- C⁺'s salt flux at its reversal bias on K3 lies more than 10 % below A's.
- S's reversal bias on K3 lies 0.5 to 1.5 mV below A's, because the diffusion potential follows
  the mobilities.
- S and C⁺ under `none` abort at the pinned configuration, as A does.
- The rescue needs the streamline term alone: S under `sl` converges at the pinned configuration.

**Reported, outside the verdict:**

- Every measure above for A and C⁺ beside S's, and T2 under `sl` beside `slcw`.
- The shift of the current, the transport number, the flow and the counter-ion's concentration at
  the wall between A, C⁺ and S, on K1 at ±50 and ±150 mV and both concentrations, with the share of
  the current carried within 0.5 nm of the wall.
- Each model's reversal bias on K3 and its salt flux at zero applied bias.
- Each ion's spread and the rest norm on K1 under `sl` and `slcw`, for A, C⁺ and S: what a
  stabilised mode costs the state of rest.
- The transport number's bias beside the current's in T1, and the observed rate of each.
- The wall time of one Newton step of S and of C⁺ against A's, under `none` and under `slcw`, and
  where the time goes. Whether that cost is acceptable is a question about A, and the author's.
- What the extension interface could express and what it could not: how the model's own
  diffusivity and wind reached the stabilisation and the Péclet diagnostic, and whether a
  composite slot was needed.

**The verdict** is the first of these that applies.

1. **Inconclusive:** a check fails and cannot be repaired as a bug, or A or C⁺ aborts on a case of
   R1, R2, R3 or N1. The report says which.
2. **Not realised:** R1, R2, R3 or N1 fails. The coupled flux, as this brief defines it, does not
   hold on the kernel. The report locates the failure, and Phase A plans the diagonal law, with the
   Einstein relation exact, as its step 3.
3. **Realised, without a stabilised mode:** R1, R2, R3 and N1 hold, P fails T1 or T2, and M fails
   T1, T2 or its containment, or could not be built within the budget, which the verdict then
   says. The author rules whether step 3 ships under `none` alone, which is `NUM-11`'s production
   policy, or falls back.
4. **Stabilised by a composite form:** the same, and M passes T1, T2 and its containment where P
   does not. Wave 1 plans a composite stabilisation slot with step 3.
5. **Stabilised per species:** P passes T1 and T2. v1's per-species operators serve, fed the
   model's own diffusivity and wind.

Where T2 is not testable, verdicts 4 and 5 are given on T1 and carry the words *rescue untested*.
Where T1 is not testable and R1 to N1 hold, verdict 3 applies with the words *stabilisation
untested*, and M is not built. Where T4 fails, verdicts 3 to 5 carry *over cost*, and the report
says which term costs it. The words *rescue untested*, *over cost* and *cost untested* qualify a
verdict and never change its class.

## Rules of the spike

- The models and modes are an extension in the spike's folder, run without a change to
  `pyproject.toml` or `uv.lock`. Where the extension interface cannot express something a model or
  a mode here needs, the session may patch `src/` on the spike's own branch, which is never merged;
  each patch is minimal and the report lists it with the door's shortcoming. A's numbers come from
  unpatched source, or the report shows that the patch leaves them unchanged.
- Every solve runs on one thread. The pilot on A and the checks pass, and their output is
  committed, before any mark is measured on S. Each mark is measured once for each model and mode.
  A change to S or to candidate P after a mark is seen is the repair of a bug or nothing, and the
  report lists each.
- The session changes nothing under `tests/`, `data/`, `specification/` or `knowledge/`, and adds
  no dependency. No fitted coefficient is written into the code.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 24 core-hours of solves.

## What the session hands back

The extension; the cases and the scripts that run and score them; `results/` with each run's
manifest hash; and `report.md`, which gives the nanopnp commit, the pilot's and the checks' output,
each mark's number and verdict, each expectation's outcome, the reported measures, every patch,
and what the result means for step 3 of Phase A and for the decision log's row *Phase A
re-ordered*. It commits on its own branch, opens no pull request, and messages the parent session
with the verdict and every departure from this brief. The parent session has the result checked
independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
