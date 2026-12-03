# WP7.08 hand-off, ship: REV-7.08-1 pulled in

## Step

Ship, after the review of PR #710 (head `12be8c7`, green, awaiting the author's merge). The author
pulled in `REV-7.08-1` ("Fix REV-7.08-1 now."): `np-ship/wp.md` §4.

## Done

- `12be8c7` docs: WP7.08 review recorded (last land).

## Measured

None this step.

## Decided

- The author pulls `REV-7.08-1` into this PR. `np-builder` fixes it; `np-reviewer` at effort medium
  reviews that diff alone.

## Open

None.

## Next

After the worker's commit and the review: set `docs/project/review/REV-7.08-1.md` to `status: fixed`
in the fix commit (or the ship's), amend the PR body's **Deliberately not done** and the report's
finding-8 row to Fixed, delete this note, commit `docs: WP7.08 REV-7.08-1 fixed`, and hand back `DONE`
with `land: yes`.
