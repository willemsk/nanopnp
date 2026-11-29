---
id: REV-59
title: attribute_to_construction raises the wrong error on a lax comparison
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-59 — attribute_to_construction raises the wrong error on a lax comparison

*Area:* interface. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** `validation/geometry.py`'s `attribute_to_construction`, given a `strict=False`
comparison, raises `MissingPlaneError` rather than saying the comparisons do not match. In-repo
callers pass strict comparisons.

**Resolved.** WP46 D6: `attribute_to_construction` raises `GeometryComparisonError` for a comparison leaving a plane outside the tip band uncrossed, before binning.
