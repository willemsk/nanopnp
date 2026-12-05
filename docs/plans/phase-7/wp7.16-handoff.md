# WP7.16 hand-off

**Step.** Implement: items 1 to 6 done and ticked; item 7 judged, its Outcome written, unticked until the author
answers the question below.

**Done.**

- Items 1 to 6, as their ticks and Outcomes say.
- This note's commit: item 7's Outcome in `docs/plans/phase-7/wp7.16-the-speed-up.md` and
  `docs/project/review/REV-7.16-1.md` (`reduce_map` on 2WCD, 6.0 %, carried).

**Measured.**

- The record `$G/speed-up.json` (`G="$(git rev-parse --absolute-git-dir)/speedup"`) holds `tube` (`before`, `plain`,
  `fresh`, `untasked`), `judgement` and `walks` on `7af3df0`; item 7's Outcome tables them.
- The quick-start's solve stage, scratch runs, unpinned: 8.8 s committed; 3.1 s untasked; 1.8 to 2.3 s with the task
  manager on four and `threadpoolctl.threadpool_limits(1, user_api="blas")` around it.

**Decided.**

- D4 and D5 adopted by their rules; no revert.
- The quick-start's slowdown is not a registered limit's miss, but it is item 4's and the first example's, so it is
  put to the author, not carried silently.

**Open.** Put to the author (handed back as `ASK`):

> The threaded assembly makes the quick-start example's solve 2.8 times slower on four cores. How should it be
> fixed? (1) Hold the linear algebra to one thread while the assembly uses every core, adding the small
> threadpoolctl package (Recommended); (2) undo the threaded assembly; (3) keep it and carry the slowdown as a
> review item.

**Next.** Read the author's answer in your prompt.

- (1): `uv add threadpoolctl` (floor the locked 3.8.0); in `src/nanopnp/solve/stage.py:_task_manager`, enter
  `threadpool_limits(1, user_api="blas")` with `ngs.TaskManager()` (import at the top: it is not on the deferred
  list of `.claude/rules/python.md`); add a row to `specification/02-product-overview.md` §2.6 (threadpoolctl, BSD-3, the solve's
  BLAS held to one thread inside the task manager) and a NOTE to QR-07 or the place RUL-7.16-3 is written, with the
  ruling recorded as RUL-7.16-5 in `specification/history/wp7.16-the-speed-up.md` and its `.holds.yaml`; `docs/guide/running.md`, *Threads
  and cost*, then says so (item 9). Run `tests/tier1/test_threaded_assembly.py`, then the quick-start check:
  `env -u OMP_NUM_THREADS -u OPENBLAS_NUM_THREADS -u MKL_NUM_THREADS uv run python -m nanopnp.validation.speedup
  _walk <case> <store>` on `costs.quickstart_case`, expecting a solve stage near 2 s. Append its numbers to item 7's
  Outcome, tick item 7, commit with `land: yes`; item 8's `whole` then runs on the capped code.
- (2): `git revert 033b8b5` (resolve `core/threads.py`, which item 5 shares), note it in item 7's Outcome, tick,
  commit.
- (3): write `docs/project/review/REV-7.16-2.md` with the Outcome's timings, tick item 7, commit.

Then item 8: `speedup.py`'s `whole --variant pardiso`, then its `RUN` (the plan's *The `RUN`s*).
