# WP7.16 hand-off, ship: the builder's slab-cost fix goes to a medium review

## Step

Ship, after the review: the builder fixed the medium review's small finding (`6f7157f`); a medium review of that diff
alone (BH1) is next, then the records and `WAIT` on PR #746.

## Done

- `32792d4` fix: cap stage 2's deposit threads at the map's size.
- `2dd70f3` fix: close the review gaps in the deposit's thread cap.
- `6f7157f` fix: count stage 2's slab cost per cell and per batch term (builder). `SLAB_BYTES_PER_CELL = 24`, new
  `BATCH_BYTES_PER_TERM = 32`; `slab_bytes = slab_cells * 24 + BATCH_TERMS * 32`; the two threaded tests patch
  `BATCH_TERMS` to 10_000 (pool test budget 11, pool 4; cap test budget 3). `REV-7.16-2` gives the new formula.

## Measured

- Builder: `uv run pytest tests/tier1/test_density.py -k ver49` 40 passed, 1 deselected, 19.8 s.
- Package cost so far (carry, no --since): 1 session, 18 sub-agents, 5.1 agent hours, 8 touches; claude-fable-5-2 0.06 M
  out, 7 M cached; claude-opus-5-5 0.46 M out, 68 M cached; claude-sonnet-5-5 0.01 M out, 1 M cached.

## Decided

- The finding was small (BH1): fixed, no row. The builder took the first of the reviewer's two options.
- `docs/guide/running.md` line 94 still reads "beyond one slab its slabs never hold more memory than the map"; the
  fix makes it true, but the word "never" stays to reword in the record commit.
- Records still to bring to merged state in the record commit: `docs/plans/phase-7/current.md` lines 18 and 20 and
  `docs/code_reviews/wp7.16.md` finding 2 still call REV-7.16-2 open (it is `fixed`).

## Open

- None.

## Next

The helper that follows reads the medium reviewer's reply on `git diff 2dd70f3 6f7157f`. If it is clean, it brings the
records of `wp.md` §4 steps 2-4 to their merged state (delete this note, `current.md` lines 18 and 20, `wp7.16.md`
finding 2, `running.md` line 94's "never", the plan's Outcome with the cost above) as `docs: WP7.16 review recorded`,
and hands back `WAIT` on PR #746 with `land: yes`. A small finding goes back as `WORKER` for `np-builder`.
