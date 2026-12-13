# WP8.11 hand-off

**Step.** Ship, preflight and §0 to §4 start done: PR #850 (base `5f6fb777`, head `3b572c9e`) found, its Verification
now records the base, head and the ticked gate box; the changelog entry `changelog.d/wp8.11.md` exists and
`CHANGELOG.md` and `knowledge/log.md` are unchanged against `origin/main`. VER-109 (a) to (d) each have a test in
`tests/tier1/test_project_results.py`. The review has not run.

**Done.** No commits except this note.

**Measured.** Nothing.

**Decided.** Nothing beyond the plan and its Outcome.

**Open.** Nothing.

**Next.** The main session runs the `/code-review` hunt on head `3b572c9e`, then starts `np-reviewer` with the
hunt's findings. After the review, a fresh ship helper does §4's steps 1 to 5: fix small findings via `np-builder`,
record `REV` rows for the rest, delete this note, update `docs/plans/phase-8/current.md` and the plan and phase
**Status** lines, commit `docs: WP8.11 review recorded` with `usage.py --summary` lines, then `WAIT` on CI.
