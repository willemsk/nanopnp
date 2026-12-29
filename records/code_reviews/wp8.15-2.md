# Code review wp8.15-2: the performance package, part 1, the measures and what the server sends

2026-12-24 · PR #1049 (`claude/optimistic-wright-2ey92v`), part 1 of the stack #1049, #1050, #1052, base `bcdbe0a1`,
head `a1253b38` · scope: `git diff bcdbe0a1...a1253b38`, against items 1 to 7 of
[the plan](../plans/phase-8/wp8.15-the-performance-package.md) (D1, D2, D6, D7, D8, D13), VER-124 (a) to (f) and (k) to
(r), FR-27, IF-09, QR-13, §5.3.2's NOTE on the store's clean-up, WB-23, WB-147, RUL-8.15-3, RUL-8.15-4 and
`.claude/rules/{python,tests,physics-numerics,user-docs,internal-docs}.md` · reviewer: `np-reviewer`, Opus 5.6; the
`/code-review` hunt gave six leads, all confirmed · status: completed.

Checks run: the source, the tests, the specification, the guides and the kept scripts read whole; of the audit's JSON
only its head and its `bytes` marks, and neither the recorded answers of `web/tests/answers/` nor the digest's
picture; each lead traced from its caller to the wait or the cache it names; the key of `shared_meshes` compared with
all that `_ingested` reads of a case; the order of the server's locks traced for a cycle. Tests run after the fixes:
the Tier 1 files of `gui/` for study, analysis, frame, follow, turn, behind, workbench, scenes, continuum, molecular
and settings; of `api/` for the stale runs, the forks, the store and the case; `core/test_paths.py`,
`core/test_documents.py`, `sweep/test_forecast.py` and `architecture/`: all passed, three skipped. Each new test fails
on the reviewed source. No gate, no whole tier, no browser or component test, no benchmark, no `--nightly`. The
recorded speeds were not measured again.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/outdated.py:154`; specification axis (D13, VER-124 (p)). The hunt's lead 1 | Confirmed. The pump awaits `_run_due`, and the watch in it waited up to 2 s for the turn, also with no run to read. The queue's ticks, a solve's progress and the follower's poll stood still meanwhile | Fixed: the watch asks for the turn without waiting, only where a run is to be read. Where the turn is taken it looks again 0.5 s later, and once reads have kept it out for 2 s it reads beside them |
| 2 | Important | `src/nanopnp/gui/web/turn.py:97`, `src/nanopnp/gui/web/behind.py:103`; specification axis (VER-124 (r)). The hunt's lead 2 | Confirmed. *Run sweep* and *Write cluster script* wait for the plan inside `TURN.beside`, and the plan's first step waits for them, until the entry is 2 s old. The follower's lock is held, so every other write waits too | Fixed: `Turn.apart` gives the turn up and has nothing make way for the call while it waits; after the wait the call is made way for again |
| 3 | Important | `src/nanopnp/api/project/runs.py:521`; specification axis (VER-124 (l)). The hunt's lead 3 | Confirmed. One study's unreadable folder raised out of `each_staleness`, failed every list of runs and ended the watch | Fixed: the study is left out. A run that no study read lists then has no answer, since it may be a sweep's point, which would read as out of date by its own swept value |
| 4 | Important | `src/nanopnp/api/project/runs.py:1050` and `:1208`, `src/nanopnp/gui/web/analysis.py:192`; specification axis (RUL-8.15-4). The hunt's lead 4 | Confirmed. A plan or a manifest that failed to open once was kept as empty under a stamp that does not move | Fixed: a file that does not open raises inside the cache, which then keeps nothing. The test covers the plan and the manifest's files; the deviations have the same fix and no test of their own |
| 5 | Important | `src/nanopnp/gui/workbench/outdated.py:121`; specification axis (VER-124 (l), RUL-8.15-4). The hunt's lead 5 | Confirmed. A model or parameter file outside the project is read for the first run that recorded it, and was stamped for each run at its own turn, so a save between two runs paired the old content with the new stamp | Fixed: one pass stamps each such file once, before the first run that recorded it is compared. Signing every run first, as the lead proposes, would read 1,000 manifests before the first answer |
| 6 | Important | `tests/tier1/core/test_paths.py:36`; standards axis (`tests.md`, *Respect file-time resolution*). The hunt's lead 6 | Confirmed by reading; not seen to fail | Fixed: the folder's time is moved by 2 s with `os.utime` after each step |
| 7 | Minor | `docs/design/workbench.md:189`; standards axis | Confirmed. The sentence added on a waiting plan cut the one on *Cluster script* in two and joined its end to a clause on held buttons | Fixed: the sentence on *Cluster script* stands before it |
| 8 | Minor | `src/nanopnp/api/case.py:54`; standards axis (`python.md`, *Public symbol*) | Confirmed. `CaseSource`, in `api/case.py`'s `__all__`, was built from `(text, path, base)` and is now built from `(path, base, write)`, and two sources that differ in their text alone compare as equal. Nothing in the repository builds or compares one | Left to the author: the changelog is part 3's. Recommended: one **Changed** line in `changelog.d/wp8.15.md` |
| 9 | Minor | `src/nanopnp/gui/web/study.py:167`; specification axis | Confirmed by reading, in older code. `record_of` keeps None for a run record that fails to open once, as in finding 4, so the run leaves the lists until its record is written or the server restarts. The diff reads the marks, the impacts and the results tree through it too | Left to the author (RUL-p988-4). Recommended: a review item; have `record_of` keep nothing where the file does not open |
| 10 | Minor | `src/nanopnp/gui/workbench/outdated.py:127`; specification axis | Confirmed by reading, in older behaviour that the diff kept. A run whose files refuse once, or whose study does not read, is kept as not out of date until something in its signature moves | Left to the author (RUL-p988-4). Recommended: the same review item; read such a run again after a pause that grows, since one that never reads would otherwise be read at every look |
| 11 | Minor | `specification/history/wp8.15-the-performance-package.holds.yaml:3`; standards axis (records) | Confirmed. RUL-8.15-3 still reads "open: WP8.15's item 6", which this part built, and does not name §5.3.2's NOTE | Left to the author: the ruling's row says the same, and the records are part 3's. Recommended: close it there, with RUL-8.15-4's items 6a and after |

Findings 1, 2, 3 and 5 are written into VER-124 (l), (p) and (r) with their fixes.

## Checked and found true

- **The arrays sent once (D1, VER-124 (a), (b)).** The key covers the dtype, the shape and the bytes sent. A key that
  the server does not know changes nothing, and the page refuses an array left out that it does not hold. `Source`
  passes the last answer on, and the map's drawing copies the points it lifts, so no held array is written to.
- **The marks' topic (D2, (c)).** Mesh's marks alone listen on it; no scene, form or tool does. The audit's `after` has
  no array sent again at any step, and no scene read at a probe.
- **The store's mark (D7, (e), (f)).** It is written in a `finally` and fails no clean-up. The workbench's own clean-up
  is taken by `settle`, with the setting on or off, and the folders' look treats a folder time under 2 s old as unknown.
- **The forecast (item 6f, (n)).** The key of a shared mesh holds the path, the format, the groups, the required names,
  the permittivities, the model and `solved`, which is all that its gates read of a case. No gate, tolerance, form or
  flux changed, and the mesh gates run once a distinct key.
- **The plan behind a read (item 6h, (r)).** The answer carries the basis it was made of, checked again when the work
  ends. No run starts from an outline: the queue and the script wait for the whole check.
- **The locks.** No thread that waits for a kept answer holds what its maker waits for, but for finding 2.
- **Tests.** Each new test guards a mechanism that VER-124 names, within the test scope. None was dropped.

## The fix after the review

The follower takes a run's stamp from the record's reader (VER-89 (c)), which the early run on the reviewed head asked
for. It was reviewed on its own diff: no finding. The follower still compares the time and the size alone, a run without
a record is still left out, and `record_stamp` answers as before for its other caller, `gui/web/study.py`. The run
record's, the follower's and the architecture's Tier 1 tests passed on it. The times its message gives were not measured
again.
