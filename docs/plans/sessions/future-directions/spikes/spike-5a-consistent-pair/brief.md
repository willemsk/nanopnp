# Spike 5a — v1's closures in the variational structure, and rest at zero bias: brief

**Status:** first draft of 22 December 2026, awaiting an independent review and then the author's
approval of its marks. The approval is recorded here in a commit made before any measured solve of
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

- **A, v1:** `epnp-ns` on `willems2020_nacl` with every correction on and no switch away from the
  validated default.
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
- **C_D**, reported only: C with the relation exact on the diffusivity instead, `μ_i = D_i/(RT)`.

C registers through the extension interface (`docs/guide/extensions.md`; `Registrar.variant` appends
terms to `epnp-ns`), as an extension packaged in the spike's folder. A variant takes no continuation
ladder (`NUM-18`), so every model here, A and B included, is solved without one, by sweeps that
warm-start each step from the last.

**Checks before any measurement**, on case K1 at 0.1 M and +50 mV: C with its three changes
switched off returns A's current, transport number and flow to 10⁻⁸; and C with change 1 alone
switched off returns B's to 10⁻⁸, because under the sharp split and a permittivity with no wall fit
the whole gradient of the permittivity is the composition's alone.

## The cases and the meshes

| Case | Pore | Electrolyte | What it tests |
|---|---|---|---|
| K1 | Cylinder, radius 2 nm, membrane 6 nm, reservoir 20 nm, wall charge −0.05 C/m², sharp split | NaCl at 0.1 M and at 1 M | Rest, the Newton solve, the shift |
| K2 | K1 with a solid fraction supplied through `inputs.eps_r`, its transition 0.15 nm wide along the wall and the membrane's faces | The same | Rest across `PHY-20`'s blend band |
| K3 | K1's pore with no wall charge | 1 M in `cis` against 0.15 M in `trans` (`FR-48`), zero bias | No net flow without a wall charge |
| K4 | `examples/05-clya-reference` | 0.5 M, +50 mV | The shift on the validated pore, as far as the budget carries |

The mesh levels halve `(maxh_nm, wall_h_nm)` from `(4, 0.2)` through `(2, 0.1)` and `(1, 0.05)` to
`(0.5, 0.025)`, and `h` is the wall size. The *working mesh* is `maxh_nm: 4` with
`wall_h_nm: auto` (`NUM-30`). A probe of A on K1 at 0.1 M and zero bias gave a velocity norm of
4.5 × 10⁻³ at a wall size of 0.35 nm and 1.5 × 10⁻⁴ at `auto`, in the solve's units: v1's residual
flow at these meshes is mostly the discretisation's, which is what `NUM-01`'s Taylor–Hood pair
predicts for a force that is nearly a gradient.

## Marks, on the prototype C

The *rest norm* is the L² norm of the velocity over the fluid at zero bias, as the run's record
gives it. An *order* is the least-squares slope of the logarithm of a quantity against that of `h`
over the four levels.

| Mark | Case | Measure | Passes at |
|---|---|---|---|
| R1 | K1, both concentrations | The rest norm, and each ion's current-density norm at zero bias, over the four levels | Each falls from every level to the next, with an order of at least 1.5 |
| R2 | K1, both concentrations, working mesh | The rest norm against the velocity norm at +50 mV, and the flow rate at zero bias against that at +50 mV | At most 10⁻² and at most 10⁻³ |
| R3 | K2, both concentrations | R1's measures, and R2's | As R1, and as R2 |
| R4 | K3, working mesh and the third level | The flow rate against `Q_Π = 2RT Δc · πR⁴/(8ηL) / (1 + 3πR/(8L))`, the flow an osmotic offset of the ideal pressure would drive | At most 10⁻² |
| R5 | K1 at 0.1 M, working mesh, zero bias and +50 mV, with `numerics.log_variables: true` | Convergence; the current, the transport number and the flow against the primitive branch's; R2 | Converges; within 1 %, 0.005 and 3 %; R2 holds |
| R6 | K1, both concentrations, working mesh, the path 0, ±50, ±100, ±150 mV | Convergence by `NUM-16`'s criterion at every step; Newton iterations in total against A's on the same path; gate aborts | Converges; at most 1.5 times A's; none that A does not have |

**Reported, outside the verdict:**

- R1 to R3's measures for A and for B, and above all B's on K2, where the note predicts that the
  blend's solid term breaks the state of rest.
- The spread over the fluid of each ion's discrete `μ̃_i` at zero bias, for C, against the mesh.
- The shift of the current, the transport number, the flow and the counter-ion's concentration at
  the wall between A, B, C and C_D, on K1 at ±50 and ±150 mV and both concentrations.
- K4: C against A, on at most 4 core-hours. If C cannot be brought to the operating point without a
  ladder, the report says so and says what was tried.
- What the extension interface could express and what it could not, and the wall time of one Newton
  step of C against A.

**The verdict** is one of three.

- **Sound:** R1 to R6 hold. Wave 1 plans Phase A's free-energy model on the kernel's present
  formulation, and Spikes 5b and 5c build on C.
- **Sound with a remedy:** every mark holds except R2, or R3's part that repeats R2: the state of
  rest converges but is too large at the working mesh. Wave 1 plans the reduced-pressure form, or
  the mesh that rest needs, with step 1; Spikes 5b and 5c go on. R5 failing alone leaves the verdict
  and is recorded as a limit of the log branch.
- **Not sound:** an order of R1 or R3 fails, or R4 or R6 fails. The structure is not realised as the
  note derives it. The report locates the failure, by term and by place, and Spikes 5b and 5c do not
  start.

## Rules of the spike

- C is an extension in the spike's folder, run without a change to `pyproject.toml` or `uv.lock`.
  Where the extension interface cannot express one of C's three changes, the session may patch
  `src/` on the spike's own branch, which is never merged; each patch is minimal and the report lists
  it with the door's shortcoming. A's and B's numbers come from unpatched source, or the report
  shows that the patch leaves them unchanged.
- The session changes nothing under `tests/`, `data/`, `specification/` or `knowledge/`, and adds no
  dependency. No fitted coefficient is written into the code; each comes from the corrections file.
- The two checks pass, and their output is committed, before any mark is measured. Each mark is
  measured once for each model. A change to C after a mark is seen is the repair of a bug or
  nothing, and the report lists each.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 24 core-hours of solves, K4's four included.

## What the session hands back

The extension; the cases and the scripts that run and score them; `results/` with each run's
manifest hash; and `report.md`, which gives the nanopnp commit, the checks' output, each mark's
number and verdict, the reported measures, every patch, and what the result means for step 3 of
Phase A and for the row of 18 December on Phase A's transport. It commits on its own branch, opens
no pull request, and messages the parent session with the verdict and every departure from this
brief. The parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
