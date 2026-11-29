# WP6.15 — NUM-22's iterative solver, measured on the pore's 3D mesh

**Status: delivered; the measure met its marks at `R/12` (D6).** Written 29 November 2026 by Fable 5.2 at high effort, on the code at `b840708`.
Inherits §8.2.64 BN1, §8.2.65 BO1, NUM-21's NOTE on the direct solve in 3D,
[WP6.14](wp6.14-the-pores-3d-mesh.md)'s mesh, measure and marks, and the test scope (§8.2.13 N1). Its last commit
on `main` takes `v0.7.0-alpha.15` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.15 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** The direct solver needed 6 GB and 51 seconds for one step on the 3D pore, so you ruled the
iterative solver first, then that this package builds both its parts: one for the potential and the ions, one
for the fluid flow. It checks each against the direct solver and measures one step on that mesh against the
same marks. A user notices nothing: no case file can choose it. Planning found that the specification's recipe
converges poorly at 1 M, where the ions screen the potential within a third of a nanometre; a multigrid that
keeps the three fields together takes about 21 iterations. For the flow, one of the specification's two
pressure approximations slows as the mesh is refined, so the plan takes the other.

**Cost.** About 1 session carried, 3 to 4 agent hours and 4 times you act, 5 if the measure misses; the last
package took 1.5 agent hours. Every push's checks grow by about 20 seconds. The measure takes three machine
minutes.

**What could go wrong.** The time mark may be narrowly missed: scaled from a mesh half the size, a step takes
under 1 GB against 4 GB, and 9 to 11.5 seconds against 10. The marks stay; a miss comes to you with two
coarser meshes measured. The flow's part is checked in 2D alone; planning ran it once on a small 3D pore,
where it converged. The solver is slow on badly stretched elements, which the mesh checks refuse.

**Your call.** Do you approve the plan? *Recommendation:* approve; your ruling for both parts is in it, the
other choices are technical.

## Execution brief

Scope: NUM-22's fallback whole, the seam that lets a solve take it, its checks against the direct solve, the
measure on WP6.14's mesh, and NUM-22 amended.

It discharges BN1's WP6.15, BO1, Phase 6's open decision 25 (D2 to D4) and its criterion 16. This plan's commit
amends NUM-22 and its NOTEs to D1 to D4, as BN1 asks; item 4 adds the measure. CON-07 binds the route, QR-12
the refusals; NUM-16 gives the tolerance its measure; the measure is a datum for RSK-17. No `IF-`, no open
`OPN-`, no new clause: the tests name NUM-22.

