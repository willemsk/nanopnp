---
id: REV-7.16-2
title: Stage 2's deposit holds one slab per thread, so its peak memory grows with the core count
area: performance
severity: low
status: fixed
ruling: 'found by the review of pull request 746, [wp7.16](../../code_reviews/wp7.16.md), finding 2; RUL-7.16-3 (the pinned count or every core); the author chose the map''s own size as the budget'
---

# REV-7.16-2: Stage 2's deposit holds one slab per thread, so its peak memory grows with the core count

Found by the hunt of WP7.16's review ([wp7.16](../../code_reviews/wp7.16.md), finding 2). `density/stage.py` and
`density/union.py:deposit` run `min(workers, slabs)` slabs at once, each holding about 110 to 150 MB (its `mean` and
`total` of `SLAB_CELLS` float64, `expm1`'s temporary, a `bincount` and the batch temporaries). On 2WCD that is about
0.5 GB on four cores against 0.13 GB serial; a 600 x 600 x 800 grid on a 64-core host would hold about 8 GB beside a
1.15 GB map. Confirmed by reading, not measured. The plan's "memory stays flat" holds for the frame count only. The
guide's *Threads and cost* now says that the peak grows with the count.

A cap replaces item 5's rule, "the pinned count or every core", with a budget the author must choose. Thinner slabs per
thread are no option: slab thickness moves the map at 10^-14 (`test_ver49_slab_thickness_does_not_change_the_map`), so
the map would depend on the machine.

*Recommendation:* at the close or the next package that touches stage 2, cap the threads at
`max(1, budget // slab_bytes)` with the budget set to the map's own size, so the deposit never holds more than the map it
writes, and measure stage 2's peak on 2WCD at 1 and 4 threads.

**Fixed** at WP7.16's ship, the author pulling it in with the map-size budget, in `fix: cap stage 2's deposit threads
at the map's size`. `deposit` runs `deposit_threads(workers, slabs=, map_bytes=, slab_cells=, batch_terms=)` threads:
`min(workers, slabs, max(1, map_bytes // (slab_cells * SLAB_BYTES_PER_CELL + batch_terms * BATCH_BYTES_PER_TERM)))`,
the budget the map's own `nbytes`, so beyond one slab the slabs held at once take no more memory than the map they
write. `SLAB_BYTES_PER_CELL = 24` counts `mean`, `total` and a `bincount` or `expm1`'s temporary, float64 each;
`BATCH_BYTES_PER_TERM = 32` counts a batch of `batch_terms` terms, the larger of `BATCH_TERMS` and the largest atom's
stencil, since a batch takes at least one atom: a fixed cost of about 32 MB a slab whatever its cells at 0.05 nm,
where a stencil holds about 19,000 terms. The medium review of the fix found that a first form, 32 B a cell, counted
the batch as 8 B a cell, which holds only for a slab of `SLAB_CELLS` cells: at n of about 1415 to 2000 nodes a slab
falls to about half of them, and the slabs held at once could exceed the map by up to about 25 %. The slab's real cost
replaced it. Its review found that a batch of `BATCH_TERMS` terms undercounts a stencil larger than it, below about
0.013 nm or in the tier-1 tests, so the batch counts the larger of the two. Slab thickness is unchanged, and the map
does not depend on the count.

Measured on 2WCD's captured stage-2 inputs (one frame, grid 317 x 275 x 275 at 0.05 nm, seven slabs of 52 planes,
3,932,500 cells each; map 91.5 MiB float32), `deposit` alone in a fresh process on the four-core container, peak by
`tracemalloc` and by `ru_maxrss` less the process's size before the call:

| | 1 thread | 4 threads |
|---|---|---|
| Before the cap, `tracemalloc` peak | 211.5 MiB | 537.7 MiB |
| Before the cap, `ru_maxrss` rise | 212.7 MiB | 488.0 to 514.8 MiB |
| Before the cap, time | 8.8 to 9.0 s | 4.3 to 4.8 s |
| After the cap, `tracemalloc` peak | 211.5 MiB | 211.5 MiB |
| After the cap, `ru_maxrss` rise | 213.4 to 213.9 MiB | 212.7 to 213.3 MiB |
| After the cap, time | 8.2 to 9.3 s | 8.2 to 9.0 s |

One slab's working set is 211.5 - 91.5 = 120 MiB, 32.0 B a cell, which sets the constant. The maps of all four runs
are `np.array_equal`. numpy releases the GIL in its loops, so the threads do run at once; `tracemalloc` sees numpy's
allocations but may undercount memory a library allocates outside Python's hooks, which is why `ru_maxrss` is given
beside it, and the two agree within 5 %.

The cap leaves 2WCD on **one** thread: its float32 map, 4 B a cell, is smaller than one slab, 32 B a cell, so a map
takes a second thread only from 16 slabs, about 63 million cells. Stage 2 on 2WCD gives up the four-thread speed-up
(about 9 s against 4.5 s). A 600 x 600 x 800 grid, 1.15 GB, takes 9 threads, about 1.1 GB of slabs.
`test_ver49_the_deposit_holds_no_more_slab_memory_than_its_map` holds the pool to the budget and the map to the serial
one; the threaded test now asserts that it ran on four threads.
