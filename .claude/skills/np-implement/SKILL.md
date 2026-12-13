---
name: np-implement
description: Implement a planned nanopnp work package, keep the specification, knowledge base and plan in step, then gate, push and open its PR. Use when asked to implement or build a work package, execute its plan, or on /np-implement.
argument-hint: "[wp n]"
---

# Implement: `$ARGUMENTS`

1. If `$ARGUMENTS` is neither empty nor of the form `wp <n>` (such as `54` or `5.01`), print `Usage: /np-implement [wp n]` and stop.
2. Read the workflow core at `${CLAUDE_SKILL_DIR}/../../workflow/core.md` (`.claude/workflow/core.md`).
3. Read `${CLAUDE_SKILL_DIR}/wp.md` beside this file and follow its instructions. If `wp <n>` is provided, it names the package; otherwise, locate the package using *The package's PR and branch* in `.claude/workflow/package.md` as directed by the core.
