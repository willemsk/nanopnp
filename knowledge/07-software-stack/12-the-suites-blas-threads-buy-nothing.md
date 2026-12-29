---
type: Library Behaviour
title: 12. The suite's BLAS threads buy nothing; parallelism has to come from workers
description: The suite's BLAS threads buy nothing; parallelism has to come from workers.
tags:
- software
- library-behaviour
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
sources:
- id: wp33-plan
  resource: records/plans/phase-3/wp33-test-durations.md
  title: WP33 test durations plan (suite timing and BLAS thread measurements)
- id: wp43-plan
  resource: records/plans/phase-4/wp43-development-loop.md
  title: WP43 development loop plan, D8 (3.14 timings and coverage sysmon)
- id: wp44-plan
  resource: records/plans/phase-4/wp44-simplify-the-loop.md
  title: WP44 simplify the loop plan (test-impact selection removal)
tested_with:
  pytest: 9.1.1
  pytest-xdist: 3.9.0
  filelock: 3.32.3
  pyyaml: 6.0.3
verified:
- by: process:arithmetic
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/materials/test_corrections.py::test_fr16_an_edited_correction_file_is_read_again_in_the_same_process
  at: '2026-10-16T00:00:00Z'
---

## 12. The suite's BLAS threads buy nothing; parallelism has to come from workers **[verified][^wp33-plan]** {#12-the-suites-blas-threads-buy-nothing-parallelism-has-to-come-from-workers}

Measured on four cores over Tiers 1 and 2, then 923 tests. Serially the suite takes 6m10s whether
or not the BLAS threads are pinned to one. Pinned, it uses half the CPU time, so the threads were
spinning, not computing: the systems here are too small to split. Under `pytest-xdist`,
`-n 4 --dist loadfile`, unpinned workers oversubscribe the cores and the suite gets *slower* (7m20s).
With `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` all set to 1 it takes 3m19s.
CI and the push gate therefore run `-n auto --dist loadfile` with the three pinned.

`--dist loadfile` keeps each module's fixtures in one worker, so a module-scoped solve is paid once,
as it is serially. A failure that appears only under `-n` means a test depends on the order it runs
in, or on state another module leaves behind, and that is a real isolation defect.

`tests/conftest.py`'s `seeded_2wcd` computes 2WCD's stages 1 to 3 once per session, under a
`FileLock` in a directory every worker shares, and copies those artefacts into each test's own fresh
store. The store is content-addressed, so the bytes are the ones the test's own walk would write.
Tests that assert a *cold* computation (VER-55's build, the example executors, the VER-49 budget) do
not take the seed.

`-m tier2` on the command line *replaces* the `-m` of `addopts`, so `addopts` cannot be what leaves
the `slow` and `nightly` tests out: `tests/conftest.py` leaves them out, whatever `-m` says, unless
`--slow` or `--nightly` is passed (§7.6; source: `tests/conftest.py`,
`pytest_collection_modifyitems`). `-m tier2` therefore times the Tier 2 part of what the gate runs.

The Qt widget tests, removed at WP5.27, ran serially and alone. A test that waited 60 s for a real browser
page passed twice under `-n auto` on a 3-core macOS runner and then failed once, while the other two
workers were in the heavy solver modules; Chromium's helper processes starved of CPU is the likely
cause, not proven.

What profiling the suite taught, each measured (WP33, 3 October 2026):

- **Profile before sharing.** In VER-58's grounded-sphere test the mesh was 3 s and the lattice
  0.08 s of a 21 s solve; the closed-form oracle at 257,750 quadrature points was 19.4 s. A test's
  own oracle can be the cost, and evaluating it once per mesh rather than once per deposit order is
  sharing, not weakening it. A periodic trapezoid rule over an integrand even in `θ` can be summed on
  `[0, π]` with interior points doubled: the same rule, 7× cheaper there, equal to 9.5 × 10⁻¹⁶.
- **On 2WCD, stage 4 is 0.41 s and the C-alpha registration 3 ms; the default-size mesh is 8.2 s.**
  Seeding to the mesh is what saves time; seeding to the contour saves nothing.
- **An NGSolve mesh pickles to the bit, and a `.vol` does not**: the text format moved the ClyA
  reference mesh's vertices by up to 5.6 × 10⁻¹⁷ nm, enough to change its geometry digest.
- **Under the serial order, the first file to ask for a session seed carries it.** Read a per-file
  time with that in mind; between two like runs a single file's time also varies by up to 20 %.
- **`copy.deepcopy` and per-call `TypeAdapter` construction** were half of `build_plan` on the
  3,675-member sweep (12.3 s → 7.0 s once removed, WP33 D12).
- **Parsing the correction YAML dominated planning until it was cached by text.** PyYAML's pure-Python
  parser was 92 % of planning the 3,675-point reference sweep (29.4 s against 4.3 s cached); the cache
  is keyed on the file text, not on path and mtime, so an edit is re-parsed however quickly it was
  written (source: `materials/corrections.py`, `_parse`). **[tested: tests/tier1/materials/test_corrections.py::test_fr16_an_edited_correction_file_is_read_again_in_the_same_process]**
- **A walk is slow because it composes the stages, not because it repeats a check**: the executed
  examples and the 2WCD walks were 3 % of the tests and 59 % of the test time.

### 12.1 Two traps a per-test recording meets **[verified][^wp44-plan]** {#121-test-impact-selection-was-built-measured-and-removed}

A recorder of what each test touched was built and removed (§8.2.11 L2). What it taught stays true:

- **A warm `functools` cache hides a dependency from every test but the first**, so a recording of
  what a test touched must empty the caches first (`nanopnp_dev/modularity.py` caches its parse of
  every module).
- **A throwaway index must keep the real index's mtime.** Git re-reads an entry as racy only when
  the file is no older than the index file, and under `core.checkStat=minimal` it compares only
  whole-second mtimes and sizes. Copied with a fresh mtime, the index hid a same-size edit made in
  its second, and `git add -A` wrote the old tree. Copy it with `cp -p`; `gate.sh` does.
- **`sys._getframe` raises an audit event of its own**, and a `co_filename` can be `<frozen runpy>`
  or `<string>`, which `realpath` resolves against the working directory.

### 12.2 Collection order under xdist's `loadfile` **[verified][^wp43-plan]** {#122-where-the-time-goes-on-314-and-coverages-sysmon-core}

pytest-xdist 3.8's `loadfile` (a `LoadScopeScheduling`) re-sorts the files by their number of tests,
most first, unless `--no-loadscope-reorder` is passed, so the collection order only breaks ties.
Measured back to back on a quiet machine (12 October 2026), every schedule sat on the longest file's
floor and the spread between two like runs, 22 s, was as large as any difference between schedules:
no collection order buys time.

### 12.3 A worker's death under `loadfile` **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_test_that_ends_its_worker_runs_once_is_named_and_leaves_no_test_unrun]** {#123-a-workers-death-under-loadfile}

On Windows pytest-timeout ends the process of a test that meets its bound, so the bound's failure is a dead worker:

- pytest-xdist 3.8.0 queued again each file the dead worker had already finished. A worker handed one got no test and
  waited for ever, so the run hung with no summary and named no test. 3.9.0 queues the unfinished files alone.
- Both versions queue the file again with the test that ended the worker still in it. Under 3.9.0 that test ran nine
  times, once more for each of the eight restarts two workers allow, which for a bound of 600 s is 90 minutes.
  The scheduler of `tests/conftest.py` counts it as run before the file is queued, so it runs once. The hook
  `pytest_handlecrashitem` is too late: xdist first offers the queue to the other workers, and one that holds two
  tests or fewer took the file and ran the test again.
- 3.9.0 sends a file to a worker that ended after its last report was read and before its end was, and the send's
  `OSError: cannot send (already closed?)` stops the whole run with exit status 3. It failed 2 of 4 push gates on
  22 December 2026. The same scheduler puts that file back at the queue's front once the worker's channel has closed;
  an error from a worker that is still up stops the run as before.
  **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_file_sent_to_a_worker_that_just_ended_goes_to_another_and_the_run_goes_on]**
