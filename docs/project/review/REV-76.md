---
id: REV-76
title: '`ModelDeclaration.unread` paths are not validated against the schema'
area: verification
severity: medium
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-76 — `ModelDeclaration.unread` paths are not validated against the schema

*Area:* verification. *Severity:* medium. *Found:* PR #91 (WP42 review pass).

**Measured.** Neither `_check_unread` nor `register_model` checks that each path in `unread` exists, or has a default; a typo in a model's set makes its refusal never fire, with no error. `_check_unread` also walks all 105 `case_fields` per call rather than the model's own set (VER-71).

**Fixed.** The author ruled the subset test (WP42): `test_ver71_every_unread_path_is_a_schema_leaf` holds every model's `unread` inside the walked leaves, and `test_ver71_the_shipped_models_are_the_ones_the_leaf_tests_cover` holds the registry to `MODELS`. No registration-time check, because `physics` may not import `io` (§5.4.1). A leaf with no schema default (poisson's `electrolyte.concentration_M`) is a leaf and is not refused, as VER-71 already allows. `_check_unread` still walks all 105 leaves per call.
