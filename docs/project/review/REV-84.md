---
id: REV-84
title: A Markdown file that a WP43 test reads is classed as prose, so its test does not run on a change to it
area: verification
severity: medium
status: fixed
ruling: '[WP43](../../plans/phase-4/wp43-development-loop.md)'
---

# REV-84 — A Markdown file that a WP43 test reads is classed as prose, so its test does not run on a change to it

*Area:* verification. *Severity:* medium. *Found:* WP43 review (`/code-review xhigh`).

`.github/scripts/prose-only.sh` calls every Markdown file prose except the paths it lists. The
tests of WP43 read `.claude/agents/*.md`, `.claude/skills/*/SKILL.md`, `.claude/rules/*.md` and
`docs/plans/*.md` (`test_agent_roster.py`: an agent's model and tools, a rule's `paths`, an
`## In brief` over 250 words). A pull request that changes only one of them is classed prose-only:
CI's `changes` job skips the test steps and reports green, and the commit gate runs ruff alone, so
a roster or In brief test never runs on it.

**Fixed.** The author's ruling, taken on the recommendation: `.claude/agents/`, `.claude/skills/`, `.claude/rules/` and `docs/plans/` are not prose in `.github/scripts/prose-only.sh`, so a change to only those runs the tests that read them, by the impact selection in the commit hook and by the shards in CI (`test_prose_only_reads_a_findings_log_as_not_prose`). A `/wp-plan` commit now pays that selection, or the development selection when no map is usable.
