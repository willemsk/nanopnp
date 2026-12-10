---
type: Ruling Record
title: "8.2 p817: The carry's foreground helpers and pull requests opened after the land, agreed 10 December 2026"
description: "Records the author's ruling at the chore of pull request 817: /np-carry's main session starts its helpers and agents in the foreground and waits on each land in the same turn, opens a helper's pull request itself once the land has pushed, and ends a wake that needs no work with an empty reply."
---

#### 8.2 p817: The carry's foreground helpers and pull requests opened after the land, agreed 10 December 2026

The author's ruling on 10 December 2026, at the chore on branch `claude/laughing-dirac-d62imc`. An
analysis of the WP8.08 carry's 33 main-session turns found seven turns that the environment's stop
hook forced while a helper ran in the background with edits in the tree, four hand-backs whose land
ran in the background past the turn's end, a plan's and a package's pull request opened by a helper
a minute before the land pushed newer commits (the plan's first CI run was cancelled and reported as
a failure), wake turns that printed a line although §8.4.4 has them end without a word, and a main
session on Opus 5.5 at high effort, where §8.2.56 BF1 names Sonnet 5.5 at medium. Offered the five
fixes, the author's words: "Do it now".

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p817-1 | **The carry's main session keeps its helpers and lands in its turn, and opens a helper's pull request after the land.** `/np-carry` said "in the foreground" but named no setting, and the environment runs an agent in the background unless `run_in_background: false` is passed, and on the cloud host even then at times ([An agent in its own worktree](../../knowledge/07-software-stack/an-agent-in-its-own-worktree.md), *Foreground is not assured*), so the setting narrows the stop hook's extra turns but cannot end them; an agent in its own worktree would, which a later chore weighs; it pointed to the core for the land's wait, and from its fifth hour the main session ended turns on a running land; a helper opened a new pull request before its hand-back, on the head before the land | Every `Agent` call of the main session sets `run_in_background: false`, and the land's foreground wait is written in `/np-carry` itself; the land's own completion notice, once its log is read, ends the turn with an empty reply, as does a wake that starts no work. A helper writes a new pull request's title and body to `.git/np-pr-title` and `.git/np-pr.md`, and the main session opens it once the land has pushed. On another model than Sonnet 5.5, the main session says so in its first reply and goes on | §8.4.4; `/np-carry` §1, §3, §4 and §5; `helper.md`; `np-implement/finish.md`, at this chore |
