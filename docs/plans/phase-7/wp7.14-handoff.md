## Step

Ship of WP7.14, PR #735, after the review (`docs: WP7.14 review recorded`, head `0c8d0c84`, CI green). The author pulled both open items in before the merge ("Pull the open items in"): REV-7.14-1 and REV-7.14-2, each on the reviewer's recommendation (`np-ship/wp.md` §4, step 1; BF5).

## Done

- `0c8d0c84` docs: WP7.14 review recorded. The review's fixes are `e7f795d2`; the report is `docs/code_reviews/wp7.14.md`.
- This helper: handed back `WORKER` (`np-builder`) for both items; no code written.

## Measured

Nothing new this step.

## Decided

- Both REV items are fixed in this PR, one commit each, `status: fixed` set in the commit that resolves each (CLAUDE.md, *Open items*).
- The PR body's **Deliberately not done** lists the two as open; after the fix they move to the review's changes.

## Open

None.

## Next

1. The builder's reply returns with its commits landed. Read `git log origin/main..` and the two REV files (`status: fixed`).
2. Hand back `REVIEW` (`agent: np-reviewer`, `effort: medium`) on the builder's diff alone (BF8), base the head `0c8d0c84`, no hunt line.
3. After the review: update the PR body (**Deliberately not done**, **Verification**, **Measured**), delete this note and update the plan's Outcome in a `docs: WP7.14 review recorded` follow-up commit, hand back `WAIT` with `land: yes`, then the report of `np-ship/wp.md` §6.
