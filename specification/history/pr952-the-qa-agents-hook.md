---
type: Ruling Record
title: "8.2 p952: The QA agent's hook where it cannot start, agreed 21 December 2026"
description: "Records the author's ruling at the chore of pull request 952: where Claude Code cannot start the QA agent's guard at all, as on Windows without Git Bash, the tool call goes on under the session's own permissions, so that the hook, which starts on every call of every session, never locks a session out."
---

#### 8.2 p952: The QA agent's hook where it cannot start, agreed 21 December 2026

RUL-p941-3 has the Claude Code hook that guards the QA agent fail closed on its own. Claude Code skipped the hook in the
agent's own file in a cloud session, so the chore put it into the project's settings, where it starts on every tool call
of every session and ends at once for any agent but `np-qa`. The chore's review found that Claude Code on Windows without
Git Bash refuses a call whose hook fails, so that every session there would be locked out. The session put it to the
author in one `AskUserQuestion` call offering a hook whose failure lets the call go on (recommended) and the hook left as
it was, with a review item. The author took the recommendation.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p952-1 | **Where Claude Code cannot start the QA agent's hook at all, the call goes on under the session's own permissions** (*the recommendation*): the hook sets `"onFailure": "continue"`. An exception to RUL-p941-3, which otherwise holds: once the guard starts, each failure of it is a refusal | No session is locked out by the hook on any platform. On such a computer the QA agent's own calls are not vetted, and its driver, which needs the guard's mark, does nothing | ADR-004's NOTE on the front end rebuilt; in this pull request |
