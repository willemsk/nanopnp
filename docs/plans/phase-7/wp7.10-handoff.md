# WP7.10 hand-off

## Step

Ship, before the review: PR #718 resolved, preflight passed, the PR body's **Measured** completed with all the
carried session's lines and its **Verification** holding the review's base and head.

## Done

- Preflight: `changelog.d/wp7.10.md` and `knowledge/log.d/2026-12-04-wp7.10.md` exist; `CHANGELOG.md` and
  `knowledge/log.md` untouched; the branch is up to date with `origin/main` (`18360d60`); every VER-95 test is in
  `tests/tier2/test_reversal_potential.py`.
- The PR body edited (no commit). This note's commit, `docs: WP7.10 hand-off, ship review`.

## Measured

- PR #718: mergeable, base `18360d60906dbe317160489adfef23d0fb6278b8`, head before this note
  `1a746e7cf709c7af1426aa7173850150bcb16115`.

## Decided

- The reviewed head is `1a746e7c` plus this note's commit and any land commit; the reply's head may differ by those.

## Open

None.

## Next

Start the helper with the review's reply: check the reviewed base and head, take its report and findings, fix a
small one by `WORKER` (`np-builder`), write the REV rows for the rest, delete this note, bring the records to their
merged state, commit `docs: WP7.10 review recorded`, update the PR's **Verification**, then hand back `WAIT` with
`land: yes` (`.claude/skills/np-ship/wp.md` §4 and §5).
