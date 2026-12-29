---
id: REV-07
title: The conservation gate and the Poisson source integrate an areal charge differently
area: numerics
severity: medium
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-07 — The conservation gate and the Poisson source integrate an areal charge differently

*Area:* numerics. *Severity:* medium. *Found:* CODE_REVIEW_002 (PR #44), *Leads not settled*.

**Measured.** The gate integrates the assembled fixed charge with `singular=True` for an areal field
(`charge/fields.py`, `assembled_total_C`), while the Poisson source assembles without it. On a
synthetic alternating field the two differed by 1e-5 to 1e-3 relative. Whether that exceeds QR-03 on
the aliased ClyA table needs that table.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
