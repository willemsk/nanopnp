---
id: REV-75
title: The two defaults modules duplicate the specs' defaults
area: coupling
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-75 — The two defaults modules duplicate the specs' defaults

*Area:* coupling. *Severity:* low. *Found:* PR #91 (WP42 review pass).

**Measured.** `mesh/defaults.py` and `numerics/defaults.py` hold 18 constants, 16 read only by `test_defaults.py`: a third copy beside the pydantic specs and `io/defaults._VALIDATED_DEFAULTS`, kept in step by a parity test alone.

**Fixed.** The author ruled the test-only constants go (WP42, "Delete test-only constants"): `mesh/defaults.py` keeps the five the CLI and `CylindricalPoreGeometry` read and `numerics/defaults.py` the two `NewtonSettings` reads; `test_defaults.py` now holds the case schema's defaults equal to `_VALIDATED_DEFAULTS` directly. The plan's D16 row and Outcome no longer state the drifted values.
