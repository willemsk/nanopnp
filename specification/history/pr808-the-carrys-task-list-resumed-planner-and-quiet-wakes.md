---
type: Ruling Record
title: "8.2 p808: The carry's task list, a resumed planner and quiet wakes, agreed 9 December 2026"
description: "Records the author's rulings at the chore of pull request 808: /np-carry's main session keeps the task list; a plan helper whose questions the author answers within 4 minutes is resumed with its context; and a session waiting on a pull request ends its turn without a word on any wake but the merge, the owner's new comment or review, and at the ship a CI result or the check-in."
---

#### 8.2 p808: The carry's task list, a resumed planner and quiet wakes, agreed 9 December 2026

The author's rulings on 9 December 2026, given as the statement of `/np-chore` on branch
`claude/laughing-dirac-d62imc`. The author's words: in an `/np-carry` session "the first builder
makes the task list, which is then not properly trackable by the user (and not sure it can be seen by
any follow-up builders). I would like the main task list to be held by the main carry session. The
subagent is free to make further sub-tasks if it seems it necessary"; "the planning sub-agent should
be allowed to resume planning after the user answers any questions, but only if its context cache is
still warm (5 minutes?), else a new agent is proposed like now"; and "after landing the plan, the
watching is triggered by any comments, and repeatedly prints out the read the doc comment even while
waiting for the merge, which takes up a turn of usage everytime. Can we make it respond to new
comments only and merge of course?" Asked the window's length, the author took "4 minutes
(Recommended)"; asked which wakes act, the author took "Owner, merge, CI; others reported
(Recommended)".

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p808-1 | **`/np-carry`'s main session keeps the task list.** §8.4.4 had a helper keep it, and the first `np-builder`, following `/np-implement`, rebuilt it from the plan, out of the author's sight until a builder ran | The main session creates and keeps one task per stage and per work item, set from each hand-back's stage and the plan's ticks; a helper sets its own items' tasks and may add tasks for steps of its stretch, and creates or deletes no item's task. `/np-implement` run directly keeps its list as before | §8.4.4; §8.4.5; `/np-carry` §4; `helper.md`; `np-implement/wp.md`, at this chore |
| RUL-p808-2 | **A plan helper whose questions are answered within 4 minutes is resumed.** §8.2.56 BF2 resumed no helper: the answers started a fresh `np-planner`, which read the note and the draft again | After an `np-planner`'s `ASK`, the main session notes the hand-back's time and lands it in the background while the author answers; where the answers are in and the land pushed under 240 s after the hand-back, it resumes that planner with `SendMessage`, the answers and the land's line, on its own model, and asks no follow-up model; otherwise a fresh helper starts as RUL-p683-1 says. The window keeps a minute's margin under the helper's 5-minute prompt cache ([26. What a Claude Code helper can do](../../knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md)). The note is still written, for the fresh helper. BF2 stands for every other hand-back | §8.4.4; `/np-carry` §3 and §4; `helper.md`; `np-planner`; `np-plan/wp.md`, at this chore. Amends BF2 |
| RUL-p808-3 | **A wake that needs no work ends the turn without a word.** A subscription delivers every event of its pull request; a waiting carry reported each bot's comment, and each edit of the documentation preview's comment, to the author, a turn each, as §8.2.67 BQ2 had any comment but the owner's reported | While a session waits on a pull request, only the merge, a new comment or review by the owner, and at the ship a CI result or the check-in start work. `subscription.created`, an edited comment, a bot's comment, and a CI result on a plan's pull request end the turn at once, unread and unreported. A new comment or review by another person is still reported with its link and never acted on, and `conflicts.yml`'s comment is still told to the author. The steward's description no longer loads it on every wake | §8.4.4, its two doors; `/np-carry` §4; `np-ship/wp.md` §5; `np-chore` step 9; the steward; `SECURITY.md`, at this chore. Amends BQ2's report of a bot's comment |
