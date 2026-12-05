# Code review wp7.16-2: the deposit's thread cap (REV-7.16-2)

2026-12-05 · PR #746 on branch `ccr-e8158450-vd5u3u`, head `32792d4` on base `8667d1a` · scope: the pull-in fix alone,
`git diff 8667d1a 32792d4` (5 files, §8.2.56 BF8), against REV-7.16-2's recommendation and the author's choice of
the map-size budget, VER-49, RUL-7.16-3, QR-07's NOTE on threads and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5
at high effort, no `/code-review` hunt given · status: completed.

Tests run: `tests/tier1/test_density.py -k ver49`, 40 passed, before and after the fix. The commit hook ran Tier 1. No
`gate.sh run`, `--nightly` or `--slow` run, and stage 2 on 2WCD was not re-measured here. Line numbers are from the
reviewed head.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/density/union.py:385`, `docs/guide/running.md:94`, `docs/project/review/REV-7.16-2.md:30` | Axis 1 (§8.4.2's prose). The docstring of `deposit_threads`, the guide and the record said the slabs "never" hold more memory than the map. The floor `max(1, …)` keeps one slab whatever the map's size, and on 2WCD that slab, 120 MiB, outweighs the 91.5 MiB map. The guide said so in its next sentence. Confirmed | Fixed (see the commit below): all three now say "beyond one slab" |
| 2 | Doubt | `src/nanopnp/density/union.py:42`, `:357` | Axis 3 (the budget's derivation). `SLAB_BYTES_PER_CELL = 32` counts the batch as 8 B a cell of a `SLAB_CELLS` slab: about 32 MB fixed, `BATCH_TERMS` terms of about 32 B. `deposit_threads` divides by the actual `slab_cells = planes * n * n`. That falls to about `SLAB_CELLS / 2` where `n * n` lies just above `SLAB_CELLS / 2` (n from about 1415 to 2000 nodes, 71 to 100 nm across at 0.05 nm). The fixed batch then costs up to 16 B a cell, so the slabs held can exceed the map by up to about a quarter. On 2WCD's slab, 3,932,500 cells, the two forms agree: 24 B a cell plus 32 MB is 120.5 MiB, against 120 MiB measured. The map does not depend on the count, so no answer is wrong | Left to the author, a `WORKER` item for the ship. *Recommendation:* a divisor `slab_cells * 24 + BATCH_TERMS * 32` names the two costs. The tier-1 tests use slabs of `2 n²` cells, where the fixed batch would dominate, so the change also needs `BATCH_TERMS` set in both threaded tests. Because of that test change it is more than a small edit. Otherwise keep the constant and say in its comment that it holds for slabs near `SLAB_CELLS` |

The fix commit is `fix: close the review gaps in the deposit's thread cap`, which also holds this report.

## Checked and found true

- **The formula.** `deposit_threads` returns `max(1, min(workers, slabs, max(1, map_bytes // (slab_cells * 32))))`,
  as REV-7.16-2 recommended with the map's `nbytes` as the budget. With `workers = 1` or one slab it returns 1, and
  `deposit` takes the serial branch. The pool is sized to the count.
- **The arithmetic in the record.** 120 MiB over 3,932,500 cells is 32.0 B a cell. 317 × 275 × 275 float32 cells are
  91.5 MiB. 52 planes × 275² = 3,932,500. A float32 map takes a second thread from 16 slabs (4 B × cells ≥ 2 × 32 B
  × slab cells), about 63 million cells. A 600 × 600 × 800 grid has 11-plane slabs of 3.96 million cells, and
  1.152 GB / (3.96 M × 32 B) gives 9 threads.
- **The map.** The slabs, their thickness and `work.slab` are unchanged. Each slab writes its own planes, so the map
  does not depend on the count. The new test holds `np.array_equal` against the serial map at the capped count.
- **The tests.** The new test's case has `1 < budget < min(64, slabs)`, and the test asserts it, so the cap binds
  strictly below both the request and the slab count and the check is not vacuous. `_pool_sizes` records the
  `max_workers` of the real executor it builds. The threaded test now asserts a pool of 4, so it cannot pass on the
  serial branch. Both check the deposit, which N1 lists, and the threaded test's name was the package's.
- **The specification.** No clause states stage 2's thread count. QR-07's NOTE and RUL-7.16-3 govern the assembly's
  count, so the cap moves no clause.
- **The prose.** The changelog's times (8.2 to 9.3 s on one thread, 4.3 to 4.8 s and 538 MiB on four) match the
  record's table. REV-7.16-2 is `status: fixed` with its measurements and the author's choice in `ruling`.

## Not assessed

- The peak and time of stage 2 on 2WCD, which the record reports and which were not run again here.
- `docs/plans/phase-7/current.md` lines 18 and 20 and [wp7.16](wp7.16.md) finding 2 still call REV-7.16-2 open. They
  are left on purpose for the ship's record commit.
