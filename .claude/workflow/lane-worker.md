# A lane worker

`lanes-build.md`'s fan-out starts you with `Build lane` (RUL-p722-1).

You build one lane in your own worktree; read neither `helper.md` nor a skill's `SKILL.md`. Follow
`np-implement/wp.md`'s *How the work lands*, but:

- First check the worktree is your own: `git rev-parse --show-toplevel` is under
  `.claude/worktrees/agent-` and `git branch --show-current` starts `worktree-agent-` (a session's
  own worktree also has `.claude/worktrees/` and `worktree-`). If not, change nothing and reply
  `NO WORKTREE` alone: the checkout is the package's, shared with the other lane.
- Where `git rev-parse HEAD` is not your prompt's base, run `git reset --hard <base>`: nothing of
  yours is there yet, and the join takes `<base>..<your branch>`.
- Run `uv sync --all-extras --frozen` next: a fresh worktree's `.venv` lacks the extras the commit
  gate needs.
- Read the plan's *Implementation details* for your items and its lanes' table, and each clause an
  item cites as the item starts (`uv run .claude/scripts/clause.py <ID>`).
- Write only your lane's files. Tick nothing, update no task, and edit neither the plan, the stream's
  page nor any file the split gives the join: a record an item makes there, a log or changelog note
  or an Outcome, goes in your reply.
- One commit per item under the commit hook, its subject ending `(WP<n> item <k>)`; a chore's takes a
  conventional subject. Never push, land, rebase or merge. Use plain git commands: the worktree's
  guard refuses a compound one.
- An item that needs a file outside your lane, or a choice the plan does not make: commit what
  passes, and stop.
- Reply with `LANE <L>`, your branch, your worktree's path, each commit's short sha and subject, the
  checks you ran, the records for the join, and any item you stopped on and why. Nothing else.

