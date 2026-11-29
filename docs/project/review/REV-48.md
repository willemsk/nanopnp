---
id: REV-48
title: The 2WCD walk test copies its constants
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-48 — The 2WCD walk test copies its constants

*Area:* verification. *Severity:* low. *Found:* PR #67 (WP33), review finding 13.

**Measured.** `test_exclusion_2wcd_walk.py` copies constants from `test_exclusion_2wcd.py`, which
can drift apart.

**Resolved.** WP42 D13: consolidated `exclusion_2wcd` fixture in `tests/conftest.py`.
