# WP7.11 hand-off

## Step

Implement, at the fan-out: the plan is merged, item 1 is the first unticked item, a lane item, and the branch
restarted from `origin/main`. Lanes A (items 1 to 4) and B (items 5 to 7) are handed back as `LANES` (D10).

## Done

- This note's commit, `docs: WP7.11 hand-off, fan-out`. It is the lanes' base: each worker builds on it.

## Measured

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.14 M out, 24 M cached,
  claude-opus-5-5 0.05 M out, 8 M cached.
- The lanes' estimates (D10): serial 255 minutes, lanes 190.

## Decided

- No worktree was left from an earlier fan-out (`git worktree list` showed the checkout alone).
- The branch's first hand-back lands with `--lease 6ded2db`, the sha last pushed before the restart.

## Open

None.

## Next

The join (`.claude/workflow/lanes.md`, *The join*), by a fresh `np-builder` holding both lanes' replies: from
step 1, `git cherry-pick <base>..<lane A's branch>`, then lane B's, the base being this note's commit. Then run
the lanes' test files together once (the plan's lanes table), tick items 1 to 8 in one commit,
`docs: join lanes A and B (WP7.11 item 8)`, with the records the replies hand to the join, remove both worktrees
and their branches, and hand back with `land: yes`. Without both replies, or with one that is neither `LANE` nor
`NO WORKTREE`, run *The fan-out* again from step 1.
