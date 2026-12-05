## Step

Ship of WP7.14, PR #735, after the review (`docs: WP7.14 review recorded`, head `0c8d0c84`, CI green). The author pulled both open items in before the merge: REV-7.14-1 and REV-7.14-2 (`np-ship/wp.md` §4, step 1; BF5). The builder fixed both; this helper checked the log and both REV files (`status: fixed`) and hands back the medium-effort review of the builder's diff (BF8).

## Done

- `0c8d0c84` docs: WP7.14 review recorded.
- `c54237c4` fix: VER-88 (e) reads the gate error classes' keyword texts (REV-7.14-1).
- `21bd5ac5` fix: the stage 4, 5 and 6 gate diagnostics split into the measured value and the limit (REV-7.14-2).

## Measured

From the builder: 135 tests passed on the nine touched test files; `test_error_base.py` 8 passed; VER-88 (e) 0 violations and 0 stale rows on `src/nanopnp`; `uv run just docs` exit 0. 45 sites build the three gate classes, 27 had fragments reworded (contour 7, region 16, shapes 1, pore 1, generate 2). The offset gate's `measured` went from 30 words to 8. Longest rendered sentences are 27 words (stage 5 bilayer crossings).

## Decided

- Both REV items are fixed in this PR, one commit each, `status: fixed` set in the commit that resolves each.
- The stage-6 opening now reads "Stage 6 wall-size gate," to match stages 4 and 5.
- Three location lists joined with "; " now join with "and" or a comma (the commit message says two).
- The PR body's **Deliberately not done** lists the two items as open; after the fix they move to the review's changes.

## Open

None.

## Next

1. The reviewer's reply returns (medium effort, diff `0c8d0c84..HEAD`, builder's commits alone). If it confirms a finding, the reviewer fixes it; a small finding goes back as `WORKER` for `np-builder` and gets no row (BH1).
2. Update the PR body (**Deliberately not done**, **Verification**, **Measured**), delete this note and update the plan's Outcome in a `docs: WP7.14 review recorded` follow-up commit, hand back `WAIT` with `land: yes`, then the report of `np-ship/wp.md` §6.
