---
id: REV-23
title: The corrections test bounds both ions by one range
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-23 — The corrections test bounds both ions by one range

*Area:* verification. *Severity:* low. *Found:* PR #2 (WP1).

**Measured.** `tests/tier1/test_corrections.py` asserts the monotonic rise of the ratio with ranges
that fit both ions, not per-ion bounds.

**Resolved.** WP42 D12: per-ion Einstein ratios (Na⁺ and Cl⁻) pinned within 1e-3 in `test_corrections.py`.
