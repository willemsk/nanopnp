---
type: Numerics
title: 6. Linear solvers
description: "UMFPACK and SuperLU measured at production size, UMFPACK on the pore's 3D mesh, which NUM-21's NOTEs cite, and NUM-22's split-preconditioned GMRES on the same mesh; NUM-21 and NUM-22 state the solver choices."
tags:
- numerics
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier2/numerics/test_factorisation_benchmark.py::test_criterion3_superlu_is_a_licence_fallback_not_a_performance_one
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_factorisation_benchmark.py::test_criterion3_umfpack_factorises_a_production_sized_problem
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/numerics/test_iterative_solver.py::test_num22_the_iterative_step_matches_the_direct_step_on_a_3d_pore
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_iterative_solve_reproduces_ver17s_direct_solve_in_2d
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_iterative_solve_reproduces_a_charged_pores_direct_solve
  at: '2026-11-29T00:00:00Z'
- by: process:tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_split_reproduces_a_five_field_direct_solve
  at: '2026-11-29T00:00:00Z'
---

## 6. Linear solvers

NUM-21 states the solver per path, why direct is right in 2D, and the wheel's missing MUMPS; §6.1
and §6.2 below are the measurements its NOTEs cite. NUM-22 states the iterative fallback; §6.3 is the
measurement its NOTEs cite.

### 6.1 Measured: UMFPACK and SuperLU at production size **[tested: tests/tier2/numerics/test_factorisation_benchmark.py::test_criterion3_umfpack_factorises_a_production_sized_problem]** **[tested: tests/tier2/numerics/test_factorisation_benchmark.py::test_criterion3_superlu_is_a_licence_fallback_not_a_performance_one]** {#61-measured-umfpack-and-superlu-at-production-size}

The five-field system of NUM-01 on the analytic cylindrical pore — `φ` P2 on all of Ω, `c_±` P2,
`u` P2 vector and `p` P1 on the fluid only — assembled with every coupling block present, then
factorised. One configuration per process, because `ru_maxrss` is a high-water mark and successive
factorisations in one process report the largest so far. Development laptop, WSL2, 24 cores, 15 GB.

| cells | DOF | nonzeros | UMFPACK | peak RSS | SuperLU | peak RSS |
|---|---|---|---|---|---|---|
| 1.50 × 10⁴ | 1.43 × 10⁵ | 8.4 × 10⁶ | 4.4 s | 855 MB | 24.0 s | 2593 MB |
| 3.84 × 10⁴ | 3.68 × 10⁵ | 2.2 × 10⁷ | 14.0 s | 2157 MB | 140.3 s | 8656 MB |
| 1.09 × 10⁵ | 1.04 × 10⁶ | 6.2 × 10⁷ | 41.1 s | 6171 MB | OOM-killed | > 15.4 GB |

**UMFPACK is comfortably viable at the reference mesh size**: 41 s and 6.2 GB at 1.09 × 10⁵ cells.
Its memory grows almost linearly in DOF (×2.52, ×2.86 for DOF ratios ×2.57, ×2.84), consistent with
the O(N log N) fill quoted above, and its time grows as roughly N^1.1 — better than the O(N^1.5)
worst case, which is what good nested dissection on a 2D mesh buys.

**SuperLU is a licence fallback, not a performance one.** It costs ≈ 3.4× the memory and 6–10× the
time, and both gaps widen with size: its time scales as ≈ N^1.8 and its memory superlinearly. At the
reference mesh size it was OOM-killed twice at 15.4 GB anonymous RSS; extrapolating the two smaller
points puts it near 28 GB and ~15 minutes. Converting the NGSolve matrix to scipy CSR costs a
further 0.2–0.7 s and is not the bottleneck.

The consequence bears on CON-11 and ADR-003: **a redistributable bundle cannot simply swap GPL-2+
UMFPACK for BSD SuperLU and keep the same capability.** At half the reference mesh size SuperLU
works but is ten times slower; at the reference size it does not run on a 15 GB laptop at all. If
the copyleft dependency has to go, the replacement is the iterative `PCFIELDSPLIT` path, not
SuperLU.

**The model's own Jacobian at 10⁶ unknowns (WP7.16) [verified]:** the table above factorises a stand-in matrix once.
The model's whole solve, session 03's tube at 108,512 cells, 1,000,560 unknowns, every correction on, four cores
of the development container, makes 33 factorisations at that size: UMFPACK's take 37.2 s first and a median of
34.6 s after, peaking at 8,872 MiB for the whole run, 1,374 s of its 1,535 s solve stage. PARDISO, from pip's `mkl`,
takes 26 to 29 s for a rung's first and a median of 14.7 s for a held one, 834 s in all at 11,212 MiB on four threads, where UMFPACK's BLAS ran on one, its quantities
within 2.9 × 10⁻¹³ of UMFPACK's. QR-07's numbers come from the UMFPACK run
([the speed-up](the-speed-up.md)).[^speedup]

