# WP6.15 — NUM-22's iterative solver, measured on the pore's 3D mesh

**Status: draft; the author's ruling on D1 is pending, and the plan is not yet approved.** Written 29 November
2026 by Fable 5.2 at high effort, on the code at `b840708`. Inherits §8.2.64 BN1, NUM-21's NOTE on the direct
solve in 3D, [WP6.14](wp6.14-the-pores-3d-mesh.md)'s mesh, measure and marks, and the test scope (§8.2.13 N1).
Its last commit on `main` takes `v0.7.0-alpha.15` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.15 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** The direct solver needed 6 GB and 51 seconds for one step on the 3D pore, so you ruled the
iterative solver first. This package builds it for the potential and the ions, checks it against the
direct solver, and measures one step on the same mesh against the same marks. A user notices nothing: no case
file can choose it. Planning found that the specification's solver, one multigrid a field, converges poorly at
1 M: the ions screen the potential within a third of a nanometre. A multigrid that
keeps the three fields together converges in about 21 iterations, with the installed library.

**Cost.** About 1 session carried, 2 to 3 agent hours and 4 times you act, 5 if the measure misses; the last
package took 1.5 agent hours. Every push's checks grow by about 5 seconds. The measure takes three
machine minutes, once.

**What could go wrong.** The time mark may be narrowly missed. On a mesh of half the size the solver took a
third of the direct solver's time and a fifth of its memory. Scaled to the planned mesh that is under 1 GB
against the mark of 4 GB, and 9 to 11.5 seconds against 10. The marks stay; a miss comes to you with two
coarser meshes measured. The solver is also slow on badly stretched elements, which the mesh checks refuse.

**Your call.** Does this package also build the flow's part of the solver? No 3D test solves the flow;
whether it is built in 3D is your later ruling. *Recommendation:* the potential and the ions now, the
flow's part with the flow.

## Execution brief

Scope: NUM-22's fallback for the block `(φ, c_i)`, the seam that lets a solve take it, its checks against the
direct solve in 2D and 3D, the measure on WP6.14's mesh, and NUM-22 amended.

It discharges BN1's WP6.15, Phase 6's open decision 25 (D2, D4) and its criterion 16. This plan's commit
amends NUM-22 and its NOTE (D8). CON-07 binds the route, QR-12 the refusals; NUM-16 gives the tolerance its
measure; the measure is a datum for RSK-17. No `IF-`, no open `OPN-`, no new clause: the tests name NUM-22.

