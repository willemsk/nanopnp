---
id: REV-12.01-3
title: "A registered flow model that cannot take log concentrations is refused at its defaults"
area: numerics
severity: medium
status: open
ruling: 'none; finding 5 of the code review of WP12.01, 30 December 2026, left to the author'
---

# REV-12.01-3: a refusal over a key that the case never set

*Area:* numerics. *Severity:* medium. *Found:* [the review of WP12.01's build](../../code_reviews/wp12.01-2.md),
finding 5.

A registered model that solves the flow and whose declaration does not honour `numerics.log_variables: true` is refused
at its defaults, with a message about a key that the case never set (`pipeline/checks/unknowns.py`, `case_unknowns`;
NUM-02; RUL-12.01-7). No shipped model is affected, and the refusal is loud.

RUL-12.01-7 gives third-order ions to a case that refuses logarithms, for two settings that the author was told of. A
model that cannot take them is a third kind, which no ruling holds. At third order its unset orders would also have to
leave the case's hash, which `io` cannot decide, because it does not know the registry.

*Recommendation:* take the concentrations at second order for such a model, which is what it solved before WP12.01,
record the deviation, and say so in NUM-02's NOTE.
