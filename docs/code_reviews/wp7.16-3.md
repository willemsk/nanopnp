# Code review wp7.16-3: the deposit's slab cost per cell and per batch term (REV-7.16-2)

2026-12-05 · PR #746 on branch `ccr-e8158450-vd5u3u`, head `6f7157f` on base `2dd70f3` · scope: the builder's fix of
wp7.16-2's finding 2 alone, `git diff 2dd70f3 6f7157f` (4 files, §8.2.58 BH1), against REV-7.16-2, VER-49 and §8.2.13
N1 · reviewer: `np-reviewer`, Opus 5.5 at medium effort, no `/code-review` hunt given · status: completed.

Tests run: `tests/tier1/test_density.py -k ver49`, 40 passed, before and after the fix. The commit hook ran Tier 1. No
`gate.sh run`, `--nightly` or `--slow` run, and stage 2 on 2WCD was not re-measured here. Line numbers are from the
reviewed head.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Major | `src/nanopnp/density/union.py:284`, `:388`; `tests/tier1/test_density.py:210`, `:215` | Axis 3 (the budget's derivation) and axis 1 (the test passes for the wrong reason). A batch takes `max(1, BATCH_TERMS // stencil.ox.size)` atoms, so where one atom's stencil holds more than `BATCH_TERMS` terms the batch holds the whole stencil, not `BATCH_TERMS` terms. `slab_bytes` counted `BATCH_TERMS * 32` and undercounted it. At 0.05 nm the largest stencil holds about 19,000 terms, far below 10^6, so production is unaffected down to about 0.013 nm. But both threaded tests patch `BATCH_TERMS` to 10,000 under stencils of 18,829 terms. In `test_ver49_the_deposit_holds_no_more_slab_memory_than_its_map` the real slab is 14,450 × 24 + 18,829 × 32 = 949 kB, and the map 2.05 MB: the asserted pool of 3 holds 2.85 MB, so the test asserted a pool that breaks the property its name states. Confirmed | Fixed (see the commit below): `deposit` passes `batch_terms=max(BATCH_TERMS, largest stencil)` to `deposit_threads`; the cap test derives its budget from the largest stencil and asserts that it exceeds 10,000, so it exercises the case. Its pool is now 2, and the old code's 3 fails it. The pool test keeps its pool of 4, which the true budget, 4, still allows |

The fix commit is `fix: close the review gaps in the deposit's slab cost`, which also holds this report.

## Checked and found true

- **The per-cell cost.** A slab holds float64 `mean` and `total` for its whole life, and then either `bincount`'s
  `counts` (at most the slab's cells) or `expm1(total)`, never both: 24 B a cell.
- **The per-term cost.** With every term kept, `_accumulate` peaks at about 33 B a term: `g` (8), `keep` (1), `index`
  (8), and two float64 temporaries in the `log1p` line or `index - lowest` with `terms` in the `bincount` line (16),
  plus `plane_factors`, about 8 / m B a term. "About 32" is the measured 2WCD figure (120 MiB against 120.5 MiB
  computed), and the gap is under 2 MB a slab, so the constant stands.
- **2WCD.** 3,932,500 × 24 + 10^6 × 32 = 126.4 MB, 120.5 MiB, against a 91.5 MiB map: budget 0, floored to 1, so
  2WCD stays on one thread and the serial branch.
- **The other tests and assertions.** No tolerance moved and no assertion was dropped. `1 < budget < min(64, slabs)`
  still holds (2 < 36), and `np.array_equal` against the serial map is kept in both.
- **The prose.** The comment, `deposit_threads`' docstring ("beyond one, their slabs fit in `map_bytes`") and
  REV-7.16-2 ("beyond one slab") agree with the code. `docs/guide/running.md:94` still says "never"; the ship's record
  commit rewords it.
