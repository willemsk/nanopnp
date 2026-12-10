---
name: np-plan
description: Plan nanopnp work at a level and commit it — the project, a phase, an amendment to a phase in flight, or one work package — then, after a compaction, review the plan, fix it and summarise it for approval. Use when asked to plan or re-plan the project, a phase or a work package, or on /np-plan.
argument-hint: <project | phase n | amend n | wp n> [review]
---

# Plan: `$ARGUMENTS`

1. Arguments: the level, then its number n (for `wp`, `54` or `5.01`), then optionally `review`. A
   missing or unknown level, or n missing for a level but `project`: print
   `Usage: /np-plan <project | phase n | amend n | wp n> [review]` and stop.
2. **The planning model** (§8.2.56 BF9). First, ask with `AskUserQuestion` which model plans:
   "Fable 5.2 at high (Recommended)" or "Opus 5.5 at xhigh", for when Fable's quota is spent. For
   `wp` without `review`, the same call asks whether to build in lanes where they pay
   (`.claude/workflow/lanes.md`'s *The question*; RUL-p722-1). Where this session's model or effort
   differs from the choice, print `/model fable` and `/effort high`, or `/model opus` and
   `/effort xhigh`, ask the author to run them and say `go`, and end the turn. A `/np-carry` helper
   skips this step: the main session asked. The plan's status line names the model and effort that
   wrote it, and under `/np-carry` each later helper's.
3. Read the core, `${CLAUDE_SKILL_DIR}/../../workflow/core.md`.
4. Read the level's file, `${CLAUDE_SKILL_DIR}/<level>.md`; `project`, `phase` and `amend` also read
   `round.md` and `rulings.md` beside it.
5. Without `review`, follow the level's file, which ends with *The pause*. With `review`, follow
   *The review* of `${CLAUDE_SKILL_DIR}/review.md`: the self-check (`self-check.md`) and the manager's
   summary (`summary.md`).

## The pause

The level's commit names `/np-plan <level> [n] review` as the next step, ahead of the level's own:
for `wp` and `amend` in `docs/plans/phase-<p>/current.md`, for `phase` in the new stream's page,
for `project` in `docs/plans/current.md`. After the level's report:

1. Print a prompt in a `text` block holding `/compact`, the level and n, the plan's path, the PR, the
   commit, the close calls the plan's text lacks, the next step's model (the core's *Models and
   executors*), and "resume with `/np-plan <level> [n] review`".
2. End the turn. A skill cannot run `/compact`; the author compacts and resumes.
