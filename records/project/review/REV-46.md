---
id: REV-46
title: Example 07 is not run at default sizes or on the ensemble
area: verification
severity: low
status: fixed
ruling: 'RUL-P12.1-8; fixed in WP12.04, which solved both'
---

# REV-46 — Example 07 is not run at default sizes or on the ensemble

*Area:* verification. *Severity:* low. *Found:* PR #65 (WP32).

**Measured.** Example 07 runs at reduced mesh sizes on one frame, not at the default sizes or on the
50-frame ensemble.

**Deferred.** Phase 6, with the ensemble legs (§8.2.5 E1; §8.2.9 I3).

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *the validation runs*, with the ensemble legs.

**Placed** (§8.2.49 AY2, 22 November 2026): Phase 11, the validation runs.

**Placed** (§8.2.51 BA5, 23 November 2026): Phase 12, the validation runs.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, ClyA on the program's own outline.

**Fixed** (WP12.04, 2 January 2027). Example 07's own point and its four corners were solved at the default mesh sizes, and
its README gives the differences. The 50-frame ensemble was solved at the default sizes as the recorded leg of VAL-16 and
VAL-17, at 14 points and with both charges (`docs/project/clya-own-outline.json`).
