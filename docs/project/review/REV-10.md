---
id: REV-10
title: The prose rule let a ruling or a report heading change without VER-63
area: verification
severity: medium
status: fixed
ruling: '[WP37](../../plans/phase-4/wp37-cycle-cuts-exit-codes-backend-guard.md)'
---

# REV-10 — The prose rule let a ruling or a report heading change without VER-63

*Area:* verification. *Severity:* medium. *Found:* PR #77 (WP35), *Deliberately not done*.

**Measured.** `.github/scripts/prose-only.sh` counted `SPECIFICATION.md` and the report pages as
prose, so a commit deleting a §8.2 row a ruling cites, or renaming a finding's heading, ran ruff
alone in the commit hook.

**Resolved.** The script treats `SPECIFICATION.md`, `docs/project/modularity.md` and
`docs/project/review-items.md` as read by tests, and `test_workflow_hooks.py` asserts each.