[^speedup]: `docs/project/speed-up.json`, `whole` and `pardiso`; WP7.16 item 8's Outcome
    (`records/plans/phase-7/wp7.16-the-speed-up.md`).

**Iterative path (required for 3D):** NUM-22's split-preconditioned GMRES, built from the pip wheel's own
objects (§6.3), not `PCFIELDSPLIT`, which needs NUM-21's source build. FEniCSx-pctools ([Řehoř & Hale (2024)][rehor2024])
shows how such nested field-split specifications are automated.

### 6.2 Measured: UMFPACK on the pore's 3D mesh **[verified]** {#62-measured-umfpack-on-the-pores-3d-mesh}

One Newton step of `pnp` (`φ`, `c₊`, `c₋`, P2), classical, 1 M, 25 mV across, from the cold state, on the
uncharged pore's fluid in 3D (`a` 2, `L` 13, `R` 50 nm; wall size 0.5 nm; `optsteps3d` 8) under the planar 3D
measure, no stabilisation, UMFPACK, one BLAS thread, one child process per mesh. The step is the assembly, the
factor and the update; the peak is the larger of the child's `ru_maxrss` and its sampled `VmRSS`. Four cores,
Intel Xeon at 2.10 GHz, 15 GiB, no swap; NGSolve 6.2.2606.[^wp614-measure]

| `maxh` | Tetrahedra | Unknowns | Non-zeros | Assembly s | Factor s | Update s | Step s | Peak GiB |
|---|---|---|---|---|---|---|---|---|
| `R/12` | 46,443 | 212,466 | 16,908,516 | 3.32 | 45.68 | 2.45 | 51.46 | 6.00 |
| `R/10` | 31,797 | 147,927 | 11,656,341 | 2.34 | 23.50 | 1.48 | 27.31 | 3.74 |
| `R/8` | 20,681 | 98,250 | 7,648,470 | 1.41 | 9.72 | 0.76 | 11.89 | 1.82 |
| `R/6` | 18,316 | 85,317 | 6,716,619 | 1.25 | 8.07 | 0.66 | 9.98 | 1.71 |

Each step lowered the free residual from 313 to 350 to under 3 × 10⁻⁷. **The factor is 83 to 89 % of each step**,
and the peak comes with it: after the assembly the child held 255 to 402 MiB. At about the same size as §6.1's
smallest 2D system, 1.48 × 10⁵ unknowns against 1.43 × 10⁵, UMFPACK took about 4.5 times its memory and 5 times its
factor's time, on another machine: nested dissection's fill on a 3D mesh grows faster than §6.1's `O(N log N)`. Between `R/10` and `R/12` the unknowns grow 1.44 times, the factor's time
1.94 times and the peak 1.60 times. The reservoirs set the count, so a coarser `maxh` buys little: `R/6` has 13 %
fewer unknowns than `R/8`.

