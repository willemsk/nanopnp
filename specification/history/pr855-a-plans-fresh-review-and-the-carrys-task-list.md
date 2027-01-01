---
type: Ruling Record
title: "8.2 p855: A plan's fresh review and the carry's task list, agreed 13 December 2026"
description: "Records the author's rulings at the chore of pull request 855, after WP8.11's post-mortem: a work package's plan is reviewed by code-review at medium in a fresh context before the author approves it, amending §8.2.56 BF3; and /np-carry's task list follows the steps it serves, a builder runs the static Tier 1 checks before it hands back, a helper edits a pull request's body through the REST API, and the main session ticks the gate box of a pull request it opens."
---

#### 8.2 p855: A plan's fresh review and the carry's task list, agreed 13 December 2026

The author's statement on 13 December 2026, given to `/np-chore` on branch
`claude/sleepy-cerf-mmaa2w` after WP8.11's post-mortem. The ruling, in the author's words: "a work
package's plan gets a fresh-context review before the author approves it. After the planner hands
back DONE at the plan stage, and before the plan's PR goes to the author, /np-carry's main session
runs `code-review` at medium on the plan PR's head, as np-plan/review.md already does for the other
levels. A fresh np-planner fixes the findings, on the model planner.md's table picks. The writer's
self-check stays." The author asked for four more changes in the same statement, which RUL-p855-2
records: the task list's order and its steps outside the plan; the static Tier 1 checks before a
builder's `DONE`, because WP8.11's land failed at the push gate on VER-88; a pull request's body
edited with `gh api`, because the GitHub tool's `update_pull_request` returned 403 twice in WP8.11;
and the gate box ticked when the main session opens a pull request. The statement also asked for a
review item, REV-p855-1, on a test that drifts unless one thread runs. Nothing was put to the author
as a question.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p855-1 | *Its review's level is amended by RUL-p1284-3.* **A work package's plan is reviewed in a fresh context before the author approves it.** §8.2.56 BF3 had the plan's writer check itself and no review run the plan; every other level's plan was reviewed by `code-review` at medium after a compaction | Under `/np-carry`, once the planner's `DONE` at the plan stage has landed and its pull request is open, the main session runs `code-review` at medium on the head, reporting only; with findings, a fresh `np-planner`, on the model the author picks from `planner.md`'s table, fixes them as `np-plan/review.md` steps 3 and 4 say, and writes the report; the main session ticks the pull request's review box once those fixes have landed, or at once when the review finds none. Only then does the pull request go to the author. `/np-plan wp <n> review`, run directly, runs the same review with `--fix`. The writer's self-check stays, before the plan's commit | §8.4.4; §8.4.5; `np-carry/SKILL.md` §2 and §4; `np-carry/planner.md`; `np-planner`; `np-plan/SKILL.md`, `review.md`, `self-check.md`, `wp.md`, `write.md`, at this chore. Amends BF3 |
| RUL-p855-2 | **`/np-carry`'s task list follows the work as it runs, and a carried package's lands and pull requests are tightened.** The author asked for these changes with RUL-p855-1, from WP8.11's post-mortem | The main session calls `TaskList` and aligns it before serving each hand-back; it creates the review, CI and merge tasks only after the item tasks, adds a task for each step outside the plan (an author's question, a failed land and its fix, and each pulled-in review item's fix, review and CI), and reopens the CI task when commits land after it was completed. A builder runs `test_error_base.py`, `test_layering.py` and `test_public_api.py` before a checkpoint or the finish. A helper updates an open pull request's body with `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -F body=@<file>`. When the main session opens a pull request after `land: pushed`, it ticks the body's gate box | §8.4.4; `np-carry/SKILL.md` §2 and §4; `np-implement/wp.md`; `helper.md`, at this chore. Amends RUL-p808-1's task list |
