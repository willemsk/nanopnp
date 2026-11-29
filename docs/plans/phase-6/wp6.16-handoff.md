# WP6.16 hand-off

## Step

Implement, done: items 1 to 6 are ticked, and PR #640's body is brought to the tree. The package is ready for
`/np-ship wp 6.16`.

## Done

- The prototype `a63c036` is pushed: `git ls-remote origin refs/heads/prototype/wp6.16-flow-3d` prints
  `a63c036d47a17eda49978401a65acafcc9a2d991`.
- `c144380` `docs: WP6.16 item 5, the flow's trial in 3D and its price`.
- `e7f5c96` `docs: WP6.16 records`.
- `docs: WP6.16 hand-off, implement`: this note and item 6's tick.

## Measured

- The push gate on the prototype's tree `fb8cc67`: passed, 412 s.
- `uv run just docs`: passed on `e7f5c96`'s tree.
- The trial's numbers are item 5's Outcome in [the plan](wp6.16-ver-17-on-a-3d-mesh.md).

## Decided

- The prototype's push needs HEAD on the prototype: the push hook reads HEAD's tree, not the pushed ref's. So
  `git checkout prototype/wp6.16-flow-3d`, push, then `git checkout ccr-c673cc9f-c36jx2`.
- The price uses the small charged pore at `maxh` 1.25 and wall 0.5 against its 2D twin as the measured bench
  (71 s + 8 s, 1.2 GiB). No analytic oracle for a charged pore's flow was measured. VER-14 on VER-83's cylinder is
  named but not measured.
- The `epnp-ns` ratio is 13 times, from the log (176.1 s against 13.7 s), not the earlier note's eleven.
- The WP plan's status is `implemented`, as WP6.15's was at this step; the ship writes `delivered`.

## Open

None.

## Next

1. `/np-ship wp 6.16` on Sonnet 5.5 at medium effort: read `.claude/workflow/helper.md`, then
   `.claude/skills/np-ship/SKILL.md`, on `ccr-c673cc9f-c36jx2`, the head of PR #640.
