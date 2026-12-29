---
id: REV-29
title: The cylindrical-pore fixture is copied into four test modules
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-29 — The cylindrical-pore fixture is copied into four test modules

*Area:* verification. *Severity:* low. *Found:* PR #32 (WP15).

**Measured.** Four Tier-1 modules each define the same cylindrical-pore fixture.

**Resolved.** WP42 D13: consolidated `cylindrical_pore_case` fixture in `tests/conftest.py` across Tier-1 test modules.
