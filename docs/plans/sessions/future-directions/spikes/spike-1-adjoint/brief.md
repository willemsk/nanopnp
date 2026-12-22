# Spike 1 — the adjoint gradient for shape and charge: brief

**Status:** first draft of 22 December 2026, awaiting an independent review and the author's
approval of its marks. No solve of the spike runs before that approval is recorded here. Planning
only, not normative requirements: `SPECIFICATION.md` always governs.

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

## What is differentiated

A quantity `J` is read from a state `u` that solves `R(u; p) = 0`, the residual v1 assembles. The
parameters `p` reach `R` and `J` along four routes, and the spike wires each by hand.

1. **The state.** `dJ/dp = ∂J/∂p + λᵀ ∂R/∂p`, with `λ` from one solve with the transposed
   Jacobian of the converged Newton step. The current is `NUM-25`'s reaction flux, a functional of
   the residual at the electrode's constrained degrees of freedom, so its partial derivatives are
   the residual's own, taken with the indicator as the test function.
2. **The mesh.** A shape parameter moves the mesh by a displacement field that is linear in the
   parameters, applied with `mesh.SetDeformation`. The partial derivative of every form with
   respect to that field is NGSolve's `DiffShape`. The `r` weight of `Measures` is the coordinate
   `ngs.x`, and it moves with the mesh.