D1 was the author's and is ruled. No case file, screen or public name changes.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 What is built, and its checks** | Both blocks, `(φ, c_i)` and `(u, p)`, the pressure's mean constraint with the second. Tier 1: one step of three fields on the small 3D pore against the direct step, and each refusal of D4. Tier 2, to Newton's convergence under both solvers: VER-17's 2D solve; a charged pore on three fields; and on five, with and without the constraint. The measure reads three fields | The phase entry lists both, "checked against the direct solve in 2D"; no 3D benchmark solves the flow (CON-01's NOTE). Offered the first block alone, the recommendation, the author chose "Both parts now": ruled by the author (§8.2.65 BO1). The checks: decided by the plan |
| **D2 The route** | NGSolve's own objects from the pip wheel: `krylovspace.GMResSolver`, a block Gauss–Seidel smoother and UMFPACK. No new dependency | BN1 leaves the route to this plan. `PCFIELDSPLIT` needs a source build (NUM-21), which a benchmark on every push cannot ask for (CON-07). Decided by the plan |
| **D3 The preconditioner** | One multiplicative pass of three stages, each on the residual the earlier ones leave. `(φ, c_i)`: a two-level multigrid on the coupled block, UMFPACK on its fields' unknowns at the mesh's vertices, then one backward Gauss–Seidel sweep over blocks, each the free unknowns of its fields at one mesh node. `u`: the same cycle. `p`, with its mean's multiplier: UMFPACK on the Jacobian's pressure block less the pressure mass matrix at the reference viscosity. GMRES: left-preconditioned, no restart, at most 200 iterations. **Not** multigrid per scalar block, **not** `selfp` | Measured. Scalar blocks solved exactly: 43 and 70 iterations, growing; the coupled cycle 26 and 21. `selfp`: 55 to 70, then 75 to 100 on a finer mesh; the mass matrix 43 to 47 on both. The viscosity's weight needs the state and saves a fifth on the corrected model. Decided by the plan |
| **D4 The tolerances** | A solve stops at a preconditioned residual reduced by 10⁻¹⁰, and is accepted only if the true residual on the free unknowns is reduced by 10⁻⁶; otherwise, and at the iteration cap, it raises naming the gate, the iterations and the residual. **Against the direct solve: 10⁻⁸ per field**: for a step of three fields from the cold state, on NUM-16's own measure, `‖d_it − d_dir‖ / max(‖s‖, floor)`; for a solve, the converged states, relative | NUM-16 converges at an update of 10⁻⁶; a hundredth of that cannot move its test, and VER-62 holds a walk to 10⁻⁸. The true residual reached 5.0 × 10⁻⁹ at the stop: the gate leaves a sound solve two decades and a failed preconditioner, near 1, none. A field that is zero in the state, a cold state's velocity, has NUM-16's floor for divisor (7.2 × 10⁻⁴ measured), so a five-field step is held by its solve. Argued before any run at a rung. Decided by the plan |
| **D5 The seam** | A solve takes a solver's name, as today, or a builder called with the space: `solver=SplitGmres`, or `partial(SplitGmres, measures=AXISYMMETRIC)` where the space has a velocity, whose mass matrix needs the measure. `damped_newton` builds the solver once a solve. The class is not registered, so no case file or screen offers it | The protocol's `solve` has no space, and the stages need one. The phase entry names no case key. Decided by the plan |
| **D6 The measure and a miss** | As WP6.14's D4, on its mesh at `R/12`: one Newton step of `pnp`, one thread, a child a run. One direct child stores its direction; three iterative children compare with it. **Marks, unchanged: a peak of at most 4 GiB, the largest of three, and a step of at most 10 s, the median of three; and D4's 10⁻⁸.** Predicted: 21 to 26 iterations, 0.6 to 0.9 GiB, 9 to 11.5 s. On a miss the script measures `R/10` and `R/8` likewise, and the helper hands back `ASK` with the table | BN1; criterion 16. Three runs: the prediction straddles the time mark. Decided by the plan |

### Grounding

Verified at `b840708` on NGSolve 6.2.2606, four cores, Intel Xeon at 2.10 GHz, 15 GiB, one thread, by the
planning sessions' scripts, uncommitted. The small pore is WP6.14's (`CylinderPore(2.0, 6.0, 10.0)`,
`maxh_nm=2.5`, `wall_h_nm=1.0`; 14,691 unknowns of three fields); the middle one is
`CylinderPore(2.0, 13.0, 25.0)`, `maxh_nm=25/8`, `wall_h_nm=0.5` (94,152); the large one
`CylinderPore(2.0, 13.0, 40.0)`, `maxh_nm=4.0`, `wall_h_nm=0.5` (155,217). A 3D step of three fields is
WP6.14's: `pnp`, classical, 1 M, 25 mV, from the cold state. The charged pore is 2D: VER-17's set-up at `R` 50
but for `wall_h_nm=0.25`, 0.15 M, 0.1 V and `surface_charge=ngs.CF(-1.0)`; under `pnp`, classical, 8,304
unknowns, under `pnp-ns` 14,110, and 40,044 at `maxh_nm=50/24`, `wall_h_nm=0.125`. GMRES stops at 10⁻¹⁰.
**No iterative solve ran at `R/12`, `R/10`, `R/8` or `R/6`.**

**D2**

- `ngsolve.config`: `USE_HYPRE`, `USE_MUMPS`, `USE_PARDISO` and `USE_MKL` are false, `USE_UMFPACK` true.
  `ngsolve.krylovspace` has `GMResSolver`; `ngsolve.preconditioners` has `H1AMG`, `BDDC`, `Local`, `MultiGrid`.
  `petsc4py`, `ngsPETSc` and `pyamg` are not installed.
- `H1AMG(bf)` takes a bilinear form and refuses a matrix (a `TypeError`), so it cannot take a scalar block of
  the assembled Jacobian: it would need each block's weak form written again (QR-13).
- `GMResSolver(mat, pre, tol, maxiter, printrates)` minimises the preconditioned residual `pre * (b - A x)`.
  `tol` is relative to the first residual, `residuals` holds each and `iterations` counts the first check too.
  **At `maxiter` it returns its iterate and raises nothing**: measured at 5 iterations, a residual of
  5.7 × 10⁻³.

**D3, the block `(φ, c_i)`**

- `space.CreateSmoothingBlocks(blocktype="vertex")` on a product space returns one block a vertex that joins
  the fields, `[0, 4897, 9794]` on the small pore, and holds free unknowns alone. With
  `blocktype=["vertex", "edge", "face"]` it returns every node's block, empty ones among them; its entries equal
  the free unknowns, 82,914 of 82,914 on the middle pore.
- `matrix.CreateBlockSmoother(blocks)` takes the table or a list of lists; `SmoothBack(y, x, 1)` is one
  backward sweep on `y` for the right-hand side `x`, reading all of `y`. `matrix.Inverse(bitarray,
  inverse="umfpack")` factorises the rows and columns the bit array marks.
- The cycle is `y = coarse * x`, then `SmoothBack(y, x, 1)`. On the middle pore: this cycle 21 iterations and
  1.24 s; a sweep each side of the coarse solve 23 and 2.19 s; a forward sweep then the coarse solve 31.
- Scalar blocks, each solved exactly by SuperLU, small and middle pore: Gauss–Seidel between the blocks 43 and 70
  iterations, Jacobi 112 and 218; with the potential's exact Schur complement 8 and 9. A point smoother in field
  order around the same coarse solve: 200 iterations, not converged.
- One iteration on the large pore: the matrix product 19 ms, the sweep 50 ms, the coarse solve of 17,832
  unknowns 57 ms.
- In 2D the potential's space covers the membrane and the ions' do not (`CoupledModel.space`), so a node there
  has a block of one. VER-17's solve at `R` 50, 5,618 unknowns: 5 Newton iterations under both solvers, 28 to 33
  GMRES iterations a step, the states equal to 1.6 × 10⁻¹⁵. The charged pore under `pnp`: 11, 23 to 25,
  3.7 × 10⁻¹⁶.
- VER-16's strip, its quality gate off and its elements stretched about a thousand to one: 25 to 300
  iterations for 1,794 unknowns, a cap of 300 reached. The smoother presumes §5.2.2's gate.

**D3, the block `(u, p)`**

- `CoupledModel.space` orders its components: an `ngs.H1` for `φ` and each ion, then with the flow an
  `ngs.VectorH1`, an `ngs.H1` and, under `pressure_constraint`, an `ngs.NumberSpace`. `isinstance` tells them
  apart; `isinstance(space, ngs.ProductSpace)` is false for a single space, whose `components` raises.
  `space.Range(i)` is a component's unknowns.
- Every node's block holds its velocity and pressure unknowns too; the `NumberSpace`'s is in none: 12,073
  entries for 12,074 free unknowns.
- `measures.volume(p * q)`, of the pressure's trial and test functions on the product space, assembles a matrix
  with the Jacobian's pattern (`nze` 741,339 each), in 2D and 3D, with the constraint and at equal order. So
  `matrix.CreateMatrix()` takes `matrix.AsVector() - mass.mat.AsVector()`, and its `Inverse` on the free
  unknowns after the velocity is the Schur solve.
- On the charged pore's Jacobian, cold and converged, the first block and the velocity each by its cycle: the
  mass matrix 43 and 47 iterations, and 43 and 47 on the finer mesh; `selfp`, `A_pp − A_pu diag(A_uu)⁻¹ A_up`,
  55 and 70, then 75 and 100. The velocity solved exactly: 40 and 39.
- The whole solve under `pnp-ns`: 11 Newton iterations under both solvers, 41 to 44 GMRES iterations a step,
  each field's state equal to 1.0 × 10⁻¹⁵, in 3.1 s against the direct 2.2 s. With `pressure_constraint=True`,
  14,111 unknowns: the same, the mean's multiplier among the fields.
- `stabilisation="reference"`, and with it `velocity_order=1` or `pressure_order=2`: 11, 34 to 39,
  1.1 × 10⁻¹⁵.
- `epnp-ns` with `wall_distance(mesh, "wall", order=2)`, its `η̃` sampled from 1.01 to 2.64: 45 to 54
  iterations, against 40 to 43 with the mass matrix weighted by the state's `1/η̃`; 11 Newton iterations.
- In 3D, the small pore under `pnp-ns`, 1 M, 25 mV, `surface_charge=ngs.CF(-0.5)`, `PLANAR_3D`, 30,136 unknowns:
  four undamped Newton steps, 34 to 40 iterations, 1.0 to 1.3 s a solve against the direct 2.2 s. Not kept.

**D4**

- `numerics/newton.py:damped_newton` tests `‖d_f‖ / max(‖s_f‖, floor)` per field on the undamped direction,
  `floor` being `field_floor_ratio × max(‖s‖, reference_norm)`, in `ngs.Norm` of the unknowns; `s` is the state
  the step starts from. It projects its residual; `solve_step` does not.
- On that measure against UMFPACK, a cold step of three fields: small pore 2.4 × 10⁻¹⁰, 6.5 × 10⁻¹¹ and
  6.4 × 10⁻¹¹ for `φ`, `c₊` and `c₋`; middle pore 3.2 × 10⁻¹⁰, 2.1 × 10⁻¹¹ and 2.1 × 10⁻¹¹.
- The true free residual at the stop, as a fraction of the right-hand side's: 8.6 × 10⁻¹² and 7.4 × 10⁻¹² on
  those steps. Over a solve it rises in the last three Newton steps: the charged pore under `pnp` 1.2 × 10⁻¹¹,
  then 8.5 × 10⁻¹⁰; under `pnp-ns` 5.9 × 10⁻¹¹, then 3.0 × 10⁻⁹; with the constraint 5.0 × 10⁻⁹; under
  `epnp-ns` 4.2 × 10⁻⁹. UMFPACK's own is 7.4 × 10⁻¹⁶.
- The charged pore's five-field solve, each direction against the direct one on that measure: the velocity
  and the pressure 7.2 × 10⁻⁴ and 3.7 × 10⁻⁴ at the cold step, where the velocity is zero, and under 10⁻⁸ from
  the sixth; the other fields at most 1.8 × 10⁻¹⁰. No error exceeds 1.4 × 10⁻⁵ of its field's update, and in
  the last three steps none exceeds 2.9 × 10⁻¹¹.

**D5**

- `numerics/linear.py`: `LinearSolver.solve(matrix, rhs, correction, freedofs)`; `SolverBuilder` takes no
  argument; `solve_correction` builds a registered solver by name at each call; `solve_step` and
  `solve_linear` hold the space. `tests/tier1/test_backend_registries.py` and
  `tests/tier1/test_ngsolve_traps.py` call `solve` with those four arguments, which stay.
- `damped_newton` calls `check_solver(solver)` once and `solve_correction` at each iteration; no caller
  passes it `freedofs`. `physics/coupled_model.py:CoupledModel.solve` hands `solver` to it.
  `space.FreeDofs()` returns one object, and `==` compares two bit arrays.
- `pipeline/checks.py:registry_options` and `check_document` offer `registered_solvers()`: a registered name
  is a case file's option.
- `CoupledModel.solve` cannot run under `PLANAR_3D` (WP6.14's *Grounding* D4), so the 3D check and the
  measure go through `solve_step`.
- Every `ngsolve` import in `src/` is inside a function (VER-72), so the `ngs.BaseMatrix` subclass of the
  cycle is defined inside the function that builds it.
- Rows: none. `numerics` is on `backend:`, `numerics/measures.py:Measures` is its own, and
  `numerics → core` and `physics → numerics` are edges (`docs/project/modularity-layering.yaml`); no public
  name is added.

**D6**

- The whole iterative step of three fields, peak resident memory beside it; the direct step in brackets:

  | Pore | Unknowns | Assembly s | Tables s | Coarse factor s | GMRES s | Iterations | Step s | Peak MiB |
  |---|---|---|---|---|---|---|---|---|
  | Small | 14,691 | 0.21 | 0.02 | 0.02 | 0.13 | 26 | 0.39 (0.64) | 170 (312) |
  | Middle | 94,152 | 1.43 | 0.13 | 0.21 | 1.54 | 21 | 3.34 (10.42) | 349 (1,996) |
  | Large | 155,217 | 3.12 | 0.23 | 0.55 | 3.29 | 21 | 7.22 | 483 |

- The prediction for `R/12`, 212,466 unknowns: the assembly is WP6.14's 3.3 s; an iteration grows from 157 ms
  on the large pore to 220 to 250 ms, the coarse solve fastest; 21 to 26 iterations; a coarse factor of about
  1 s.
- WP6.14's direct step at `R/12` took 51.5 s and 6.00 GiB, and a mesh 7.3 s: the four children take about two
  minutes, six with the two coarser rungs, so the measure is a `RUN`.

### Implementation details

**Item 1, the solver and its seam.**

- `src/nanopnp/numerics/iterative.py`, new; its docstring one line. Constants `RESIDUAL_REDUCTION = 1.0e-10`,
  `TRUE_RESIDUAL_REDUCTION = 1.0e-6`, `MAX_ITERATIONS = 200`. `IterativeSolveError(RuntimeError)`.
- `SplitGmres(space, measures=None)`, `name = "split-gmres"`. Its components are `space.components` of a
  product space, else the space. The layout it takes: `ngs.H1` components alone; or those, one `ngs.VectorH1`,
  one `ngs.H1` and at most one `ngs.NumberSpace`, in that order. Any other raises a `ValueError` naming NUM-22
  and the component, as does a velocity without `measures`.
- With `lo` and `hi` the ends of the velocity's `space.Range`, both `space.ndof` without one, the constructor
  keeps:
  - two lists of blocks, from each block of `CreateSmoothingBlocks(blocktype=["vertex", "edge", "face"])`: its
    entries below `lo`, and its entries from `lo` to `hi`, an empty part dropped. It raises where the entries
    below `hi` do not number the free unknowns below `hi`;
  - three `BitArray`s: the entries of `blocktype="vertex"` below `lo`; those from `lo` to `hi`; and the free
    unknowns from `hi` on;
  - with a velocity, `mass`, a `BilinearForm(space)` of `measures.volume(p * q)`, `p` and `q` the trial and
    test functions of the component after the velocity, assembled once;
  - `space.FreeDofs()`, and `iterations: list[int]`, which takes each solve's count.
- `solve(matrix, rhs, correction, freedofs)`: a `ValueError` where `freedofs` is not the space's own set. It
  zeroes `correction` and projects `rhs` on the free unknowns into a copy `b`; a `b` of norm zero ends there.
  Otherwise, per solve: for each of the first two stages `matrix.Inverse(bits, inverse="umfpack")` and
  `matrix.CreateBlockSmoother(blocks)`; with a velocity, the shifted matrix of *Grounding* and its `Inverse` on
  the third bit array, an `IterativeSolveError` where the two `nze` differ.
- The cycle's `Mult(x, y)`: `y = coarse₁ x`; `smooth₁.SmoothBack(y, x, 1)`. With a velocity:
  `r = x − matrix y`; `y += coarse₂ r`; `smooth₂.SmoothBack(y, x, 1)`; `r = x − matrix y`; `y += schur r`.
- `GMResSolver(mat=matrix, pre=cycle, tol=RESIDUAL_REDUCTION, maxiter=MAX_ITERATIONS, printrates=False)
  .Solve(rhs=b, sol=correction)`. Then two gates, each an `IterativeSolveError`: `iteration cap` where
  `residuals[-1] > RESIDUAL_REDUCTION * residuals[0]`, and `true residual` where the projected
  `b - matrix * correction` exceeds `TRUE_RESIDUAL_REDUCTION` times `b`, in `ngs.Norm`. Each message names its
  gate, the iterations, the reduction reached and NUM-22.
- `numerics/linear.py`: `SpaceSolverBuilder = Callable[[FESpace], LinearSolver]` and
  `build_solver(solver, space)`: a name goes through `check_solver` and `create_solver`, a builder is called
  with the space. `solve_step` and `solve_linear` take either and call `build_solver(...).solve(...)`.
  `solve_correction` does not change. The module's docstring loses "Direct".
- `numerics/newton.py:damped_newton`: `linear = build_solver(solver, space)` in place of `check_solver`, and
  `linear.solve(residual_form.mat, residual, direction, freedofs)` in the loop.
  `physics/coupled_model.py:CoupledModel.solve`: the annotation widens.

**Item 3, the measure.** One script, `<git dir>/wp6.15/measure.py`, untracked.

- A child, `measure.py <direct|iterative> <n>`, builds WP6.14's mesh, model, state and form (its
  *Implementation details*, item 2). `direct` times the assembly, `Inverse(freedofs, inverse="umfpack")` and
  the update, and saves the direction to `<git dir>/wp6.15/direct-<n>.npy`. `iterative` times the assembly,
  `SplitGmres(space)` and its `solve`; then it loads the stored direction and takes D4's measure per field.
  Each prints one JSON line: `n`, tetrahedra, unknowns, the times, the iterations, the free residual before
  and after the step, `ru_maxrss` after the assembly and at the end, and the three differences.
- The parent runs `direct 12`, then `iterative 12` three times, each child with the three thread variables at
  1, sampling `VmRSS` every 0.5 s and killing past 12 GiB or 900 s. The marks are met when each child ended,
  each step lowered the free residual by 10³, the largest iterative peak is at most 4 GiB, the median
  iterative step at most 10 s, and every difference at most 10⁻⁸. On a miss it repeats the four children at
  `n` 10 and 8.
- Run `iterative small` in the foreground first. Hand back `RUN`:
  `uv run python <git dir>/wp6.15/measure.py > <git dir>/wp6.15/measure.log 2>&1`. The next helper writes the
  Outcome from the log: each child's row, the machine, NGSolve's version and the verdict.
- On a miss that helper hands back `ASK` as `.claude/workflow/author.md` says, the table in the question:
  the finest rung that met every mark on every push; `slow` at `R/12`; the benchmark stops at its mesh. A
  difference over 10⁻⁸ is not a rung's miss: it is investigated first, and the tolerance stands.

**Item 4, the records.** `knowledge/06-numerics-fem/06-linear-solvers.md`: a section 6.3 with the Outcome's
table and *Grounding* D3's and D4's counts, each marked `[tested: ...]` or `[verified]`, its *Iterative path*
line brought to NUM-22; its line in the directory's `index.md`;
`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`: `GMResSolver` silent at its cap;
`knowledge/log.md`. NUM-22's NOTE on BN1: the measure. `specification/history/holds-now.yaml`: BN1's and BO1's
`open:` lose WP6.15. The Phase 6 plan: the status line, the delivered row, *True of the codebase today*,
criterion 16 and a miss's ruling. `CHANGELOG.md`, this plan and `docs/plans/current.md`.

### Work items

- [x] `3a14a07` 1. `src/nanopnp/numerics/iterative.py`, `src/nanopnp/numerics/linear.py`,
  `src/nanopnp/numerics/newton.py`, `src/nanopnp/physics/coupled_model.py`;
  `tests/tier1/test_iterative_solver.py` (D3, D4, D5); done when `tests/tier1/test_iterative_solver.py`,
  `tests/tier1/test_linear_solver.py`, `tests/tier1/test_newton.py` and
  `tests/tier1/test_backend_registries.py` pass, and the land's push gate. **Executor:** main
- [x] `fad00e2` 2. `tests/tier2/test_iterative_solve_2d.py` (D1); done when it passes. **Executor:** main
  > **Outcome — the file is `test_iterative_solve_2d.py`.** The tests directories hold no `__init__.py`, so
  > pytest refuses a second module named `test_iterative_solver.py` ("import file mismatch"). The counts are
  > *Grounding*'s: 5, 11, 11 and 11 Newton iterations, 23 to 44 GMRES iterations a step, the states within
  > 1.6 × 10⁻¹⁶ to 1.0 × 10⁻¹⁵.
- [x] `39012cc` 3. The measure of *Implementation details*, by a `RUN` (D6); done when this item's Outcome holds each
  child's row and the verdict, and on a miss the `ASK` is handed back: the code and review say so.
  **Executor:** main
  > **Outcome — the marks are met at `R/12`, so no coarser rung ran.** One Newton step of `pnp`, classical,
  > 1 M, 25 mV, from the cold state, on WP6.14's mesh at `R/12`: 46,443 tetrahedra, 212,466 unknowns, 187,626
  > free, `nze` 16,908,516. No stabilisation, one thread; Intel Xeon at 2.10 GHz, four cores, 15.7 GiB,
  > Python 3.14.6, NGSolve 6.2.2606. The peak is `max(ru_maxrss at the end, sampled VmRSS)`; a step is the
  > assembly, the tables or the factor, and the solve with the update.
  >
  > | Child | Assembly s | Tables s | Factor or GMRES s | Iterations | Step s | Peak MiB | Differences `φ`, `c₊`, `c₋` |
  > |---|---|---|---|---|---|---|---|
  > | Direct | 3.46 | — | 41.66, update 2.22 | — | 47.34 | 6,139 | — |
  > | Iterative 1 | 3.54 | 0.40 | 5.36 | 21 | 9.29 | 658 | 2.7 × 10⁻¹⁰, 8.2 × 10⁻¹², 8.2 × 10⁻¹² |
  > | Iterative 2 | 3.48 | 0.42 | 5.10 | 21 | 9.01 | 658 | the same |
  > | Iterative 3 | 3.61 | 0.36 | 5.06 | 21 | 9.02 | 659 | the same |
  >
  > The free residual fell from 340.5 to 2.57 × 10⁻⁷ under both solvers. **Verdict against D6: met.** The
  > largest iterative peak is 0.64 GiB against 4 GiB, the median step 9.02 s against 10 s, the worst difference
  > 2.7 × 10⁻¹⁰ against 10⁻⁸; each child ended and lowered the residual by 10⁹. Against the direct step: 5.1
  > times faster, 9.3 times less memory. The prediction held: 21 iterations, 0.64 GiB, 9.0 s, at its low end.
- [x] `0190243` 4. The records of *Implementation details*, with the ruling of a miss; done when the code and review
  say so. **Executor:** main
  > **Outcome — no miss, so no ruling.** The concept's new section is §6.3 of
  > `knowledge/06-numerics-fem/06-linear-solvers.md`; `GMResSolver`'s silent cap is trap 22. NUM-22's NOTEs cite
  > §6.3, and the one on BN1 states the measure.

### Verification

Rows 1 and 2: `tests/tier1/test_iterative_solver.py`, on the small pore, built as WP6.14's measure builds its
own. Rows 3 to 5: `tests/tier2/test_iterative_solve_2d.py`, each solve as
`tests/tier2/test_access_conductance.py:_solve` writes its own, with `solver=`; the charged pore is
*Grounding*'s, row 5's solver `partial(SplitGmres, measures=AXISYMMETRIC)`.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_num22_the_iterative_step_matches_the_direct_step_on_a_3d_pore` | 1 | NUM-22; CON-01 | Two copies of the cold state with the bias; `solve_step(form, state)` and `solve_step(form, state, solver=SplitGmres)`. Per field, the states' difference on D4's measure, `s` the state before the step; the iterative step's free residual under 10⁻³ of the one before | 10⁻⁸, D4; measured 2.4 × 10⁻¹⁰ |
| `test_num22_a_solve_short_of_its_tolerance_raises_naming_its_gate` | 1 | NUM-22; QR-12 | The same step raises an `IterativeSolveError`: `MAX_ITERATIONS` patched to 3, naming `iteration cap`; `TRUE_RESIDUAL_REDUCTION` patched to 10⁻³⁰, naming `true residual`. After each the state is unchanged | Exact |
| `test_num22_the_iterative_solve_reproduces_ver17s_direct_solve_in_2d` | 2 | NUM-22; VER-17 | VER-17's solve at `R` 50 under both solvers: equal Newton iterations; each field's states within the tolerance, relative to the direct one; `qoi.extract`'s conductances likewise | 10⁻⁸, D4; measured 1.6 × 10⁻¹⁵ |
| `test_num22_the_iterative_solve_reproduces_a_charged_pores_direct_solve` | 2 | NUM-22 | The charged pore under `pnp`: equal Newton iterations, each field's states within the tolerance | 10⁻⁸, D4; measured 3.7 × 10⁻¹⁶ |
| `test_num22_the_split_reproduces_a_five_field_direct_solve` | 2 | NUM-22 | The charged pore under `pnp-ns`, without and with `pressure_constraint=True`: equal Newton iterations; each field's states within the tolerance, the mean's multiplier among them | 10⁻⁸, D4; measured 1.0 × 10⁻¹⁵ |

```bash
uv run pytest tests/tier1/test_iterative_solver.py tests/tier1/test_linear_solver.py \
  tests/tier1/test_newton.py tests/tier1/test_backend_registries.py \
  tests/tier2/test_iterative_solve_2d.py -q --durations=5
```

### Out of scope

- VER-17 in 3D with its clause, the gates' sampler and the indicator current in 3D, the flow's price: WP6.16.
- A kept 3D check of the flow's block, and the viscosity's weight in the mass matrix: the package that the
  ruling on the flow in 3D opens (open decision 23).
- A case file or screen that selects the solver, its settings in the manifest, a multigrid on the coarse
  level, `PCFIELDSPLIT`, the measure on macOS and Windows: no package.

### Open questions

None.

## Outcome

**Review.** [CODE_REVIEW_111](../../code_reviews/CODE_REVIEW_111.md), head `be2b718` on base `994e290`: nine
findings, eight fixed in `3a64b20`, one left as REV-304 (no test bounds the preconditioner's iteration count). The
first was a false `iteration cap` refusal at an Arnoldi breakdown; the gates now refuse a NaN, and
`IterativeSolveError` is a class-four exit (VER-70's count 40 to 41).

**Measured cost** against the In brief's estimate of 1 session, 3 to 4 agent hours and 4 touches:

- Plan: 1 session, 2 sub-agents, 1.1 agent hours, 3 touches; claude-fable-5-2 0.29 M out, 23 M cached, claude-opus-5-5
  0.00 M out, 1 M cached.
- Implement: 1 session, 2 sub-agents, 0.6 agent hours, 0 touches; claude-opus-5-5 0.08 M out, 12 M cached.
- Carry to the review: 1 session, 7 sub-agents, 2.1 agent hours, 4 touches; claude-fable-5-2 0.29 M out, 23 M cached,
  claude-opus-5-5 0.15 M out, 21 M cached, claude-sonnet-5-5 0.00 M out, 0 M cached. The carry's line includes the
  plan's and implement's work.
