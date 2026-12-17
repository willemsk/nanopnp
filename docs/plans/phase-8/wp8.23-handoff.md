# WP8.23 hand-off, ship: the review is next

- **Step:** ship, at `.claude/skills/np-ship/wp.md` §4 (the review), after §0 to §3.
- **Done:** PR #896 found open and mergeable on `41b9a42`, on `main` at `b52dd6a` (not behind). The preflight read the
  PR body, `changelog.d/wp8.23.md` and the empty `CHANGELOG.md` and `knowledge/log.md` diff. The PR's **Verification**
  now records the review's base `b52dd6a` and head `41b9a42` (patched with `gh api -X PATCH`). The screen's gallery
  was published and collected in item 14, so `/np-gui review` is not repeated.
- **Measured:** none.
- **Decided:** the reviewed head is `41b9a42`; this note's commit is the only later commit.
- **Open:** none.
- **Next:** the main session runs the `/code-review` hunt on `claude/relaxed-lamport-c4smgk` (the prompt is in the
  hand-back), then starts `np-reviewer`. Afterwards a fresh shipper takes `wp.md` §4 steps 1 to 5: small findings via
  `WORKER` to `np-builder`, open items as `REV-8.23-<k>`, delete this note, update
  `docs/plans/phase-8/current.md` and both Status lines, commit `docs: WP8.23 review recorded` with
  `uv run .claude/scripts/usage.py --summary` in the Outcome and the PR's **Measured**, and update the PR's
  **Verification** with the report link, findings and fix commits.
