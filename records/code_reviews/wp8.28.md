# Code review wp8.28: Study's runs and setup, the plan's review

2026-12-22 · PR #1011, head `ee09c17` · scope: the plan
[`docs/plans/phase-8/wp8.28-studys-runs-and-setup.md`](../plans/phase-8/wp8.28-studys-runs-and-setup.md) and its
amendments (VER-121, Appendix A's FR-25, FR-27 and FR-31 rows, WB-140 to WB-142, the ruling record and the Phase 8
plan's WP8.28 entry), against `SPECIFICATION.md`, RUL-8.28-1 to RUL-8.28-3, RUL-8.10-6, RUL-8.10-7, RUL-P8.4-16,
RUL-P8.6-4, RUL-8.22-2, REV-8.10-5, WB-98, WB-102, WB-138, criterion 14 of the Phase 8 plan, the inherited plans of
WP8.10, WP8.21, WP8.31 and WP8.32, and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at
medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Fable 5.2 at high, the
author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `ee09c17` (`api/project/runs.py`'s `of`, `member`,
`staleness`, `_listed_by`, `_points` and `_finished`; `pipeline/run.py`'s `read_run` and `keyed_walk`;
`io/runs.py`'s `read_record` and `held_record`; `api/results.py`'s `differences`, `quantity_differences` and
`_scalars`; `api/sweep.py`'s `_run_point` and `_failed`; `io/store.py:Store.sweep_directory`;
`sweep/plan.py`'s point names; `gui/solver.py:_member`; `gui/web/queue.py`'s `Entry`, `Queue.drop` and
`Queue.retry`; `gui/web/runs.py`'s `queue_sweep` and `recorded_convergence`; `gui/web/study.py`'s `Listed`,
`listed_points`, `planned`, `_plan`, `_texts`, `forget` and `_runs_seen`; `gui/web/blocked.py:study_blocked`;
`gui/web/map.py`'s cells; `gui/workbench/outdated.py`'s `Outdated.of`, `_read`, `_files` and `_signature`;
`gui/workbench/frame.py:clean_store`; `gui/workbench/opened.py:Opened`; `gui/workbench/forms.py:FormField`;
`gui/workbench/suites/study.py`'s `states`, `map`, `runs`, `shown`, `pick`, `stale`, `rows`, `picked`, `_output`,
`_outputs_of`, `_Form._outputs`, `run_state` and its topics; `web/src/frame/Form.tsx:MultiControl`;
`web/src/frame/BottomPanel.tsx`'s *Retry*; `web/plugins/study/map.ts`'s *Run*; `tests/gui/gui_study.py:VIEWS`;
`tests/gui/suites/test_gui_study.py`'s tests of VER-108 (h), (i) and (k); and
`tests/tier1/gui/test_gui_study_side.py`'s `Bench` and its test of a misnamed output). The plan's words counted by
section. No test and no gate: the land gates the tree.

## Findings

All twelve are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the code.
None changes one of the author's three choices (RUL-8.28-1 to RUL-8.28-3), and none needed a new ruling. Finding 1 is
fixed both ways it offered, 2 more widely than proposed, and 6 by the first of its two proposals.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 259; D6; item 6; VER-121 (e) | Each `run.json` was still read many times: `recorded_convergence` calls `read_record`, `ProjectRuns.member` calls `held_record`, and one out-of-date answer reads every record of the study through `_listed_by`, then the run again through `read_run`. Confirmed, and the plan's oracle, a count of `io.runs.read_record`'s calls, would not have seen the readers that bind the function at import | Fixed: `recorded_convergence` takes the record from `replayed`; `ProjectRuns.of`, `newest_first`, `member`, `sweep_points` and `staleness` take `read=held_record`, which `staleness` gives to its listing, and `Outdated._read` passes `record_of` (items 1 and 6, which names `gui/web/runs.py` and `gui/workbench/outdated.py`). `Outdated` still reads a run's own files once for each answer, kept by its signature, so D6 and VER-121 (e) say so: (e) counts the reads of each `run.json`'s text over 100 copies of the state's run folder with the out-of-date answers left aside, then asserts that one answer reads its own run's record once and no other's |
| 2 | Important | Line 268; item 7; VER-121 (d), (f) | A solved point read *stopped* once its sweep was run again and cancelled, because an entry that ended other than done gave the point its word whatever the member file said. Confirmed: `Queue.drop` ends a waiting entry as failed, and `run_point` writes `failed`, `cancelled` or nothing | Fixed, more widely: a member that says `ok` is *solved* however a later entry ended, since that file can only be an earlier solve's; a process ended before it wrote is covered as a dropped entry is, and the row reads the same after a restart. Neither retry button takes such a point (item 8); VER-121 (d) and (f) assert it |
| 3 | Important | Line 66; D9; item 9; VER-121 (g) | `quantity_differences` returns every number both runs record, equal ones too, and leaves out one that a single run records, so *Numbers* would have listed equal values and the sentence for no difference would never show. Confirmed | Fixed: *Numbers* holds the rows whose two values are not equal; where the two records do not hold the same keys a note says that a number only one run records is not compared; where no row stands, one sentence. D9, WB-141 and VER-121 (g) say so, (g) with a run and a copy of its folder for the sentence |
| 4 | Important | Line 70; D13; item 14; VER-121 (h) | *Run all not run* found a study not run by its records, so a second press queued again each study whose first run waited or ran. Confirmed: `StudySide.map` reads `StudyRow.runs`, while the cell's *Run* is drawn on the state `empty` | Fixed: the button takes a study that has no record and no counted entry that has not ended, and `unrun` counts the same; VER-121 (h) presses it twice |
| 5 | Important | Line 292; D10; item 12 | The field would have been served the word the file misnames, `MultiControl` sends back its whole list, and the write refused it, with no checkbox to untick. Confirmed; nothing said how a study that forms no case is drawn | Fixed: the field's value holds the known words alone, so the misnamed word goes at the first tick as it does today; where the outputs are unknown the field is held with today's sentence. `test_study_side_an_output_the_study_misnames_goes_as_another_is_pressed` joins the tests rewritten; VER-121 (h) asserts it |
| 6 | Important | Line 100; D3; item 7; VER-121 (d) | `StudySide.picked` looks among the rows sent and falls back to the first, so shutting a sweep moved the pick from its point to the study's newest run. Confirmed | Fixed by the first proposal: a point picked stays the pick while its sweep is shut, resolved against the sweep's points, and *Runs* marks the sweep's row; the form and the three views keep what the user was reading. A restart forgets every pick, as it does today (`_Held`) |
| 7 | Important | Line 125; D4's grounding; item 7; VER-121 (d) | `StudySide.stale` maps a run folder to one row key, and two sweeps that share a point share its run folder, so one of the two rows lost its mark. Confirmed | Fixed: `stale` maps a folder to every row key that holds it; the grounding no longer says a point's row is marked as a run's is; VER-121 (d) has two sweeps whose members name one run folder |
| 8 | Important | Line 309; D11; items 13 and 14; VER-121 (h) | `study_blocked` resolves the case and looks for its files, while `keyed_walk` may refuse for a stage's key, and nothing said what the map then shows. Confirmed | Fixed: the map asks `preflight` only where `study_blocked` passes, and a refusal it raises is the verdict, worded as `_plan` words a sweep's, with no stage and no link; VER-121 (h) replaces `preflight` by one that raises |
| 9 | Important | Line 277; D7; item 8; VER-121 (k) | A picked sweep's counts stood in a note not marked quiet, and `useNotesSaid` says every note that changes. Confirmed | Fixed: the sweep's name is in the note `picked` and its counts, folder and dataset in a quiet note; VER-121 (k) picks a sweep |
| 10 | Important | Line 273; item 7; VER-121 (f) | An older failed entry of a point kept its `again`, so its queue line still offered *Retry* after *Retry failed* queued the point. Confirmed in `BottomPanel.tsx` | Fixed: queuing a point sets `again` to None on every earlier entry of its folder and index; VER-121 (f) asserts `Queue.retry`'s refusal |
| 11 | Important | Line 408; items 7, 9 and 10; VER-108 (h) | `solved` holds a sweep on disk, so *Runs* gains a row there and the tests of VER-108 (h), (i) and (k) count a row too many; two more views break the six unpackings of `VIEWS`. Confirmed | Fixed: item 7 amends VER-108 (h) and rewrites the tests that count *Runs*' rows, in the browser and in `test_gui_study_side.py`; items 9 and 10 name `tests/gui/gui_study.py`; D12, a Verification row and the list of rewritten tests say so |
| 12 | Important | Line 187; D11's grounding; item 14; VER-121 (h) | The kept summary was dropped by the study's files and the count of ended entries alone, and neither sees the store cleaned or an input file changed. Confirmed: `clean_store` names `frame:log` and `frame:store`, and `MAP_TOPICS` holds neither | Fixed: the summary is also kept by the size and time of each file `input_paths` names and by `Opened.cleaned`, which `clean_store` counts up; `MAP_TOPICS` gains `frame:store`; VER-121 (h) cleans the store. Item 14 names `gui/workbench/frame.py` and `gui/workbench/opened.py` |

**What the fixes moved besides.** D2's estimate rose from 715 to about 795 minutes; lanes still save under a quarter
(135 of 795), so the build stays serial. Item 6's done-criterion gains `tests/tier1/api/test_project_stale.py`, since
`staleness` takes a reader. A clean-up of the store by another program is not seen until the tool is shown again,
which drops the kept summary as it drops the kept plan. One out-of-date answer for a sweep's point still reads that
study's member files (`_points`); the plan leaves the speed of a long sweep opened to WP8.15, and its *Out of scope*
now names these answers.

## The word targets

With the fixes the plan holds 6,600 words against a target of 3,500: 1,741 in the grounding, 1,520 in the details
against 1,000, and 3,339 elsewhere against 1,500. Before the review it held 5,467, 1,368, 1,125 and 2,974. The twelve
fixes added about 1,130 words: some 370 are grounding facts the review found missing, 400 are steps of the details,
and the rest are clauses of nine decisions and the Verification rows. Each addition is a check, a grounding fact or a
choice that affects correctness, so the plan is kept whole (RUL-p988-3). The In brief is unchanged at 273 words. Open:
none.
