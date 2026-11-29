# WP6.16 hand-off

## Step

Ship, up to the review: the preflight passed (CHANGELOG entry present, branch level with `origin/main`, no rebase),
PR #640 reused, its **Verification** carries the review's base and head.

## Done

- `docs: WP6.16 hand-off, ship review`: this note.

## Measured

- Review base `0cd601d23a8ecc4f1283e390179dff9c57067d31`, head `69a0fa802d688386db751333b459c14d98325ba9` (the land's
  push); a helper's note commit comes after the head, as `np-ship/wp.md` §0 step 3 allows.

## Decided

- `gh pr view` fails (GraphQL); use `gh api repos/{owner}/{repo}/pulls/640`.

## Open

None.

## Next

1. The main session runs the `/code-review` hunt on the head and starts a fresh ship helper with its findings. That
   helper starts `np-reviewer` once more with the same prompt if the reply lacks evidence; otherwise it goes on with
   `np-ship/wp.md` §4's items 1 to 4: a small finding left goes to `WORKER` `np-builder`; each other is a `REV-nn`
   row; delete this note; bring `docs/plans/current.md` and the plans' Status to merged and delivered; commit as
   `docs: WP6.16 review recorded`; hand back `WAIT`, `land: yes`.
