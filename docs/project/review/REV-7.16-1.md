---
id: REV-7.16-1
title: Reducing 2WCD's density map to (r, z) is over the speed-up's 5 % limit after the fixes
area: performance
severity: low
status: deferred
ruling: 'WP7.16''s D2 and D3: a cost still over its limit after the fixes is carried with its timings (RUL-7.16-1); the close, WP7.17, places it; RUL-7.17-4: deferred to the next package that touches stage 3'
---

# REV-7.16-1: Reducing 2WCD's density map to (r, z) is over the speed-up's 5 % limit after the fixes

Found by WP7.16's item 7 ([its plan](../../plans/phase-7/wp7.16-the-speed-up.md)). `symmetry/reduce.py:reduce_map`, one
of REV-171's seven costs, is timed on example 06's walk of 2WCD, four cores, no thread variable set:

| Run | Commit | `reduce_map` | The walk | Share | Limit |
|---|---|---|---|---|---|
| Before the fixes (item 2) | `8144195` | 7.78 s | 179.6 s | 4.3 % | 5 %, a cost under 1 s never over |
| After the fixes (item 7) | `7af3df0` | 10.49 s | 174.3 s | 6.0 % | 5 %, a cost under 1 s never over |

No commit between the two runs changed `symmetry/`; the walk's other parts moved (the union density 15.65 s to 5.69 s,
the solve 93.8 s to 70.2 s). The rise of 2.7 s is the machine's variance between two runs of the same code, or a
cost the record cannot place; either way the share sits at the limit and went over it in the run that judges.

The function multiplies one harmonic at a time: per slab of z planes, one sparse product for the mean, two for the
moments and one per resolved Cₙ harmonic, each over the slab's float64 copy, after a cubic-spline detrend of every
plane (REV-171's "multiplies one harmonic at a time").

*Recommendation:* the next package that touches stage 3 times `reduce_map` alone on 2WCD's map, three runs, and
batches the harmonics into one sparse product over a stacked right-hand side where the time holds above 5 %.

**Deferred** at WP7.17's item 6 (RUL-7.17-4): to the next package that touches stage 3, as its reviewer recommends.
