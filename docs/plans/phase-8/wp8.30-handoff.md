# WP8.30 hand-off, ship: review started

- **Step:** Ship. Preflight and the PR's base and head SHAs are done (`np-ship/wp.md` §0 to §4, before the hunt).
- **Done:** PR #899's Verification now records base `4713783`, head `debdccc`. No code commit this step.
- **Measured:** None.
- **Decided:** The branch is not behind `main` (0 commits); `changelog.d/wp8.30.md` exists and `CHANGELOG.md` and `knowledge/log.md` are untouched.
- **Open:** None.
- **Next:** The main session runs the `/code-review` hunt on `claude/gifted-babbage-hixegd`, then starts `np-reviewer` with the
  prompt handed back, which must also check the two unticked Verification boxes (test scope and names; no test skipped or
  loosened). Then continue at `np-ship/wp.md` §4's numbered steps (delete this note, update `docs/plans/phase-8/current.md`
  and both Status lines, commit `docs: WP8.30 review recorded` with `usage.py --summary`), and hand back `WAIT` for CI.
  A review fix that changes more than prose restarts the five runs (D10).
