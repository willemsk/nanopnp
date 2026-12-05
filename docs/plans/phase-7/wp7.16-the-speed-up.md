# WP7.16 — The speed-up

**Status: draft, not yet a plan.** Drafted on 5 December 2026, on `e715582`, under `/np-carry`, by Fable 5.2 at high
effort: the grounding and the drafted decisions, three of them the author's and not yet ruled (Q1 to Q3 below). The
helper that follows records the rulings and writes the rest. It inherits WP49's cost study and its harness, WP56's
measure of the tube (REV-156) and WP6.14's and WP6.15's measures of the direct solve.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A solve is slow: a plain tube of sixteen thousand cells took thirteen minutes when it was last
timed, most of it spent building the equations on one processor core, not solving them. This package writes down,
before it times anything, how large each part of a solve may be; then it times each part, and makes two changes
where a part is over its limit: the linear solver keeps the analysis of its matrix between steps where today it
repeats it, and the equations are built on several cores. It times seven smaller costs an earlier review named, and
one solve of a million unknowns, with the solver the program ships and with Intel's, which a user may add. The
requirement that such a solve takes "acceptable" time gets seconds and gigabytes in place of that word. No factor
is promised.

**Cost.** One carried session, three to four agent hours and about four machine hours of timed runs; your touches
are three answers and two merges.

**What could go wrong.** A faster path could move a result. Trials on small problems gave the same numbers to the
last digit; the thirteen stored check runs are all run again, and a change that moves one is undone. Keeping the
analysis could need more memory at a million unknowns: it is measured, and the change is dropped if the peak
grows by more than a tenth. A part still over its limit afterwards becomes a review item.

**Your call.** Three answers, asked before this plan is finished: the limits, what the requirement promises, and
whether a plain run takes every core.

## Execution brief

Scope: the phase plan's entry for WP7.16, each cost measured against a threshold this plan registers before any
timed run (§8.2.50 AZ6; §8.2.12 M2; §8.1's Phase 7 gate; RUL-P7.1-8), each one over it fixed or carried, and QR-07's
seconds and gigabytes (§8.2.53 BC12). It owns REV-60, REV-156, REV-171, REV-281 and REV-282. No new requirement
identifier (the phase plan's verification row). Depends on WP7.15 merged; no other stream.

Constraints: no backend swap (§8.2.24 Z6); no compiler, source build or JIT on the end-user path (CON-07); no
closed-source component on the default path (CON-08); VER-62 at 10⁻⁸ and a miss reverted (G10); the weak forms
written once (QR-13).

### Decisions

Drafted. A row marked **the author's** waits for its ruling; its *Choice* is the recommendation.

| Decision | Choice | Why/source |
|---|---|---|
| D1. The costs, their cases and the harness | A new `src/nanopnp/validation/speedup.py`, run as `uv run python -m nanopnp.validation.speedup <leg>`, each timed run in a fresh child process, writing `docs/project/speed-up.json` with `environment_record`'s block per leg. Legs: `tube`, session 03's case at `numerics.mesh: {maxh_nm: 0.175, wall_h_nm: 0.175}` (16,562 cells), its solve split into the Jacobian's assembly, the residual, the linear solve and the rest, with each rung's seconds per Newton step; `walks`, REV-171's seven callables on the quick-start and 2WCD walks and the reference sweep's plan; `step`, one Newton step of the same case at `0.068` (108,512 cells, about 10⁶ unknowns) per solver; `whole`, that case's whole solve. No timer enters production code | WP49's harness and record are the precedent (`validation/costs.py`); the tube is REV-156's; QR-07 names the size. Decided by the plan |
| D2. The thresholds, registered here before any timed run | **The author's (Q1).** On the tube, as a plain run gives it: building the equations (the Jacobian's assembly and the residual) at most **50 %** of the solve stage's seconds; a Newton step of a rung of NUM-18's stages 7 to 9 at most **2 times** a step of its stage-6 rung; each smaller cost, the symbolic analysis that a held factorisation saves and each of REV-171's seven, at most **5 %** of its solve stage, walk or plan, and counted over only above 1 s | Recorded before any of this package's runs (WP56): 72.5 % (473 s and 74 s of 754 s), 3.1 to 4.2 times (17.6 to 24.1 s against 5.7 s), the saving unmeasured. 5 % is WP49's mark for a build cost. AZ6; RUL-P7.1-8 |
| D3. What a fix may be | Four, and no other: the held factorisation (D4), the threaded assembly (D5), `ops.compile` on an integrand a profile shows uncompiled, and a change inside one of REV-171's seven callables. A cost still over its threshold after them is carried as `REV-7.16-<k>` with its timings | M2: a fix too large for the package is carried. Decided by the plan |
| D4. The held factorisation (REV-60) | `numerics/linear.py:UmfpackSolver` keeps the inverse it built and calls its `Update()` when it is handed the same matrix object and free set again; any other call builds a new one. Adopted where its saving on the tube is over D2's 5 % and its marks hold: each direction within 10⁻¹² of a fresh factorisation's, and the tube's peak resident memory at most 1.10 times the peak before | The reference reused its sparsity pattern (NUM-21's NOTE). Measured: bitwise equal on a probe (Grounding). Decided by the plan |
| D5. The threaded assembly (REV-282) | `solve/stage.py:SolveStage.run` runs its ladder inside NGSolve's task manager, its count set by `SetNumThreads` to the count the run was pinned to. Adopted where the Jacobian's assembly and the residual together take at most two thirds as long on four threads as on one, on the tube. **The author's (Q3):** with no count pinned, the task manager takes every core, as the linear algebra does today; a sweep's member and a workbench run keep their pinned count. `Compile(realcompile=True)` is not tried | Measured: a threaded Jacobian and residual equal the serial ones bitwise, and NGSolve ignores `OMP_NUM_THREADS` (Grounding). CON-07 rules out the compiler. `threads_per_solve` and `--threads` exist |
| D6. The solve at 10⁶ unknowns and QR-07 | **The author's (Q2).** `step` times one cold Newton step with UMFPACK, and with PARDISO where `uv run --with mkl` loads it, one child each; `whole` times the whole solve after the fixes, four threads, with a budget of 6,000 s. QR-07 then reads: the whole solve of that case completes within 1.25 times the measured seconds and 1.10 times the measured peak, each rounded up to two figures, on the machine named by its processor, cores and memory; measured again at each phase's close, recorded and not gated. PARDISO adds no dependency and no lock entry; `docs/guide/` says how a user registers it where it loads | BC12: the package sets the numbers on a named machine. The margins are argued before the number: two runs of one step differ by 9 % (47.3 and 51.5 s), a file's time by up to 20 %, a peak by under 1 % (6,171 and 6,139 MiB). CON-08; REV-281 |
| D7. A moved number | None is expected. The land's push gate walks two of VER-62's seven; this package also runs the other five and VER-80's seven once after its last fix, since a fix is on every solve's path. A fix that moves a pin beyond 10⁻⁸ is reverted | AZ6; G10. Decided by the plan |
| D8. Lanes | Serial | The held factorisation and the threaded assembly write disjoint files, about 25 minutes each: 50 minutes serial against 40 in lanes, under the 30 minutes asked. The timed runs hand back a `RUN`, which no lane may (point 5). Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified at `e715582`, NGSolve 6.2.2608, on the development container: 4 cores, Intel Xeon at 2.30 GHz, 15 GiB.
No cost was timed.

