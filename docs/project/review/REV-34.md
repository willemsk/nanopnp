---
id: REV-34
title: Two reference tests duplicate the frozen case
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-34 — Two reference tests duplicate the frozen case

*Area:* verification. *Severity:* low. *Found:* PR #46 (WP22).

**Measured.** `FROZEN_CASE`, `as_yaml` and the D10 figures are copied between the Tier-2 and Tier-3
VAL-05 files.

**Resolved.** WP42 D13: `VAL05_FROZEN_CASE` template, `as_yaml`, `reference_triangles` and `d10_figures` fixtures in `tests/conftest.py`.
