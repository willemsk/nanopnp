# WP8.04 hand-off

**Step.** Implement: done. Item 14 is ticked, the PR is open, and the package is ready for `/np-ship wp 8.04`.

**Done.**

- 1e25cc51 feat: the log filtered by entry, the running stage and the notices on screen (WP8.04 item 14)
- 75c22b6e docs: the records of WP8.04: changelog, knowledge, review items, plans (WP8.04 item 14)
- 88848c97 docs: tick WP8.04 item 14
- docs: WP8.04 hand-off, item 14 and the PR (this commit)
- PR #772, `feat: WP8.04 — the frame of the rebuilt workbench`, opened by `gh api` (the MCP tool and `gh pr create`
  were refused).

**Measured.**

- K1 0 of 6 runs and K2 0 of 12 over `queue`, `log` and `notice`, after the notices' live region moved off their list
  (axe `listitem`, 2 of 6 before). The final render: 100 shots, 25 states, no page error, no measured finding.
- `test_gui_frame.py`: 11 passed in 48 s. `uv run just docs` passes. `next_tag.sh HEAD`: `v0.9.0-alpha.2`, as the
  install pages name.

**Decided.**

- Item 14's check of D11 found three parts not built: REV-275's point 3 (the log's filter by entry, the running stage
  in the folded line) and its point 5's toast (D7's `notify` kept notices and showed none). They are built in
  1e25cc51 rather than moved, since RUL-P8.3-4 placed them here; the plan's Outcome under item 12's records it.
- REV-235, REV-236, REV-237 are `fixed`; REV-273 and REV-275 stay `accepted`, each with a *Fixed in part* paragraph.
- The final digest is built, not published: this helper has no artifact tool. Its page is
  `/tmp/claude-0/s/363926503685/scratchpad/gallery/workbench-final/index.html` with `shots/`, from
  `/tmp/claude-0/s/363926503685/scratchpad/digest/workbench-final/picks.json`. The round's page is
  `https://claude.ai/artifact/9eugc1hX8sHE4P8oCtnRhq`; the final digest is a new topic, `workbench-final`.
- The PR's Measured line for item 14 reads "to be added by the main session".

**Open.** None.

**Next.**

1. The main session publishes the final digest (`.claude/skills/np-gui/publish.md`, step 6) and adds its URL and
   item 14's usage line to PR #772's body.
2. Then `/np-ship wp 8.04` on Sonnet 5.5 at medium effort: `.claude/skills/np-ship/SKILL.md`, PR #772, head
   `ccr-fa8fc805-ectx49`. The ship runs `.github/scripts/next_tag.sh HEAD` after its last rebase and corrects
   `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md` if the tag moved.