**D1**

- `validation/costs.py:CategoryTimer`, `instrument`, `environment_record`, `check_stage_total` and `_run_child`
  are WP49's harness: `instrument(timer, {category: [dotted names]}, group=, within=)` replaces each named callable
  by a timed wrapper and raises `CostStudyError` for a name that imports nothing, so a misnamed target cannot time
  nothing. Tried: it times `ngsolve.BilinearForm.AssembleLinearization`, `ngsolve.BilinearForm.Apply` and
  `nanopnp.numerics.linear.UmfpackSolver.solve` (pybind11 `instancemethod`s take `setattr`).
- `SOLVE_RUN = "nanopnp.solve.stage.SolveStage.run"` is the stage total; `walk_entry` refuses a run whose timed
  total is more than 2 % off `StageRecord.seconds`.
- The solve artefact's summary holds `rungs`, each `{rung, stage, model, seconds, newton: {iterations, ...}}`
  (`solve/continuation.py:RungResult.summary`); `stage` is NUM-18's stage number.
- `docs/user-testing/sessions/03-numerics/wall-0175.case.yaml` is REV-156's case: `schema: nanopnp/case/v0.6`,
  `epnp-ns`, every correction on, 0.1 M, 0.05 V, stabilisation `none`. `read_case(path, model=CaseDocument)`
  reads it; `io/case_paths.py:substitute(document, {"name": ..., "numerics.mesh": {...}})` and `io/case.py:dump_case`
  write the variant, as `costs.py:_a1_case` does. Measured through `Session(store, write=False).run(Case.load(p),
  upto="mesh")`: at 0.175 and 0.175, 16,562 cells and 8,463 vertices in 1.5 s; at 0.068 and 0.068, 108,512 cells
  and 54,723 vertices in 10.7 s. WP56's 16,444 cells came from `nanopnp mesh cylinder`, a command that no longer
  exists, on NGSolve 6.2.2606.
- `tests/tier1/test_cost_study.py` is gone (outside the test scope); `costs.py` has no test.
- `docs/project/modularity-layering.yaml` holds `validation → api`, `→ io`, `→ core` as static rows; `speedup.py`
  imports `validation.costs`, `io` and, inside functions, `api`.

**D2**

- WP56's record (its plan, item 9's Outcome): 761 s, 754 s in the solve, 60 Newton steps over 15 rungs;
  `AssembleLinearization` 473 s, `UmfpackSolver.solve` 184 s (its `Inverse` 164 s), `Apply` 74 s, the gates'
  sampling 25 s, the Péclet report 16 s; `6-flow` 22.9 s for 4 steps, the six corrected rungs 88.2 to 120.4 s for
  5 steps each. Measured before the kernel (WP6.10 to WP6.12).
