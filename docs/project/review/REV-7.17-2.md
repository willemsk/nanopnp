---
id: REV-7.17-2
title: On 24 cores the union density's deposit and the plan's corrections are over the speed-up's 5 % limit
area: performance
severity: low
status: deferred
ruling: 'found at WP7.17''s item 7, where criterion 10 of the Phase 7 plan has each cost over its threshold fixed or carried (RUL-7.16-1); deferred to the next package that touches stage 3, by the author at the ship'
---

# REV-7.17-2: On 24 cores the union density's deposit and the plan's corrections are over the speed-up's 5 % limit

Found by WP7.17's item 7 ([its plan](../../plans/phase-7/wp7.17-the-close.md)), which runs
`python -m nanopnp.validation.speedup walks` again for the *End-of-phase report*. The run is on `3b8ca49a` (`c6bece2c`
once landed on `main`), 24 cores (`linux-x86_64/X86_V3`, WSL2), no thread variable set; WP7.16's record,
`docs/project/speed-up.json`, is on four cores of another host. The limit is RUL-7.16-1's: a twentieth of the walk, and
a cost under 1 s is never over.

| Cost | Walk | WP7.16, four cores | Here, 24 cores | Over |
|---|---|---|---|---|
| `union_deposit` | 2WCD (example 06) | 5.69 s, 3.3 % of 174.3 s | 14.55 s, 10.2 % of 143.1 s | yes |
| `corrections` | the reference sweep's plan | 3.96 s, 3.9 % of 101.2 s | 4.78 s, 5.1 % of 93.8 s | yes |
| `reduce_map` | 2WCD | 10.49 s, 6.0 % (REV-7.16-1) | 6.67 s, 4.7 % | no |
| `locate` | 2WCD | 1.65 s, 0.9 % | 1.14 s, 0.8 % | no |

The deposit's absolute time rose 2.6-fold on the larger host while the walk's solve fell from 70.2 s to 42.7 s.
`density/union.py:deposit` runs its slabs of z planes on `min(workers, slabs, budget)` threads, seven here, the slab
count. A slab's work is elementwise NumPy, `exp`, `log1p` and `bincount`, with no BLAS call, so its threads overlap
only where NumPy releases the GIL, and seven of them may contend for it or for memory bandwidth where four did not.
That is a reading of the code, not a measurement. The `corrections` share sits at
the limit, as `reduce_map`'s did at WP7.16: the two runs differ by the host's variance or by a cost the record
cannot place.

*Recommendation:* the package that takes REV-7.16-1, the next to touch stage 3, times `deposit` alone on 2WCD's
captured inputs on this host at 1, 2, 4 and 7 threads, three runs each, and caps `deposit_threads` at the count
that times best where more threads cost more. `corrections` is timed again in the same
run; a share that crosses 5 % between two runs of the same code is reported with both runs, not fixed.

**Deferred** at the ship of Phase 7 (the author's answer, as its reviewer recommends): to the next package that
touches stage 3, with REV-7.16-1.
