# Spike 5a — v1's closures in the variational structure, and rest at zero bias: brief

**Status:** third draft of 22 December 2026, revised after an independent review of the first and
that reviewer's second pass on the next (Opus 5.6 at high effort, the same day), awaiting the
author's approval of its marks. The approval is recorded here in a commit made before any measured solve of
the spike runs, and the file is not edited afterwards; the spike's report records every departure
from it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

This is the first of three parts of Spike 5 of [00-overview.md](../../00-overview.md): part (a), the
variational pair of v1's own closures with the Einstein relation exact, and its state of rest. The
coupled Stefan–Maxwell flux and its stabilisation are Spike 5b; the cost of further species, of the
buffer's two equations and of compiled assembly is Spike 5c. Both build on this part's model. The
structure is that of
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md), *The
structure*, and the result feeds Wave 1 of
[01-project-replan-input.md](../../01-project-replan-input.md).

## The question

Can v1's fitted laws, its Borukhov sterics and its permittivity fit be placed in one free-energy
structure on the kernel as it stands, so that the model rests at zero bias as the structure
promises, at what cost to the Newton solve, and with what shift of the quantities v1 was validated
on? The spike measures a state of rest, a convergence and a shift. It does not ask whether the
consistent model agrees with experiment better than v1: consistency is not accuracy, and that is
Rung 4's question.

## The models compared

Every model runs on `willems2020_nacl` with every correction on and `numerics.stabilisation: none`.

- **A, v1:** `epnp-ns` with no switch away from the validated default.
- **B, v1 with its pair:** A with `physics.dielectric_gradient_forces: true` (`PHY-23`), whose
  momentum term takes the whole gradient of the permittivity.
