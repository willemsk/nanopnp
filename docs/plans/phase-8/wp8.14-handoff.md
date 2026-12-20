# WP8.14 hand-off, ship review start

- **Step:** Ship. §0 to §3 done: PR #926 is open (base `711c9538`, head `7caf9481`), the preflight passed (changelog and log
  entries present, `CHANGELOG.md` and `knowledge/log.md` untouched, branch level with `main`). The screen's digest was
  published and its marks collected during the build, so no new `/np-gui` run is needed. The PR's **Verification** now
  records the reviewed base and head.
- **Done:** no code commits; the PR body was updated with the review's SHAs.
- **Measured:** none.
- **Decided:** the review covers head `7caf948197566fb9679cdd23299852899f50eefb`; this note's commit follows it and
  is allowed past the reviewed head (`wp.md` §0).
- **Open:** none.
- **Next:** the main session runs the `/code-review` hunt on branch `claude/serene-euler-had90v`, then starts
  `np-reviewer` with the hunt's findings. Afterwards `wp.md` §4 steps 1 to 5 (delete this note, update `current.md` and both
  Status lines, commit `docs: WP8.14 review recorded`), then §5.
