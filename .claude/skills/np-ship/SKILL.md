---
name: np-ship
description: Ship a finished nanopnp work package or close a phase — land it, reuse its PR, run the /code-review hunt and have np-reviewer review and fix it once, drive CI to green; a phase also checks its close and tags the release. Use when asked to ship, review or open the PR for a package, close a phase, or on /np-ship.
argument-hint: "[wp n | phase n]"
---

# Ship: `$ARGUMENTS`

1. If `$ARGUMENTS` is neither empty nor of the form `wp <n>` (such as `54` or `5.01`) or `phase <n>`, print `Usage: /np-ship [wp n | phase n]` and stop.
2. Read the workflow core at `${CLAUDE_SKILL_DIR}/../../workflow/core.md` (`.claude/workflow/core.md`).
3. If `wp <n>` or no argument is given, read `${CLAUDE_SKILL_DIR}/wp.md` beside this file and follow its instructions; if `phase <n>` is given, read `${CLAUDE_SKILL_DIR}/phase.md` and follow it instead (it runs `wp.md` as well).