- **C, the prototype:** a model registered beside `epnp-ns` that differs from A in three things and
  in nothing else.
  1. *The Einstein relation is exact, on the mobility.* In the diffusive, steric and decrement parts
     of each ion's flux the diffusivity is `μ_i RT`, with `μ_i` as `PHY-14` gives it, so that each
     flux is `−μ_i c_i ∇μ̃_i`.
  2. *The decrement is in each chemical potential:* `μ_i^diel = −½ ε_0 (∂ε_r/∂c_i) |∇φ|²`, with
     `∂ε_r/∂c_i = (1 − χ) ∂ε_r,f/∂c_i` under a solid fraction `χ` (`PHY-23`'s NOTE).
  3. *The body force is* `ρ_ion E + Σ_i μ_i^diel ∇c_i`, with the same `μ_i^diel`. Only the
     concentrations' gradients enter: never the blend's `∇χ` or `∇ε_p`, and never a wall distance's.
- **E, C_S**, the controls: E is A with change 1 alone, and so without the decrement; C_S is C
  without the force that cancels the blend's solid parts, the error the note warns of.
- **C_D**, reported only: C with the relation exact on the diffusivity instead, `μ_i = D_i/(RT)`.

**How C is built.** C is an extension in the spike's folder (`docs/guide/extensions.md`), a
`Registrar.variant` of `epnp-ns` run with `physics.dielectric_gradient_forces: true`, because the
kernel hands a term the solid blend only under that switch and a term without it would drop the
factor `1 − χ` with no error. C is then B's terms with two added: the difference `μ̃_i − D̃_i`, in
the solve's units, on the diffusive, steric and decrement parts of each flux; and a force that
cancels the `∇χ` and `∇ε_p` parts of B's momentum term. The first draft's reviewer built C this way
with no change to `src/`. A variant takes no continuation ladder (`NUM-18`), so every model here, A and B
included, is solved without one: each case starts at zero bias and reaches a bias by a sweep that
warm-starts each step from the last. A cold start at +50 mV failed the positivity gate for A and C
alike in the review's probes.

**The log branch's C.** `numerics.log_variables` excludes the switch, and v1's dielectric terms
refuse the log branch. Mark L1 therefore takes C built a second way, with the switch off and its
dielectric terms written for `w_i = ln c̃_i`, where `∂ε_r/∂c_i = (∂ε_r/∂w_i)/c_i`. It serves the
sharp split alone, and so case K1 alone.

**Checks before any measurement**, on case K1 at 0.1 M and +50 mV, reached from zero bias:
C with its changes switched off returns B's current, transport number and flow to 10⁻⁸, and with the
switch off as well returns A's; C with change 1 alone switched off returns B's to 10⁻⁸, because under
the sharp split and a permittivity with no wall fit the whole gradient of the permittivity is the
composition's alone; and the log branch's C, run in the primitive branch, returns C's to 10⁻⁸.

## The cases, the meshes and the measures

| Case | Pore | Electrolyte | What it tests |
|---|---|---|---|
| K1 | Cylinder, radius 2 nm, membrane 6 nm, reservoir 20 nm, wall charge −0.05 C/m², sharp split | NaCl at 0.1 M and at 1 M | The structure, the Newton solve, the shift |
| K2 | K1 with a solid fraction supplied through `inputs.eps_r`: 1 in the membrane, falling to 0 across 0.15 nm centred on the wall and on the membrane's faces, on a grid of 0.01 nm or finer that covers the membrane | The same | The structure across `PHY-20`'s blend band |
| K3 | K1's pore with no wall charge | 1 M in `cis` against 0.15 M in `trans` (`FR-48`), zero applied bias | That no osmotic offset has entered the force |
| K4 | `examples/05-clya-reference` | 0.5 M, +50 mV | The shift on the validated pore, as far as the budget carries |

- **Meshes.** K1's four levels halve `(maxh_nm, wall_h_nm)` from `(4, 0.2)` through `(2, 0.1)` and
  `(1, 0.05)` to `(0.5, 0.025)`. K2 takes the last two alone, because a coarser wall does not
  resolve the half of the band that lies in the fluid. The *working mesh* is `maxh_nm: 4` with
  `wall_h_nm: auto` (`NUM-30`). The levels are not a uniform refinement: only the wall's edges take
  the wall size, and the element count rises by less than four a level. No mark is therefore an
  order of convergence.
- **The lumen's core** is the fluid with `|z| ≤ L/2 − 0.5 nm`, which leaves out the mouths' sharp
  rims, where the decrement's second derivatives of the potential are singular.
- **The spread** of an ion's `μ̃_i` is the root mean square, under the axisymmetric measure without
  its `2π`, over the lumen's core, of `ln c̃_i + z_i φ̃ + μ̃_i^st + μ̃_i^diel` less its value in the
  reservoir, in units of `RT`; `μ̃_i^st = −(a_i³/a_0³) ln(1 − Φ)` is the potential of `PHY-05`'s
  flux. It is evaluated with this one expression for every model, `μ̃_i^diel` and its factor `1 − χ`
  included, with `χ` read from the case's supplied field where the kernel hands a model none.
- **The rest norm** is the L² norm of the velocity over the whole fluid at zero bias, in the
  solve's units, as the run's record gives it.

In the review's probes of K1 at 0.1 M the rest norm of A fell over the four levels from
9.5 × 10⁻⁴ to 1.0 × 10⁻⁴, and C's and E's fell likewise: the flow at rest is the discretisation's on
these meshes, for v1 as for the prototype, as `NUM-01`'s Taylor–Hood pair predicts for a force that
is nearly a gradient. The spread is what tells the fluxes apart: for Na⁺ at 0.1 M about 0.32 in A at
every level, 0.022 in E and 0.005 to 0.007 in C. The flow at rest against A's is what tells the
forces apart: on K2 at a wall size of 0.05 nm C's rest norm was 0.9 of A's and C_S's was 10.8 of it.

## Marks, on the prototype C

Three marks test the structure: the spread tests the fluxes, and the flow at rest against v1's tests
the body force. The controls are expected to fail them. Two marks are guards, which v1 also meets.

| Mark | Kind | Case | Measure | Passes at |
|---|---|---|---|---|
| S1 | Structure, the fluxes | K1, both concentrations, the working mesh and the two finest levels | Each ion's spread | At most 0.01; at most a tenth of A's on the same mesh; at the finest level at most 1.1 times its value at the level before, wherever it exceeds 0.005 |
| S2 | Structure, the fluxes | K2, both concentrations, both levels | Each ion's spread | As S1, the working mesh left out |
| S3 | Structure, the force | K1 at its four levels and K2 at its two, both concentrations | The rest norm | Falls from each level to the next; at most three times A's at every level; and on K2 at most a third of C_S's at every level |
| G2 | Guard, the size of rest | K1, both concentrations, the working mesh | The rest norm against the velocity's norm at +50 mV | At most 10⁻² |
| G3 | Guard, the pressure | K3, the working mesh and K1's third level | The flow rate against `Q_Π = 2RT Δc · πR⁴/(8 η₀ L) / (1 + 3πR/(8L))`, with `Δc` of 0.85 M and `η₀` the corrections file's viscosity at infinite dilution | At most 0.1 |
| N1 | The solve | K1, both concentrations, the working mesh, the path 0, ±50, ±100, ±150 mV | Convergence by `NUM-16`'s criterion at every step; Newton iterations in total against A's on the same path; gate aborts | Converges; at most 1.5 times A's; none that A does not have |
| L1 | The log branch | K1 at 0.1 M, the working mesh, zero bias and +50 mV, the log branch's C under `numerics.log_variables: true` | Convergence; the current, the transport number and the flow at +50 mV against C's in the primitive branch; S1 | Converges; within 1 %, 0.005 and 3 %; S1 holds |

A solve of C that aborts or does not converge fails the mark that needed it.

G3 is a guard against mixing the two formulations of the pressure, which would drive a flow near
`Q_Π` itself. The flow it bounds is real and does not vanish with the mesh: zero applied bias leaves
the electrodes' term of `PHY-09`, about −49 mV, across the pore, and a current flows.

**Registered expectations, outside the verdict.** The report says whether each held.

- A's spread exceeds S1's ceiling at every mesh and does not fall. If A meets the ceiling, S1 tells
  nothing apart and the verdict is *inconclusive*.
- E's spread exceeds S1's ceiling: a prototype without the decrement fails S1.
- C_S's rest norm on K2 is more than three times A's, and B's does not fall with the mesh, because
  each momentum term carries the blend's solid part.

**Reported, outside the verdict:**

- Every measure above for A, B, E and C_S beside C's.
- Each ion's current-density norm at zero bias over the lumen's core, for each model and level.
- The shift of the current, the transport number, the flow and the counter-ion's concentration at
  the wall between A, B, C, E and C_D, on K1 at ±50 and ±150 mV and both concentrations.
- K4: C against A, on at most 6 core-hours. A's ladder solution may start C there through a listed
  patch of the warm start's check on the model's name. *Not reached* is a result, with what was
  tried.
- What the extension interface could express and what it could not, and the wall time of one Newton
  step of C against A's, which the review's probes put at 8 to 12 times.

**The verdict** is the first of these that applies.

1. **Inconclusive:** a check fails and cannot be repaired as a bug, A aborts on a case a mark needs,
   or A meets S1's ceiling. The report says which, and Spikes 5b and 5c wait for the parent
   session's word.
2. **Not sound:** S1, S2, S3, G3 or N1 fails. The structure is not realised as the note derives it.
   The report locates the failure, by term and by place, and Spikes 5b and 5c do not start.
3. **Sound with a remedy:** G2 fails: the structure holds, and the flow at rest is too large at the
   working mesh. Wave 1 plans the reduced-pressure form, or the mesh that rest needs, with step 1;
   Spikes 5b and 5c go on.
4. **Sound:** S1, S2, S3, G2, G3 and N1 hold. Wave 1 plans Phase A's free-energy model on the
   kernel's present formulation, and Spikes 5b and 5c build on C.

L1 moves no verdict. Where it fails, the report records the log branch as a limit of the model and
says what a `FreeEnergyModel` would need for it.

## Rules of the spike

- C is an extension in the spike's folder, run without a change to `pyproject.toml` or `uv.lock`.
  Where the extension interface cannot express something a model here needs, the session may patch
  `src/` on the spike's own branch, which is never merged; each patch is minimal and the report lists
  it with the door's shortcoming. A's and B's numbers come from unpatched source, or the report
  shows that the patch leaves them unchanged.
- Every solve runs on one thread, and every norm and spread is integrated at the order the solve's
  own forms take.
- The session changes nothing under `tests/`, `data/`, `specification/` or `knowledge/`, and adds no
  dependency. No fitted coefficient is written into the code; each comes from the corrections file.
- The checks pass, and their output is committed, before any mark is measured. Each mark is
  measured once for each model. A change to C after a mark is seen is the repair of a bug or
  nothing, and the report lists each.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 24 core-hours of solves, K4's six included.

## What the session hands back

The extension; the cases and the scripts that run and score them; `results/` with each run's
manifest hash; and `report.md`, which gives the nanopnp commit, the checks' output, each mark's
number and verdict, each expectation's outcome, the reported measures, every patch, and what the
result means for step 3 of Phase A and for the decision log's row *Phase A re-ordered*. It commits on its own branch, opens
no pull request, and messages the parent session with the verdict and every departure from this
brief. The parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