D1 is the author's: it narrows the package against its phase entry. BN1 gives the route (D2) to the plan. No
case file, screen or public name changes.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 What is built** *(the author's, pending)* | *Recommended:* the block `(φ, c_i)` alone. A space with a velocity or a pressure is refused naming NUM-22. The `(u, p)` block and its Schur complement come with the flow in 3D: WP6.16's trial tries them on its branch, and they are built if the author rules the flow in. *Otherwise:* both blocks now, the flow's checked in 2D alone | CON-01's NOTE: no 3D benchmark solves the flow, and whether it is built is the author's ruling after WP6.16. The measure and VER-17 in 3D read three fields. **Put to the author** |
| **D2 The route** | NGSolve's own objects from the pip wheel: `krylovspace.GMResSolver`, a block Gauss–Seidel smoother and UMFPACK on the coarse level. No PETSc, no new dependency | BN1 leaves the route to this plan. `PCFIELDSPLIT` needs a source build (NUM-21), which a benchmark on every push cannot ask for (CON-07). Decided by the plan |
| **D3 The preconditioner** | A two-level multigrid on the coupled block. A solve of all fields' unknowns at the mesh's vertices, by UMFPACK, then one backward Gauss–Seidel sweep over blocks, each block the free unknowns of every field at one mesh node. GMRES is left-preconditioned and not restarted, at most 200 iterations. **Not** multigrid per scalar block | Measured: scalar blocks solved exactly take 43 and 70 iterations on two meshes, growing with the domain, and a point smoother fails at 200; the coupled two-level takes 26 and 21. Decided by the plan |
| **D4 The tolerances** | A solve stops when the preconditioned residual has fallen by 10⁻¹⁰. It is accepted only if the true residual on the free unknowns has fallen by 10⁻⁸; otherwise, and at the iteration cap, it raises naming the gate, the iterations and the residual. **Against the direct solve: 10⁻⁸** per field, on NUM-16's own measure, `‖d_it − d_dir‖ / max(‖s‖, floor)` | NUM-16 converges at an update of 10⁻⁶; a direction wrong by a hundredth of that cannot move its test, and 10⁻⁸ is what VER-62 holds a walk to. The stop is two decades tighter, for the gap between the two norms. Argued here, before any run at a rung. Decided by the plan |
| **D5 The seam** | A solve takes a solver's name, as today, or a builder called with the space: `solver=TwoLevelGmres`. `damped_newton` builds the solver once for a solve. The class is not in the solver registry, so no case file and no screen offers it | The protocol's `solve` has no space, and the blocks need one. The phase entry names no case key (CON-01's NOTE: 3D in benchmarks alone). Decided by the plan |
| **D6 The measure and a miss** | As WP6.14's D4, on its mesh at `R/12`: one Newton step of `pnp`, one thread, one child a run. One direct child stores its direction; three iterative children each compare with it. **Marks, unchanged: a peak of at most 4 GiB, the largest of three, and a step of at most 10 s, the median of three; and D4's 10⁻⁸.** Predicted: 21 to 26 iterations, 0.6 to 0.9 GiB, 9 to 11.5 s. On a miss the script measures `R/10` and `R/8` the same way, and the helper hands back `ASK` with the table | BN1; criterion 16. Three runs because the prediction straddles the time mark. Decided by the plan |
| **D7 The checks kept** | Tier 1: one step on the small 3D pore against the direct step, and each refusal of D4. Tier 2: VER-17's 2D solve and a charged pore's, each to Newton's convergence under both solvers | The phase entry: "checked against the direct solve in 2D". The 2D mesh has a membrane, where the potential alone lives. Decided by the plan |
| **D8 NUM-22** | Amended in this plan's commit to D1 to D4, with the measurements that moved it; its NOTE gains the measure in item 4 | BN1: "NUM-22 amended in that commit". Decided by the plan |

### Grounding

Verified at `b840708` on NGSolve 6.2.2606, four cores, Intel Xeon at 2.10 GHz, 15 GiB, one thread. The
measurements are the planning session's scripts, uncommitted. The small pore is WP6.14's
(`CylinderPore(2.0, 6.0, 10.0)`, `maxh_nm=2.5`, `wall_h_nm=1.0`; 14,691 unknowns); the middle one is
`CylinderPore(2.0, 13.0, 25.0)`, `maxh_nm=25/8`, `wall_h_nm=0.5` (94,152); the large one
`CylinderPore(2.0, 13.0, 40.0)`, `maxh_nm=4.0`, `wall_h_nm=0.5` (155,217). Each step is WP6.14's: `pnp`,
classical, 1 M, 25 mV, from the cold state. **No iterative solve ran at `R/12`, `R/10`, `R/8` or `R/6`.**

**D2**

- `ngsolve.config`: `USE_HYPRE`, `USE_MUMPS`, `USE_PARDISO` and `USE_MKL` are false, `USE_UMFPACK` true.
  `ngsolve.krylovspace` has `GMResSolver`; `ngsolve.preconditioners` has `H1AMG`, `BDDC`, `Local`, `MultiGrid`.
  `petsc4py`, `ngsPETSc` and `pyamg` are not installed.
- `H1AMG(bf)` takes a bilinear form and refuses a matrix (measured, a `TypeError`), so a scalar block of the
  assembled Jacobian cannot be given to it; it would need each block's weak form written again (QR-13).
- `GMResSolver(mat, pre, tol, maxiter, printrates)` minimises the preconditioned residual `pre * (b - A x)`.
  `tol` is relative to the first residual, `residuals` holds each and `iterations` counts the first check too.
  **At `maxiter` it returns its iterate with no exception and no warning**: measured, 5 iterations, a residual
  of 5.7 × 10⁻³, nothing raised.

**D3**

- `space.CreateSmoothingBlocks(blocktype="vertex")` on a product space returns one block a vertex that joins
  the fields, `[0, 4897, 9794]` on the small pore, and holds free unknowns alone: 1,512 entries for 504 free
  vertices. `blocktype=["vertex", "edge", "face"]` returns every node's block, empty ones among them; its
  entries equal the free unknowns, 82,914 of 82,914 on the middle pore. It takes 0.2 s on the large pore.
- `matrix.CreateBlockSmoother(table)` returns a smoother with `SmoothBack(y, x, 1)`, one backward sweep on `y`
  for the right-hand side `x`. `matrix.Inverse(bitarray, inverse="umfpack")` factorises the rows and columns
  the bit array marks.
- The cycle is `y = coarse * x`, then `SmoothBack(y, x, 1)`: it needs no residual of its own. Measured on the
  middle pore, GMRES to 10⁻¹⁰: this cycle 21 iterations and 1.24 s; a sweep each side of the coarse solve 23
  and 2.19 s; a forward sweep then the coarse solve 31; the two added 40.
- Scalar blocks, each solved exactly by SuperLU, under GMRES to 10⁻¹⁰, small and middle pore: Gauss–Seidel
  between the blocks 43 and 70 iterations, Jacobi 112 and 218; with the potential's exact Schur complement 8
  and 9. `matrix.CreateSmoother(freedofs)`, a point smoother in field order, around the same coarse solve: 200
  iterations, not converged.
- One iteration on the large pore: the product with the matrix 19 ms, the sweep 50 ms, the coarse solve of
  17,832 unknowns 57 ms; the coarse factor 0.42 s. SuperLU on that block factorises in 1.14 s and solves in
  17 ms, no gain over 21 iterations.
- In 2D, `mesh_cylinder_pore` has a membrane: the potential's space covers it and the ions' do not
  (`CoupledModel.space`), so a node there has a block of one. VER-17's solve at `R` 50, 5,618 unknowns: 5 Newton
  iterations under both solvers, 28 to 33 GMRES iterations a step, the conductances equal to 1.7 × 10⁻¹⁶.
- A charged pore in 2D, VER-17's set-up at `R` 50 but for `wall_h_nm=0.25`, 0.15 M, 0.1 V and
  `surface_charge=ngs.CF(-1.0)`, 8,304 unknowns, `|φ̃|` up to 3.9: 11 Newton iterations under both, 23 to 25 GMRES iterations, the states equal to
  2.3 × 10⁻¹⁶.
- VER-16's strip (`tests/tier2/test_pnp_benchmarks.py`), meshed with the quality gate off and elements
  stretched about a thousand to one: 25 to 300 GMRES iterations for 1,794 unknowns, the cap of 300 reached.
  The Newton counts still matched the direct solve's. A point smoother presumes §5.2.2's gate.

**D4**

- `numerics/newton.py:damped_newton` tests `‖d_f‖ / max(‖s_f‖, floor)` per field on the undamped direction,
  `floor` being `field_floor_ratio × max(‖s‖, reference_norm)`, in `ngs.Norm` of the unknowns; `s` is the state
  the step starts from.
- Measured on that measure, stop at 10⁻¹⁰, against UMFPACK: small pore 2.4 × 10⁻¹⁰, 6.5 × 10⁻¹¹ and
  6.4 × 10⁻¹¹ for `φ`, `c₊` and `c₋`; middle pore 3.2 × 10⁻¹⁰, 2.1 × 10⁻¹¹ and 2.1 × 10⁻¹¹. The true free
  residual fell by 8.6 × 10⁻¹² and 7.4 × 10⁻¹².
- UMFPACK's own linear residual on those steps is 7.4 × 10⁻¹⁶ of the right-hand side.

**D5**

- `numerics/linear.py`: `LinearSolver.solve(matrix, rhs, correction, freedofs)`; `SolverBuilder` takes no
  argument; `solve_correction` builds a registered solver by name at each call; `solve_step` and
  `solve_linear` hold the space. `tests/tier1/test_backend_registries.py` and
  `tests/tier1/test_ngsolve_traps.py` call `solve` with those four arguments, which stay.
- `damped_newton` calls `check_solver(solver)` once and `solve_correction` at each iteration; no caller
  passes it `freedofs`. `physics/coupled_model.py:CoupledModel.solve` hands `solver` to it.
- `pipeline/checks.py:registry_options` and `check_document` offer `registered_solvers()`: a registered name
  is a case file's option.
- `CoupledModel.solve` cannot run under `PLANAR_3D` (WP6.14's *Grounding* D4), so the 3D check and the
  measure go through `solve_step`.
- Every `ngsolve` import in `src/` is inside a function (VER-72), so the `ngs.BaseMatrix` subclass of the
  cycle is defined inside the function that builds it.
- Rows: none. `numerics` is on `backend:` and `numerics → core` and `physics → numerics` are edges
  (`docs/project/modularity-layering.yaml`); no public name is added.

**D6**

- The whole iterative step, peak resident memory beside it; the direct step in brackets:

  | Pore | Unknowns | Assembly s | Tables s | Coarse factor s | GMRES s | Iterations | Step s | Peak MiB |
  |---|---|---|---|---|---|---|---|---|
  | Small | 14,691 | 0.21 | 0.02 | 0.02 | 0.13 | 26 | 0.39 (0.64) | 170 (312) |
  | Middle | 94,152 | 1.43 | 0.13 | 0.21 | 1.54 | 21 | 3.34 (10.42) | 349 (1,996) |
  | Large | 155,217 | 3.12 | 0.23 | 0.55 | 3.29 | 21 | 7.22 | 483 |

- The prediction for `R/12`, 212,466 unknowns: the assembly is WP6.14's 3.3 s; an iteration grows from 157 ms
  on the large pore to 220 to 250 ms, the coarse solve fastest; 21 to 26 iterations; a coarse factor of about
  1 s.
- WP6.14's direct step at `R/12` took 51.5 s and 6.00 GiB, and a mesh 7.3 s: one direct and three iterative
  children take about two minutes, six with the two coarser rungs, so the measure is a `RUN`.

### Implementation details

**Item 1, the solver and its seam.**

- `src/nanopnp/numerics/iterative.py`, new; its docstring one line. Constants `RESIDUAL_REDUCTION = 1.0e-10`,
  `TRUE_RESIDUAL_REDUCTION = 1.0e-8`, `MAX_ITERATIONS = 200`. `IterativeSolveError(RuntimeError)`.
- `TwoLevelGmres(space)`, `name = "two-level-gmres"`. The constructor takes `space.components`, or the space
  itself where it has none, and raises a `ValueError` naming NUM-22 and the component where one is not an
  `ngs.H1`. It keeps `space.CreateSmoothingBlocks(blocktype=["vertex", "edge", "face"])`, a `BitArray` of the
  entries of `blocktype="vertex"`, and `space.FreeDofs()`; it raises where the table's entries do not number
  the free unknowns. `iterations: list[int]` takes each solve's count.
- `solve(matrix, rhs, correction, freedofs)`: a `ValueError` where `freedofs` is not the space's own set. A
  right-hand side of norm zero on the free unknowns gives a zero correction. Otherwise the smoother and the
  coarse inverse of *Grounding* D3, the cycle, and
  `GMResSolver(mat=matrix, pre=cycle, tol=RESIDUAL_REDUCTION, maxiter=MAX_ITERATIONS, printrates=False)
  .Solve(rhs=rhs, sol=correction)`. Then two gates, each an `IterativeSolveError`: `iteration cap` where
  `residuals[-1] > RESIDUAL_REDUCTION * residuals[0]`, and `true residual` where the projected
  `rhs - matrix * correction` exceeds `TRUE_RESIDUAL_REDUCTION` times the projected `rhs`. Each message names
  its gate, the iterations, the reduction reached and NUM-22.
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
  `TwoLevelGmres(space)` and its `solve`; then it loads the stored direction and takes D4's measure per
  field. Each prints one JSON line: `n`, tetrahedra, unknowns, the times, the iterations, the free residual
  before and after the step, `ru_maxrss` after the assembly and at the end, and the three differences.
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

**The amendment of NUM-22**, written by this plan's final commit into `specification/06-numerics.md`; the
bracketed sentence follows D1's ruling.

> **NUM-22.** An iterative fallback SHALL be implemented before any 3D capability: GMRES, preconditioned by a
> multiplicative split over the blocks `{(φ, c_i), (u, p)}`. The block `(φ, c_i)` SHALL take a two-level
> multigrid that keeps its fields coupled: a direct solve of every field's unknowns at the mesh's vertices,
> then one backward Gauss–Seidel sweep over blocks that join the fields' unknowns at each mesh node. The block
> `(u, p)` takes a Stokes Schur complement approximated by `selfp` or the pressure mass matrix
> `S ≈ −μ⁻¹ M_p`. A solve SHALL stop at a preconditioned residual reduced by 10⁻¹⁰ and SHALL be refused unless
> its true residual on the free unknowns is reduced by 10⁻⁸. [The block `(u, p)` is built with the flow in 3D
> (CON-01's NOTE); until then a system with a velocity or a pressure SHALL be refused.]

Its NOTE gains: the route is NGSolve's own objects of the pip wheel (CON-07); multigrid per scalar block is
not built, with *Grounding* D3's counts and their reason, the ions screening the potential within 0.3 nm at
1 M; the coarse solve is direct, so the fallback carries a mesh whose vertex system a direct solve carries;
the smoother presumes §5.2.2's gate; and 10⁻⁸ is a hundredth of NUM-16's tolerance. NUM-21's table keeps
`PCFIELDSPLIT` on its source-build row.

**Item 4, the records.** `knowledge/06-numerics-fem/06-linear-solvers.md`: a section 6.3 with the Outcome's
table and *Grounding* D3's counts, each marked `[tested: ...]` or `[verified]`; its line in the directory's
`index.md`; `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`: `GMResSolver` silent at its
cap; `knowledge/log.md`. NUM-22's NOTE: the measure. `specification/history/holds-now.yaml`: BN1's `open:`
loses WP6.15. The Phase 6 plan: the status line, the delivered row, *True of the codebase today*, criterion
16, open decision 25 and a miss's ruling. `CHANGELOG.md`, this plan and `docs/plans/current.md`.

### Work items

- [ ] 1. `src/nanopnp/numerics/iterative.py`, `src/nanopnp/numerics/linear.py`,
  `src/nanopnp/numerics/newton.py`, `src/nanopnp/physics/coupled_model.py`;
  `tests/tier1/test_iterative_solver.py` (D3, D4, D5); done when `tests/tier1/test_iterative_solver.py`,
  `tests/tier1/test_linear_solver.py`, `tests/tier1/test_newton.py` and
  `tests/tier1/test_backend_registries.py` pass, and the land's push gate. **Executor:** main
- [ ] 2. `tests/tier2/test_iterative_solver.py` (D7); done when it passes. **Executor:** main
- [ ] 3. The measure of *Implementation details*, by a `RUN` (D6); done when this item's Outcome holds each
  child's row and the verdict, and on a miss the `ASK` is handed back: the code and review say so.
  **Executor:** main
- [ ] 4. The records of *Implementation details*, with the ruling of a miss; done when the code and review
  say so. **Executor:** main

### Verification

Rows 1 and 2 are `tests/tier1/test_iterative_solver.py`, on *Grounding*'s small pore, built as WP6.14's
measure builds its own; rows 3 and 4 are `tests/tier2/test_iterative_solver.py`, each solve written as
`tests/tier2/test_access_conductance.py:_solve` writes its own, with `solver=`.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_num22_the_iterative_step_matches_the_direct_step_on_a_3d_pore` | 1 | NUM-22; CON-01 | Two copies of the cold state with the bias; `solve_step(form, state)` and `solve_step(form, state, solver=TwoLevelGmres)`. Per field, the difference of the two states on D4's measure, `s` the state before the step; the free residual after the iterative step under 10⁻³ of the one before | 10⁻⁸, D4; measured 2.4 × 10⁻¹⁰ |
| `test_num22_a_solve_short_of_its_tolerance_raises_naming_its_gate` | 1 | NUM-22; QR-12 | The same step raises an `IterativeSolveError`: with `MAX_ITERATIONS` patched to 3, naming `iteration cap`; with `TRUE_RESIDUAL_REDUCTION` patched to 10⁻³⁰, naming `true residual`. After each the state is unchanged | Exact |
| `test_num22_the_iterative_solve_reproduces_ver17s_direct_solve_in_2d` | 2 | NUM-22; VER-17 | VER-17's solve at `R` 50 under UMFPACK and under `TwoLevelGmres`: the Newton iterations equal; each field's states within the tolerance, relative to the direct one; the conductances of `qoi.extract` likewise | 10⁻⁸, D4; measured 1.6 × 10⁻¹⁵ |
| `test_num22_the_iterative_solve_reproduces_a_charged_pores_direct_solve` | 2 | NUM-22 | *Grounding* D3's charged pore under both solvers: the Newton iterations equal, each field's states within the tolerance | 10⁻⁸, D4; measured 2.3 × 10⁻¹⁶ |
| The land's push gate | 1, 2 | Each file's own | Unchanged: a named solver takes the path it took | Unchanged |

```bash
uv run pytest tests/tier1/test_iterative_solver.py tests/tier1/test_linear_solver.py \
  tests/tier1/test_newton.py tests/tier1/test_backend_registries.py \
  tests/tier2/test_iterative_solver.py -q --durations=5
```

### Out of scope

- VER-17 in 3D with its clause, the gates' sampler and the indicator current in 3D, and the flow's price:
  WP6.16.
- The `(u, p)` block, if D1 is ruled as recommended: WP6.16's trial, then the package the ruling on the flow
  in 3D opens.
- A case file or a screen that selects the solver, its settings in the manifest, an algebraic multigrid on
  the coarse level, `PCFIELDSPLIT`, the measure on macOS and Windows: no package.

### Open questions

D1, put to the author before this plan is committed as final.
