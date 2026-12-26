# Spike 1 — the adjoint gradient for shape and charge: brief

**Status:** approved on 22 December 2026 by the parent session, as written, under the author's
delegation of that evening ("Run autonomously and use your best judgement for any decisions"),
after an independent review of the first draft and that reviewer's second pass and final read
(Opus 5.6 at high effort, the same day). The author has not read these marks and may overturn
them. This commit precedes every measured solve of the spike, and the file is not edited
afterwards; the spike's report records every departure from it. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

This is Spike 1 of [00-overview.md](../../00-overview.md), the *Tier B Adjoint Spike*. It decides
whether Wave 2b of [01-project-replan-input.md](../../01-project-replan-input.md) is planned:
Level 2 of [reverse-design-tier-b.md](../../reverse-design-tier-b.md), the sculpting of a wall and
its charge by gradients. That note lists the three reasons a gradient is not free on the kernel,
and the spike tests each. Its state adjoint is also the one `FR-47` needs in Phase 9, so the result
is evidence for that plan too.

## The question

Can one adjoint solve at a converged state of v1 give the exact derivative of a quantity with
respect to the wall's shape and to the fixed charge's parameters, on the kernel as it stands and
wired by hand at library level, and does that derivative follow the pore when it is meshed afresh?
The spike tests the derivative. It builds no optimiser, and it judges no design.

The review's prototype has already built such a gradient without a patch to `src/`, and in its
second pass every direction passed the tests registered here. The spike therefore does not ask
whether a gradient can be had at all. It measures one against marks registered beforehand, by the
transposed route Level 2 needs, in a session that does not see the prototype's code, and it
measures what the prototype left out: the deposit by that route, the reach, the cost's parts and
the sensitivity along the wall.

## What is differentiated

A quantity `J` is read from a state `u` that solves `R(u; p) = 0`, the residual v1 assembles. The
parameters `p` reach `R` and `J` along four routes, and the spike wires each by hand.

1. **The state.** `dJ/dp = ∂J/∂p + λᵀ ∂R/∂p`, with `λ` from one solve with the transposed
   Jacobian of the converged Newton step. The current is `NUM-25`'s reaction flux, a functional of
   the residual at the electrode's constrained degrees of freedom, so its partial derivatives are
   the residual's own, taken with the indicator as the test function.
2. **The mesh.** A shape parameter moves the mesh by a displacement field of order 1 that is
   linear in the parameters, applied with `mesh.SetDeformation`. Triangles stay affine. The partial
   derivative of every form with respect to that field is NGSolve's `DiffShape`. The `r` weight of
   `Measures` is the coordinate `ngs.x`, and it moves with the mesh. A curved wall of order 2 is
   outside this spike.
