Read [CLAUDE.md](CLAUDE.md) in full before anything else: it is the entry point to every instruction,
rule, and workflow.

Agents that do not auto-load `.claude/rules/` by path must also read the matching rule file before
editing: `.claude/rules/user-docs.md` for user-facing Markdown, `.claude/rules/internal-docs.md` for
internal instructions and living design docs, and `.claude/rules/{physics-numerics,python,tests}.md`
for code, physics, or tests.