- `physics/kernel.py:integrals` passes every slot's closed integrand through `context.ops.compile`, which is
  `physics/backend.py:NGSolveOperators.compile`, `expression.Compile(realcompile=False)`. REV-282's "`Compile(`
  appears once" is no longer true: the solve's weak forms are compiled lists of steps.
- REV-171's callables, as they stand: `geometry/contour.py:enforce_spacing`, a `while` loop with an `argmin` over
  all edges per removed vertex; `charge/deposit.py:locate`; `density/union.py:deposit`;
  `symmetry/reduce.py:reduce_map`; `physics/pb.py`'s `ngs.BilinearForm(space)` after `screened_residual`;
  `physics/coupled_model.py`'s `NondimensionalCoefficients(...)`; `sweep/plan.py:build_plan`, which calls
  `materials/corrections.py:load_corrections` per member, its parse cached by text (`_parse`, `lru_cache`).
  `docs/sweeps/phase1-reference.sweep.yaml` is the 3,675-point plan.

**D4**

- `numerics/newton.py:damped_newton` builds `linear = build_solver(solver, space)` once per solve and calls
  `linear.solve(residual_form.mat, residual, direction, freedofs)` each iteration: one `UmfpackSolver` lives for
  one Newton solve. `linear.py:solve_linear` and `solve_step` build a solver per call, so they never reuse.
- `UmfpackSolver.solve` is `correction.data = matrix.Inverse(freedofs, inverse=self.name) * rhs`: a new inverse,
  symbolic analysis included, each call.
- Tried: `form.mat` is the same Python object after a second `AssembleLinearization`; the object `Inverse`
  returns has `Update()`; after the matrix changed, `inverse.Update()` then `inverse * rhs` equals a fresh
  `Inverse(...) * rhs` with a difference of exactly 0.0, on a linear and on a nonlinear form.
- `solve/continuation.py:run_ladder` drops the previous rung's solution before the next solve because "one
  factorisation of the five-field system is 6.2 GB at the reference mesh". Whether `Update()` frees the old
  numeric factor before it builds the new one is not known: D4's memory mark measures it.
- `LinearSolver` is the protocol an installed package's solver meets through `SOLVERS` (door `solver`); its
  `solve` signature does not change.
- `tests/tier1/test_linear_solver.py` holds the solvers' tests on its `slab` fixture.

**D5**

- No file of `src/nanopnp` enters `ngs.TaskManager`. Tried: `ngs.SetNumThreads(n)` then `with ngs.TaskManager():`
  gives `ngs.GetNumThreads() == n` inside and 1 after; a nested `with` is accepted; with no `SetNumThreads` the
  count inside is 4 on this machine, and it is still 4 under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`.
- Tried on a nonlinear two-field P2 form of 10,554 unknowns: the Jacobian's values and the residual assembled on
  1, 2 and 4 threads equal the serial ones with a largest difference of exactly 0.0, and two threaded assemblies
  equal each other.
- `solve/stage.py:_threads` reads `OPENBLAS_NUM_THREADS` and records it as `summary["threads"]`, `None` where
  nothing pinned it; `io/runs.py` types it `int | None`. The count is pinned by `cli/__init__.py` (`--threads`),
  `sweep/run.py:pin_threads` (a sweep's worker, 1) and `gui/solver.py:_worker` (the workbench's
  `threads_per_solve`, 1 by default). The gate and CI pin the three variables to 1, so their solves stay serial.
- `SolveStage.run` is what `nanopnp run`, `Session.run`, a sweep's member and the workbench reach; a caller of
  `model.solve` or `run_ladder` alone gets no task manager.

**D6**

- `numerics/linear.py:_REJECTED["pardiso"]` refuses the name unless a caller registered it
  (`test_num21_pardiso_and_mumps_may_be_registered`). On this wheel `Inverse(..., inverse="pardiso")` raises
  "MKL Pardiso is not available. Ensure that MKL is installed: pip install mkl". `uv run --with mkl` was refused
  by this session's permissions, so whether it loads is still read and not run.
- QR-07 is `specification/03-requirements.md`'s row and NOTE; its matrix row reads "None yet"; NUM-21's NOTEs and
  ADR-001's row carry "read and not run".
- `knowledge/06-numerics-fem/06-linear-solvers.md` §6.1: a stand-in five-field matrix of 1.04 × 10⁶ unknowns
  factorises in 41.1 s at 6,171 MB on another machine; no solve of the model at that size is recorded.

**D7**

- VER-62's walks are `test_ver62_*` in `tests/tier2/test_examples_0*.py`, five of the seven and VER-80's guards
  `nightly`; `tests/tier1/test_stability_golden.py` tests the comparison itself.

### Work items

To be written by the helper that follows, from the rulings. In outline: the harness and its registered constants;
a `RUN` of `tube` and `walks` before any fix; the fixes D3 allows, each with its test; a `RUN` of `tube`, `step`,
`whole` and the nightly walks after them; QR-07, NUM-21's NOTEs, the review items, the knowledge and the changelog.

### Open questions

Q1 to Q3, put to the author with this draft (the hand-off note holds them verbatim).
