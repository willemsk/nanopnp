---
id: REV-8.18-1
title: Whether a term or an equation may be typed as mathematics
area: physics
severity: low
status: deferred
ruling: 'none; the author''s question of 26 December 2026, kept for the project''s re-plan (RUL-P8.4-13; RUL-8.19-1). Answered for a reaction''s rate law, which a case types as an expression (FR-51); whether any other term may be typed is Phase 13''s round''s (RUL-p1150-20)'
---

# REV-8.18-1: whether a term or an equation may be typed as mathematics

*Area:* physics. *Severity:* low. *Found:* the author asked during WP8.18
([the plan](../../plans/phase-8/wp8.18-the-composers-tool.md)), on 26 December 2026: "Will this tool already allow for
defining differential equations purely via math input, or is that planned elsewhere?" and then "record typed equations
for the re-plan". It is a question for the author at that re-plan, and no ruling that the feature will be built.

**The question.** Should the workbench and the case file take a term, or a whole equation, typed as mathematics? The
composer's tool does not: it composes registered terms alone (RUL-8.18-1). A new term is a Python function that an
installed package registers. The mathematics on *Equations* is that term's display record, written beside the function,
and nanopnp never reads it back.

**What stands in the way.** S3 had the architecture leave room for equations the user writes, and FR-40 keeps that
room; no package is scheduled for it. S3 and [the design document](../../../docs/design/workbench.md)'s *Later tools* say that
it would amend QR-13 and RSK-15. The rule that the shell holds no physics is RSK-15's text today; QR-13's is that each
weak form is expressed once. No test tier could verify a typed term, so every run's manifest would mark it unverified
(FR-45), which refuses nothing.

**What WP8.18 leaves ready.** A composition is a list of names, `physics.terms` in the case file, so a typed term could
be one more name in that list (the plan's D2). No code is built for it.

**Two sizes to weigh.**

- One typed term added to an equation that exists, as a flux of an ion or a force on the fluid. The kernel already takes
  a term's drift and its force density as one statement each (§5.4.4).
- A whole new equation. It also needs its own unknowns, boundary conditions, scaling and solve strategy, which a
  registered model states today (§5.4.3).

*Recommendation:* put the question to the author at the project's re-plan after Phase 8's close, the two sizes
separately.

*Carried* (27 December 2026). Deferred to the project's re-plan under the author's rule for the close (RUL-8.19-1), by
the item's own question: the author asked for it to be recorded for that re-plan (RUL-P8.4-13). The re-plan holds it
next.
