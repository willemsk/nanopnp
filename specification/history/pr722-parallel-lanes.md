---
type: Ruling Record
title: "8.2 p722: Parallel lanes of a build, agreed 4 December 2026"
description: "Records the author's rulings at the chore of pull request 722: a work package's build, and a chore that changes code or tests, may run in parallel lanes where the author chose it before planning; a split is made only where it saves at least 30 minutes and a quarter of the build; and at most two lanes run at once."
---

#### 8.2 p722: Parallel lanes of a build, agreed 4 December 2026

The author's statement on 4 December 2026, given to `/np-chore` on branch
`claude/admiring-faraday-rtz2ui`, in the author's words: "I would like explore if we can add
parallel-agent task implementation to `/np-chore` (or `/np-implement` as well if possible). It the
planner would then have to identify which tasks can be executed in parallel (in dedicated work trees)
and how then have to be merged. Parallel execution should be a choice asked of the user before
planning starts (much like the model choice now), and the planner should also evaluate if it can be
done at all, and if it would result in significant time gains." The chore first probed an agent in
its own worktree (`knowledge/07-software-stack/an-agent-in-its-own-worktree.md`), then put three
questions to the author with `AskUserQuestion`; the author took each recommended option. The
mechanics, a worker per lane in a worktree, the join by cherry-pick in the plan's order and the
`LANES` hand-back, were decided by the chore.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p722-1 | **Parallel lanes are offered for a work package's build and for a chore that changes code or tests.** The author chose "Packages and code chores" over packages only, chores only, or recording the findings alone. Every build ran its items one after another | `/np-plan wp` and `/np-carry` ask, beside the planning model, whether the build runs in lanes where they pay; `/np-chore` asks before its change where it will touch `src/` or `tests/`. On that answer the planner, or the chore's session, judges whether the items split and whether the split pays, and writes a `Lanes` row either way. Each lane goes to an `np-builder` in its own worktree; the join cherry-picks the lanes in order, ticks them and lands; under `/np-carry` a builder hands back `LANES` | §8.4.4; `.claude/workflow/lanes.md`, `helper.md`; `np-plan`'s `SKILL.md`, `wp.md` and `review.md`; `np-implement/wp.md`; `/np-carry`; `/np-chore`; `np-builder`, in this commit; §8.4.5's helper bullet, at the chore's review |
| RUL-p722-2 | **A split is made only where its estimate saves at least 30 minutes and at least a quarter of the serial build.** The author chose it over 15 minutes, or any gain. The estimates of agent time carry about 30 % error, while the join and its conflict risk are certain | The estimate takes each item's time from measured comparable packages, each commit gate at about 4 minutes alone and 7 while the other lane's runs, plus about 5 minutes for the workers' start and 10 for the join. Below the threshold the build is serial, and the plan says so with both estimates | §8.4.4; `.claude/workflow/lanes.md`, *Does it pay*, in this commit |
| RUL-p722-3 | **At most two lanes run at once.** The author chose two over three, or a count the planner picks. On the 4-core cloud host the commit gate took 233 s alone and 383 s and 409 s with two at once | A third group of independent items waits for the join and runs serially after it | §8.4.4; `.claude/workflow/lanes.md`, *Can it be split*, in this commit |
