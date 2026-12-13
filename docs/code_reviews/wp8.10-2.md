# Code review wp8.10-2: the pulled-in REVs of Study and the runs

2026-12-12 · PR #835, head `b7bd7831` on base `365be71d` · scope: the fix of the two pulled-in review items alone
(§8.2.56 BF8), `git diff 365be71d..b7bd7831` (2 commits, 21 files; the code in `e6393e47`, the records and the
hand-off note in `b7bd7831`), against the plan [`docs/plans/phase-8/wp8.10-study-and-the-runs.md`](../plans/phase-8/wp8.10-study-and-the-runs.md)'s
D8 and `listed_runs`, RUL-8.10-6 with its pointers in RUL-8.10-1 and RUL-8.10-5, WB-45, WB-98, WB-102, VER-108 (j),
REV-8.10-3 and REV-8.10-4 · reviewer: `np-reviewer`, Opus 5.5 at low effort, with no `/code-review` hunt as input ·
status: completed. [The first report](wp8.10.md) is the package's review, whose findings 1 and 2 these fix.

Checks run, after the fixes: `uv run pytest tests/tier1/test_gui_study_side.py` (10 passed). No benchmark, sweep,
`gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/study.py:516`, `src/nanopnp/gui/web/runs.py:112` | Axis 2 (WB-45: a run opened from its queue line draws its convergence; D9; RUL-8.10-6: a sweep's point not listed). `_queued` gives every entry of a study, a sweep's point among them, the tool `study:runs`, so a point's line still opens Runs with `entry=<n>`; `listed_runs` no longer lists a point, so `picked` finds no row of that number and falls back to the newest run. A waiting or running point's line now opens another run's convergence and lines, REV-8.10-4's symptom, where the base listed and picked it; the side still follows the point (`study_entries`), redrawing a plot that is not its own. The classic shell's rebuild, `queue_rebuild`, is the same, but the rebuilt workbench queues none. Confirmed by reading `picked`, `_queued` and the frame's queue line | Left to the author: either fix chooses what a point's line opens, against WB-45 and RUL-8.10-6's list, and is more than a small edit. Recommended: Runs draws a point picked from its line, unlisted and uncounted, named by its sweep label (`picked` returns an unlisted row for an uncounted entry of the study), so WB-45 holds and *Runs* keeps RUL-8.10-6's list; else the point's line opens Sweep's *Points*. **Outcome:** the author, "Pick the most long term stale solution", read as the most stable one: every queue line opens a row that is listed, with no hidden picked state. Fixed (`5ff7999e`) on RUL-8.10-7: *Runs* lists each sweep point the queue holds as a row of its own under *The sweep's points*, by its label and uncounted, and `picked` finds it |
| 2 | Nit | `src/nanopnp/gui/workbench/frame.py:408`, `src/nanopnp/gui/web/study.py:814` | Axis 1 (cost). `FrameSide.queue` now calls `queue_places`, which for each study with a counted entry builds a `StudyModel` and runs `listed_runs`: `runs.of` reads and validates every `run.json` of the study, and each is stat'ed. The pump publishes `frame:queue` at each move of the queue, up to every 0.25 s while a run says anything, and counted entries stay in the queue for the session; before, a queue read touched no file. Study's own views already pay this per read, so it doubles, not creates, the cost. A doubt: not measured | Left to the author. Recommended: keep the places per study keyed by the record folders' names and `run.json` mtimes (a `scandir` and a stat, no parse) and the counted entries' numbers and states, recounting only where one moved. **Outcome:** the author, "Cache the count, fix now (Recommended)". Fixed (`5ff7999e`): `QueuePlaces`, held by `FrameSide`, as recommended; no change of behaviour |
| 3 | Nit | `src/nanopnp/gui/workbench/suites/study.py:1500` | Axis 2 (WB-80: the words a user reads say what is so). The form said "It wrote no record; the log says why." for every ended entry, a *done* one with no record the study holds among them, where the log says only that it finished and where. Confirmed | Fixed (`066ff875`): a failed entry keeps the line; a done one says "Its record is not among the study's runs." |
| 4 | Nit | `knowledge/07-software-stack/the-study-suite-in-the-rebuilt-workbench.md:42` | Axis 1 (the knowledge base's marks: a `[tested]` claim is true). "A picked entry stays picked while the queue holds it, so its queue line never opens another run" is false for a sweep's point (finding 1). Confirmed | Fixed (`066ff875`): the claim names the study's own runs |
| 5 | Nit | `src/nanopnp/gui/web/study.py:751` | Axis 1 (§8.4.2). `Listed.number` was "None for a record of an earlier session"; it is None for any record no entry of the queue wrote, one written outside the workbench during this session among them, as `listed_runs` orders it. Confirmed | Fixed (`066ff875`) |
| 6 | Nit | `src/nanopnp/gui/web/study.py:791` | Axis 2 (WB-98: each run listed once). Between the child writing a run's `run.json` and the next poll setting its entry *done*, `runs.of` holds the record while the entry has not ended, so the run is listed twice, the record placed after every entry queued before it was written. The queue lines' places do not move, and the base had the same window. A doubt: one pump tick, 0.25 s | Left to the author. Recommended: accept it; the parent cannot tell the running entry's folder before its `Finished` event. **Outcome:** accepted as is, as recommended; no fix |

The fix commits are `066ff875` (3 to 5) and `5ff7999e` (1 and 2, on the author's answers); finding 6 is accepted
as is. Open: none.

## Checked and found true

- **One count (REV-8.10-3).** `listed_runs` orders the study's counted entries by `queued`, ties broken by the entry's
  number, and the records no entry wrote by their `run.json` mtime, with 0 as the tie-break; an ended entry whose
  `run.directory` names a record the study holds is that record's row at the entry's queue time, its `number` kept,
  so runs that end out of queue order keep their places. An ended entry whose `run.directory` is set but names no
  record `runs.of` holds, or is `None`, is its own row. A record of an earlier session, written before any entry of
  this one was queued, takes its place before them. `queue_places` reads the same rows, so the line's
  `<study> run <n>`, which the frame's `plainEntry` writes "Run n of <study>", is the row's place. The queue never
  drops an entry within a session, so "while the queue holds it" is the session; after it, a record is placed by its
  write time, which RUL-8.10-6 rules.
- **Not counted.** `Entry.counted` defaults to False; only `queue_run` without `upto` sets it, and both shells call it
  so. A sweep's point, a rebuild (`queue_rebuild`), a build and `boot_project`'s walk are neither counted nor listed,
  and their records do not reach `runs/<study>` but a rebuild's, which is the rebuilt record already listed.
  `study_entries` is unchanged, so `follow`, `_signature` and `Opened.run_due` still follow every entry of the study.
- **Picked (REV-8.10-4).** `picked` maps `entry:<n>` to the row whose `number` is `n`: the entry while it waits, runs
  or ended with no record, its record's row once it wrote one; `run_state` says *failed* or *stopped* (cause
  `dropped`) for an ended entry without a record, `blocked`, so the tree no longer calls the study *solved*.
- **The layering.** `gui/workbench/frame.py` already imports `gui.web.builds`, `changes`, `fields` and `queue`; one
  more import from `gui.web` is the same edge, and `study.py` imports no NiceGUI.
- **The words.** "failed, a check refused it", "failed, it broke off" and "stopped before it ended" map `Cause`'s three
  values; a failed entry with no cause reads as broken off. No identifier stands in a text the user reads.
- **The tests.** The two new side tests check the count, the labels from `FrameSide.queue`, the picked key and the
  tree's state, the plan's mechanisms; VER-108 (j)'s added assertion reads the line before the click and the marked
  row's place after it, one count. Neither passes for the wrong reason: the fixture's record is place 1, the sweep's
  point keeps its label, and the refused entry's key is asserted, not the fallback's.
- **The records.** RUL-8.10-6's row, its holds line and the pointers in RUL-8.10-1 and RUL-8.10-5; WB-98, WB-102 and
  VER-108's header and (j); D8, the `listed_runs` bullet, the Verification row and the Outcome; REV-8.10-3 and
  REV-8.10-4 set fixed; the changelog fragment and the knowledge log line; PR #835's body names RUL-8.10-6 and the
  two items fixed in `e6393e47`.
