---
id: REV-60
title: UMFPACK repeats its symbolic analysis every Newton step
area: performance
severity: low
status: fixed
ruling: '§8.2.9 I3; §8.2.46 AV5; §8.2.49 AY3; §8.2.50 AZ6; §8.2.53 BC7: Phase 7''s speed-up, its thresholds registered in its plan'
---

# REV-60 — UMFPACK repeats its symbolic analysis every Newton step

*Area:* performance. *Severity:* low. *Found:* CODE_REVIEW_002 (PR #44), *Leads not settled*.

**Measured.** `numerics/linear.py` redoes the symbolic factorisation on every Newton iteration; the
saving from reusing it is unmeasured.

**Deferred.** Phase 6, measured with the envelope's throughput (§8.2.9 I3).

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *the speed-up*, after the assembly (REV-156).

**Placed** (§8.2.49 AY3, 22 November 2026): Phase 6, the speed-up, its last package before the close.

**Placed** (§8.2.50 AZ6, 22 November 2026): Phase 6's speed-up, with no fixed target. Its plan registers each threshold before it measures, on the code as the restructure leaves it; a cost over its threshold is fixed or carried.

**Placed** (§8.2.53 BC7, 24 November 2026): Phase 7's speed-up, its thresholds registered in its plan.

**Fixed** (WP7.16, 5 December 2026; [WP7.16's plan](../../plans/phase-7/wp7.16-the-speed-up.md), D4 and item 7's Outcome): `UmfpackSolver` keeps its inverse and calls
`Update()` when handed the same matrix and free set again (NUM-21). On REV-156's tube, 16,562 cells, against an inverse
built anew each call: the linear solve 125.4 s against 140.7 s, a saving of 15.3 s, 9.2 % of the solve stage, over the
5 % limit; the peak 1.011 times; the quantities equal. On QR-07's whole solve at 1,000,560 unknowns UMFPACK's held
factorisation is no cheaper than its first (a median of 34.6 s against 37.2 s), and PARDISO's halves (14.7 s against
26 to 29 s); the record is `docs/project/speed-up.json`.
