# WP7.10 hand-off, ship, pulling the REVs in

## Step

Ship, after the report on PR #718 (green, mergeable, head 0e8f236d). The author said "Pull the REVs in":
REV-7.10-1, REV-7.10-2 and REV-7.10-3 are to be fixed in this PR before the merge. This helper read the
three rows and asked the author REV-7.10-3's decision; it changed nothing.

## Done

Nothing new beyond 0e8f236d.

## Measured

None.

## Decided

REV-7.10-1 (draw trans against its own bulk, `resolved.reservoir_ratio`; amend V16's wording; code at
`src/nanopnp/post/export.py:537`, `post/fields.py:111`) and REV-7.10-2 (refuse `rectification` without
`current` at plan time as `_check_lines` does for the crossing, `src/nanopnp/sweep/plan.py:737`; amend
§5.3.1's sentence) follow their recommendations: the author pulled them in. REV-7.10-3 waits on the
author's answer.

## Open

REV-7.10-3: what a result near E_rev carries (a flag, a threshold making t+ null, or nothing), asked in
the ASK that ended this helper.

## Next

With the author's answer to REV-7.10-3, hand back one `WORKER` for `np-builder` with all three rows
(`docs/project/review/REV-7.10-{1,2,3}.md`): fix the code, amend the specification clauses named in each
(V16, §5.3.1's NOTE on `outputs:`, NUM-27's NOTE and RUL-7.10-3 in `specification/history/`), tests only
in scope, set each row's `status` to `fixed`, and drop each from the PR body's **Deliberately not done**.
Then hand back `REVIEW` at `effort: medium` of that diff alone (BF8), then `WAIT` for CI.
