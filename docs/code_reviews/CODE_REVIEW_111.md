# Code review 111: WP6.15, NUM-22's iterative solver

2026-11-29 · PR #423, branch `ccr-a8f5529a-gq95fv`, head `be2b718` on base `994e290` · scope: the package's 15
commits, 24 files, +1,049 −71, read from `git diff 994e290...be2b718`, against [the plan](../plans/phase-6/wp6.15-the-iterative-solver.md),
NUM-22 and its NOTEs, QR-12, CON-07, §8.2.64 BN1, §8.2.65 BO1, Phase 6's criterion 16, IF-02's NOTE on exit codes
and VER-70 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the `/code-review` hunt's six findings ·
status: completed.

Probes: NGSolve 6.2.2606's `krylovspace.GMResSolver._SolveImpl` and `CheckResidual`, read; the flow's weak form
(`physics/coupled.py` slots, `physics/flow.py`) for the sign of the Schur approximation; a scratch order-1 `pnp` step
on a 2D pore under `SplitGmres`, before and after the fix (before: `iteration cap` after 1 iteration at a reduction
of 1.000); `_velocity_index` on seven product layouts; the exit-code table and VER-70's guard. Tests run:
`tests/tier1/test_iterative_solver.py`, `test_nan_gates.py`, `test_linear_solver.py`, `test_newton.py`,
`test_backend_registries.py`, `test_cli.py`, `test_library_behaviour.py` and `tests/tier2/test_iterative_solve_2d.py`,
all passing after the fix. No benchmark, sweep, `gate.sh run` or `--nightly`; the measure at `R/12` was not re-run.
Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | High | `src/nanopnp/numerics/iterative.py:206-207` | Axes 2 and 3 (NUM-22's stop; hunt 1). NGSolve's GMRES leaves its loop on an Arnoldi vector of norm below 10⁻¹² before it calls `CheckResidual`, so `residuals[-1]` is the residual before the breakdown. An exact preconditioner, order 1 without the flow, where every free unknown is at a vertex, ends with `residuals` holding the first alone, and the solve raised `iteration cap` on an exact answer. At a breakdown after the first step, NGSolve also solves its Hessenberg system with the last column unrotated, so its iterate is not guaranteed. Confirmed by the scratch step | Fixed in the commit below: the cap is `iterations >= MAX_ITERATIONS` (`CheckResidual` stops there); a stop before it with an unrecorded reduction computes `‖cycle (b − A x)‖ / r₀` itself and refuses one short of 10⁻¹⁰ as `preconditioned residual`. `test_num22_a_solve_whose_gmres_breaks_down_converged_is_accepted` failed before and passes after; trap 22 records it |
| 2 | Medium | `src/nanopnp/numerics/iterative.py:17`; `src/nanopnp/core/errors.py:47` | Axis 2 (IF-02's NOTE: every public exception type is classified or excluded with a reason). `IterativeSolveError` was in neither table and would exit `1`, as an unexpected failure, though it is a numerical gate of the QR-12 family. Confirmed | Fixed: classified `4`, beside `GateViolationError`; `CHANGELOG.md` says so. VER-70's count of class-four gates moves from 40 to 41 (`tests/tier1/test_nan_gates.py:97`), the guard's own enumeration, not a tolerance |
| 3 | Medium | `src/nanopnp/numerics/iterative.py:206-207`, `:217` | Axis 3 (VER-70; "never return a plausible wrong answer"). Both gates were `x > tol`, which a NaN passes: a NaN residual or `residuals[0] == 0` (a division by zero) would let a solve through or raise the wrong error. With finding 2 the class is a gate's, so VER-70's guard reads these tests. Confirmed by reading | Fixed: `not x <= tol`, and a first residual not above zero gives an infinite reduction |
| 4 | Low | `src/nanopnp/numerics/iterative.py:52` | Axis 2 (QR-12, naming the offending component; hunt 2). A layout of known kinds in the wrong order named the first non-scalar, often the velocity in its right place: `[H1, VectorH1, H1, H1]` named component 1. Confirmed | Fixed: the refusal names the first component that breaks the sequence (component 3 there), or a missing one (`[H1, VectorH1]`: component 2 is missing) |
| 5 | Low | `src/nanopnp/numerics/iterative.py:112-113` | Axis 3 (hunt 3). The coarse solves' vertex bits were not intersected with the free set, and only the full table is checked against `FreeDofs()`. Today `CreateSmoothingBlocks(blocktype="vertex")` holds free unknowns alone, so nothing is wrong now; a Dirichlet unknown in it would give the correction a value on the boundary data that the projected true residual cannot see. Doubt | Fixed: `vertices & free` |
| 6 | Low | `src/nanopnp/numerics/linear.py:172` | Axis 1 (hunt 4). `solve_correction` had no caller in `src/` or `tests/` once every solve went through `build_solver`: a second public entry beside the seam. Confirmed | Fixed: removed, and recorded under *Removed* in `CHANGELOG.md` |
| 7 | Nit | `src/nanopnp/numerics/iterative.py:62`; `tests/tier1/test_iterative_solver.py:23`; `tests/tier2/test_iterative_solve_2d.py:21` | Axis 1 (`.claude/rules/python.md`: no docstring on a test or on private code; hunt 5). Confirmed | Fixed: `_Layout`'s docstring deleted; the two attribute docstrings became comments |
| 8 | Nit | `src/nanopnp/numerics/linear.py:1`; `tests/tier2/test_iterative_solve_2d.py:28` | Axis 1 (requirement identifiers live in test names and commits, not prose; hunt 6). Confirmed | Fixed: the module docstring and the comment lose their identifiers |
| 9 | Low | `tests/tier2/test_iterative_solve_2d.py`; `tests/tier1/test_iterative_solver.py` | Axis 3 (what a test could pass for the wrong reason). Every test holds the answer, none the preconditioner: a Schur approximation with its sign flipped, or a smoother sweeping the wrong blocks, still converges within 200 iterations on these meshes, so every test passes while NUM-22's NOTE (43 to 47 iterations with the flow, 21 to 26 without) no longer holds. The sign is right today: the momentum takes `−p div v` and the continuity `−q div u`, so the Schur complement is `−B A⁻¹ Bᵀ ≈ −M_p` and `A − M_p` is its sign. Doubt | Left to the author. Recommendation: hold each step's GMRES count in the tier-2 tests under a bound with margin over the measured counts (for example 60 with the flow, 40 without), the solver instance captured by the builder. A new tolerance is the plan's to set, so it is not added here |

The fix commit is `fix: close the review gaps in WP6.15's iterative solver`, which carries this report.

## Checked and found true

- **NUM-22 as amended.** GMRES, left-preconditioned, no restart, at most 200 iterations; one multiplicative pass:
  a direct solve on the vertex unknowns of `(φ, c_i)`, then one backward block Gauss–Seidel sweep over node blocks
  that join the fields; the same on the velocity, each on the residual the stages before it leave; then UMFPACK on
  the pressure block less the pressure mass matrix, with the mean's multiplier among the pressure bits. The stop
  at 10⁻¹⁰ and the true-residual refusal at 10⁻⁶, on the projected right-hand side. The clause, its NOTEs and the
  plan agree with the code.
- **The Schur approximation's sign and measure.** The pressure mass matrix is assembled with the solve's own
  `measures.volume`, so `r dr dz` in 2D, consistent with the Jacobian's continuity row; it carries no `1/r`, so
  VER-07's order rule does not bind it. The reference viscosity is 1 in the model's scaling (`2 η̃ ε(ũ)`,
  `−p̃`). The shared pattern is checked by `nze` before the subtraction; both matrices come from one space's graph.
- **Dirichlet data.** `correction` is zeroed, the right-hand side projected, and every stage writes free unknowns
  alone (finding 5 closes the one unchecked set), so the step keeps the boundary values; the refusal test checks the
  state unchanged after each raise.
- **The seam.** `build_solver` builds a registered name or calls a builder with the space; `damped_newton` builds
  once a solve, after its own argument check; `SplitGmres` refuses a `freedofs` that is not its space's. No case
  file or screen reaches the class (D5).
- **CON-07 and the guards.** NGSolve's pip wheel alone; `ngsolve` and `numpy` imported inside functions; no
  backend construct in `physics/`; no new dependency.
- **The test scope (§8.2.13 N1).** The added tests are numerics: the step against the direct step in 3D, the two
  gates' refusals, and the three 2D solves to convergence. None is outside the scope; none was dropped.
- **The records.** NUM-22's NOTEs, the knowledge's §6.3 and trap 22, `holds-now.yaml`'s BN1 and BO1, the Phase 6
  plan's criterion 16 and `CHANGELOG.md` state the measure the plan's Outcome gives.

## Not assessed

- The measure at `R/12` (0.64 GiB, 9.02 s, 21 iterations): not re-run; read from the plan's Outcome.
- The flow's block in 3D: out of the package's scope (BO1).
