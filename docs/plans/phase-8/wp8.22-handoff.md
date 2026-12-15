# WP8.22 hand-off

**Step:** ship, §4 started: preflight passed (changelog entry, no `CHANGELOG.md` or `knowledge/log.md` change, tests
for VER-111 present, branch not behind `main`); the PR #869 body records the review's base and head under
**Verification**. The hunt and the review are handed back to the main session.

**Done:** PR #869's body updated with base `a6010e7b` and head `cb67298a`; this note.

**Measured:** none.

**Decided:** none.

**Open:** none.

**Next:** After the hunt and `np-reviewer` return, continue `.claude/skills/np-ship/wp.md` §4 from the reply: have
`np-builder` fix any small finding left, record any other as `REV-8.22-<k>`, delete this note, update the stream's
position page (`docs/plans/phase-8/current.md`) and the package and phase plans' **Status** lines to merged and
tagged (`v0.9.0-alpha.12` expected), add `uv run .claude/scripts/usage.py --summary` to the plan's Outcome and the
PR's **Measured**, commit as `docs: WP8.22 review recorded`, and hand back `WAIT` with `land: yes`.
