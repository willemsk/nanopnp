# Spike 5b — the coupled two-ion flux and its stabilisation: brief

**Status:** first draft, awaiting an independent review and the author's approval. No solve of the
spike is measured before the approval is recorded here. It builds on Spike 5a's model C, whose
verdict of *sound* is under an independent check; if that check overturns the verdict, this brief
is withdrawn. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

This is the second of three parts of Spike 5 of [00-overview.md](../../00-overview.md): part (b), the
coupled two-ion Stefan–Maxwell flux and its `streamline` and `crosswind` stabilisation. It decides
step 3 of Phase A in
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md), *Step 3*,
which the decision log's row *Phase A re-ordered* makes conditional on it. Spike 5a's
[brief](../spike-5a-consistent-pair/brief.md) defines model C, the cases K1 and K3, the lumen's
core, the spread and the rest norm, and they are used here as defined there.

## The question

Can a symmetric two-ion Onsager flux be assembled on the kernel as it stands, hold what the
diagonal law holds, restore the salt diffusion the diagonal law loses, and take a stabilised mode
that vanishes with the mesh and rescues an under-resolved double layer, at what cost to the Newton
step? The spike does not ask whether the coupled law agrees with experiment better than v1: its
third coefficient is taken here from v1's own fits, and Rungs 2 to 4 test the data.

## The law and its data

Each ion's flux relative to the solvent is `N_i = −Σ_j L_ij ∇μ̃_j`, with `μ̃_j` model C's potential
(the ideal, electric, steric and decrement parts), and the convective part is v1's. In the solve's
units, with the driver `⟨c⟩` and the wall distance `d` of `PHY-10` and both ions' fitted
`D_i(⟨c⟩, d)` and `m_i = μ_i RT` (`PHY-14`):

```
t_± = m_± / (m_+ + m_−)            D_s = t_− D_+ + t_+ D_−
𝒟_+ = D_s / (2 t_−)                𝒟_− = D_s / (2 t_+)
ξ   = max(0, 1/(m_+ + m_−) − 2 t_+ t_− / D_s)

−c_+ ∇μ̃_+ = N_+/𝒟_+ + (ξ/⟨c⟩)(c_− N_+ − c_+ N_−)
−c_− ∇μ̃_− = N_−/𝒟_− + (ξ/⟨c⟩)(c_+ N_− − c_− N_+)
```

With `a = 1/𝒟_+`, `b = 1/𝒟_−`, `x = ξ/⟨c⟩` and `Δ = ab + x(a c_+ + b c_−)`, the inverse is closed:
`L_++ = c_+(b + x c_+)/Δ`, `L_−− = c_−(a + x c_−)/Δ` and `L_+− = L_−+ = x c_+ c_−/Δ`. It is
symmetric, and positive definite wherever `ξ ≥ 0`.

- **What the data are.** The three coefficients are those that return, in a neutral bulk at
  `c_± = ⟨c⟩`, v1's own conductivity and transport number (from `m_±`) and v1's own salt diffusion
  at zero current, `D_s`. Nothing but the corrections file is read, and no coefficient is written
  into the code. `D_s` from `willems2020_nacl` is 1.54, 1.48 and 1.43 × 10⁻⁹ m²/s at 0.1, 0.5 and
  1 M, within 4 % of the measured salt diffusion of NaCl; the diagonal law's value,
  `2 m_+ m_−/(m_+ + m_−)`, is 0.88, 0.79 and 0.75 of it. The share of the cation–anion friction in
  the bulk resistance, `ξ (m_+ + m_−)`, is 0.12 at 0.1 M and 0.25 at 1 M.
- **The floor.** `ξ` is positive from 10⁻³ M to 5 M at every wall distance, because both ions'
  `D_i` exceed `m_i` there. Below about 3 × 10⁻⁴ M the fits cross by less than 10⁻³, and the floor
  holds `ξ` at zero. The report says at which integration points of a scored state the floor acts.
- **The wall.** `D_i` and `m_i` carry the same ion wall function, so every pair diffusivity scales
  with it and the symmetry is kept.
- **What changes against C and against v1.** With `ξ = 0` and `𝒟_i = m_i` the law is C's. In a
  neutral bulk its migration is v1's and C's; its diffusion potential follows `m_+ − m_−`, where
  v1's follows `D_+ − D_−`. Where co-ions are depleted the cross term vanishes and the counter-ion
  moves with `𝒟_i`, which exceeds `m_i` by 14 % at 0.1 M and 34 % at 1 M: surface conduction rises.
  That is the note's hypothesis for the double layer, and the spike reports its size without
  judging it.

## The models and the stabilised modes

Every model runs on `willems2020_nacl` with every correction on.

- **A, v1**, and **C**, Spike 5a's prototype, taken unchanged from
  `origin/claude/spike-5a-consistent-pair` at `aa1c4f6`, with that commit recorded.
