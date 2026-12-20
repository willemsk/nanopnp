---
type: Ruling Record
title: "8.2 p925: Cited equations in user guides, agreed 20 December 2026"
description: "Records the author's rulings at the chore of pull request 925: a user-facing page may show a model equation where it helps the reader, taken from a specification clause and linked to it, and correction formulas and fitted coefficients are still not copied."
---

#### 8.2 p925: Cited equations in user guides, agreed 20 December 2026

The author's statement on 20 December 2026, given to `/np-chore`, asked to replace the ban on restating model equations in
user-facing documentation with a cited-equation rule, which it called the middle ground the author had chosen that day.
Its reason was that the ban stopped a guide from showing the relation a reader needs to read an output or set a parameter,
such as the reversal potential's in `docs/guide/outputs.md`. The ban had kept one source of truth, because restatements
of ePNP-NS have drifted in sign (`knowledge/01-physics-epnpns/08-errata-in-the-source-with-the-arithmetic.md`), and the
new rule keeps that protection: the specification stays the only authority, and every equation in a user document points
to the clause it comes from, so that a reviewer can check it. Told that pull request 923 had since merged, the author also
allowed this chore to restore the equations that the guides had lost under the ban. The chore's review then found
that the statement settled nothing for the other user-facing pages, and the chore put that one question to the author with
`AskUserQuestion`. The author took the recommendation.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p925-1 | **A user guide, example README or README may show a model equation where it helps the reader use `nanopnp`, with its source.** It comes from a clause of §4 or §6, or one they cite, with the same symbols, signs and conventions; a link next to it leads to that clause in the rendered specification; and it is written in Unicode or a code span. Correction formulas and fitted coefficients are still not copied | The rule in `.claude/rules/user-docs.md` and the `np-docs-audit` skill's check say the same. `docs/guide/outputs.md` and `case-files.md` show the reservoirs' potential difference and the reversal potential again. The model pages are still rendered verbatim, and no math extension is enabled | §8.1, in this pull request |
| RUL-p925-2 | *Added 20 December 2026, at the chore's review.* **The same three conditions hold on every user-facing page.** Asked what should apply to the pages RUL-p925-1 does not name, the author chose "Same three conditions (Recommended)" over "No equations there" and "Leave it unstated" | The permission and the ban on copied correction formulas and fitted coefficients cover every page `.claude/rules/user-docs.md` governs, the front page, Getting started, the reference and examples pages and the notebook READMEs among them | §8.1, in this pull request |
