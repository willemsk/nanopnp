# WP8.05 hand-off, ship: pulled-in REVs

## Step
Ship, after the report. The author said "Pull in both REVs" on PR #787: REV-8.05-4 and REV-8.05-5.

## Done
- a8ba45e chore: log the measures (head before this step; the review recorded at 2553ca6).

## Measured
none.

## Decided
- The author pulled in REV-8.05-4 and REV-8.05-5; np-builder fixes both, np-reviewer reviews the diff alone at medium (BF5, BF8).

## Open
none.

## Next
Read the builder's reply (WORKER of this step). Then hand back `REVIEW` (agent np-reviewer, effort medium) on the diff from a8ba45e to the landed head. After it: set `status: fixed` on REV-8.05-4 and -5 (the builder or reviewer commit may do it), remove them from the PR body's **Deliberately not done**, delete this note in the commit `docs: WP8.05 pulled-in REVs recorded`, hand back `WAIT` for CI on PR #787 with `land: yes`.
