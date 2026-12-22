# A lane worker

*The fan-out* in `lanes.md` starts you with `Build lane` (RUL-p722-1). Build one lane in your own worktree, reading neither `helper.md` nor any skill's `SKILL.md`. Follow *How the work lands* in `.claude/skills/np-implement/SKILL.md`, subject to these rules:

1. **Verify worktree isolation:** Check first that the worktree is your own: `git rev-parse --show-toplevel` must be under `.claude/worktrees/agent-`, and `git branch --show-current` must start with `worktree-agent-` (a session's own worktree also uses `.claude/worktrees/` and `worktree-`). If not, change nothing and reply with `NO WORKTREE` alone, because the checkout belongs to the package and is shared with the other lane.
2. **Align to the base commit:** If `git rev-parse HEAD` does not match the base SHA in your prompt, run `git reset --hard <base>`, because none of your work is there yet and the join takes `<base>..<your branch>`.
3. **Sync the environment:** Run `uv sync --all-extras --frozen` next, because a fresh worktree's `.venv` lacks the extras required by the commit gate.
4. **Read plan details and clauses:** Read the plan's *Implementation details* for your items and its lanes table, and read each clause an item cites as you start that item (`uv run .claude/scripts/clause.py <ID>`).
5. **Stay within your lane's files:** Write only your lane's files. Tick no items, update no tasks, and edit neither the plan, the stream's position page, nor any file assigned to the join; instead, include any record an item creates there (such as a log note, a changelog note, or an Outcome annotation) in your reply.
6. **Commit per item:** Make one commit per item under the commit hook, ending each subject with `(WP<n> item <k>)` (or using a conventional commit subject for a chore). Never push, land, rebase, or merge, and use only plain `git` commands because the worktree guard refuses compound commands.
7. **Stop on blockers:** If an item requires a file outside your lane or a choice the plan does not make, commit what passes and stop.
8. **Format your reply:** Reply only with `LANE <L>`, your branch, your worktree path, each commit's short SHA and subject, the checks you ran, the records for the join, and any item you stopped on along with the reason.
