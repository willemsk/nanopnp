---
id: REV-08
title: Newton's update test takes one norm over every field
area: numerics
severity: medium
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-08 — Newton's update test takes one norm over every field

*Area:* numerics. *Severity:* medium. *Found:* CODE_REVIEW_002 (PR #44), *Leads not settled*.

**Measured.** `numerics/newton.py` tests `‖δu‖ / max(‖u‖, reference_norm)` with one ℓ2 norm over all
fields. With `a = 1 nm`, ũ ~ 1e-3, so the velocity and pressure blocks may be only about 1e-3
relatively converged when the test passes. The code matches NUM-16 as written, so this is a question
of the specification, for EOF and hydrodynamic-force accuracy.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
