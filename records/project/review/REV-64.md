---
id: REV-64
title: A sweep's plan-time NUM-34 gate skips generated meshes
area: verification
severity: low
status: fixed
ruling: 'RUL-12.04-4; fixed in WP12.04; §8.2.9 I3; §8.2.46 AV5; §8.2.49 AY2; §8.2.51 BA5: Phase 12, the validation runs: WP12.04 (RUL-P12.1-8)'
---

# REV-64 — A sweep's plan-time NUM-34 gate skips generated meshes

*Area:* verification. *Severity:* low. *Found:* PR #42 (WP21); verified open at `5559c7e`.

**Measured.** `sweep/plan.py` skips a generated mesh, which does not exist until the member's stage
6, so a NUM-34 violation on one surfaces at the member's solve rather than in seconds at plan time.

**Deferred.** Phase 6, with the envelope sweeps (§8.2.9 I3). The violation is loud, at the member's solve.

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *the validation runs*, with the envelope sweeps.

**Placed** (§8.2.49 AY2, 22 November 2026): Phase 11, the validation runs.

**Placed** (§8.2.51 BA5, 23 November 2026): Phase 12, the validation runs.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, whose plan runs the sweeps on generated meshes.

**Fixed** (WP12.04, 2 January 2027). A plan that has a store builds each distinct generated mesh once, into that store,
and gates its wall distance before any solve. A mesh whose outline is still to be drawn from a structure, and one that
cannot be made, are left to their points and counted (§5.3.4; VER-162).
