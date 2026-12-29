---
id: REV-91
title: About 400 tests name their requirement only in a comment
area: documentation
severity: low
status: wontfix
ruling: '§8.2.11 L10; §8.2.46 AV5; §8.2.49 AY2; §8.2.51 BA5: closed at Phase 12''s plan (RUL-P12.1-9)'
---

# REV-91 — About 400 tests name their requirement only in a comment

*Area:* documentation. *Severity:* low. *Found:* WP45.

The strip removed test docstrings. Where a test's requirement identifier lived only there, a one-line comment above the test keeps it; the test name still does not carry it (CLAUDE.md asks tests named for their requirement).

**Deferred** (§8.2.11 L10): renamed in a later package.

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *V&V in CI*, which renames each test in scope for its requirement.

**Placed** (§8.2.49 AY2, 22 November 2026): Phase 11, V&V in CI.

**Placed** (§8.2.51 BA5, 23 November 2026): Phase 12, V&V in CI.

**Ruled** `wontfix` (RUL-P12.1-9, 29 December 2026): the older tests keep their names. On that day 372 of the 3,179 test
functions had a name that does not begin with a requirement. A new test carries its identifier where
`.claude/rules/tests.md` asks for one.
