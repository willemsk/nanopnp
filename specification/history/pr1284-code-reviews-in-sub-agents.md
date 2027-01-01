---
type: Ruling Record
title: "8.2 p1284: Code reviews in Opus sub-agents, and models by scope, agreed 1 January 2027"
description: "Records the author's rulings at the chore of pull request 1284: every /code-review run happens in an Opus 5.6 sub-agent at high effort, the carry's and the ship's sessions run on Sonnet, plans and builds take their model from what the work touches, and a session that another one started asks with the question tool like any other."
---

#### 8.2 p1284: Code reviews in Opus sub-agents, and models by scope, agreed 1 January 2027

The author, on 1 January 2027: "the `/code-reviews` can and should now run in Opus 5.6 high sub-agents." While the
chore was being prepared they added: "when launched by an orchestrator, the np-carry questions are not posed with the
ask user tool, but just in a message. I also would like to remove the question on why a certain model was chosen for
planning. I would also like the recommendation for planning and execution be more fine-grained based on the scope of
the task. Particularly for building sub-agents, Sonnet high may be sufficient in a lot of cases."

The session, which another one had started, first tried the skill: a Sonnet 5.6 session started an Opus 5.6 agent at
high effort that ran `/code-review` on a commit of three files, and both the agent and the skill's fork ran on Opus
(`knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md`). It then put five choices to the author in one
plain message, each with a recommendation, and said that the planning status line would read `as recommended` or
`the author's pick` unless told otherwise. The author answered "Use all recommendations", which also chose one pull
request. The third choice rested on reading the author's words, that the questions "are not posed with the ask user
tool", as the wanted behaviour. Before the merge the author wrote: "I meant that the lack of usage of the ask user
tool was a bug, not the desired behaviour." RUL-p1284-4 holds that.

At the chore's review (finding 15), the author was asked whether parsers, file formats, wide rewrites and new
requirements should be built on Opus in any work, or only in the work of the table's middle row. The review and the
session both recommended any work. The author answered "Only the middle row".

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1284-1 | **Every `/code-review` run happens in a sub-agent on Opus 5.6 at high effort**, a ship's or a chore's hunt and a plan's review alike, which the main session starts. A helper starts none, because the skill runs one layer below the agent that calls it. This amends §8.2.61 BK1's direct call | The hunt is an Opus hunt whatever model the session runs on. Its findings pass through one more agent, and a reply with neither findings nor `none` is a failed run | §8.4.4; §8.4.5; `.claude/workflow/core.md`, *`/code-review` runs*; `np-ship`, `np-chore`, `np-carry` and `np-plan/review.md`; in this pull request |
| RUL-p1284-2 | **`/np-carry`'s main session and a standalone `/np-ship` run on Sonnet 5.6 at high.** Offered that (*the recommendation*: the hunt no longer takes the session's model) and keeping Opus 5.6 at high. Supersedes RUL-p927-6 | These sessions cost less. They still serve the hand-backs and the failed lands, and `np-builder` still writes the fixes | §8.4.5; `.claude/workflow/core.md`, *Models and executors*; `np-carry`, `np-ship` and `np-implement`; in this pull request |
| RUL-p1284-3 | **A plan's review runs at the level `high`**, in place of `medium`. Offered raising it (*the recommendation*: on the trial commit `high` found four things and `medium` one, and the review takes its effort from the level word) and keeping `medium`. The review reports only, and the session that started it writes the report and fixes, as the carry already did | More findings to fix in a plan, at some more cost. A standalone review no longer uses `--fix`. Amends RUL-p855-1's level | §8.4.4; `.claude/skills/np-plan/`; `np-carry/SKILL.md` §4; in this pull request |
| RUL-p1284-4 | **A session that another session started asks with the question tool, as every session does.** Not using it there is a bug. A session that starts another does not tell it otherwise | A child session once held an answer that the author had not given (3 December 2026). The documentation says that a question waits and does not explain that answer, and it has not been tried again | §8.4.4; `.claude/workflow/author.md`; the knowledge note on child sessions; in this pull request |
| RUL-p1284-5 | **A plan and a build take their model from what the work touches.** Physics, numerics, a solver or a tolerance: Fable 5.2 plans and Opus 5.6 builds. A new interface or format, a new area or three open decisions: Opus at `xhigh` plans, and Opus builds parsers, file formats, wide rewrites and specification text, Sonnet 5.6 the rest. Everything else: Opus at high plans and Sonnet builds. A build is judged stretch by stretch, the plan names each stretch's model, and a chore follows the builds' column. The middle row's Opus cases count only in a package or chore that meets that row's description, and specification text means new or rewritten requirement clauses, not the clause that a stretch amends for its own behaviour. Sonnet was left out of planning. Amends RUL-p927-1 and BG6, and supersedes RUL-p927-4 and RUL-p927-8 | Many stretches are built on Sonnet, with `np-reviewer` and the hunt on Opus as the check. No recent record of a whole build on Sonnet exists, so a weaker one would show as more review findings. A plan with no `Builders` row is built on Opus | §8.4.4; §8.4.5; `.claude/workflow/core.md`, *Models by scope*; `.claude/skills/`; `.claude/workflow/lanes.md`; in this pull request |
| RUL-p1284-6 | **The planning question asks for no reason.** The plan's status line says `as recommended` or `the author's pick`. Amends RUL-p927-2 and supersedes RUL-p927-7 | One question fewer. The record no longer tells a choice made to save quota from one made for speed | §8.4.4; §8.4.5; `np-carry/planner.md`, `np-plan/`; in this pull request |
