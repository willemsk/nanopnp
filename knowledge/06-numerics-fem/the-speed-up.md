---
type: Numerics
title: The speed-up, where a solve's time goes (WP7.16)
description: Where the time of a five-field solve goes after WP7.16, and why. On a 16,562-cell tube the linear solve is most of it once the equations are built on every core; a held factorisation saves 9 %; the BLAS threads under UMFPACK must be held to one inside NGSolve's task manager; at 10^6 unknowns UMFPACK takes 1,535 s and 8.7 GiB and PARDISO 834 s and 10.9 GiB, the quantities equal to 3e-13.
tags:
- numerics
- performance
- linear-solvers
sources:
- id: wp7.16-plan
  resource: records/plans/phase-7/wp7.16-the-speed-up.md
  title: WP7.16 plan, D2 to D6 and the Outcomes of items 2, 5, 7 and 8
- id: speed-up-record
  resource: docs/project/speed-up.json
  title: The speed-up harness's record, the tube, the walks, the whole solve and PARDISO's
- id: qr-07
  resource: specification/03-requirements.md
  title: SPECIFICATION.md QR-07, its NOTE and its NOTE on threads
- id: rul-7.16
  resource: specification/history/wp7.16-the-speed-up.md
  title: RUL-7.16-1 to RUL-7.16-5
generated:
  by: claude-code/0.8.0-alpha.16
  at: '2026-12-05T00:00:00Z'
verified:
- by: process:tests/tier1/numerics/test_linear_solver.py::test_num21_a_held_factorisation_solves_with_the_new_values
  at: '2026-12-05T00:00:00Z'
- by: process:tests/tier1/mesh/test_threaded_assembly.py::test_the_threaded_assembly_writes_the_serial_jacobian_and_residual
  at: '2026-12-05T00:00:00Z'
---

## The speed-up, where a solve's time goes (WP7.16)

A solve's stage spends its time in three places: assembling the Jacobian, assembling the residual and the linear
solve. `python -m nanopnp_dev.speedup` times each in a fresh child process, wrapping the callables from outside,
so that no timer sits in production code.[^plan]

### Building the equations is no longer the cost

On user-testing session 03's tube at 0.175 nm, 16,562 cells, every correction on, four cores, WP56 measured 754 s in
the solve stage, 62 % of it the Jacobian. After the kernel of WP6.10 to WP6.12 compiled each integrand once, the same
case took 240.4 s, the Jacobian 67.8 s and the linear solve 148.4 s. With the assembly in NGSolve's task manager on
four cores it takes 150.9 s: the Jacobian 17.1 s, the residual 2.8 s, the linear solve 125.4 s.[^plan][^record] The
threaded assembly writes the serial one's matrix and residual to 10⁻¹² relative, measured as identical
[tested: test_the_threaded_assembly_writes_the_serial_jacobian_and_residual].

### The BLAS threads under UMFPACK oversubscribe the task manager

With the task manager on every core and OpenBLAS free to start its own threads under UMFPACK, the quick-start
example's solve stage went from 3.2 s to 8.8 s on four cores; the tube's was unchanged. Holding the BLAS to one thread
at run time inside the task manager, `threadpoolctl.threadpool_limits(1, user_api="blas")`, gives 1.5 to 1.9 s on the
quick-start and 149.1 s on the tube, so on these systems the BLAS's own threads buy nothing (QR-07's NOTE on threads;
RUL-7.16-5).[^plan] The suite showed the same
([the suite's BLAS threads](../07-software-stack/12-the-suites-blas-threads-buy-nothing.md)).

### A held factorisation: UMFPACK and PARDISO differ

`UmfpackSolver` keeps its inverse and calls `Update()` when the same matrix and free set come back, which a Newton
step's matrix does [tested: test_num21_a_held_factorisation_solves_with_the_new_values]. On the tube it saves 15.3 s,
9.2 % of a solve stage that builds each inverse anew, at 1.011 times the peak. At 1,000,560 unknowns UMFPACK's
`Update()` is no cheaper than a fresh inverse, a median of 34.6 s against 37.2 s first, so its saving at that size is
the analysis alone. PARDISO's first factorisation of a rung takes 26 to 29 s and its `Update()` a median of 14.7 s: its
held analysis halves a step.[^record]

### The whole solve at a million unknowns

The tube at 0.068 nm, 108,512 cells, 1,000,560 unknowns from `6-flow` on, on four cores (Intel Xeon at 2.30 GHz,
15.7 GiB):[^record]

| Solver | Wall | Solve stage | Linear | Building share | Peak |
|---|---|---|---|---|---|
| UMFPACK | 1,570 s | 1,535 s | 1,374 s | 7.9 % | 8,872 MiB |
| PARDISO (`uv run --with mkl`) | 866 s | 834 s | 674 s | 14.2 % | 11,212 MiB |

The linear solve is 89 % of UMFPACK's stage. PARDISO takes 0.54 times its time at 1.26 times its peak, and the
quantities agree to 2.9 × 10⁻¹³ relative. The two ran on different thread counts: NGSolve 6.2.2608's PARDISO wrapper
(`ngsolve/solvers/mkl_pardiso.py`, `_mkl_threads`) suspends the task manager and sets MKL's count to its four threads
at each call, past the `threadpool_limits` that holds UMFPACK's BLAS to one [verified].[^wrapper] QR-07 reads 2,000 s
and 9.6 GiB from UMFPACK's run, with the margins of RUL-7.16-2. PARDISO stays an option a user registers, MKL being closed (CON-08; NUM-21's NOTE). A Newton step of
stages 7 to 9 costs at most 1.18 times one of `6-flow` in either run, so the corrections no longer make a step dearer
in the way WP56 saw (13 times).

[^plan]: WP7.16 plan, the Outcomes of items 2, 5 and 7 (`records/plans/phase-7/wp7.16-the-speed-up.md`), linux-x86_64,
    NGSolve 6.2.2608, four cores, no thread variable set.
[^wrapper]: NGSolve 6.2.2608's `ngsolve/solvers/mkl_pardiso.py`, read: `_find_mkl` loads pip's `mkl_rt` at `import ngsolve`,
    and `_mkl_threads` calls `MKL_Set_Num_Threads_Local(GetNumThreads())`, which overrides MKL's global count, around
    each PARDISO phase (WP7.16's review, `records/code_reviews/wp7.16.md`).
[^record]: `docs/project/speed-up.json`, `tube`, `whole` and `pardiso`: `whole` on `0ae66f0`, PARDISO on `21a51ee`
    with `mkl` 2026.2.2; WP7.16 item 8's Outcome.
