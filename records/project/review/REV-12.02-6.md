---
id: REV-12.02-6
title: "A run's internal checks are listed among its results in developer's words"
area: software
severity: low
status: open
ruling: 'none; older screen, left by the screen review of WP12.02, 31 December 2026'
---

# REV-12.02-6: checks mixed with results in a run's Quantities

*Area:* software. *Severity:* low. *Found:* the screen review of WP12.02.

*two pi included*, *routes checked* and *clamp activations* stand among the results of a run, under names that only a
developer reads (WB-127).

*Recommendation:* a *Checks* group of its own, with plain names.

**Later** (31 December 2026): the author wants the checks moved, "Move but later"
([the verdicts](../../design/reviews/2026-12-31-pore-numbers.md), `checks-among-results`).
