# WP7.16 — The speed-up

**Status: delivered, 5 December 2026.**
A solve builds its equations on every core unless a count is pinned, the BLAS under UMFPACK held to one thread
meanwhile (RUL-7.16-3, RUL-7.16-5), and UMFPACK keeps its factorisation between Newton steps (NUM-21): the tube's solve
stage fell from 240.4 s to 150.9 s, no pin moved (items 7 and 8). The union density deposits on threads; `reduce_map`
on 2WCD stays over its limit, REV-7.16-1, and stage 2's peak memory grows with the core count, REV-7.16-2. QR-07 reads 2,000 s and 9.6 GB on the development container, from a whole
solve of 1,570 s and 8,872 MB; PARDISO takes 0.54 times UMFPACK's time at 1.26 times its peak (item 8's Outcome; NUM-21's
NOTE; RUL-7.16-2, RUL-7.16-4). REV-60, REV-156, REV-171, REV-281 and REV-282 are `fixed`. The record is
[`speed-up.json`](../../../docs/project/speed-up.json); the knowledge, [the speed-up](../../../knowledge/06-numerics-fem/the-speed-up.md).
Measured cost, against In brief's estimate of three to four agent hours (plan, implement and ship to the review, summed):
1 session, 22 sub-agents, 5.5 agent hours, 8 touches; claude-fable-5-2 0.06 M out, 7 M cached, claude-opus-5-5 0.49 M
out, 74 M cached, claude-sonnet-5-5 0.02 M out, 1 M cached (the ship's review included). The review fixed eight findings;
REV-7.16-2, the ninth, the author pulled in and it is fixed: stage 2's threads are capped so that its slabs hold no more than the map.
Live: `python -m nanopnp.validation.speedup whole` is run again at each phase's close (`np-ship/phase.md`, step 3);
a change to the solve's threads reads QR-07's NOTE on threads first.
Drafted on 5 December 2026, on `e715582`, under `/np-carry`, by Fable 5.2 at high
effort; the rulings recorded and the plan finished the same day by Opus 5.5 at high effort. It inherits WP49's cost
study and its harness, WP56's measure of the tube (REV-156) and WP6.14's and WP6.15's measures of the direct solve.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A solve is slow: a plain tube of sixteen thousand cells took thirteen minutes when it was last
timed, most of it spent building the equations on one processor core. This package has written down, before timing
anything, how large each part of a solve may be; it then times each part and makes two changes where a part is over
its limit: the solver keeps the analysis of its matrix between steps where today it repeats it, and the equations
are built on every core unless a count is set. It times seven smaller costs an earlier review named, and one whole
solve of a million unknowns. The requirement that such a solve takes "acceptable" time gets seconds and gigabytes
on the development machine in place of that word. No speed factor is promised. Intel's solver, PARDISO, is timed on
the same large solve, installed for that run alone, as you allowed during the build; a solve still uses the
default solver.

**Cost.** One carried session, three to four agent hours and about four machine hours of timed runs, one of them
PARDISO's; your touches are the three answers given, the allowance of `mkl` and two merges.

**What could go wrong.** A faster path could move a result. Small trials gave the same numbers to the last digit;
the fourteen stored check runs are run again, and a change that moves one is undone. Keeping the
analysis could need more memory: it is measured on the tube before the large solve, and the change is dropped if
the peak grows by more than a tenth. A part still over its limit afterwards becomes a review item.

**Your call.** None: you answered the three questions and allowed `mkl` at the build. Merging the plan approves it.

## Execution brief

**Scope.** The phase plan's entry for WP7.16: each cost measured against a limit registered here before any timed
run, each one over it fixed or carried (§8.2.50 AZ6; §8.2.12 M2; RUL-P7.1-8), and QR-07's seconds and gigabytes
(§8.2.53 BC12). It owns REV-60, REV-156, REV-171, REV-281 and REV-282; REV-281 whole, PARDISO's timing included, since
the build (RUL-7.16-4). No new identifier. The plan's commit amends QR-07's row and NOTE (RUL-7.16-2).

**Dependencies.** WP7.15, merged at `e715582`. No other stream.

**Constraints.** No backend swap (§8.2.24 Z6); no compiler or JIT on the end-user path (CON-07); no closed component
on the default path, `mkl` in neither `pyproject.toml` nor `uv.lock` (CON-08); VER-62 at 10⁻⁸, a miss reverted (G10); the weak forms written once (QR-13).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The harness | `validation/speedup.py`, each timed run a fresh child process, its record `docs/project/speed-up.json`. Legs: `tube`, REV-156's case at 0.175 nm, 16,562 cells, `before` the fixes, then `plain`, `fresh` (an inverse built anew each call) and `untasked` (no task manager); `walks`, REV-171's seven on the quick-start and 2WCD walks and the reference sweep's plan; `whole`, the case at 0.068 nm, 108,512 cells. No timer in production code | WP49's harness; REV-156's case; QR-07's size. Decided by the plan |
| D2. The limits, registered before any timed run | On the tube as a plain run gives it: the Jacobian's assembly and the residual at most **50 %** of the solve stage; a Newton step of each rung of NUM-18's stages 7 to 9 at most **2 times** a step of `6-flow`; the held factorisation's saving, against the solve stage, and each of REV-171's seven, against its walk or the plan, at most **5 %**, a cost under 1 s never over. Predicted: the first over before the fixes (72.5 %) and near 50 % after; the second over (3.1 to 4.2), which no fix targets, so carried; the rest under | WP56's numbers (Grounding). Ruled by the author, "Half, twice, a twentieth" (RUL-7.16-1) |
| D3. What a fix may be | The held factorisation (D4), the threaded assembly (D5), `ops.compile` on an integrand a profile shows uncompiled, and a change inside one of REV-171's seven. A cost still over its limit is carried as `REV-7.16-<k>` with its timings | M2. Decided by the plan |
| D4. The held factorisation (REV-60) | `UmfpackSolver` keeps its inverse and calls `Update()` when handed the same matrix and free set again; any other call builds anew. Adopted where `fresh`'s linear seconds less `plain`'s exceed 5 % of `fresh`'s solve stage, `plain`'s peak is at most 1.10 times `fresh`'s, and the tube's quantities agree within 10⁻⁸ relative; otherwise reverted | NUM-21's NOTE: the reference reused its pattern. Decided by the plan |
| D5. The threaded assembly (REV-282) | `SolveStage.run` runs its ladder inside NGSolve's task manager, on the count the run was pinned to, and **on every core where none was**. Adopted where `plain`'s Jacobian and residual seconds are at most two thirds of `untasked`'s, its solve stage is shorter, and the quantities agree within 10⁻⁸; otherwise reverted. `Compile(realcompile=True)` is not tried | CON-07. Ruled by the author, "Every core unless a count is set" (RUL-7.16-3); the rest decided by the plan |
| D6. The whole solve and QR-07 | `whole` times the case at 108,512 cells after the fixes, a plain run, within 10,800 s. QR-07 reads its run's seconds times 1.25 and peak times 1.10, each rounded up to two figures, on the development container named by processor, cores and memory; measured again at each phase's close, recorded and not gated. PARDISO is timed on the same case, `whole --variant pardiso` under `uv run --frozen --with mkl`, within the same 10,800 s, PARDISO registered in its child alone: its seconds, peak and factorisations are recorded beside UMFPACK's and not judged, and QR-07 stays UMFPACK's; REV-281 is fixed with both | Two runs of one step differ by 9 %, a peak by under 1 % (Grounding). Ruled by the author, "The timed solve on the development machine, with a margin" (RUL-7.16-2); PARDISO's timing by the author at the build, "I allow the `mkl` argument" (RUL-7.16-4); the rest decided by the plan |
| D7. A moved number | None is expected. After the last fix the fourteen walks of VER-62 and VER-80 run once; a fix that moves a pin beyond 10⁻⁸ is reverted | AZ6; G10. Decided by the plan |
| D8. Lanes | Serial | Two fixes of about 25 minutes each save under the 30 minutes asked; the timed runs are `RUN` hand-backs, which no lane makes. Ruled by the author (RUL-p722-1); decided by the plan |

### Grounding

Verified at `e715582`, NGSolve 6.2.2608, on the development container: 4 cores, Intel Xeon at 2.30 GHz, 15 GiB;
the second helper's facts read at `e2f8a59`, the same code. No cost was timed.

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
- `costs.py:_run_child(arguments)` runs only `-m nanopnp.validation.costs`; `_quickstart_case`, `_charged_case`
  (example 06's preparation of 2WCD) and `_peak_rss_mb` (`RUSAGE_SELF`'s `ru_maxrss`) are private.
- `instrument` replaces another module's import only of a function (`not isinstance(raw, type)`), so a class is
  timed through a method. `NondimensionalCoefficients` is `physics/coefficients.py`'s frozen dataclass, built for a
  state by `physics/coupled_model.py:CoupledModel.coefficients`; `physics/pb.py:solve_pb_recorded` adds
  `screened_residual(...)` to its `ngs.BilinearForm(space)`, and `physics/single_field.py` calls it too.
- `Session.run` returns `pipeline/run.py:RunResult`: `.quantities` is stage 11's summary,
  `.artefacts["solve"].summary` the ladder's (`rungs`; `mesh` with `elements`), `.stages` each
  `StageRecord.seconds`. No summary holds a count of unknowns.
- `sweep/plan.py:plan_from_document(path)` builds a sweep's plan, its meshes checked.
- `docs/guide/running.md`, *Threads and cost*, says NGSolve and the linear algebra use every core unless told
  otherwise, and links `cost-study.json`.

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
- `damped_newton` hands one `freedofs` object to every call; `SOLVERS.register("umfpack", UmfpackSolver)` makes
  `create_solver` build an instance per Newton solve, so a held inverse lives one Newton solve.
- Its `slab` is `SlabGeometry(width_nm=8λ_D).generate(maxh_nm=λ_D/3)` at 0.1 M, boundaries `wall` and `bulk`.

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
- `solve/stage.py` imports `ngsolve` inside its functions already; `run` calls `run_ladder(prepared, ...)` once,
  after `ladder(...)` and `_warm(...)`.
- `tests/tier1/test_kernel.py:_coupled_state(mesh)` returns `epnp-ns`'s model, its five-field space and a smooth
  state, on the fixture `CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.4)`;
  `model.residual_form(space, AXISYMMETRIC)` is added to a `BilinearForm` (`test_physics_models.py`). A sibling
  imports it as `tests/tier2/test_term_effects.py` imports `test_axis_weight_order`.
- FR-25's record, `summary["threads"]` and `io/runs.py:RunRecord.threads`, stays `None` for an unpinned run.

**D6**

- `numerics/linear.py:_REJECTED["pardiso"]` refuses the name unless a caller registered it
  (`test_num21_pardiso_and_mumps_may_be_registered`). On this wheel `Inverse(..., inverse="pardiso")` raises
  "MKL Pardiso is not available. Ensure that MKL is installed: pip install mkl". At the plan `uv run --with mkl` was
  refused by the session's permissions. Tried at the build, on `f69596a`, once the author allowed it (RUL-7.16-4):
  `uv run --frozen --with mkl` installs `mkl` 2026.2.2 for the run alone; on an H1 form of order 2 of 11,829
  unknowns `Inverse(..., inverse="pardiso") * rhs` equals UMFPACK's to 2.6 × 10⁻¹⁵ relative, and on a nonlinear form
  a PARDISO inverse's `Update()` after the matrix changed equals a fresh PARDISO inverse to 1.5 × 10⁻¹⁵, so the
  held factorisation (D4) holds for it too.
- QR-07 is `specification/03-requirements.md`'s row and NOTE; its matrix row reads "None yet"; NUM-21's NOTEs and
  ADR-001's row carry "read and not run".
- `knowledge/06-numerics-fem/06-linear-solvers.md` §6.1: a stand-in five-field matrix of 1.04 × 10⁶ unknowns
  factorises in 41.1 s at 6,171 MB on another machine; no solve of the model at that size is recorded.
- Appendix A's coverage paragraph counts QR-07 among the 20 requirements of "none yet".
- The margins' noise: `06-linear-solvers.md` §6.2 and §6.3 give one 3D step under UMFPACK, the same machine, at
  51.5 s and 47.3 s, 9 % apart, peaking at 6.00 GiB and 6,139 MiB, under 1 % apart.
- `.claude/skills/np-ship/phase.md`, step 3 (the plan said step 1; corrected at item 9), runs the end-of-phase
  report's numbers again on the close's tree.

**D7**

- VER-62's walks are `test_ver62_*` in `tests/tier2/test_examples_0*.py`, five of the seven and VER-80's guards
  `nightly`; `tests/tier1/test_stability_golden.py` tests the comparison itself.

### Implementation details

**Item 1, the harness.** In `costs.py`, `_run_child` becomes `run_child(arguments, *, module="nanopnp.validation.costs",
environment=None, timeout_s=None)`, a `subprocess.TimeoutExpired` raised as `CostStudyError` naming the budget;
`_quickstart_case`, `_charged_case` and `_peak_rss_mb` lose their underscore; all four join `__all__`.

`speedup.py`, run as `python -m nanopnp.validation.speedup {tube,walks,whole} [--variant V ...] [--repository P]
[--out F]`, children `_solve <case> <store> <variant>`, `_walk <case> <store>` and `_plan <sweep>`. Constants, the
registered limits first: `BUILDING_SHARE = 0.50`, `STEP_RATIO = 2.0`, `SMALL_SHARE = 0.05`, `SMALL_FLOOR_S = 1.0`,
`ASSEMBLY_RATIO = 2 / 3`, `HELD_PEAK_RATIO = 1.10`, `QUANTITY_RTOL = 1e-8`, `WHOLE_BUDGET_S = 10_800`,
`QR07_TIME_MARGIN = 1.25`, `QR07_PEAK_MARGIN = 1.10`; `TUBE_CASE` (the session's case), `TUBE_MESH_NM = 0.175`,
`WHOLE_MESH_NM = 0.068`, `SWEEP = Path("docs/sweeps/phase1-reference.sweep.yaml")`,
`RECORD_PATH = Path("docs/project/speed-up.json")`;

- `TUBE_CATEGORIES`: `jacobian` `ngsolve.BilinearForm.AssembleLinearization`, `residual`
  `ngsolve.BilinearForm.Apply`, `linear` `nanopnp.numerics.linear.UmfpackSolver.solve`;
- `REV171`: `enforce_spacing` `nanopnp.geometry.contour.enforce_spacing`, `locate`
  `nanopnp.charge.deposit.locate`, `union_deposit` `nanopnp.density.union.deposit`, `reduce_map`
  `nanopnp.symmetry.reduce.reduce_map`, `pb_form` `nanopnp.physics.pb.screened_residual`, `coefficients`
  `nanopnp.physics.coupled_model.CoupledModel.coefficients`, `corrections`
  `nanopnp.materials.corrections.load_corrections`.

A tube or whole case is `substitute(read_case(TUBE_CASE, model=CaseDocument), {"name": f"speedup-{nm}",
"numerics.mesh": {"maxh_nm": nm, "wall_h_nm": nm}})` through `dump_case`. Every `tube` and `whole` child runs with
`costs.THREAD_VARIABLES` removed from its environment, a plain run; each gets its own temporary store,
`Session(store, write=False).run(Case.load(case))`.

`_solve`: `before` and `plain` replace nothing; under `fresh`, `UmfpackSolver.solve` is first replaced by today's body, `correction.data =
matrix.Inverse(freedofs, inverse="umfpack") * rhs`; under `untasked`, `nanopnp.solve.stage._task_manager` by
`contextlib.nullcontext`, refused as `CostStudyError` where the name is absent. Then a wrapper on
`UmfpackSolver.solve` appends `{"unknowns": matrix.height, "seconds": ...}` per call, and `instrument` times
`SOLVE_RUN` (group `stage-total`) and `TUBE_CATEGORIES` within it. It emits `wall_s`, `solve_s`, `peak_mb`,
`totals`, `linear_calls`, `cells` (the summary's `mesh.elements`), `rungs` (each `rung`, `stage`, `seconds`,
`newton.iterations`) and the float `quantities`.

A variant's entry, `check_stage_total` passing first: `building_share = (jacobian + residual) / solve_s`;
`step_ratio`, the largest per-step seconds of a rung of stage 7, 8 or 9 over `6-flow`'s; each with `over`.
`judgement`, once `plain`, `fresh` and `untasked` are held: `held_saving = (fresh.linear − plain.linear) /
fresh.solve_s`, `held_peak = plain.peak_mb / fresh.peak_mb`, `assembly_ratio = (plain.jacobian + plain.residual) /
(untasked.jacobian + untasked.residual)`, the largest relative difference of `plain`'s quantities from each
other's, and `adopt_held` and `adopt_threads` by D4 and D5.

`walks`: `_walk` on `costs.quickstart_case` and `costs.charged_case`, timing `SOLVE_RUN` and each `REV171` but
`corrections`, emitting `wall_s` and `totals`; `_plan` times `corrections` within
`plan_from_document(sweep)`, emitting its `wall_s`, where `sweep` is `SWEEP` and its base case copied to a temporary
directory beside `clya-reference.msh`, which `mesh/reference.py:ReferenceGeometry` and `mesh/idealised.py:write_gated_msh`
write there untimed, as the sweep's README does: the mesh is not checked in, and the plan gates it as `nanopnp sweep
plan` does (a new static edge `validation → mesh`). Each cost's entry: `seconds`, `share` of its
walk's or the plan's `wall_s`, `over = seconds > SMALL_FLOOR_S and share > SMALL_SHARE`.

`whole`: `_solve` at `WHOLE_MESH_NM`, variant `plain`, `timeout_s=WHOLE_BUDGET_S`; its entry adds `factorisation`,
the largest `unknowns` with its first call's seconds and the median of the later ones, `machine` (`/proc/cpuinfo`'s
first `model name`, else `platform.processor()`; `os.cpu_count()`; `os.sysconf("SC_PAGE_SIZE") *
os.sysconf("SC_PHYS_PAGES")` in GiB) and `qr07`: `wall_s × 1.25` and `peak_mb / 1024 × 1.10` GB, each rounded up
to two significant figures.

`whole --variant pardiso` (RUL-7.16-4), run under `uv run --frozen --with mkl`: the `_solve` child's variant
`pardiso` first registers, in its own process, `SOLVERS.register("pardiso", P)` with `P` a subclass of
`UmfpackSolver` whose `name` is `"pardiso"` and which overrides nothing, so the `linear` timer and the per-call
wrapper on `UmfpackSolver.solve` time it; the parent's case adds `"numerics.linear": {"solver": "pardiso"}` to
`_mesh_case`'s substitution. Its entry, `factorisation` and `machine` as `whole`'s but no `qr07`, goes to
`record["pardiso"]` with `against_umfpack`, once `whole` is held: the ratios of `solve_s`, `peak_mb` and the first
and median factorisation seconds to UMFPACK's, and the largest relative difference of the quantities, recorded and
not judged. A `tube` leg refuses the variant.

The record is `{"environment": {leg: costs.environment_record()}, "limits": {...}, "tube": {variant: entry},
"judgement": {...}, "walks": {"quickstart", "2wcd", "plan"}, "whole": {...}, "pardiso": {...}}`, merged into an existing `--out` as
`costs.main` does.

**The `RUN`s.** `G="$(git rev-parse --absolute-git-dir)/speedup"; mkdir -p "$G"`; then `M="uv run python -m
nanopnp.validation.speedup"`:

- item 2: `$M tube --variant before --out "$G/speed-up.json" > "$G/before.log" 2>&1 && $M walks --out
  "$G/speed-up.json" >> "$G/before.log" 2>&1`;
- item 7: `$M tube --variant plain --variant fresh --variant untasked --out "$G/speed-up.json" > "$G/after.log"
  2>&1`, with `$M walks` appended where item 5 changed a callable;
- item 2, as run: the `tube` part wrote the record and the `walks` part failed on the sweep's absent mesh, so the
  `walks` part, the plan's mesh generated, runs again alone: `$M walks --out "$G/speed-up.json" >> "$G/before.log"
  2>&1`;
- item 8: `CONTRIBUTING.md`'s *Updating a dependency*, step 2's eight files in the checkout, in a subshell with its
  exports, to `$G/walks.log`; then `$M whole --out "$G/speed-up.json" > "$G/whole.log" 2>&1`; then
  `uv run --frozen --with mkl python -m nanopnp.validation.speedup whole --variant pardiso --out "$G/speed-up.json" >
  "$G/pardiso.log" 2>&1` (RUL-7.16-4).

**Item 3.** `UmfpackSolver.__init__` sets `_matrix`, `_freedofs` and `_inverse` to `None`. `solve`: where
`_inverse is not None and matrix is self._matrix and freedofs is self._freedofs`, `self._inverse.Update()`;
otherwise `self._inverse = matrix.Inverse(freedofs, inverse=self.name)` and the two held; then `correction.data =
self._inverse * rhs`. Test on `slab`: `ngs.H1(slab, order=2, dirichlet="wall|bulk")`, the form `(grad(u) * grad(v)
+ sinh(u) * v) * dx`, a state `Set(sin(x))`, then `Set(2 * sin(x))`; the residual by `Apply`, the matrix by
`AssembleLinearization`.

**Item 4.** `solve/stage.py:_task_manager()`, a context manager: `count = _threads() or os.cpu_count() or 1`,
`ngs.SetNumThreads(count)`, then `with ngs.TaskManager(): yield count`. `run` wraps its `run_ladder(...)` call in
it alone.

### Work items

- [x] 1. `src/nanopnp/validation/costs.py`, `src/nanopnp/validation/speedup.py`: the harness with its registered
  limits (D1, D2); done when the code and review say so and `uv run python -m nanopnp.validation.speedup --help`
  runs. **Executor:** main
- [x] 2. The `RUN` before any fix: `tube --variant before` and `walks` (D1, D2); done when the record holds both
  legs and this item's Outcome tables each cost against its limit. **Executor:** main

  > **Outcome — one cost over its limit, `density/union.py:deposit` on 2WCD; the two D2 predictions of an over
  > missed.** The record is `$G/speed-up.json`: the tube on `f69596a`, the walks on `8144195`, which differ in the
  > harness alone, four cores, no thread variable set; it goes to `docs/project/speed-up.json` at item 9. The tube, 16,562 cells:
  > 244.2 s of wall, 240.4 s in the solve stage, 60 Newton steps over 15 rungs, a peak of 1,294 MB. Its stage
  > splits into the Jacobian 67.8 s (28.2 %), the residual 11.6 s (4.8 %) and the linear solve 148.4 s (61.7 %),
  > 62 calls: 2 at 33,487 unknowns, 26 at 89,627 with a median of 1.11 s, 34 at 154,230 with a median of 3.51 s.
  > WP56 took 761 s; the kernel (WP6.10 to WP6.12) has taken the Jacobian from 473 s to 68 s, so the building
  > share predicted at 72.5 % is 33 %, and the linear solve, D4's target, is now the larger part. The reference
  > sweep's mesh took 8.4 s, untimed and outside the plan's 87.2 s.
  >
  > | Cost | Where | Seconds | Measure | Limit | Over |
  > |---|---|---|---|---|---|
  > | Jacobian and residual | tube | 79.4 | 33.0 % of the solve stage | 50 % | no |
  > | A step of stages 7 to 9 against `6-flow`'s | tube | 6.74 (`9-salt-0.07071M`) against 4.49 | 1.50 times | 2 times | no |
  > | The held factorisation's saving | tube | not measurable before item 3 | judged at item 7 | 5 % | — |
  > | `enforce_spacing` | quick-start; 2WCD | 0.0; 0.00004 | 0.0 %; 0.0 % | 5 %, 1 s | no; no |
  > | `locate` | quick-start; 2WCD | 0.0; 1.49 | 0.0 %; 0.8 % of 179.6 s | 5 %, 1 s | no; no |
  > | `union_deposit` | quick-start; 2WCD | 0.0; **15.65** | 0.0 %; **8.7 %** of 179.6 s | 5 %, 1 s | no; **yes** |
  > | `reduce_map` | quick-start; 2WCD | 0.0; 7.78 | 0.0 %; 4.3 % of 179.6 s | 5 %, 1 s | no; no |
  > | `pb_form` | quick-start; 2WCD | 0.001; 0.001 | 0.03 %; 0.0 % | 5 %, 1 s | no; no |
  > | `coefficients` | quick-start; 2WCD | 0.006; 0.009 | 0.2 %; 0.005 % | 5 %, 1 s | no; no |
  > | `corrections` | the reference sweep's plan, 3,675 points | 3.82 | 4.4 % of 87.2 s | 5 %, 1 s | no |
  >
  > The quick-start walk took 3.6 s, 3.2 s in the solve; 2WCD's 179.6 s, 93.8 s in the solve. The steps of stages
  > 7 to 9 cost 1.17 to 1.50 times a step of `6-flow`, against the 3.1 to 4.2 WP56 measured, so no rung is carried
  > for D2's second limit. Items 3 and 4 go on, each judged at item 7 by its own rule (D4, D5), and item 5 takes
  > `union_deposit`.
- [x] 3. `src/nanopnp/numerics/linear.py`, `tests/tier1/test_linear_solver.py`: the held factorisation (D4); done
  when `tests/tier1/test_linear_solver.py` and `tests/tier1/test_newton.py` pass. **Executor:** main
- [x] 4. `src/nanopnp/solve/stage.py`, `tests/tier1/test_threaded_assembly.py`: the threaded assembly (D5;
  RUL-7.16-3); done when `tests/tier1/test_threaded_assembly.py` passes. **Executor:** main
- [x] 5. A fix inside one of REV-171's seven that item 2 shows over, with its test where the test scope holds it,
  or none (D3); done when the code and review say so. **Executor:** main

  > **Outcome — `union_deposit` fixed inside `density/union.py:deposit`, the map bit-identical.** A profile on
  > 2WCD's 54,084 atoms, one frame, a grid of 317 × 275 × 275 at 0.05 nm, 462 million terms in seven slabs, put
  > half the time in gathering three factors per term. `_accumulate` now gathers one product of the x and y
  > factors and one z factor, and masks a slab's partial batch in place of flattening it; `deposit(..., workers=)`
  > deposits its slabs of z planes on threads, each writing its own planes, and the stage passes the pinned count
  > or every core, the rule RUL-7.16-3 set for the assembly. `core/threads.py:pinned_threads` and `thread_count`
  > hold that rule for both; `solve/stage.py:_threads` went into them. On the inputs the walk captured, against
  > the committed code: 18.4 s before, 11.9 s on one thread and 6.2 s on four, `np.array_equal` each time.
  > `tests/tier1/test_density.py::test_ver49_slabs_deposited_on_threads_give_the_serial_map` holds the threaded
  > map to the serial one exactly. The coordinates are still scaled per slab, which keeps memory flat in the frame
  > count. Item 7 appends `walks`, as item 5 changed a callable.
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. The `RUN` after the fixes: `tube` in `plain`, `fresh` and `untasked`; D4 and D5 judged, a fix that misses
  reverted with `git revert`, a cost still over its limit a `docs/project/review/REV-7.16-<k>.md` with its timings
  (D2 to D5); done when the code and review say so and the land's push gate passes. **Executor:** main

  > **Outcome — D4 and D5 adopted by their rules; `reduce_map` on 2WCD carried as REV-7.16-1; the threaded
  > assembly makes the quick-start's solve 2.8 times slower, put to the author.** The record `$G/speed-up.json`, on
  > `7af3df0`, four cores, no thread variable set. The tube, 16,562 cells:
  >
  > | Variant | Solve stage | Jacobian | Residual | Linear | Peak | Building share | Step ratio |
  > |---|---|---|---|---|---|---|---|
  > | `before` (item 2) | 240.4 s | 67.8 s | 11.6 s | 148.4 s | 1,294 MB | 33.0 % | 1.50 |
  > | `plain` | 150.9 s | 17.1 s | 2.8 s | 125.4 s | 1,309 MB | 13.2 % | 1.22 (`9-salt-0.1M`) |
  > | `fresh` | 165.6 s | 17.0 s | 2.7 s | 140.7 s | 1,295 MB | 11.9 % | 1.19 |
  > | `untasked` | 217.4 s | 64.9 s | 10.9 s | 129.0 s | 1,299 MB | 34.9 % | 1.48 |
  >
  > D4: the held factorisation saves 15.3 s, 9.2 % of `fresh`'s solve stage, over 5 %; the peak is 1.011 times
  > `fresh`'s, under 1.10; the quantities differ by 0.0: adopted. D5: the Jacobian and residual take 0.262 times
  > `untasked`'s, under two thirds; the solve stage is 150.9 s against 217.4 s; the quantities differ by 8.7 × 10⁻¹⁴:
  > adopted. Both D2 limits hold. The tube's solve stage went from 240.4 s to 150.9 s.
  >
  > The walks: the quick-start 9.2 s of wall, 8.8 s in the solve (3.6 s and 3.2 s at item 2); 2WCD 174.3 s, 70.2 s
  > in the solve (179.6 s, 93.8 s); the plan 101.2 s (87.2 s). `union_deposit` on 2WCD is 5.69 s, 3.3 %, under;
  > `locate` 1.65 s, 0.9 %; `corrections` 3.96 s, 3.9 % of the plan; the rest under 0.02 s. `reduce_map` on 2WCD is
  > 10.49 s, 6.0 %, over, from 7.78 s and 4.3 % on code no commit changed: [REV-7.16-1](../../project/review/REV-7.16-1.md).
  >
  > The quick-start's slower solve is item 4's: NGSolve's task manager on every core and OpenBLAS's threads under
  > UMFPACK oversubscribe the four cores on its small systems. Its solve stage, scratch runs on the same tree, unpinned
  > unless named: 8.7 to 9.2 s as committed; 3.0 to 3.1 s with no task manager; 2.4 to 3.5 s with everything pinned to
  > one thread; 1.6 to 2.3 s with the task manager on four and the BLAS on one (by `OPENBLAS_NUM_THREADS` or
  > `OMP_NUM_THREADS` alone); 9.4 s with the task manager on two; 6.9 to 7.6 s with it around the assemblies alone;
  > 1.8 to 2.3 s with the BLAS held to one thread at run time inside the task manager
  > (`threadpoolctl.threadpool_limits(1, user_api="blas")`). The tube with the task manager on four and the BLAS on
  > one: 149.1 s in the solve stage, 124.3 s linear, 1,307 MB, quantities as `plain`'s, so its BLAS threads buy
  > nothing, as the suite's did (`knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md`). The
  > remedy needs a new runtime dependency, `threadpoolctl` (BSD-3, pure Python, today in the lock through MDAnalysis
  > alone), or a revert of item 4: put to the author.
  >
  > The author chose "Hold the linear algebra to one thread (Recommended)" (RUL-7.16-5): `_task_manager` enters
  > `threadpoolctl.threadpool_limits(1, user_api="blas")` with the task manager, threadpoolctl 3.8.0 becomes a runtime
  > dependency, and §2.6's row and QR-07's NOTE on threads (RUL-7.16-3, RUL-7.16-5) are written in the same commit,
  > so item 9 has that NOTE done. The quick-start walk on the capped code, four cores, no thread variable set, three
  > runs: 1.89 to 2.30 s of wall, 1.53 to 1.94 s in the solve stage, against 8.8 s committed and 3.2 s at item 2.
- [x] 8. `src/nanopnp/validation/speedup.py`: `whole`'s variant `pardiso` (D6; RUL-7.16-4); then the `RUN` on the
  final code: the eight walk files of `CONTRIBUTING.md`'s step 2, then `whole`, then `whole --variant pardiso` (D6,
  D7); done when each walk holds its pin and `whole` is recorded in both variants. A run over its budget or killed is a review item put to
  the author before the merge (RUL-P7.1-8). **Executor:** main

  > **Outcome — each walk holds its pin; `whole` takes 1,570 s and 8.7 GB, so QR-07 reads 2,000 s and 9.6 GB;
  > PARDISO solves it in 0.54 times UMFPACK's time at 1.26 times its peak.** The record `$G/speed-up.json`: the walks
  > and `whole` on `0ae66f0`, PARDISO on `21a51ee`, which differ in the hand-off note alone; four cores (Intel Xeon at
  > 2.30 GHz, 15.7 GiB), no thread variable set. The eight walk files: 45 passed in 198.5 s, so no fix moved a pin
  > (D7). `whole`, 108,512 cells, 1,000,560 unknowns at the last stage, both runs within the 10,800 s budget and
  > `exit 0`:
  >
  > | Variant | Wall | Solve stage | Linear | Jacobian | Residual | Building share | Peak | Step ratio (`8-steric`) |
  > |---|---|---|---|---|---|---|---|---|
  > | UMFPACK (`whole`) | 1,570.2 s | 1,534.9 s | 1,373.7 s | 103.6 s | 17.0 s | 7.9 % | 8,872 MB | 1.11 |
  > | PARDISO | 866.3 s | 834.5 s | 673.6 s | 101.5 s | 16.9 s | 14.2 % | 11,212 MB | 1.18 |
  >
  > Factorisations at 1,000,560 unknowns, 33 in each run: UMFPACK's first 37.2 s, the later median 34.6 s, the held
  > `Update()` no cheaper than a fresh inverse at this size; PARDISO's first of each of the seven rungs from `6-flow`
  > 26.2 to 29.0 s, its 26 `Update()`s a median of 14.7 s, so its held analysis halves a step. Against UMFPACK:
  > solve stage 0.544, peak 1.264, first factorisation 0.779, later median 0.428; the quantities at +50 mV differ by
  > 2.9 × 10⁻¹³ at most (current 6.667948 × 10⁻¹¹ A, conductance 1.333590 × 10⁻⁹ S, transport number 0.384943, EOF
  > −5.43 × 10⁻²⁴ m³/s). QR-07 from UMFPACK's run: 1,570.2 s × 1.25 = 1,963 s, rounded up to 2,000 s; 8,872 MB / 1,024
  > × 1.10 = 9.53 GB, rounded up to 9.6 GB. Both D2 limits hold in both runs. The walks' log shows `--- Logging error ---`
  > blocks: xdist workers writing MDAnalysis's netCDF4 notice to a closed capture stream at teardown, no test failing.
- [x] 9. The records: `docs/project/speed-up.json` from `$G`; QR-07's numbers and machine, its matrix row and the
  coverage paragraph (RUL-7.16-2); where D5 is adopted, QR-07's NOTE on threads (RUL-7.16-3);
  `docs/guide/running.md`, *Threads and cost*; `.claude/skills/np-ship/phase.md`'s step 3 running `whole` again;
  a concept `knowledge/06-numerics-fem/the-speed-up.md` and §6.1 of `06-linear-solvers.md`; a note in
  `knowledge/log.d/`; `changelog.d/wp7.16.md`; REV-60, REV-156, REV-171, REV-281 and REV-282 `fixed`
  with their measures, REV-281's UMFPACK's and PARDISO's; NUM-21's NOTEs and ADR-001's row, which say PARDISO was
  read and not run, given its measure (RUL-7.16-4); the phase plan's live line and `current.md`; done when the code and
  review say so and `uv run just docs` passes. **Executor:** main

### Verification

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_linear_solver.py::test_num21_a_held_factorisation_solves_with_the_new_values` | 1 | NUM-21 | One held `UmfpackSolver` against a fresh one for each call: (a) the same matrix after its values change; (b) another matrix; (c) another free set | 10⁻¹² relative, max norm (D4) |
| `tests/tier1/test_threaded_assembly.py::test_the_threaded_assembly_writes_the_serial_jacobian_and_residual` | 1 | none | `_coupled_state`'s five-field form: `mat.AsVector()` and the residual inside `_task_manager()` at 4 threads (`OPENBLAS_NUM_THREADS` set by `monkeypatch`) against outside it | 10⁻¹² relative; measured 0.0 |
| The eight walk files, item 8 | 2 | VER-62; VER-80 | Each of the fourteen walks against its pin, the reference environment | 10⁻⁸ (G10) |

The harness is outside the test scope (N1).

### Out of scope

PARDISO on the default path, or `mkl` in `pyproject.toml` or `uv.lock` (CON-08; §8.2.24 Z6): it is timed under
`uv run --frozen --with mkl` alone (RUL-7.16-4). A cost still over its limit: its `REV-7.16-<k>`, which the close,
WP7.17, places. A compiled C++ form: CON-07.

### Open questions

None: the author ruled D2, D5 and D6 (RUL-7.16-1 to RUL-7.16-3) and, at the build, PARDISO's timing (RUL-7.16-4).
