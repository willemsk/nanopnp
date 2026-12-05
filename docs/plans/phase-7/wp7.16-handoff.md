# WP7.16 hand-off, ship: the medium review's doubt goes to np-builder

## Step

Ship, after the review: the REV-7.16-2 pull-in's medium review is back; one small finding goes to `np-builder`, then a
medium review of that diff alone, then `WAIT` on PR #746.

## Done

- `32792d4` fix: cap stage 2's deposit threads at the map's size.
- `2dd70f3` fix: close the review gaps in the deposit's thread cap (reviewer: "never" became "beyond one slab" in
  `deposit_threads`' docstring, `docs/guide/running.md` and `REV-7.16-2`; report `docs/code_reviews/wp7.16-2.md`).

## Measured

- Review of `git diff 8667d1a 32792d4`: density tests `-k ver49` 40 of 40 before and after the reviewer's fix.
- Package cost so far (carry, no --since): 1 session, 18 sub-agents, 5.1 agent hours, 8 touches; claude-fable-5-2 0.06 M
  out, 7 M cached; claude-opus-5-5 0.46 M out, 68 M cached; claude-sonnet-5-5 0.01 M out, 1 M cached.
- CI on `b33ad52`: lint, docs, changes passed; tiers 1-2 running at last read. The `CI result` failure on `257659e` was
  its tier jobs cancelled by the push of `b33ad52`.

## Decided

- The reviewer's doubt (axis 3) is a small finding (BH1), fixed now, no row: `SLAB_BYTES_PER_CELL = 32` counts the batch
  as 8 B a cell, true only for a slab of `SLAB_CELLS` cells; at n about 1415 to 2000 the slabs held exceed the map by up
  to about 25 %. The map is unaffected.
- The reviewer left the choice: divide by `slab_cells * 24 + BATCH_TERMS * 32` (the two threaded tests, slabs of 2n²
  cells, then also patch `BATCH_TERMS`), or keep the constant and say in its comment that it holds for slabs near
  `SLAB_CELLS`. The builder takes the first; 2WCD stays at 120.5 MiB a slab, one thread.
- Records still to bring to merged state in the record commit: `docs/plans/phase-7/current.md` lines 18 and 20 and
  `docs/code_reviews/wp7.16.md` finding 2 still call REV-7.16-2 open (it is `fixed`).

## Open

- None.

## Next

The helper that follows reads the builder's reply, takes its commit's diff, and hands back `REVIEW` with
`agent: np-reviewer`, `effort: medium`, on that diff alone (BH1). Then it brings the records of `wp.md` §4 steps 2-4
to their merged state (delete this note, `current.md` lines 18 and 20, `wp7.16.md` finding 2, the plan's Outcome with
the cost above) as `docs: WP7.16 review recorded`, and hands back `WAIT` on PR #746 with `land: yes`.
