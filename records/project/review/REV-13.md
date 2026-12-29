---
id: REV-13
title: Example 06's key test cannot see a stage-7 key change
area: verification
severity: medium
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-13 — Example 06's key test cannot see a stage-7 key change

*Area:* verification. *Severity:* medium. *Found:* PR #72 (WP34), review findings not acted on.

**Measured.** The check that every key of example 06 is unchanged does not cover stage 7, so a
change to the charge stage's key would pass it.

**Resolved.** WP42 D11: stage-7 keys of Example 06 pinned in `test_validation_identity.py` before and after `case_identity`.
