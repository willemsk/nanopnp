# WP6.12 hand-off

## Step

Ship, §0 to §4 before the review. PR [#231](https://github.com/willemsk/nanopnp/pull/231), head
`claude/clever-lamport-4y01q3`, base `3404d47df404367b896aa63aa685356f4745a3b3` (equals `origin/main`, no rebase).

## Done

- Preflight passed: CHANGELOG has `## [0.7.0-alpha.12]`, `duplicates.py` passes, tree clean.
- The PR body brought to the tree: the remaining Measured lines (items 5 and 6, the Reading lines), the Cost line at
  1.3 agent hours, and the Verification line with the reviewed base and head. Head recorded: `a06e408` plus this
  note's commit and whatever the land adds.
- This commit: this note.

## Measured

- Package so far: 0.3 + 0.5 + 0.4 + 0.1 = 1.3 agent hours, 2 touches (plan 3 to 5 hours, 5 to 7 touches).

## Decided

None.

## Open

None.

## Next

The main session runs the hunt and starts `np-reviewer` with the prompt of the `REVIEW` hand-back. Then the next
helper (`/np-ship wp 6.12`, `.claude/skills/np-ship/wp.md` §4 after the reply): fix small findings by `WORKER`,
write `REV` rows for the others, delete this note, bring `docs/plans/current.md` and the Status lines to their
merged state, commit `docs: WP6.12 review recorded`, record the pass under the PR's Verification, hand back
`WAIT`, `land: yes`. The tag is `v0.7.0-alpha.12`.
