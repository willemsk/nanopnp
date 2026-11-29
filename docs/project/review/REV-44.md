---
id: REV-44
title: The Stern-layer test re-solves the drawn slab
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-44 — The Stern-layer test re-solves the drawn slab

*Area:* verification. *Severity:* low. *Found:* PR #60 (WP30).

**Measured.** `test_stern_layer.py`'s generated-slab clause re-solves the slab it already drew.

**Resolved.** WP42 D13: `drawn_slab` module-scoped fixture in `tests/tier2/test_stern_layer.py`.