- The send can also succeed to a worker that is ending. xdist then names the file's first test as the one that ended the
  worker, and never runs it. All Windows legs of 23 December 2026 failed so. The likely reason is that the venv's
  `python.exe` starts the interpreter as a child, so a kill ends the first while the second still holds the pipe; this
  is inferred from the logs, and the same output was reproduced on Linux by ending a worker after its send. The
  scheduler therefore names no test for a worker that reported none as started, and puts its files back.
  **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_worker_that_ends_with_a_file_it_never_started_leaves_no_test_unrun_and_blames_none]**
- With no test named, a run whose workers all end before a test would exit 0 at xdist's restart limit, having run
  nothing. The scheduler fails a run that ends with tests still waiting.
  **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_run_whose_workers_all_end_before_a_test_fails_though_no_test_did]**
- xdist gives out no test until every worker has collected. A run that reaches the restart limit before then has none
  waiting, and also exited 0 once one worker had collected. The scheduler fails it too.
  **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_run_that_ends_before_every_worker_collected_fails_though_no_test_did]**
- xdist's `load` and `worksteal` meet the same race in `_send_tests`, and `worksteal` also in its request for tests
  back. Both take the test that ended a worker out of the queue themselves, so they never ran it again, but the send's
  error stopped the run, and a test that never started could be named. The suite's schedulers cover both, with one
  limit: a worker that had already run a test, and ends while it holds the next one unstarted, still has that one named
  as the test that ended it, and that one does not run.
  **[tested: tests/tier1/architecture/test_worker_ended.py::test_a_worker_that_ends_as_tests_are_asked_back_leaves_no_other_test_unrun]**
- The stacks that pytest-timeout prints did not reach the CI log. The summary's line,
  `worker 'gw0' crashed while running '<test>'`, is what names the test.

[^wp33-plan]: `records/plans/phase-3/wp33-test-durations.md` (suite BLAS thread and extended-test timing measurements).
[^wp43-plan]: `records/plans/phase-4/wp43-development-loop.md`, D8 and item 10 (CPython 3.14.6 suite timings and the collection order under xdist).
[^wp44-plan]: `records/plans/phase-4/wp44-simplify-the-loop.md` and `SPECIFICATION.md` §8.2.11 L2 (test-impact selection measurements and removal).
