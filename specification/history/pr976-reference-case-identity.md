---
type: Ruling Record
title: "8.2 p976: What a reference case is, agreed 22 December 2026"
description: "Records the author's ruling at the chore of pull request 976: the identity of a golden's case names the sizes of an idealised pore and leaves out the revision of this program's solver."
---

#### 8.2 p976: What a reference case is, agreed 22 December 2026

The second codebase review ([pr973](../../records/code_reviews/pr973.md), CR-40 and CR-42) found that two idealised pores of
different size shared one case identity, and that raising the solve's `algorithm_revision` gave every golden another
one. The session put the choice in one `AskUserQuestion` call, its recommendation first, with the choice that pull
request 974 records. No golden existed on that day.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p976-1 *Extended by RUL-p979-2.* | **The identity of a golden's case names the sizes of an idealised pore, and leaves out the revision of this program's solver** (*the recommendation*), over leaving out the revision alone and over changing neither | Amends E3 of §8.2.5, which left every case without a deposited charge as it was. The hashes of the five frozen cases move once. No solve key and no stored run changes | VAL-03; in this pull request |