3. **The wall distance.** `solve/state.py` hands `PHY-02`'s field to the residual as a static
   `GridFunction`, so `DiffShape` sees none of its dependence on the shape. The field is the
   output of `physics/distance.py:wall_distance`, a chain of four operations:
   - a screened-Poisson solve for `w`, equal to 1 on the wall;
   - the clamp of `w` to `[exp(−d_max/ℓ), 1]` and the map `−ℓ log(·)`;
   - `Set`, which is the element's own L2 projection, averaged over the elements that share a
     degree of freedom;
   - the zeroing of the wall's degrees of freedom.

   Under a deformation of order 1 the first operation alone depends on the mesh explicitly, and
   the other three pass that dependence on. The overview calls this a three-stage chain because it
   counts the mollifying pass. That pass is off in the validated field (`NUM-31`'s ruling AM6),
   nothing under `src/` calls it, and no case key switches it on. The spike differentiates the
   production chain, and the chain with the pass as a variant.
4. **The fixed charge.** Three kinds are covered.
   - *The wall's charge* is an expression on the wall, which `residual_form` already accepts.
   - *A registered form* (`inputs.charge.form`) reaches the solve as a `RadialGrid` behind a
     `VoxelCoefficient`, whose derivative NGSolve returns as zero without an error (trap 21 of
     `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`), under `DiffShape` as
     under `Diff`. The spike writes the form as a symbolic expression of `ngs.Parameter`s instead.
     Such a charge is *fixed in space*: the wall moves and the charge stays.
   - *A deposited charge* (`charge/deposit.py`) is a discontinuous field bound to one mesh. With
     its coefficients *held*, a moved element keeps its density and changes its charge. The spike
     has it *carried* with the material: each element keeps its charge. In this geometry the
     conserved measure is `ρ r dr dz`, so the density is multiplied by `r₀ / (r det F)`, with `F`
     the gradient of the map from the base mesh to the deformed one and `r₀` the base radius. On
     the deformed mesh NGSolve returns the displacement's spatial gradient, and there
     `1/det F = det(I − ∇u)`. The overview's `det(F)⁻¹` is read as the whole factor. Under this
     rule the charge term's own shape derivative is exactly zero, so the gradient leaves that
     term out of `DiffShape`. A carried gradient depends on how the displacement is extended
     into the membrane, which Wave 2b has to settle for a real pore.

**The route is the transposed one throughout.** A gradient of the spike is one transposed solve of
the state and one transposed pass through the distance chain for each quantity, whatever the number
of parameters. A tangent solve for each parameter is a check, never the gradient.

**Outside this spike:** a stabilised mode, whose element size depends on the shape (`FR-47`'s
ruling BC17 calls the adjoint exact in the default mode alone); the log-concentration branch;
`PHY-20`'s solid blend; the transfer of a state to a fresh mesh; any optimisation loop; 3D; and an
analyte.

## What is already measured

**This session's probe**, on a rectangle with no physics, NGSolve 6.2.2608:

| Probe | Result |
|---|---|
| `DiffShape` of `∫ x sin(xy) dx` against the integral on a deformed mesh | With the same quadrature on both sides the Taylor remainder falls at an order of 2.2 to 2.6. With NGSolve's default rule on the derivative it stalls at an order of 1.1 |
| `DiffShape` of a `VoxelCoefficient`'s integral | 0.558 against a difference quotient of 0.753 |
| `GridFunction.Set` on `H1` at order 2 | Equal to the averaged element projections to 6 × 10⁻¹⁵ |

**The review's prototype**, on the base T below, on the working mesh unless a row says otherwise.
In its second pass the reviewer ran C1 and S1 as registered here, by the transposed route. The
report compares the session's numbers with these.

| Measure | Prototype's value |
|---|---|
| The base | 23,190 unknowns on the working mesh; `I` = 154.5 pA at 0.1 M; the floor `φ_J` at most 6 × 10⁻¹⁵ of `J` |
| The Jacobian | The residual's remainder falls at an order of 2.00 in three directions at all three states: nothing is lagged |
| A1 | At most 9 × 10⁻¹⁴ at 0.1 M and 3.5 × 10⁻¹² at 1 M |
| The residual's quadrature | Its eleven terms assemble at orders 3, 3, 8, 2, 3, 3, 3, 7, 3, 7 and 3. Re-assembled with those rules it equals production's to 2 × 10⁻¹⁴. With NGSolve's default rule on the derivative, the gradient of `I` is wrong by 3 × 10⁻⁵ to 1.6 × 10⁻³ |
| C1 and S1 | All 117 combinations of state, direction and quantity pass. The worst gradient error is 1.3 × 10⁻⁷, for `Q` along `q4` at 0.1 M. One direction passes by the order's second limb: `Q` along `q3` at 1 M, whose orders run 1.83, 1.92, 1.91, 1.96, 2.31 and 0.38; its remainder falls below 100 `φ_J` after the first step, so those orders do not count. With a first step of 0.1 in place of 2 × 10⁻³, the right gradient of `Q` along `q4` shows 4 × 10⁻⁵, the central difference's own truncation |
| D1 and D2 | At a step of 2 × 10⁻⁵ nm every tangent agrees with the central difference to 4 × 10⁻⁸ or better, on all three meshes. At 10⁻⁴ nm the mollified chain's right tangent is 2.4 × 10⁻⁵ off along `s1`, and at 0.003 to 0.1 nm the production chain's is 1 to 5 × 10⁻² off for most fields, because integration points cross the cap at `d_max`. The transposed pass's identity holds to 10⁻¹² |
| The chain's share of the gradient of `I` along `s1` | 7.6 % at 0.1 M and 6.9 % at 1 M with the reviewer's extension, and 13 to 32 % with extensions that decay faster: it depends on the extension. Along `s5` it is 0.3 to 0.6 % |
| The controls | The rule: 3.3 to 7.8 × 10⁻⁴ along `s1`. The grid: 3.2 to 9.7 × 10⁻³ along `s1` and 4.9 to 6.6 × 10⁻³ along `s4`. The held deposit: 2.3 to 5.7 × 10⁻³ along `s1` and 3.9 × 10⁻² along `s5` |
| T-grid | `I` within 3.4 × 10⁻⁷ of T's |
| The deposit | Held, `s1` at 0.1 nm changes its charge by 1.0 %. E2's errors, with the chain by its tangent, are at most 8 × 10⁻⁸ |
| The flow's indicator | Held against set again on the base's own band, the gradient of `Q` along `s5` differed by 3.3 × 10⁻⁵ under the reviewer's first extension. Set again on a band that follows the membrane under the explicit `s5` field, it equals the held one to 4 × 10⁻¹¹ |
| M1 | For `s1` the fit and the adjoint are 0.01 % apart for `I` and for `Q`, with a standard error of at most 0.03 %. For `s5` they are 0.16 % and 0.13 % apart, with one of at most 0.28 % |
| K1 | 1.05 s against 2.80 s on the working mesh, a ratio of 0.37, and 2.33 s against 6.55 s on the finer mesh, 0.36 |
| The meshes | The working mesh has 2,890 elements, the finer 6,063 and the coarse 482. T passes `NUM-34`, the quality gates and `QR-03` on all three |
| The reach, by element quality alone | The first failure lies at 0.35 to 0.70 nm on the working mesh, and at 0.70 nm or beyond on the coarse mesh |
| A clamp | Integration points change side of the distance's cap within a step, and the Taylor test of `J` still passes |

**A fault of `src/` that the review found.** `CylinderPore.name_edges` names a mouth's seam `cis`
or `trans` where OCC returns its height one ulp above `L/2`, and the seam then becomes an electrode
across the mouth. The run exits cleanly, every gate passes, and the current is wrong: 90.7 pA at a
radius of 1.95 nm against 76.6 pA at 1.96 nm. It hits 7 of M1's 17 pores, the radii 1.95, 2.02
and 2.1 nm and the thicknesses 5.8, 5.96, 6.04 and 6.2 nm, and it does not hit T. The rules below
repair it on the spike's branch.

## The case, the parameters and the quantities

**The base, T**, is case K1 of Spike 5a's [brief](../spike-5a-consistent-pair/brief.md), with a
fixed charge added: a cylinder of radius 2 nm through a membrane of 6 nm with a permittivity of
3.2, reservoirs of 20 nm, a wall charge of −0.05 C/m², a sharp split, `epnp-ns` on
`willems2020_nacl` with every correction on, the mode `none`, and primitive variables. Its three
*states* are NaCl at 0.1 M at +100 mV and at −100 mV, and at 1 M at +100 mV, each reached from zero
bias by warm-started steps of 50 mV.

- **The ring.** `gaussian_ring` in the membrane: centre `r` 3.0 nm, centre `z` +1.5 nm, width
  0.4 nm, charge −4 e. T takes it as the symbolic expression, which evaluates what the registered
  builder evaluates on its grid, with the same projection to a volume density, `1/(2πr)`.
- **Variant T-grid** takes the ring as production does, on a grid of spacing 0.02 nm over `r` from
  1 to 5 nm and `z` from −0.5 to 3.5 nm.
- **Variant T-dep** takes it as a deposit of that grid's lattice, at the solve's order, bound
  before the mesh is deformed. `mesh_geometry_digest` does not see a deformation, so a deposit
  bound afterwards is accepted and wrong. For the deposit's conservation gate the ring is one
  source atom: `r` 3.0 nm, `z` 1.5 nm, width 0.4 nm, −4 e, one frame and no shift.
- **Meshes.** The *working mesh* is 5a's: `maxh_nm: 4` with `wall_h_nm: auto` (`NUM-30`), which
  resolves to a wall size of 0.05 nm at both concentrations. The *finer mesh* is
  `(maxh_nm, wall_h_nm) = (2, 0.025)`. The *coarse mesh* is `(4, 0.35)`, the largest wall size the
  knowledge base records as passing `NUM-34`.

**Shape parameters.** Each is an amplitude in nm of a displacement of the lumen's wall
`r = R + δR(z)` or of the membrane's faces, at the base value zero.

| Parameter | Displacement |
|---|---|
| `s1` | The radius: `δR = 1` |
| `s2` | A taper: `δR = z / (L/2)` |
| `s3` | A constriction at the centre: `δR = exp(−(z / 1 nm)²)` |
| `s4` | A bump at the cis mouth, `z = +L/2`, which moves the rim: `δR = exp(−((z − L/2) / 1 nm)²)` |
| `s5` | The membrane's thickness: each face moves outwards along `z` by the amplitude, and its reservoir moves with it rigidly, as a fresh case of thickness `L + 2 s5` has them. Its field is `(0, clamp(2z/L, −1, 1))` over the whole mesh |

The session extends each of `s1` to `s4` to the whole mesh, both the fluid and the membrane, by a
linear solve of its own choice, and stores the five fields at order 1. Under `s1` to `s4` the
extension leaves the electrodes and the outer boundary where they are and keeps the faces in their
planes, and under all five the axis stays on the axis. The mesh's deformation is the sum of the five
fields times their amplitudes, so every discrete quantity is a smooth function of the amplitudes
until an element inverts.

**Charge parameters.**

| Parameter | Meaning | Scale |
|---|---|---|
| `q1` | The wall's charge `σ₀` | 0.05 C/m² |
| `q2` | The slope `σ₁` of `σ(z) = σ₀ + σ₁ z / (L/2)`, at the base value zero | 0.05 C/m² |
| `q3` | The ring's charge | 4 e |
| `q4`, `q5` | The ring's centre in `z` and in `r` | 1 nm |
| `q6` | The ring's width | 1 nm |

A shape parameter's scale is 1 nm.

**Quantities.** `I`, the total current by the reaction flux; `I_Na`, the cation's; and `Q`, the
flow through the pore by `post/qoi.py:indicator_eof`. Each takes one adjoint solve. The reaction
flux's indicator does not depend on the shape. The flow's does: `axial_indicator` sets it from the
coordinate `z` on a band that scales with the membrane. The spike's `Q` *holds* the indicator's
degrees of freedom while the mesh deforms. Along `s5` that is production's own rule, because the
band follows the membrane. The report gives the difference to an indicator set again on the base's
own band, along `s4` and `s5`.

## The tests

- **The quadrature.** The session assembles the residual with an explicit rule for each of its
  terms, found by matching production's assembly term by term. Every derivative of a term takes
  that term's rule. NGSolve's default for a `DiffShape` form is another rule.
- **The Taylor test.** Along a direction `δ` of unit size in the parameters' scales, with steps
  `ε_k = 2 × 10⁻³ · 2⁻ᵏ` for `k` = 0 to 6, the remainder is `|J(p + ε δ) − J(p) − ε g·δ|`, with
  `g` the adjoint gradient. Every perturbed state is solved afresh on the same mesh, deformed for
  a shape direction, from the base state.
- **The gradient's error** is `|g·δ − c|` over the gradient's *size*, the larger of `|c|` and
  10⁻⁴ `|J|`, with `c` the central difference at the step that minimises its change from the step
  before.
- **The floor.** Every solve of a test iterates past `NUM-16`'s criterion until the undamped update
  is below 10⁻¹¹ of the field. The program's loop also stops once the residual is below its absolute
  floor, so the session lowers that floor or takes the last undamped steps by hand. The floor `φ_J`
  is the change of `J` when the base is solved again from a state perturbed by 10⁻³ of each field. A
  remainder counts towards an order only where it exceeds 100 `φ_J`.
- **A direction passes the order** where the remainder falls at an order of at least 1.9 over
  three consecutive halvings, or where at every step it is at most `ε` times 10⁻⁶ of the
  gradient's size. The second limb admits a direction whose second derivative nearly vanishes.
- **The directions** are each parameter alone, one fixed combination of the five shape parameters,
  and one of the six charge parameters, with weights drawn once from a seeded uniform
  distribution on `[−1, 1]` and committed with the scripts.
- **A deformed mesh's quality.** `from_ngsolve`, `element_quality` and the deposit's digest read
  the undeformed coordinates, so the quality gates of §5.2.2 pass on any deformation as they
  stand. The session computes them on mesh data whose vertices it has moved, and shows the
  computation refusing an element it has inverted on purpose.
- **A fresh mesh's labels.** For every mesh generated from a case, the session asserts that the
  `interface` boundary's length is `2R` and that no edge named `cis` or `trans` lies on a mouth.

**Facts the review met**, given so that the session does not spend its budget finding them:

- `DiffShape` takes a test or trial function of the displacement's space as its direction and
  refuses a `GridFunction`, and `Diff` of a form needs a direction even for a `Parameter`.
- Every term of the residual passes through `Measures.volume` or `Measures.surface`, and
  `residual_form` takes the measures as an argument, so a subclass can set each term's rule.
- `residual_form` always writes the residual in the space's own trial and test functions. To put a
  state or an adjoint in their place, compose the terms through `CoupledModel.context` and
  `physics/kernel.py`.
- `Set` integrates at order 4 in `wall_distance()`. At order 5 the rebuilt distance is up to 2 nm
  off, which the check of the chain catches.

**Checks before any mark.** Their output is committed before a mark is measured.

- *The residual.* Assembled with the explicit rules, it equals production's to 10⁻¹² of the norm
  of the full residual vector, the constrained rows included.
- *The Jacobian.* The matrix Newton assembles is the residual's derivative: along three random
  directions of the state, with steps of `10⁻² · 2⁻ᵏ` of each field's norm for `k` = 0 to 6, the
  remainder of the residual vector falls at an order of at least 1.9, at all three states. A
  lagged coefficient fails this check, and the report then names it.
- *The quantities and the gates.* The script's `I`, `I_Na` and `Q` equal `post/qoi.py`'s to
  10⁻¹². On T, T-grid and T-dep the script runs the gates a library solve skips: `NUM-34`,
  `NUM-26`, the positivity gate, and `QR-03`'s conservation checks, `check_conservation` for T-grid
  and `check_deposit_conservation` for T-dep. T's symbolic ring integrates to −4 e within `QR-03`'s
  0.1 %.
- *The chain.* The spike's chain of explicit operators returns `wall_distance()`'s degrees of
  freedom to 10⁻¹¹ nm on the working mesh, and again under `s1` at 0.05 nm.
- *The partial derivatives.* At the base state held fixed, with the Taylor test's steps, the
  residual vector's remainder falls at an order of at least 1.9 along each shape parameter with
  the distance field held, along the distance field alone, and along `q4` to `q6`. The review's
  final read found an order of 2.00 along the distance field in six directions. The residual is
  linear in `q1` to `q3`, and along those the remainder is at most 10⁻¹² of the full residual
  vector's norm at every step.

## Marks

| Mark | Kind | Where | Measure | Passes at |
|---|---|---|---|---|
| A1 | The transposition | T, the three states, the three quantities, the directions `q1` and `s1` | The identity between the adjoint and the tangent: `λᵀ ∂R/∂p δ` against `(∂J/∂u) u′`, with `u′` from the linearised solve | Equal to a relative 10⁻¹⁰ |
| C1 | Charge | T, the three states, the three quantities, `q1` to `q6` and their combination | The order; the gradient's error | Every direction passes the order; at most 10⁻⁶ |
| S1 | Shape | T, the three states, the three quantities, `s1` to `s5` and their combination | The order; the gradient's error | Every direction passes the order; at most 10⁻⁶ |
| G1 | Validity | S1's meshes, at the base and at the largest step | `NUM-34`, `NUM-26` at 0.1 %, the positivity gate, and the quality gates on the moved vertices | Every gate passes |
| N1 | The chain is seen | T at 0.1 M and at 1 M, +100 mV, `I`, `s1` | The gradient's error with the distance chain left out | At least 10⁻³ |
| E1 | The deposit is carried | T-dep, each of `s1` to `s5` at 0.1 nm | The change of the total charge and of each element's charge | At most a relative 10⁻¹⁰ |
| E2 | Shape, with a deposit | T-dep at 0.1 M and +100 mV, `I` and `Q`, `s1`, `s3`, `s4` and the combination | As S1, against runs that carry the deposit | As S1 |
| M1 | The gradient follows a fresh mesh | T at 0.1 M and +100 mV on the working mesh, `I` and `Q`, `s1` and `s5` | The adjoint gradient against the slope at the base of a least-squares quadratic through nine runs, each meshed afresh from its own case: the base and the base ± 0.02, 0.05, 0.1 and 0.2 nm | Within 2 % of the slope |
| K1 | Cost | T at 0.1 M and +100 mV, on the working mesh and on the finer mesh, `I`, with no other solve running | The wall time of one gradient with respect to all eleven parameters, the state's factorisation not reused, against that of one solve from the base to `s1` = 0.02 nm under the case's own Newton settings; each the median of five, taken in turn | At most 1 |

- A1 tests that the transposed solve is the tangent's transpose. It passes with a wrong Jacobian
  or a wrong partial derivative, which the checks and C1 and S1 are there to catch.
- C1 and S1 take their gradients by the transposed route, the chain included. A gradient built
  with the chain's tangent fails the mark, whatever its error.
- A gate that fails under G1 at a step makes that step unusable. G1 fails where a direction is
  left with fewer than four usable steps.
- M1 is *not testable* where the fit's standard error of the slope exceeds 0.5 % of the slope, or
  where a fresh mesh fails a gate of G1 or the check of its labels after the repair. `s5 = a`
  is a case of thickness `L + 2a`.
- E1 passes by construction if the factor is right, and it guards the construction: the report
  shows it failing under `s1` to `s4` with `1 / det F` alone. Under `s5` no radius changes and
  that factor already conserves.
- Along `s5` M1 cannot see the chain: leaving the chain out moves that gradient of `I` by less
  than 1 %. N1 and S1 test the chain.

**The distance chain on its own, a diagnostic.** These locate a failure of S1 and decide no class,
except through the qualifier for the mollifying pass.

- *D1.* On the working mesh, along `s1` to `s5` at a step of 2 × 10⁻⁵ nm, the chain's tangent agrees
  with a central difference of `wall_distance()` on the deformed mesh to a relative 10⁻⁶ in the
  L2 norm over the fluid, with the norm over the lumen beside it; and the tangent and the
  transposed pass satisfy their identity to 10⁻¹⁰.
- *D2.* The same with the mollifying pass, at a smoothing length of 0.1 nm, and S1's test along
  `s1` for `I` at 0.1 M and +100 mV with that field in the residual.

**Controls, after the marks.** Each is a gradient built wrong on purpose, and each has to fail.
N1 is the first of them and stands among the marks because a class depends on it.

- *The rule.* `DiffShape` at NGSolve's default quadrature: the gradient's error of `I` along `s1`
  exceeds 10⁻⁵.
- *The grid.* `DiffShape` on T-grid, through the `VoxelCoefficient`: the gradient's error of `I`
  along `s1` and `s4` exceeds 10⁻³.
- *The held deposit.* The held gradient against runs that carry the deposit: the error of `I`
  along `s1` and `s5` exceeds 10⁻³.

A control that does not fail says that the Taylor test cannot see that trap at this state. The
report then gives the term's size and says that the matching mark is no evidence against the trap.

**Reported, outside the verdict:**

- Every gradient, on the working mesh and on the finer one, and the share of each that passes
  through the distance chain.
- Each of the prototype's values in the table above, beside the session's.
- The clamps: for the concentration driver's range, the distance's floor at zero, its cap at
  `d_max`, and `w`'s cap at 1, the share of integration points where each is active at the base,
  how many change side within the largest step, and the size of the kink in `J` where one does.
- The sensitivity along the wall: the derivative of `I` and of `Q` with respect to the wall's
  charge and to its normal displacement, as functions of `z`, from one adjoint solve each, with the
  share of the shape sensitivity that lies within 0.5 nm of a rim.
- A difference quotient of `I` across two fresh meshes 0.02 nm apart in radius, one-sided and
  centred, against the adjoint gradient: what a search without gradients sees.
- *The reach.* Along `s1` in both directions, `s3` and `s4`, on the working mesh and on the coarse
  mesh, in steps of 0.05 nm up to 1 nm: the first amplitude at which each gate of G1 fails, and
  beside it the difference of `I` between the deformed mesh and a fresh mesh of the same pore under
  `s1`. This is the step a deformed mesh can take before Level 2 has to mesh afresh. Where T fails
  a gate on the coarse mesh at the base, the reach is reported on the working mesh alone.
- The carried gradient's dependence on the extension: E2's gradient of `I` along `s1` under a
  second extension of the session's choice that differs inside the membrane.
- The cost's parts: the transposed solve, the shape derivative's assembly and its compilation,
  the distance chain, and the memory at the peak; and the cost with the state's factorisation
  reused.
- What the kernel could not express: each patch, and what an adjoint would need of the extension
  interface, of `Measures`, of `wall_distance()`, of the quality gates and of the deposit's lock
  to its mesh.
- What the result means for `FR-47`: which of its tests in BC17 this spike has already run.

**The verdict** is the first of these that applies.

1. **Inconclusive:** a check fails and cannot be repaired as a bug of the spike's own code; or T
   aborts; or S1 holds and N1 fails, so that the test has not seen the chain. The report says
   which.
2. **No adjoint:** A1 or C1 fails. The state's adjoint does not hold on the kernel as this brief
   wires it. The report locates the term, and both Wave 2b and `FR-47`'s plan take it as a finding.
3. **Charge only:** A1 and C1 hold, and S1 or G1 fails. Level 2 is planned for the charge alone,
   and a wall's shape stays with Level 1's search. D1 says whether the chain is where it fails.
4. **Shape, on a deformed mesh only:** A1, C1, S1, G1 and N1 hold, and M1 fails or is not
   testable. The gradient is exact for the mesh it deforms and is not shown to follow the pore.
   Wave 2b waits on a study of meshing between steps.
5. **Feasible:** A1, C1, S1, G1, N1 and M1 hold. Wave 2b may be planned.

Verdicts 3 to 5 carry *no mollified chain* where D2 fails, verdicts 4 and 5 carry *deposit not
carried* where E1 or E2 fails, and verdicts 2 to 5 carry *over cost* where K1 fails. These words
qualify a verdict and never change its class.

## Rules of the spike

- The adjoint is scripts in the spike's folder, at library level, run without a change to
  `pyproject.toml` or `uv.lock`. The session writes it from this brief and does not see the
  review's prototype. Where the kernel cannot express something the adjoint needs, the session may
  patch `src/` on the spike's own branch, which is never merged. Each patch is minimal, and the
  report lists it with the shortcoming it works around. The base state's quantities come from
  unpatched source, or the report shows that the patch leaves them unchanged.
- **The seam's repair** is the first such patch: before `name_edges` applies its rules, an unnamed
  edge at `|z| = L/2` within the pore's radius is named the mouth. The report shows T's mesh and
  quantities unchanged by it.
- A derivative is of the discrete problem as it is computed: the same quadrature rule, the same
  projection and the same clamps. Where an operation of production cannot be differentiated as it
  stands, the session stops and reports to the parent session before it replaces the operation.
- Every solve runs on one thread. The checks pass, and their output is committed, before any mark
  is measured. Each mark is measured once. A change to the adjoint after a mark is seen is the
  repair of a bug or nothing, and the report lists each.
- The session changes nothing under `tests/`, `data/`, `specification/` or `knowledge/`, and adds
  no dependency.
- A choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 8 core-hours of solves.

## What the session hands back

The scripts; the cases; `results/` with each run's numbers; and `report.md`, which gives the
nanopnp commit, the checks' output, each mark's number and verdict, each control's outcome, the
reported measures, every patch, and what the result means for Wave 2b and for `FR-47`. It commits
on its own branch, opens no pull request, and messages the parent session with the verdict and
every departure from this brief. The parent session has the result checked independently before
`00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
