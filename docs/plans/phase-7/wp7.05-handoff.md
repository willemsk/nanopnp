# WP7.05 hand-off

## Step

Ship, first helper (Sonnet 5.5 at medium): preflight done, PR #696 body brought current, review not yet run.

## Done

- Preflight: the branch is up to date with `origin/main` (`1e35866`), `changelog.d/wp7.05.md` exists, no change to
  `CHANGELOG.md` or `knowledge/log.md`.
- PR #696's body: the items 4-6 Measured line and the two Reading lines written in; **Verification** holds the base
  `1e35866f04649a32bb5b350c755aa24129eb96c6` and head `a74dd3b610786e9ab28aa65a4d28f1515e8ca726`.
- `docs: WP7.05 hand-off, ship review`: this note.

## Measured

None beyond the PR body's.

## Decided

- The `mcp__github__update_pull_request` tool returns 403 here; `gh api -X PATCH repos/willemsk/nanopnp/pulls/696 -F
  body=@<file>` works (read the body with `gh api repos/.../pulls/696 --jq .body`).

## Open

None.

## Next

The main session lands this commit (`just land`), runs the `/code-review` hunt on the head, and starts the next
shipper with the findings. It then starts `np-reviewer` (review of PR #696, base 1e35866, head the landed head); fixes
small findings through `np-builder`, writes `REV` rows, deletes this note, brings the records to their merged state
(`docs: WP7.05 review recorded`), then `WAIT`s on CI (`.claude/skills/np-ship/wp.md` §4 to §5).
