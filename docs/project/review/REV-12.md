---
id: REV-12
title: No test shows every case leaf changes the forms or is provenance-only
area: verification
severity: medium
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-12 — No test shows every case leaf changes the forms or is provenance-only

*Area:* verification. *Severity:* medium. *Found:* PR #43 (CR-1 to CR-17), a proposed test not
taken.

**Measured.** VER-24 classifies the switches both ways, but no test walks every `CaseDocument` leaf
to show it either changes the assembled forms or is listed as provenance-only, so an inert key can
enter the schema unnoticed.

**Resolved.** WP42 D3–D8: VER-71 classifies 105 case leaves across 7 kinds in `src/nanopnp/validation/case_leaves.py`; `ModelDeclaration.unread` declares and refuses unread leaves; residual probes verify active leaves.