The 3D benchmark on every push needs a step of at most 4 GiB and 10 s (WP6.14's D5); only `R/6` met both, by 0.02
s on this machine. The author ruled for NUM-22's iterative fallback, measured on the `R/12` mesh against the same
marks (§8.2.64 BN1); §6.3 measures it.

### 6.3 Measured: NUM-22's split on the pore's 3D mesh **[tested: tests/tier1/numerics/test_iterative_solver.py::test_num22_the_iterative_step_matches_the_direct_step_on_a_3d_pore]** **[tested: tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_iterative_solve_reproduces_ver17s_direct_solve_in_2d]** **[tested: tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_iterative_solve_reproduces_a_charged_pores_direct_solve]** **[tested: tests/tier2/numerics/test_iterative_solve_2d.py::test_num22_the_split_reproduces_a_five_field_direct_solve]** **[verified]** {#63-measured-num-22s-split-on-the-pores-3d-mesh}

§6.2's step at `R/12`, solved by `numerics/iterative.py` `SplitGmres`: GMRES, left-preconditioned by one
multiplicative pass of NUM-22's blocks, stopped at a preconditioned residual reduced by 10⁻¹⁰. One direct child
stored its direction, and three iterative children compared with it; the machine, the measure and the threads
are §6.2's. A step is the assembly, the solver's tables or the factor, and the solve with its update; the
difference is per field on NUM-16's measure, `‖d_it − d_dir‖ / max(‖s‖, floor)`.[^wp615-measure]

| Solver | Assembly s | Tables or factor s | Solve s | Iterations | Step s | Peak MiB |
|---|---|---|---|---|---|---|
| UMFPACK | 3.46 | 41.66 | 2.22 | — | 47.34 | 6,139 |
| Split, three runs | 3.48 to 3.61 | 0.36 to 0.42 | 5.06 to 5.36 | 21 | 9.01 to 9.29, median 9.02 | 658 to 659 |

Each run's step lies 2.7 × 10⁻¹⁰, 8.2 × 10⁻¹² and 8.2 × 10⁻¹² from the direct step for `φ`, `c₊` and `c₋`, and
lowers the free residual from 340.5 to 2.57 × 10⁻⁷, as UMFPACK's does. **The split takes a fifth of the direct
step's time and about a ninth of its memory, and meets the marks of 4 GiB and 10 s**; the solve is 57 % of its step.
The direct child here took 47.3 s against §6.2's 51.5 s: the same machine, another run.

**The iteration count does not grow with the mesh.** On four pores of the same kind, `R` 10, 25, 40 and 50 nm:
26 iterations at 14,691 unknowns, 21 at 94,152, 155,217 and 212,466; a step of 0.39, 3.34, 7.22 and 9.02 s; a
peak of 170, 349, 483 and 658 MiB. Solved exactly, the scalar blocks of
`φ`, `c₊` and `c₋` with Gauss–Seidel between them take 43 and 70 iterations at 14,691 and 94,152 unknowns, with
Jacobi 112 and 218; a point smoother around the same coarse solve does not converge in 200. At 1 M the ions
screen the potential within 0.3 nm, so the fields do not decouple. One backward sweep after the coarse solve takes
21 iterations at 94,152 unknowns in 1.24 s; a sweep each side 23 in 2.19 s; a forward sweep before it 31.

**The flow's block, in 2D.** On a charged pore, 0.15 M and 0.1 V, the Stokes Schur complement taken as the
pressure mass matrix ([Boffi, Brezzi & Fortin (2013)][boffi2013]) takes 43 to 47 iterations at both 14,110 and 40,044 unknowns; `selfp` takes 55 to 70, then
75 to 100. Weighting the mass matrix by the state's `1/η̃` saves a fifth on the corrected model: 40 to 43
iterations against 45 to 54.

**Against the direct solve, to Newton's convergence**: VER-17's solve at `R` 50, 5,618 unknowns, 5 Newton
iterations under both solvers and 28 to 33 GMRES iterations a step; the charged pore under `pnp`, 8,304, 11 and
23 to 25; under `pnp-ns`, 14,110, 11 and 41 to 44, with the pressure's mean constraint the same. The converged
states agree to 1.0 × 10⁻¹⁵ or better. The true residual at the stop is at most 5.0 × 10⁻⁹ of the right-hand
side's, rising over a solve's last three Newton steps; UMFPACK's is 7.4 × 10⁻¹⁶.

**The five fields in 3D.** **[verified]**[^wp616-measure] The flow's step under `pnp-ns`, with a surface
charge of −0.5, on VER-17's pore with 0.5 nm on the wall. Each step was a cold one, one thread, on an Intel Xeon
at 2.30 GHz:

| Mesh | Unknowns (free) | Assembly s | Tables s | GMRES s | Iterations | Step s | Peak GiB |
|---|---|---|---|---|---|---|---|
| `R/6` | 174,759 (151,809) | 5.5 | 2.8 | 10.9 | 27 | 19.2 | 1.29 |
| `R/12` | 435,028 (383,866) | 15.1 | 8.3 | 30.8 | 29 | 54.2 | 3.12 |

The count stays near the three fields' 21. The flow's step at `R/12` is six times §6.3's three-field step and
takes five times its memory. A whole `pnp-ns` solve at `R/6` took 6 Newton iterations and 27 to 48 GMRES
iterations a step, in 117 s and 1.64 GiB. On the small pore (`CylinderPore(2.0, 6.0, 10.0)`, wall 0.5 nm,
127,162 unknowns) it took 67 s and 1.17 GiB, and the current and flow rate lie 0.30 % and 0.75 % from the 2D
axisymmetric solve.

**The smoother presumes §5.2.2's gate.** On VER-16's strip with the gate off, elements stretched about a
thousand to one, it takes 25 to 300 iterations for 1,794 unknowns.

[^wp615-measure]: WP6.15, 29 November 2026: the Outcome of item 3 in
    `records/plans/phase-6/wp6.15-the-iterative-solver.md`, its script and log kept outside the tree, and its
    *Grounding* D3, D4 and D6, measured at `b840708` on NGSolve 6.2.2606.

[^wp616-measure]: WP6.16, 29 November 2026: the Outcome of item 5 in
    `records/plans/phase-6/wp6.16-ver-17-on-a-3d-mesh.md`, the prototype `a63c036` on the branch
    `prototype/wp6.16-flow-3d`, measured on NGSolve 6.2.2606.

[^wp614-measure]: WP6.14, 29 November 2026: the Outcome of item 2 in
    `records/plans/phase-6/wp6.14-the-pores-3d-mesh.md`, its script and log kept outside the tree.

---

<!-- bibliography-refs:start -->
[boffi2013]: ../../docs/reference/bibliography.md#boffi2013
[rehor2024]: ../../docs/reference/bibliography.md#rehor2024
<!-- bibliography-refs:end -->
