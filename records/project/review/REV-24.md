---
id: REV-24
title: Sampler construction may still be duplicated
area: process
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-24 — Sampler construction may still be duplicated

*Area:* process. *Severity:* low. *Found:* PR #13 (Phase 0 consolidation); not re-measured.

**Measured.** The per-point sampler rebuild was fixed by `FieldSampler.shared`; whether the
SI-expression building is still duplicated was not checked.

**Resolved.** WP46 item 10: measured on the cylindrical-pore case (`tests/conftest.py` `CYLINDRICAL_PORE_CASE`, epnp-ns, Na+/Cl-, 0.1 M, stabilisation as the case sets it): a run of ten solves of the continuation ladder builds the SI concentration expressions ten times, once per solve and once for both gates, against 36 Newton iterates and 46 positivity checks. The count per field per iterate is zero, below one, so nothing is removed; `tests/tier1/test_gate_builds.py` holds it.