- **S, the coupled prototype:** C with its fluxes replaced by the law above, and nothing else
  changed: C's body force, C's solid blend and C's reservoir values.
- **S₀**, a check: S with `ξ` forced to zero and `𝒟_i` set to `m_i`.

S is an extension in the spike's folder, built as the session judges best: as further difference
terms on C's variant, or as a model of its own that assembles each flux once (5a's report
recommends the second). A variant takes no continuation ladder (`NUM-18`), so every model here is
solved without one, as in Spike 5a.

Three modes are compared, each on the transport rows alone. The flow terms of `reference` are left
out: the P2/P1 pair is stable without them, they cost an order of convergence and six times the
Newton steps (`knowledge/06-numerics-fem/04-stabilisation.md`, §4.3.3), and the coupled flux does
not touch them.

| Mode | A | C and S |
|---|---|---|
| `none` | v1's | The same |
| `sl`, the streamline term alone | v1's `supg` | v1's operator with the model's own diffusivity and wind |
| `slcw`, streamline and crosswind | `StreamlineStabilisation(crosswind=True)`, registered by the extension | The same operator with the model's own diffusivity and wind |

- **C's own diffusivity** is `m_i`, and its wind is the rest of its bracket. v1's `supg` on C would
  read `D̃_i`, the error 5a's report names; the report gives that inherited mode beside the own one.
- **S, candidate P (per species).** Row `i` is read as a scalar advection–diffusion row,
  `N_i = −𝔻_ii ∇c̃_i − c̃_i b_i`, with `𝔻_ii = L_ii/c̃_i` and `b_i` everything else of the row over
  `c̃_i`, the other ion's whole gradient included, less the flow's part as v1 writes it. Both are
  finite as `c̃_i → 0`. v1's `τ_i`, `ν_K` and `P_b` take `(𝔻_ii, b_i)` at the iterate, with v1's
  approximate residual `b_i · ∇c̃_i`.
- **S, candidate M (composite).** Only if P fails a stabilised mark may the session build one other
  form, of its own design, that treats the two rows together. It commits the form's description
  before measuring any mark on it.

**Checks before any measurement**, on K1 at 0.1 M and +50 mV, reached from zero bias, under `none`:
S₀ returns C's current, transport number and flow to 10⁻⁸; S's assembled `L` is symmetric to
rounding and its smaller eigenvalue is positive at every integration point of the converged state;
and a bulk evaluation of S's coefficients returns v1's `m_+ + m_−`, `t_+` and `D_s` to 10⁻¹² at
0.01, 0.1, 0.5, 1 and 3 M. Under `sl` and `slcw`, S₀ returns C's numbers under C's own modes to
10⁻⁸.

## The cases, the paths and the pilot

| Case | Pore | Electrolyte | What it tests |
|---|---|---|---|
| K1 | 5a's: radius 2 nm, membrane 6 nm, wall charge −0.05 C/m² | 0.1 M and 1 M | Rest, the Newton solve, the shift |
| U | K1's pore with no wall charge | 0.1 M and 1 M, +50 mV | That the bulk's conduction is v1's |
| K3 | 5a's: uncharged, 1 M against 0.15 M | Each model at its own reversal bias | The salt diffusion the third coefficient restores |
| P | The pore of `tests/tier2/numerics/test_stabilised_mode.py`: radius 2 nm, membrane 13 nm, `maxh_nm: 5` | 0.5 M, +50 mV | The stabilised modes |

- **Meshes.** K1, U and K3 take 5a's working mesh, and K1 also its two finest levels for rest. P
  takes its wall sizes from the knowledge base's two tables: 0.8, 0.4 and 0.2 nm at −0.05 C/m² for
  the vanishing of the bias, and the pinned configuration below for the rescue.
- **Paths.** K1 and U start at zero bias and reach a bias by warm-started steps of 50 mV. P reaches
  its state with the mode fixed: the wall charge from zero in steps of at most 0.02 C/m² at zero
  bias, then +25 mV and +50 mV. Every model takes the same path.
- **The reversal bias** of K3 is the applied bias at which the total current is below 10⁻³ of the
  model's own at zero applied bias, found by a secant from 0 and +10 mV. The *salt flux* there is
  half the sum of the two ions' particle fluxes through the pore.
- **The pilot, on A alone,** runs before S is solved on P. It measures A's bias of the current,
  `|I_mode − I_none|/|I_none|`, at the three wall sizes for `sl` and `slcw`. It then finds the
  *pinned configuration*: the first of `(wall_h_nm, σ)` = (1.0, −0.12), (1.0, −0.16), (1.2, −0.12),
  (1.2, −0.16), (1.5, −0.16) at which A under `none` aborts at a gate on the path and A under
  `slcw` converges. The knowledge base records the first under the `NUM-18` ladder and `reference`;
  the path and the mode differ here, so it is found again. If none of the five serves, mark T2 is
  *not testable* and the verdict says so.