3. **The wall distance.** `solve/state.py` hands `PHY-02`'s field to the residual as a static
   `GridFunction`, so `DiffShape` sees none of its dependence on the shape. The field is the
   output of `physics/distance.py:wall_distance`, a chain of four operations, each of which
   depends on the mesh:
   - a screened-Poisson solve for `w`, equal to 1 on the wall;
   - the clamp of `w` to `[exp(−d_max/ℓ), 1]` and the map `−ℓ log(·)`;
   - `Set`, which this session's probe shows to be the element's own L2 projection, averaged over
     the elements that share a degree of freedom;
   - the zeroing of the wall's degrees of freedom.

   The overview calls this a three-stage chain because it counts the mollifying pass. That pass is
   off in the validated field (`NUM-31`'s ruling AM6), nothing under `src/` calls it, and no case
   key switches it on. The spike differentiates the production chain, and the chain with the pass
   as a variant.
4. **The fixed charge.** Three kinds are covered.
   - *The wall's charge* is an expression on the wall, which `residual_form` already accepts.
   - *A registered form* (`inputs.charge.form`) reaches the solve as a `RadialGrid` behind a
     `VoxelCoefficient`, whose derivative NGSolve returns as zero without an error (trap 21 of
     `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`). The spike writes the
     form as a symbolic expression of `ngs.Parameter`s instead. Such a charge is *fixed in space*:
     the wall moves and the charge stays.
   - *A deposited charge* (`charge/deposit.py`) is a discontinuous field bound to one mesh. With
     its coefficients held, a moved element keeps its density and changes its charge. The spike
     carries it *with the material*: each element keeps its charge. In this geometry the conserved
     measure is `ρ r dr dz`, so the factor is `r₀ / (r det F)`, with `F` the gradient of the
     deformation in the `(r, z)` plane. The overview's `det(F)⁻¹` is read as that factor.

**Outside this spike:** a stabilised mode, whose element size depends on the shape (`FR-47`'s
ruling BC17 calls the adjoint exact in the default mode alone); the log-concentration branch;
`PHY-20`'s solid blend; the transfer of a state to a fresh mesh; any optimisation loop; 3D; and an
analyte.

## What this session's probe has already measured

On NGSolve 6.2.2608, on a rectangle with no physics, before this brief was written:

| Probe | Result |
|---|---|
| `DiffShape` of `∫ x sin(xy) dx` against the integral on a deformed mesh | With the form's own quadrature (`bonus_intorder=6` on both sides) the Taylor remainder falls at an order of 2.2 to 2.6. With NGSolve's default rule on the derivative it stalls at an order of 1.1 |
| `DiffShape` of a `VoxelCoefficient`'s integral | 0.558 against a difference quotient of 0.753: the field's own gradient is dropped without an error |
| `GridFunction.Set` on `H1` at order 2 | Equal to the averaged element projections to 6 × 10⁻¹⁵ |
| `Diff` of a form with respect to a `GridFunction` it reads | Assembles |

The first row sets a rule of the spike: a derivative takes the quadrature rule of the form it
differentiates.

## The case, the parameters and the quantities

**The base, T**, is case K1 of Spike 5a's [brief](../spike-5a-consistent-pair/brief.md), with a
fixed charge added: a cylinder of radius 2 nm through a membrane of 6 nm, reservoirs of 20 nm, a
wall charge of −0.05 C/m², a sharp split, `epnp-ns` on `willems2020_nacl` with every correction on,
the mode `none`, and primitive variables. NaCl at 0.1 M and at 1 M, each at +100 mV, reached from
zero bias by warm-started steps of 50 mV.

- **The ring.** `gaussian_ring` in the membrane: centre `r` 3.0 nm, centre `z` +1.5 nm, width
  0.4 nm, charge −4 e. T takes it as the symbolic expression, which evaluates what the registered
  builder evaluates on its grid, with the same projection to a volume density.
- **Variant T-grid** takes the ring as production does, on a grid of spacing 0.02 nm.
- **Variant T-dep** takes it as a deposit of that grid's lattice, at the solve's order.
- **Meshes.** The *working mesh* is 5a's: `maxh_nm: 4` with `wall_h_nm: auto` (`NUM-30`). The
  *finer mesh* is `(maxh_nm, wall_h_nm) = (2, 0.1)`. The *coarse mesh* has the largest wall size of
  0.5, 0.45, 0.4, 0.35 and 0.3 nm at which T passes `NUM-34`.

**Shape parameters.** Each is an amplitude in nm of a displacement of the lumen's wall
`r = R + δR(z)` or of the membrane's faces, at the base value zero.

| Parameter | Displacement |
|---|---|
| `s1` | The radius: `δR = 1` |
| `s2` | A taper: `δR = z / (L/2)` |
| `s3` | A constriction at the centre: `δR = exp(−(z / 1 nm)²)` |
| `s4` | A bump at the trans mouth, which moves the rim: `δR = exp(−((z − L/2) / 1 nm)²)` |
| `s5` | The membrane's thickness: both faces move outwards along `z` |

The session extends each to the whole mesh, both the fluid and the membrane, by a linear solve of
its own choice, and stores the five fields at order 1. The extension leaves the electrodes and the
outer boundary where they are, keeps the axis on the axis, and keeps the faces in their planes
under `s1` to `s4`. The mesh's deformation is the sum of the five fields times their amplitudes, so
every discrete quantity is a smooth function of the amplitudes until an element inverts.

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
flow through the pore by `post/qoi.py:indicator_eof`. Each takes one adjoint solve.

## The tests

- **The Taylor test.** Along a direction `δ` of unit size in the parameters' scales, with steps
  `ε_k = ε₀ 2⁻ᵏ` for `k` = 0 to 5, the remainder is `|J(p + ε δ) − J(p) − ε g·δ|`, with `g` the
  adjoint gradient. Every perturbed state is solved afresh on the same mesh, deformed for a shape
  direction, from the base state.
- **The gradient's error** is `|g·δ − c|` over the larger of `|c|` and 10⁻⁴ `|J|`, with `c` the
  central difference at the step that minimises its change from the step before.
- **The floor.** Every solve of a test iterates past `NUM-16`'s criterion until the undamped
  update is below 10⁻¹¹ of the field. The floor `φ_J` is the change of `J` when the base is solved
  again from a state perturbed by 10⁻³ of each field. A remainder counts towards an order only
  where it exceeds 100 `φ_J`.
- **The directions** are each parameter alone, one fixed combination of the five shape parameters,
  and one of the six charge parameters, with weights drawn once from a seeded uniform
  distribution on `[−1, 1]` and committed with the scripts.

**Checks before any mark.** Their output is committed before a mark is measured.

- *The Jacobian.* The matrix Newton assembles is the residual's derivative: along three random
  directions of the state, the remainder of the residual vector falls at an order of at least 1.9,
  at both concentrations. A lagged coefficient fails this check, and the report then names it.
- *The quantities.* The script's `I`, `I_Na` and `Q` equal `post/qoi.py`'s to 10⁻¹², and on T the
  script runs the gates a library solve skips: `NUM-34`, `NUM-26` and the positivity gate.
- *The chain.* The spike's chain of explicit operators returns `wall_distance()`'s degrees of
  freedom to 10⁻¹² nm on the working mesh, and again under `s1` at 0.05 nm.
- *The partial derivatives.* At the base state held fixed, the residual vector's remainder falls
  at an order of at least 1.9 along each shape parameter with the distance field held, along the
  distance field alone, and along each charge parameter.
- *The controls.* Two gradients are built wrong on purpose: the shape gradient with the distance
  chain left out, and the gradient with respect to `q4` and `q5` on T-grid, through the
  `VoxelCoefficient`. Each has to fail the mark it stands beside. A control that passes says that
  the mark cannot see that term at this state, and the report then gives the term's share and says
  that the mark's pass is no evidence for it.

## Marks

| Mark | Kind | Where | Measure | Passes at |
|---|---|---|---|---|
| A1 | The state adjoint | T, both concentrations, the three quantities, the directions `q1` and `s1` | The identity between the adjoint and the tangent: `λᵀ ∂R/∂p δ` against `(∂J/∂u) u′`, with `u′` from the linearised solve | Equal to a relative 10⁻⁹ |
| C1 | Charge | T, both concentrations, the three quantities, `q1` to `q6` and their combination | The Taylor test; the gradient's error | An order of at least 1.9 over three consecutive halvings; at most 10⁻⁶ |
| D1 | The distance chain | The working mesh, `s1` to `s5` | The chain's tangent against a central difference of `wall_distance()` on the deformed mesh, in the L2 norm over the fluid; the identity between the chain's tangent and its transpose | Within a relative 10⁻⁶; equal to 10⁻¹⁰ |
| D2 | The chain with the mollifying pass | As D1, with a smoothing length of 0.1 nm | As D1 | As D1 |
| S1 | Shape | T, both concentrations, the three quantities, `s1` to `s5` and their combination | The Taylor test; the gradient's error | An order of at least 1.9 over three consecutive halvings; at most 10⁻⁵ |
| E1 | The deposit is carried | T-dep, each of `s1` to `s5` at 0.1 nm | The change of the total charge and of each element's charge | At most a relative 10⁻¹⁰ |
| E2 | Shape, with a deposit | T-dep at 0.1 M, `I` and `Q`, `s1`, `s3`, `s4` and the combination | As S1 | As S1 |
| M1 | The gradient follows a fresh mesh | T at 0.1 M on the finer mesh, `I` and `Q`, `s1` and `s5` | The adjoint gradient against the slope at the base of a least-squares quadratic through nine runs, each meshed afresh from its own case: the base and the base ± 0.02, 0.05, 0.1 and 0.2 nm | Within 5 % of the slope |
| G1 | Validity | Every mesh of S1, E2 and M1, at the base and at the largest step | `NUM-34`, `NUM-26` at 0.1 %, the positivity gate, and the mesh-quality gates of §5.2.2 | Every gate passes |
| K1 | Cost | T at 0.1 M on the working mesh and on the finer mesh, `I`, with no other solve running | The median wall time of one gradient with respect to all eleven parameters against that of one solve from the base to a neighbouring parameter value | At most 3 times |

- M1 is *not testable* where the fit's standard error of the slope exceeds 2 % of the slope.
  The report then gives the scatter, which is the noise a derivative-free search of Level 1 sees.
- A gate that fails under G1 at a step makes that step unusable, and the test takes a smaller
  `ε₀`. G1 fails where no three consecutive halvings remain.
- E1 passes by construction if the factor is right, and it guards the construction: the report
  shows it failing with the factor `1 / det F` alone, without the `r₀ / r`.
- Without the carrying, a deposit's gradient can still pass a Taylor test, because holding the
  coefficients is a smooth rule too. Conservation is what tells the two rules apart, which is why
  E1 stands beside E2.

**Registered expectations, outside the verdict.** The report says whether each held.

- The distance chain carries more than 1 % of the gradient of `I` with respect to `s1` at 0.1 M.
- On T-grid, `I` differs from T's by less than 0.1 %.
- With a deposit's coefficients held, `s1` at 0.1 nm changes its total charge by more than
  `QR-03`'s 0.1 %.
- On the working mesh, a difference quotient of `I` across two fresh meshes 0.02 nm apart in
  radius is more than 5 % off the adjoint gradient.
- No integration point changes side of a clamp within the largest step of a passing Taylor test.

**Reported, outside the verdict:**

- Every gradient, on the working mesh and on the finer one, and the share of each that passes
  through the distance chain.
- The clamps: for the concentration driver's range, the distance's floor at zero, its cap at
  `d_max`, and `w`'s cap at 1, the share of integration points where each is active at the base,
  and the size of the kink in `J` where a point changes side.
- The sensitivity along the wall: the derivative of `I` and of `Q` with respect to the wall's
  charge and to its normal displacement, as functions of `z`, from one adjoint solve each, with the
  share of the shape sensitivity that lies within 0.5 nm of a rim.
- *The reach.* Along `s1` in both directions, `s3` and `s4`, on the working mesh and on the coarse
  mesh, in steps of 0.05 nm up to 1 nm: the first amplitude at which each gate of G1 fails, and
  beside it the difference of `I` between the deformed mesh and a fresh mesh of the same pore under
  `s1`. This is the step a deformed mesh can take before Level 2 has to mesh afresh.
- The cost's parts: the transposed solve, the shape derivative's assembly and its compilation,
  the distance chain, and the memory at the peak.
- What the kernel could not express: each patch, and what an adjoint would need of the extension
  interface, of `Measures`, of `wall_distance()` and of the deposit's lock to its mesh.
- What the result means for `FR-47`: which of its tests in BC17 this spike has already run.

**The verdict** is the first of these that applies.

1. **Inconclusive:** a check fails and cannot be repaired as a bug of the spike's own code, or T
   aborts. The report says which.
2. **No adjoint:** A1 or C1 fails. The state's adjoint does not hold on the kernel as this brief
   wires it. The report locates the term, and both Wave 2b and `FR-47`'s plan take it as a finding.
3. **Charge only:** A1 and C1 hold, and D1, S1 or G1 fails. Level 2 is planned for the charge
   alone, and a wall's shape stays with Level 1's search.
4. **Shape, on a deformed mesh only:** A1, C1, D1, S1 and G1 hold, and M1 fails or is not
   testable. The gradient is exact for the mesh it deforms and is not shown to follow the pore.
   Wave 2b waits on a study of meshing between steps.
5. **Feasible:** A1, C1, D1, S1, G1 and M1 hold. Wave 2b may be planned.

Verdicts 3 to 5 carry *no mollified chain* where D2 fails, verdicts 4 and 5 carry *deposit not
carried* where E1 or E2 fails, and verdicts 2 to 5 carry *over cost* where K1 fails. These words
qualify a verdict and never change its class.

## Rules of the spike

- The adjoint is scripts in the spike's folder, at library level, run without a change to
  `pyproject.toml` or `uv.lock`. Where the kernel cannot express something the adjoint needs, the
  session may patch `src/` on the spike's own branch, which is never merged. Each patch is minimal,
  and the report lists it with the shortcoming it works around. The base state's quantities come
  from unpatched source, or the report shows that the patch leaves them unchanged.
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
- **Budget:** one session and 16 core-hours of solves.

## What the session hands back

The scripts; the cases; `results/` with each run's numbers; and `report.md`, which gives the
nanopnp commit, the checks' output, each mark's number and verdict, each expectation's outcome,
the reported measures, every patch, and what the result means for Wave 2b and for `FR-47`. It
commits on its own branch, opens no pull request, and messages the parent session with the verdict
and every departure from this brief. The parent session has the result checked independently
before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
