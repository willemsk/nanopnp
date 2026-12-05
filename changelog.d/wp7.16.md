WP7.16: the speed-up (QR-07; NUM-21; RUL-7.16-1 to RUL-7.16-5; REV-60, REV-156, REV-171, REV-281, REV-282). The
[plan](../docs/plans/phase-7/wp7.16-the-speed-up.md) records the work.

- **Changed** (numerics): a solve builds its equations on every core unless `--threads`, a sweep's worker or the
  workbench pins a count, and holds the linear algebra under the direct solver to one thread meanwhile. The direct
  solver keeps its factorisation between the Newton steps of a rung and refreshes its values. Session 03's tube of
  16,562 cells solves in 150.9 s where it took 240.4 s; the quick-start example's solve in about 1.7 s where it took
  3.2 s. No stored key or pinned number moved.
- **Changed** (specification): QR-07 promises the whole solve of a million unknowns within 2,000 s and 9.6 GiB on the
  development container, four cores, measured at 1,570 s and 8.7 GiB and measured again at each phase's close.
  NUM-21's NOTE and ADR-001 give PARDISO's measure on the same solve: 0.54 times UMFPACK's time at 1.26 times its
  peak, the quantities equal to 3 × 10⁻¹³. It stays an option a user registers.
- **Changed** (dependencies): threadpoolctl 3.8.0 (BSD-3, pure Python) is a runtime dependency.
- **Changed** (density): the union density deposits its slabs on every core, on no more threads than the map's own
  size pays for at about 120 MiB a slab, and gathers fewer factors per term, the map bit-identical. 2WCD's map, 92 MiB,
  is deposited on one thread: 8.2 to 9.3 s at a peak of 212 MiB, where four threads took 4.3 to 4.8 s and 538 MiB
  (15.7 s before this package, 5.7 s on four threads in `docs/project/speed-up.json`).
- **Added** (validation): `python -m nanopnp.validation.speedup`, the timed harness with its registered limits, and its
  record `docs/project/speed-up.json`. Reducing 2WCD's map to (r, z) is over its limit and carried as REV-7.16-1.
