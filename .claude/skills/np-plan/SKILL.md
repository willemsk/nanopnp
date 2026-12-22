---
name: np-plan
description: Plan nanopnp work at a level and commit it — the project, a phase, an amendment to a phase in flight, or one work package — then, after a compaction, review the plan, fix it and summarise it for approval. Use when asked to plan or re-plan the project, a phase or a work package, or on /np-plan.
argument-hint: <project | phase n | amend n | wp n> [review]
---

# Plan: `$ARGUMENTS`

1. Parse the arguments as the planning level, followed by its number `n` (for `wp`, such as `54` or
   `5.01`), and optionally `review`. If the level is missing or unknown, or if `n` is missing for any
   level other than `project`, print `Usage: /np-plan <project | phase n | amend n | wp n> [review]`
   and stop.
2. **The planning model** (§8.2.56 BF9; RUL-p927-1, RUL-p927-2, RUL-p927-7). First, ask with `AskUserQuestion`
   which model should plan: "Fable 5.2 at high" or "Opus 5.6 at xhigh". For `wp`, recommend and word
   the options as *At the plan's start* in `${CLAUDE_SKILL_DIR}/../np-carry/planner.md` specifies,
   and take the reason as it specifies when the author picks against the recommendation. At the
   other levels, recommend Fable unless Fable's quota is spent. For
   `wp` without `review`, ask in the same call whether to build in lanes where they pay (see *The
   question* in `.claude/workflow/lanes.md`; RUL-p722-1), and how the package should arrive (*The
   question* in `.claude/workflow/stack.md`). If this session's model or effort differs
   from the chosen option, print `/model fable` and `/effort high`, or `/model opus` and
   `/effort xhigh`, ask the author to run those commands and reply `go`, and end the turn. A
   `/np-carry` helper skips this step because the main session has already asked. Record the model
   and effort that wrote the plan, with its reason, on the plan's status line, along with each later
   helper's model and effort when running under `/np-carry`.
3. Read the core workflow file at `${CLAUDE_SKILL_DIR}/../../workflow/core.md`.
4. Read the level's file at `${CLAUDE_SKILL_DIR}/<level>.md`. For `project`, `phase`, and `amend`,
   also read `round.md` and `rulings.md` in the same directory.
5. If `review` is omitted, follow the level's file, which ends with *The pause*. If `review` is
   present, follow *The review* in `${CLAUDE_SKILL_DIR}/review.md`, which runs `code-review` at
   medium in a fresh context and ends with the manager's summary (`summary.md`; RUL-p855-1).

## The pause

In the level's commit, name `/np-plan <level> [n] review` as the next step ahead of the level's own
next step: in `docs/plans/phase-<p>/current.md` for `wp` and `amend`, in the new stream's page for
`phase`, and in `docs/plans/current.md` for `project`. After delivering the level's report:

1. Print a prompt inside a `text` block that contains `/compact`, the level and `n`, the plan's
   path, the PR, the commit, any close calls omitted from the plan's text, the next step's model
   (from *Models and executors* in the core), and `"resume with `/np-plan <level> [n] review`"`.
2. End the turn. A skill cannot run `/compact` itself, so wait for the author to compact and resume.
