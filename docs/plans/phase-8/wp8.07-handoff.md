# WP8.07 hand-off

## Step

ship, §0 to §4: PR #810 found (open, base `main`, head `claude/clever-franklin-pfsb1i`), preflight passed, the
branch is 10 commits behind `origin/main`. Handed back `REVIEW` with `land: onto-main`.

## Done

- Preflight: `changelog.d/wp8.07.md`, `knowledge/log.d/2026-12-10-wp8.07.md`, REV-8.07-1 present;
  `CHANGELOG.md` and `knowledge/log.md` untouched; VER-105 has its test file. No code touched by this step.
- this note, `docs: WP8.07 hand-off, ship preflight`

## Measured

- `origin/main` is 10 commits ahead of the head `127f0dd1`.

## Decided

- The review runs on the head the land pushes: the hunt and the reviewer take that sha as head, and the
  base is `origin/main` at the land.

## Open

None.

## Next

The helper after the review: read the reviewer's reply (reviewed base and head, commits, report path, each
finding with outcome); write the PR's head and base shas under **Verification** (REST
`gh api repos/willemsk/nanopnp/pulls/810`, no GraphQL); fix a small finding left via `WORKER` for `np-builder`;
open items as `REV-8.07-<k>`; delete this note; bring `docs/plans/phase-8/current.md` and both Status lines to
merged state; commit `docs: WP8.07 review recorded`; hand back `WAIT` (`land: yes`). Browser tests need
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, `NANOPNP_REQUIRE_BROWSER=1`.
