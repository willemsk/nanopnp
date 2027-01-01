---
name: np-plan
description: Plan nanopnp work at a level and commit it — the project, a phase, an amendment to a phase in flight, one work package, or a new standalone package that belongs to no phase — then, after a compaction, review the plan, fix it and summarise it for approval. Use when asked to plan or re-plan the project, a phase or a work package, or on /np-plan.
argument-hint: <project | phase n | amend n | wp n | new what> [review]
---

# Plan: `$ARGUMENTS`

1. Parse the arguments as the planning level, its number `n` (for `wp`, such as `54` or `5.01`), and optionally `review`. If the level is missing or unknown, or `n` (for `new`, `<what>`) is missing for any level but `project`, print `Usage: /np-plan <project | phase n | amend n | wp n | new what> [review]` and stop. For `new <what>`, where `<what>` is the author's request in plain words, ask step 2's questions first, as for `wp` without `review`, then take the steps of *Starting one* under *Standalone packages* in the core, which give the package its name, and continue as `wp 0.<pr>`; every later step and command, the review included, names it that way, so a `review` that ends `<what>` is part of the request.
2. **The planning model** (§8.2.56 BF9; RUL-p1284-5, RUL-p1284-6). First, ask with `AskUserQuestion` which model should plan, or in a message where another session started this one (*Where the question goes* in `.claude/workflow/author.md`). A `/np-carry` helper skips this step, because the main session has asked.
   - For `wp` without `review`, take the options, their wording, and the recommendation from *At the plan's start* in `${CLAUDE_SKILL_DIR}/../np-carry/planner.md`. For `wp` with `review`, offer "Fable 5.2 at high" and "Opus 5.6 at xhigh", and recommend Fable where that file would and Opus otherwise. At the other levels, offer "Fable 5.2 at high" and "Opus 5.6 at xhigh", and recommend Fable unless its quota is spent.
   - For `wp` without `review`, ask in the same call about lanes (*The question* in `.claude/workflow/lanes.md`; RUL-p722-1) and about delivery (*The question* in `.claude/workflow/stack.md`).
   - If this session's model or effort differs from the answer, print `/model fable` or `/model opus` with the answer's `/effort high` or `/effort xhigh`, ask the author to run them and reply `go`, and end the turn.
   - The plan's status line records the model and effort that wrote the plan, with `as recommended` or `the author's pick`, and under `/np-carry` each later helper's.
3. Read the core at `${CLAUDE_SKILL_DIR}/../../workflow/core.md`.
4. With `review`, follow `${CLAUDE_SKILL_DIR}/review.md`. Otherwise, follow the level's file: `wp.md`, `project.md`, or `phase.md` for `phase` and `amend`. `project`, `phase`, and `amend` read `rulings.md` first.

## The pause

In the level's commit, name `/np-plan <level> [n] review` as the next step, ahead of the level's own: in `records/plans/phase-<p>/current.md` for `wp` and `amend` (for a standalone package, in its plan's **Status** line), in the new stream's page for `phase`, and in `records/plans/current.md` for `project`. After the level's report:

1. Print a prompt in a `text` block with `/compact`, the level and `n`, the plan's path, the PR, the commit, any close calls the plan does not hold, the next step's model (*Models and executors* in the core), and "resume with `/np-plan <level> [n] review`".
2. End the turn. A skill cannot run `/compact`, so the author compacts and resumes.
