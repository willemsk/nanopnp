# WP7.16 hand-off, ship: the pulled-in REV-7.16-2

## Step

Ship, after the review (recorded at 8a4cd9c). The author pulled in REV-7.16-2 with the map-size budget.

## Done

- No commit of this step yet but this note. CI on 8a4cd9c: lint, tests (tier1), tests (tier2), documentation
  and changes succeeded; the `CI result` aggregate was still queued.

## Measured

- None yet.

## Decided

- The author's word: "Pull in REV-7.16-2 with the map-size budget". The budget is the map's own size in
  bytes; threads = `max(1, budget // slab_bytes)`, capped by `workers` and the slab count.

## Open

- None.

## Next

`np-builder` (WORKER) fixes `deposit` in `src/nanopnp/density/union.py` and its caller in
`src/nanopnp/density/stage.py`, measures 2WCD stage 2's peak at 1 and 4 threads, sets REV-7.16-2 to
`fixed`, updates the guide's *Threads and cost*, and commits. Then the next helper hands back `REVIEW`
(`np-reviewer`, `effort: medium`) on the builder's diff alone, then `WAIT` on PR #746.
