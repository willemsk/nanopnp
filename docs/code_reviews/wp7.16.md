# Code review wp7.16: the speed-up

2026-12-05 · PR #746, head `d51bfb1` on base `d14348e` · scope: the package's diff, `git diff d14348e...d51bfb1`
(40 files), against the plan [`docs/plans/phase-7/wp7.16-the-speed-up.md`](../plans/phase-7/wp7.16-the-speed-up.md),
QR-07, NUM-21, NUM-22, VER-49, VER-62, VER-80, CON-07, CON-08, RUL-7.16-1 to RUL-7.16-5, REV-7.16-1 (open), REV-60,
REV-156, REV-171, REV-281 and REV-282 (set to fixed) and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high
effort, with the session's `/code-review` hunt (9 findings) as input · status: completed.

Tests run, with the three thread variables at 1 as the gate sets them: `test_threaded_assembly`, `test_linear_solver`,
`test_newton`, `test_density` and `test_gui_solver_process`, all in `tests/tier1`: 83 passed after the fixes. `mypy`
on the three changed modules and `ruff` were clean. The commit hook ran Tier 1 at each commit. Three probes, none of
them timed runs: UMFPACK's `Update()` against a fresh and a second inverse at 652,057 unknowns; whether `form.mat`
stays the same object across assemblies, so that a held inverse is reused; and `thread_count()` under `taskset -c
0,1`. No `gate.sh run`, `--nightly`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 9 are the hunt's findings, in its order; 10 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/core/threads.py:19` | Axis 2 (RUL-7.16-3, "every core where none was pinned"; QR-07's NOTE on threads). `os.cpu_count()` counts the host's cores and ignores the affinity mask. Under `taskset` or a scheduler's CPU binding, an unpinned solve ran `SetNumThreads(host cores)` and stage 2 ran `deposit(workers=host cores)` on the few cores it had. That is the oversubscription RUL-7.16-5 exists to remove. Confirmed. A cgroup quota without binding (`docker --cpus`) is not visible to either call | Fixed (`edac585`): `_cores()` uses `os.process_cpu_count()` on 3.13 and later, `len(os.sched_getaffinity(0))` on 3.12, and `os.cpu_count()` where neither exists. Under `taskset -c 0,1` an unpinned count is 2. On the development container all three give 4, so QR-07's measurement is unchanged. The guide says that "every core" means the process's cores |
| 2 | Important | `src/nanopnp/density/stage.py:201`, `src/nanopnp/density/union.py:359` | Axis 3 (a gate that can fail by memory). Stage 2 runs `min(workers, slabs)` slabs at once. Each slab holds its `mean` and `total` (`SLAB_CELLS` float64 each, 32 MB), `expm1(total)`'s temporary and a `bincount` of up to the slab's cells, plus about 25 MB of batch temporaries. That is roughly 110 to 150 MB per thread. On 2WCD's 7 slabs this means about 0.5 GB on the four-core container against about 0.13 GB serial. A 600 × 600 × 800 grid on a 64-core host would run 64 slabs at once, about 8 GB beside a 1.15 GB map. The plan's "keeps memory flat" is about the frame count, which still holds. Neither the guide nor A1's record said that the memory grows with the thread count. Confirmed by reading; not measured | The guide's part is fixed (`edac585`): *Threads and cost* says that stage 2 deposits on the same count, each thread holding a slab of up to four million cells, so its peak grows with the count. The cap was left to the author: it replaces the plan's item 5 rule, "the pinned count or every core", with a budget that the author must choose. Thinner slabs per thread are not an option, because slab thickness moves the map at 10⁻¹⁴ (`test_ver49_slab_thickness_does_not_change_the_map`), which would make the map depend on the machine. *Recommendation:* carry it as REV-7.16-2 to the close. Cap the threads at `max(1, budget // slab_bytes)`, with the budget the map's own size, so the deposit never holds more than the map it writes, and measure stage 2's peak on 2WCD at 1 and 4 threads. *Outcome:* the author pulled it in; fixed (REV-7.16-2, `fixed`; reviewed in [wp7.16-2](wp7.16-2.md) and [wp7.16-3](wp7.16-3.md)) |
| 3 | Nit | `src/nanopnp/numerics/linear.py:67` | Axis 3 (D4's memory mark). The finding is that `Update()` may refactorise beside the old factor, and that the whole solve's `fresh` peak was never measured. | Refuted for `Update()`: probe, H1 of order 3, 652,057 unknowns. One inverse peaks at 1,856 MiB. `Update()` after new values also peaks at 1,856 MiB. A second inverse built beside the first peaks at 2,826 MiB. So `Update()` does not hold two factors, and D4's tube measurement (1.011 times) carries to the whole size. The held inverse alive during assembly adds nothing to the peak, which is at the factorisation. One real case remains. Handed another matrix, `solve` built the new inverse while the local `inverse` still held the old one, so the two coexisted, as in the probe's 2,826 MiB. No Newton solve reaches that branch, because one solver serves one matrix. Fixed (`edac585`): the old inverse is released before the new one is built |
| 4 | Nit | `src/nanopnp/solve/stage.py:134`; NUM-21's NOTE | Axis 2 (RUL-7.16-4: PARDISO's measure recorded beside UMFPACK's; RUL-7.16-5). The hunt's mechanism is partly wrong. NGSolve 6.2.2608 loads pip's `mkl_rt` at `import ngsolve` (`_find_mkl`), so MKL is loaded before the limit. But `ngsolve/solvers/mkl_pardiso.py:_mkl_threads` calls `MKL_Set_Num_Threads_Local(GetNumThreads())` around every PARDISO phase and suspends the task manager. That local count overrides threadpoolctl's global one. So the recorded PARDISO run factorised on four threads, while UMFPACK's BLAS was held to one. The 0.54 ratio in NUM-21's NOTE, ADR-001's row and the concept compares the two without saying so. Confirmed by reading NGSolve's source | Fixed (`edac585`): NUM-21's NOTE, ADR-001's row, §6.1 of `06-linear-solvers.md` and the concept now say that PARDISO ran on four threads and UMFPACK's BLAS on one, and why. The concept cites the wrapper. `threadpool_info()` is not added to the record: it would show the libraries loaded, not the local count that NGSolve sets |
| 5 | Nit | `src/nanopnp/solve/stage.py:299` | Axis 2 (FR-25). The claim is that `threads` should record `thread_count()`. | Refuted: the plan settles it (Grounding D5, last bullet: the record "stays `None` for an unpinned run"), and FR-25 records departures from the default, which an unpinned run is not. The record never held an unpinned count: before this package it was `None` too. Recording one would make the manifest depend on the machine. The number moves by 8.7 × 10⁻¹⁴ between the threaded and the serial solve (`judgement.quantities_against_untasked`), far below VER-62's 10⁻⁸. A pinned run still records its count (`test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread`) |
| 6 | Nit | `src/nanopnp/core/threads.py:14` | Axis 2 (the guide: setting the three variables in the shell "does the same" as `--threads`). Only `OPENBLAS_NUM_THREADS` was read, so a run pinned by `OMP_NUM_THREADS` alone, common on clusters, built its equations on every core. Confirmed | Fixed (`edac585`): `pinned_threads()` returns the smallest positive count among `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` (`PINNING_VARIABLES`). Wherever `OPENBLAS_NUM_THREADS` is set the answer is at most what it was, so no pinned run gains threads. The command line, a sweep's worker and the workbench set all three equal, so RUL-7.16-3's list is unchanged. The threaded assembly's test now pins all three to 4, since the gate sets them to 1 |
| 7 | Nit | `src/nanopnp/validation/speedup.py:224` | Axis 2 (D5: `untasked` is the solve with no task manager). Replacing `_task_manager` with `nullcontext` also dropped the BLAS limit added at item 7's ruling, so a later `tube` run would compare two changes. The recorded judgement is sound: it ran on `7af3df0`, before the limit existed. Confirmed for the harness as it stands | Fixed (`edac585`): `untasked` enters `_untasked`, which keeps `threadpool_limits(1, user_api="blas")` and no task manager |
| 8 | Nit | `src/nanopnp/validation/speedup.py:620` | Axis 2 (D1: each record traceable to its commit). Each `tube` run overwrote `environment.tube`, so the record's `before` (`f69596a`) carries the environment of `7af3df0`. Confirmed. The plan's item 2 and 7 Outcomes name both commits, so the recorded data is still attributable | Fixed (`edac585`): each tube variant's entry carries its own `environment`. The existing record is left as measured |
| 9 | Nit | `knowledge/06-numerics-fem/the-speed-up.md:3` | Axis 1 (`CLAUDE.md`, *Durable learnings*: no number in a concept's name or title). | Refuted: the rule (`knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`) bars the ordinal of the numbered concepts (`06-linear-solvers.md`). It does not bar the package that produced a concept. Every concept of this phase carries its package the same way: `the-continuation-trial.md` (WP7.15), `the-mesh-error-estimate.md` (WP7.13), `the-dielectric-decrements-order.md` (WP7.12) and others |
| 10 | Important | `specification/03-requirements.md:374` | Axis 3 (the unit of a SHALL figure). `peak_rss_mb` is `ru_maxrss` / 1024, so it is in MiB, and QR-07's 9.6 is MiB / 1024 × 1.10, so it is in GiB. The NOTE wrote "9.6 GB" and "8,872 MB". Read in SI units, the promise is 9.6 × 10⁹ B against a measured 9.30 × 10⁹ B, a margin of 3 % where RUL-7.16-2 set 10 %. The concept's "8.9 GB" and "11.2 GB" were right in neither unit. The specification writes MiB and GiB elsewhere (NUM-21's NOTE on the direct solve in 3D). Confirmed | Fixed (`edac585`): QR-07's NOTE reads **9.6 GiB** and 8,872 MiB. NUM-21's NOTE, the guide, the changelog fragment, the concept (8.7 GiB and 10.9 GiB), §6.1 of `06-linear-solvers.md`, the log note, REV-281, `np-ship/phase.md`, `current.md` and the phase plan follow it. The record's key is renamed `qr07.peak_gib`, and no value moves. The package plan's Outcomes are left as written |

The drop commit is `3731921` (`test: drop tests outside the test scope`). It removes
`test_the_assembly_takes_the_pinned_count_or_every_core`, which checks which thread count the task manager takes. That
count is a default that changes speed and no answer, so it falls under N1's deletions. Its row leaves the plan's
*Verification* table. The fix commit is `edac585`. This report is its own commit. Every other new test is in scope:

- `test_num21_a_held_factorisation_solves_with_the_new_values` catches a held inverse that solves with stale values,
  another matrix's analysis or another free set's. The probe confirms that `form.mat` is the same object after a
  second `AssembleLinearization`, so the test's second call does exercise `Update()`.
- `test_the_threaded_assembly_writes_the_serial_jacobian_and_residual` catches a threaded assembly that writes other
  values. It asserts that the task manager really ran on 4 threads, so it cannot pass on a serial assembly.
- `test_ver49_slabs_deposited_on_threads_give_the_serial_map` catches a threaded deposit that differs from the serial
  map. Its `SLAB_CELLS` of two planes makes several slabs, so the threaded path runs.

## Checked and found true

- **The deposit's gather (VER-49).** `plane_factors[a, iy, ix] = f_x[a, ix] · f_y[a, iy]`. Flattened at
  `(oy + m)(2m + 1) + ox + m`, it multiplies by `f_z` in the same order as before, `(f_x f_y) f_z`, so `g` is
  bit-identical. The union of the per-atom column runs is masked to each atom's `[start, stop)`, so no term outside
  the slab is kept. The early return on `stop > start` matches the old `reached == 0`. Each slab writes only its own
  planes. `gate_density` runs per slab in its worker and re-raises through `future.result()`. Cancellation is checked
  per frame in each worker, and on an error the pending slabs are cancelled.
- **The held factorisation (D4; NUM-21).** It is reused only on the same matrix object and free set. `damped_newton`
  builds one solver per Newton solve and hands it one `freedofs`. A wrapper rebuilt over a replaced C++ matrix is a
  new object, so the held inverse is never updated against another matrix. `PardisoSolver` inherits `solve`, so the
  harness's wrappers on `UmfpackSolver.solve` time it, as D6 says.
- **The task manager (D5; RUL-7.16-3, RUL-7.16-5).** `SolveStage.run` wraps only `run_ladder`. The count goes to
  `SetNumThreads` before the task manager is entered. The BLAS limit and the task manager are entered and left
  together. The gate's and CI's pinned runs stay serial. The workbench and the sweep workers pin all three variables,
  in their own processes.
- **QR-07's numbers (RUL-7.16-2).** 1,570.2 s × 1.25 = 1,962.8 s, rounded up to two figures as 2,000 s. 8,872 MiB /
  1,024 × 1.10 = 9.53, which rounds up to 9.6 GiB. `round_up` rounds before `ceil`, so 13.000000000000002 does not
  become 14. The record's `whole` ran with the thread variables removed, as the NOTE's "no thread count pinned" says.
- **Constraints.** `mkl` is in neither `pyproject.toml` nor `uv.lock` (CON-08). threadpoolctl is pure Python, BSD-3,
  and listed in §2.6 and `THIRD-PARTY-LICENSES.md` (CON-07, CON-09). `physics/` is unchanged (QR-13). The two new
  layering rows, `validation → mesh` and `validation → sweep`, are in `modularity-layering.yaml`. No form, flux,
  measure, quadrature order or tolerance changes. REV-60, REV-156, REV-171, REV-281 and REV-282 are each fixed with
  their measures, and REV-7.16-1 carries `reduce_map` with its timings.

## Not assessed

- No timed run was repeated: the record's seconds and peaks are taken as measured. In particular, whether UMFPACK's
  BLAS threads buy anything at 10⁶ unknowns was not measured. RUL-7.16-5 holds them to one on the strength of the
  tube and the quick-start. The measure that would show it is a `whole` run with the limit lifted, at a phase's
  close.
- PARDISO was not run: `mkl` is not installed here, and finding 4 rests on reading NGSolve's wrapper.
- Stage 2's peak at several thread counts (finding 2) was estimated from the arrays, not measured.