## Marks, on the prototype S

| Mark | Kind | Case and mode | Measure | Passes at |
|---|---|---|---|---|
| R1 | Structure, rest | K1, both concentrations, the working mesh and the two finest levels, `none` | Each ion's spread; the rest norm | Spread at most 0.01; rest norm at most 1.2 times C's on the same mesh |
| R2 | Guard, the bulk | U, both concentrations, `none` | The current and the transport number against A's | Within 0.5 % and 0.002 |
| R3 | Structure, the third coefficient | K3, `none` | The salt flux at the model's reversal bias against A's at A's | Within 5 % |
| N1 | The solve | K1, both concentrations, the working mesh, the path 0, ±50, ±100, ±150 mV, `none` | Convergence by `NUM-16`'s criterion; Newton iterations in total against C's; gate aborts | Converges; at most 1.5 times C's; none that C does not have |
| T1 | Stabilised, the bias vanishes | P at −0.05 C/m², wall sizes 0.8, 0.4 and 0.2 nm, `sl` and `slcw` | The bias of the current | Falls from each level to the next; at each level at most 1.5 times A's under the same mode, or 1.5 × 10⁻³ where A's is below 10⁻³ |
| T2 | Stabilised, the rescue | P at the pinned configuration, `slcw` | Convergence on the path; Newton iterations in total against A's under `slcw`; the positivity gate | Converges at every step; at most 1.5 times A's; the gate passes |
| T3 | Stabilised, containment | P at the pinned configuration and at 0.2 nm, `slcw` | The crosswind viscosity at each sampled point against the model's own cell Péclet number | Zero wherever the Péclet number is at most 1 |
| T4 | Cost | K1 at 0.1 M on the working mesh, and P at 0.2 nm; `none` and `slcw` | The median wall time of one Newton step against C's under the same mode | At most 2 times C's |

A solve of S that aborts or does not converge fails the mark that needed it.

**Registered expectations, outside the verdict.** The report says whether each held.

- C's salt flux at its reversal bias on K3 differs from A's by more than 10 %. If C's is within
  5 %, R3 tells nothing apart and the verdict is *inconclusive*.
- S under `none` aborts at the pinned configuration, as A does. If it converges, T2 asks only that
  S under `slcw` converges too, and the report says so.
- S's reversal bias on K3 differs from A's by 1 to 5 mV, because the diffusion potential follows
  the mobilities.

**Reported, outside the verdict:**

- Every measure above for A and C beside S's, and C under v1's inherited `supg` beside its own.
- The shift of the current, the transport number, the flow and the counter-ion's concentration at
  the wall between A, C and S, on K1 at ±50 and ±150 mV and both concentrations, with the share of
  the current carried within 0.5 nm of the wall.
- Each model's reversal bias on K3 and its salt flux at zero applied bias.
- Each ion's spread and the rest norm on K1 under `sl` and `slcw`, for A, C and S: what a
  stabilised mode costs the state of rest.
- The transport number's bias beside the current's in T1, and the observed rate of each.
- What the extension interface could express and what it could not: where the model's own
  diffusivity and wind reach the stabilisation and the Péclet diagnostic, and whether a composite
  slot was needed.
- The wall time of one Newton step of S against A's, and where the time goes.

**The verdict** is the first of these that applies.

1. **Inconclusive:** a check fails and cannot be repaired as a bug, A or C aborts on a case a mark
   needs, or C meets R3. The report says which.
2. **Not realised:** R1, R2, R3 or N1 fails. The coupled flux, as this brief defines it, does not
   hold on the kernel. The report locates the failure, and Phase A plans the diagonal law, with the
   Einstein relation exact, as its step 3.
3. **Realised, without a stabilised mode:** R1, R2, R3 and N1 hold, and T1, T2 or T3 fails for P
   and for M where M was built. The author rules whether step 3 ships under `none` alone, which is
   `NUM-11`'s production policy, or falls back.
4. **Stabilised by a composite form:** the same, and M passes T1, T2 and T3 where P does not. Wave 1
   plans a composite stabilisation slot with step 3.
5. **Stabilised per species:** P passes T1, T2 and T3. v1's per-species slots serve, fed the
   model's own diffusivity and wind.

Where T2 is not testable, verdicts 4 and 5 are given on T1 and T3 and carry the words *rescue
untested*. Where T4 fails, verdicts 3 to 5 carry *over cost*, and the report says which term costs
it. Neither moves the class.

## Rules of the spike

- S is an extension in the spike's folder, run without a change to `pyproject.toml` or `uv.lock`.
  Where the extension interface cannot express something a model or a mode here needs, the session
  may patch `src/` on the spike's own branch, which is never merged; each patch is minimal and the
  report lists it with the door's shortcoming. A's numbers come from unpatched source, or the
  report shows that the patch leaves them unchanged.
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
