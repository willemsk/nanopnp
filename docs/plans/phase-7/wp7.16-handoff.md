# WP7.16 hand-off, ship: REV-7.16-2 fixed, its review next

## Step

Ship, after the review: the pulled-in REV-7.16-2 is fixed and committed; its medium-effort review is next.

## Done

- `32792d4` fix: cap stage 2's deposit threads at the map's size. `density/union.py`: `SLAB_BYTES_PER_CELL = 32`,
  `deposit_threads()`, `deposit` runs on it; `tests/tier1/test_density.py`: the new
  `test_ver49_the_deposit_holds_no_more_slab_memory_than_its_map`, and the threaded-map test asserts its pool of 4;
  `docs/guide/running.md` *Threads and cost*; `changelog.d/wp7.16.md`; `REV-7.16-2` `fixed` with the measurements.
  `density/stage.py` is unchanged: the cap lives in `deposit`.

## Measured

- 2WCD stage-2 `deposit`, map 91.5 MiB, 7 slabs of 3,932,500 cells: tracemalloc peak 211.5 MiB at 1 thread and
  537.7 MiB at 4 before the cap; 211.5 MiB at both after. `ru_maxrss` rise agrees within 5 %.
- One slab's working set: 120 MiB, 32.0 B a cell.
- Time: 8.2 to 9.3 s on one thread; 4.3 to 4.8 s on four before the cap. After it, 2WCD runs on one thread.
- `tests/tier1/test_density.py`: 41 passed.

## Decided

- The cap leaves 2WCD on one thread: a float32 map (4 B a cell) takes a second thread only from 16 slabs, about
  63 million cells. A 600 x 600 x 800 grid takes 9.
- The author, shown that cap, answered "Keep the map-size budget (Recommended)": the cap stands.
- No specification clause states the deposit's thread rule, so none changed. The knowledge base never stated the old
  behaviour, so it is unchanged.
- Left as recorded: `docs/code_reviews/wp7.16.md`, finding 2 ("the cap is left to the author"), the plan's In brief,
  and `docs/plans/phase-7/current.md` lines 18 and 20, which still call REV-7.16-2 open. The ship updates the last
  where its own steps edit `current.md`.

## Open

- None.

## Next

Hand back `REVIEW` with `agent: np-reviewer` and `effort: medium`, on the diff `git diff 8667d1a 32792d4` alone (BF8).
Then hand back `WAIT` on PR #746.
