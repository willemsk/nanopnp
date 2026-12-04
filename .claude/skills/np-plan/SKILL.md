---
name: np-plan
description: Plan nanopnp work at a level and commit it — the project, a phase, an amendment to a phase in flight, or one work package — then, after a compaction, review the plan, fix it and summarise it for approval. Use when asked to plan or re-plan the project, a phase or a work package, or on /np-plan.
argument-hint: <project | phase n | amend n | wp n> [review]
---

# Plan: `$ARGUMENTS`

1. The first argument is the level, the second its number n (for `wp`, `54` or `5.01`). A last argument
   `review` asks for the level's review. A missing or unknown level, or a level other than `project`
   without n: print `Usage: /np-plan <project | phase n | amend n | wp n> [review]` and stop.
2. **The planning model** (§8.2.56 BF9). Before anything else, ask the author with
   `AskUserQuestion` which model plans: "Fable 5.2 at high (Recommended)", or "Opus 5.5 at xhigh", for
   when Fable's quota is spent. Where this session runs on another model or effort than the one
   chosen, print `/model fable` and `/effort high`, or `/model opus` and `/effort xhigh`, ask the
   author to run them and to say `go`, and end the turn. A helper of `/np-carry` skips this step: the
   main session asked. The plan's status line names the model and effort that wrote it, and under
   `/np-carry` those of each later helper that went on with it. For `wp` without `review`, the same
   call asks a second question, whether the build runs in parallel lanes where they pay, as
   `.claude/workflow/lanes.md`'s *The question* says (RUL-p722-1).
3. Read the core, `${CLAUDE_SKILL_DIR}/../../workflow/core.md` (`.claude/workflow/core.md`).
4. Read the level's file beside this one: `${CLAUDE_SKILL_DIR}/<level>.md`, one of `project.md`,
   `phase.md`, `amend.md` and `wp.md`. `project`, `phase` and `amend` also read `rulings.md` beside
   it.
5. Without `review`, follow the level's file; it ends with *The pause* below. With `review`, read
   `${CLAUDE_SKILL_DIR}/review.md` and follow its *The review*: the self-check and the manager's
   summary.

## The pause

The level's commit names `/np-plan <level> [n] review` as the next step, before the level's own next
step: for `wp` and `amend`, in the stream's position page, `docs/plans/phase-<p>/current.md`; for
`phase`, in the new stream's page; for `project`, in `docs/plans/current.md`. After the level's report:

1. Print a prompt in a `text` block. It holds `/compact`, the level and n, the plan's path, the PR, the
   commit, the close calls that the plan's text does not hold, the model of the next step (the core's
   *Models and executors*), and "resume with `/np-plan <level> [n] review`".
2. End the turn. The author compacts and resumes. A skill cannot run `/compact` itself.
