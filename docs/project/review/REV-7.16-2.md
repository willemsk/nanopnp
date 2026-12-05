---
id: REV-7.16-2
title: Stage 2's deposit holds one slab per thread, so its peak memory grows with the core count
area: performance
severity: low
status: open
ruling: 'found by the review of pull request 746, [wp7.16](../../code_reviews/wp7.16.md), finding 2; RUL-7.16-3 (the pinned count or every core); the budget is the author''s to choose'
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
