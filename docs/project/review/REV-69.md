---
id: REV-69
title: VER-67 defers its refusal texts to a plan
area: verification
severity: low
status: fixed
ruling: '[WP40](../../plans/phase-4/wp40-stale-refusals.md)'
---

# REV-69 — VER-67 defers its refusal texts to a plan

*Area:* verification. *Severity:* low. *Found:* PR #86 (WP40), the `/wp-ship` review at `bccf29f`.

**Measured.** The VER-67 row points to "WP40 Design §1" for the exact refusal texts. `docs/plans/`
is planning, not requirements, and the texts are repeated in code, tests, the plan and the
changelog, so archiving the plan leaves the row undefined.

**Fixed.** The author ruled the rule goes in the row: VER-67 states that a refusal names its
requirement and the release that schedules it or that none does, and no longer cites the plan.
