# WP6.15 hand-off

**Step.** Implement, first helper: items 1 and 2 committed; item 3's measure is handed back as a `RUN`.

**Done.**

- `3a14a07` feat: NUM-22's split-preconditioned GMRES and the solver seam (item 1).
- `fad00e2` test: NUM-22's split reproduces the direct solve to convergence in 2D (item 2).
- `89210e1` perf: build NUM-22's smoothing blocks with numpy (item 1's tables, 0.73 s to 0.15 s on the middle pore).
- This commit: the hand-off and item 2's tick.

**Measured.**

- Small 3D pore, 14,691 unknowns, one cold step of three fields: 26 GMRES iterations; per-field difference from
  the direct step on D4's measure 2.4 × 10⁻¹⁰, 6.5 × 10⁻¹¹, 6.4 × 10⁻¹¹; step 0.36 s (direct 0.63 s); peak
  175 MiB (direct 314 MiB); tables 0.023 s.
- 2D, Newton iterations under both solvers and GMRES iterations a step: VER-17 at `R` 50, 5,618 unknowns, 5 and
  28 to 33, states within 1.7 × 10⁻¹⁶; charged pore under `pnp`, 8,304, 11 and 23 to 25, 3.7 × 10⁻¹⁶; under
  `pnp-ns`, 14,110, 11 and 41 to 44, 1.0 × 10⁻¹⁵; with the constraint, 14,111, 11 and 41 to 44, 1.0 × 10⁻¹⁵.
- `tests/tier2/test_iterative_solve_2d.py` takes 15 s; `tests/tier1/test_iterative_solver.py` 2 s.

**Decided.**

- The Tier 2 file is `tests/tier2/test_iterative_solve_2d.py`, not the plan's name: pytest refuses two test
  modules of one basename in package-less directories. The plan is corrected, with an Outcome on item 2.
- Without a velocity, the first stage's smoother takes `CreateSmoothingBlocks`' table as it is; with one, each
  row is split by numpy masks. `Table.NumPy()` rows view the table's memory: the table is held and rows copied.
- The branch is still 10 commits behind `main` (none in `src/`); not rebased.

**Open.** None.

**Next.** The helper after the `RUN`:

1. Read the log `/home/user/nanopnp/.git/wp6.15/measure.log`: a `machine` line, then one JSON line per child
   (`direct` then three `iterative`) and a `rung` line with `met`; rungs `10` and `8` follow only on a miss. The
   script is `/home/user/nanopnp/.git/wp6.15/measure.py`.
2. Write item 3's Outcome in `docs/plans/phase-6/wp6.15-the-iterative-solver.md`, under item 3: each child's
   row (unknowns, assembly, tables, solve, step, iterations, peak from `max(maxrss_end_kib, sampled_peak_kib)`,
   the three differences), the machine, NGSolve's version, "no stabilisation, one thread", and the verdict
   against D6, in one commit; tick item 3 with that commit's sha in item 4's first commit. Item 2 is ticked here.
3. If `met` is true at `12`, go on to item 4 (the records). On a miss, hand back `ASK` as the plan's
   *Implementation details*, item 3, says; a difference over 10⁻⁸ is investigated first.
