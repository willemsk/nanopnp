---
id: REV-60
title: UMFPACK repeats its symbolic analysis every Newton step
area: performance
severity: low
status: deferred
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
