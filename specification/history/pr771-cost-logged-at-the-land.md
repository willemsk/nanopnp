---
type: Ruling Record
title: "8.2 p771: The work's cost logged at the land, agreed 7 December 2026"
description: "Records the author's ruling at the chore of pull request 771: the cost and reading measures are logged by the land, one line per push in a log of the branch, and summed by the ship alone; no report, pause, prompt or hand-off note carries them, and the 10,000-word reading limit is logged, not policed."
---

#### 8.2 p771: The work's cost logged at the land, agreed 7 December 2026

The author's ruling on 7 December 2026, given at `/np-chore` on branch
`claude/agent-effort-reporting-noise-tlmpi0`. The author's statement: since `/np-carry`, sessions
reported agent effort and the words they read at every step, and passed the lines to helpers in their
prompts, which the author judged noise in the main session's context and the implementers'. The
chain was §8.4.5's line at the end of every level's report, `/np-carry`'s §5, which ran `usage.py`
after each hand-back and passed its lines to the next helper, the hand-off note's **Measured**, which
carried them on, and AZ17's rule that a helper make its first change with an edit tool so that the
reading count ends. Asked where the log is written, what becomes of the reading limit and where the
cost is still shown, the author took the recommended option of each.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p771-1 | **The land logs the cost; only the ship reads it.** `just land` runs `usage.py --log` before the push gate, which appends the whole measure of the session `$CLAUDE_CODE_SESSION_ID` names and each window's reading as one JSON line to that session's file, `.claude/measures/<branch>/<session>.jsonl`, and commits it as `chore: log the measures`, amending a head that is such a commit not yet pushed. At the ship, `usage.py --summary` sums the log, each session's last line being its total and the running session's measure taking the place of its own, into the pull request's **Measured** and the plan's Outcome, and names each first window of `/np-implement` over the 10,000-word limit. No report, pause, helper prompt or hand-off note carries a `usage.py` line, and no rule shapes an agent's work to the count | One small commit per land, in files no two sessions share, so that no rebase conflicts on them; a land of a session with no transcript logs nothing, and a failed log does not stop the push. An over-limit window is seen at the ship, not mid-package. AM11's line per level and AZ17's edit-tool instruction are superseded; the count itself, AZ9, stands, and a window whose first change a shell command makes is counted too high | §8.4.4; §8.4.5: at this chore |
