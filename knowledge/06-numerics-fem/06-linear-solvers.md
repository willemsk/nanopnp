---
type: Numerics
title: 6. Linear solvers
description: "UMFPACK and SuperLU measured at production size, and UMFPACK on the pore's 3D mesh, which NUM-21's NOTEs cite; NUM-21 and NUM-22 state the solver choices."
tags:
- numerics
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier2/test_factorisation_benchmark.py::test_criterion3_superlu_is_a_licence_fallback_not_a_performance_one
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/test_factorisation_benchmark.py::test_criterion3_umfpack_factorises_a_production_sized_problem
  at: '2026-10-16T00:00:00Z'
---

## 6. Linear solvers

NUM-21 states the solver per path, why direct is right in 2D, and the wheel's missing MUMPS; §6.1
and §6.2 below are the measurements its NOTEs cite.

### 6.1 Measured: UMFPACK and SuperLU at production size **[tested: tests/tier2/test_factorisation_benchmark.py::test_criterion3_umfpack_factorises_a_production_sized_problem]** **[tested: tests/tier2/test_factorisation_benchmark.py::test_criterion3_superlu_is_a_licence_fallback_not_a_performance_one]** {#61-measured-umfpack-and-superlu-at-production-size}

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

**Iterative path (held in reserve, required for 3D):** NUM-22. FEniCSx-pctools (arXiv:2402.02523)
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
marks (§8.2.64 BN1).

[^wp614-measure]: WP6.14, 29 November 2026: the Outcome of item 2 in
    `docs/plans/phase-6/wp6.14-the-pores-3d-mesh.md`, its script and log kept outside the tree.

---

