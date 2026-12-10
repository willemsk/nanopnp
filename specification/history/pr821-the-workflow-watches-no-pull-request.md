---
type: Ruling Record
title: "8.2 p821: The workflow watches no pull request, agreed 10 December 2026"
description: "Records the author's ruling at the chore of pull request 821: no session subscribes to a pull request's activity or schedules a check-in; a session that waits on one ends its turn, and the author says when CI has run, when to check, or that it merged."
---

#### 8.2 p821: The workflow watches no pull request, agreed 10 December 2026

The author's ruling on 10 December 2026, given in the session of `/np-chore` on branch
`claude/eager-euler-u9hzy8`, whose statement was a structural pass over the workflow's Markdown. The
author's words: "Can you also remove any watching of the PRs? I will notify manually on CI status
and merges, or tell you when to check."

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p821-1 | **The workflow watches no pull request.** A session subscribed to its pull request's activity (`subscribe_pr_activity`) and scheduled fallback check-ins, the steward's at 1, 2, 4, 8, 12 and 24 hours; `/np-carry`'s main session held the subscription and the check-in and acted on the events RUL-p808-3 and RUL-p808-4 let through | No session subscribes to a pull request or schedules a check-in, and none asks whether to. A session that waits on CI or a merge says so and ends its turn; the author says when CI has run, when to check, or that the pull request merged, and the session reads the live state then. `/np-ship` stops after the review's land and after each fix's land or rerun, and at its report; `/np-carry`'s `WAIT` tells the author and ends the turn, and its plan's and ship's `DONE` wait on the author's word of the merge; the steward loses its fallback schedule; `/np-chore` asks nothing at its end. What a session reads on the pull request keeps the two doors' rule: only the owner's comment, review or edit of their own is the author's word | §8.4.4; `/np-carry` §4; `helper.md`; `np-ship/wp.md` §§0, 4 to 6; the steward; `np-chore` step 9, at this chore. Amends RUL-p808-3 and RUL-p808-4 as to events: their rule of whose word counts stands for what a session reads |
