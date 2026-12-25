# Code review wp8.17: the guided route and the full guide, the plan's review

2026-12-25 · PR #1079, head `d14687c` · scope: the plan
[`docs/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md`](../plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md)
and its amendments (VER-126, Appendix A's FR-36 row, WB-151 to WB-155 and the ruling record), against
`SPECIFICATION.md`, RUL-8.17-1 to RUL-8.17-6, WB-08, WB-107, WB-110 and WB-139, criteria 10 to 12 of the Phase 8 plan,
and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting
only (RUL-p855-1); the fixes by a fresh `np-planner`, Fable 5.2 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `d14687c`, whose `src/`, `web/` and `tests/` are those
of `8a9b894` (`io/store.py`'s `cleaning`, `evict`, `remove`, `_remove`, `_entries`, `_open_gate` and `_lock`;
`io/project.py`'s `ITEM_NAME`, `valid_name`, `ProjectFile` and `project_lock`; `api/project/storage.py`'s `kept` and
`clean`; `api/project/runs.py`'s `of`, `sweeps`, `_listed`, `_points`, `member`, `_swept_study`, `_files`,
`_manifest_files` and `_strays`; `api/project/studies.py`'s `case`, `new` and `clone`; `api/project/folder.py`'s
`free_name`, `store`, `changing` and `_linked`; `api/project/problems.py`'s `changes` and `reset`;
`api/project/models.py`'s `new`, `set_values`, `_edited`, `_cover` and `_same_as_source`; `api/case.py`'s `source` and
`with_`; `api/session.py:Session.run`; `pipeline/run.py`'s `input_files` and `run_document`; `core/paths.py:structure_file`;
`gui/workbench/history.py`'s `WINDOW_KEYS`, `Recording`, `step_of`, `undo`, `redo`, `_apply`, `_set`, `_check` and
`forget`; `gui/workbench/held.py`; `gui/workbench/opened.py:Opened`; `gui/workbench/follow.py:Follow._named`;
`gui/workbench/frame.py`'s `UNRECORDED`, `new_model`, `clone_model`, `rename_model`, `delete_model`, `new_study`,
`clone_study` and `reset`; `gui/workbench/suites/library.py`'s `_Shown`, `tidy` and `_of`;
`gui/workbench/suites/physics.py`'s `_choose_set`, `_preset`, `_followed` and its fields' `resets`;
`gui/workbench/suites/served.py:write_value`; `gui/web/changes.py:listed_changes`; `gui/web/physics.py`'s `unread` and
`declared_unread`; `gui/web/runs.py`'s `_queued` and its requests; `gui/web/study.py:request`; `gui/web/builds.py` and
`gui/web/meso.py`'s `request`; `gui/solver.py`'s walk; `io/defaults.py`'s `SWITCH_PATHS` and `mapping_changes`;
`web/src/frame/Settings.tsx:StoreBlock`; `web/tests/frame/settings.test.ts`; `.claude/scripts/gui/pore.py:cut`). The
plan's words counted by section. No test and no gate: the land gates the tree.

## Findings

All eleven are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the code.
None changes one of the author's rulings (RUL-8.17-1 to RUL-8.17-6), so none went back to the author. Where the review
offered two fixes, the disposition says which was taken and why.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 286; item 5; D6 | `clear_deleted` held `Store.cleaning()` and called `Store.evict(only=)`, which takes `cleaning()` again. The gate is a blocking lock on a new handle (`_open_gate`), so the clean-up would wait for ever. Confirmed | Fixed: `Store.evict_only(digests)`, new, removes through `_remove` and takes no lock; `clear_deleted` calls it inside its one `cleaning()` and calls neither `evict` nor `remove`. The grounding says why; VER-126 (e) asserts that the clean-up returns with the gate free, on the project's own store |
| 2 | Important | Line 53; D6 | The clean-up, unrecorded, changed the project file's `deleted`, and `History._check` refuses and empties the history where a key no longer holds what the step left. Undo of a deletion after the clean-up was refused with a false message. Confirmed | Fixed by the first proposal: `History.step_of` leaves the key `deleted` out of every step, as it leaves `schema`, so `_check` and `_set` never compare or write it. The undo then brings the study back without its runs, which D6 and WB-153 now say; VER-126 (g) asserts delete, clean up, undo, with the earlier steps kept |
| 3 | Important | Line 185; items 5 and 6; D6 | `History._set` writes a step's files itself, so the undo of *New study* or of a first study, and the redo of a deletion, removed a study with runs and listed nothing. A later study of the name would show the runs as its own. Confirmed: a run is no step, so the creation is still the last step | Fixed by listing, not by refusing, since a refused step would block every earlier undo: `ProjectStudies.relist(gone)` lists a study that is gone while runs of its own are kept and takes off a name that is a study again, and `History._set` calls it after each undo and redo (D6, items 5 and 6, WB-153). VER-126 (d) and (g) assert both directions |
| 4 | Important | Line 286; item 5; D6 | `ProjectRuns._listed` goes by name: a case named `x` run through the project's session lies in `runs/x/`, and `sweeps` gives a sweep of another case to the study whose name it has. The clean-up would remove both, against D6's "never a run made outside a study". Confirmed: a study's run records `studies/<name>.yaml` as its `case` file, and a case made in memory records none | Fixed by the first proposal, which removes less: `ProjectRuns.kept_of(name)` takes the runs whose manifest names the study's file and the sweeps whose plan's base is that file, and the dialog's count, Analysis's list and the clean-up all read it. What is left under the name stays in no list, as the details say. VER-126 (d) and (e) and the Verification row give both kinds the deleted study's name |
| 5 | Important | Line 334; items 13 and 14; D3 | "A step counts as done where a later one is" let a bias set earlier mark steps 1 to 4 done, so the route opened at *Run study* over a structure never prepared. Confirmed | Fixed: step 4 is done where step 5 is, and steps 1 to 3 where step 6 is, since a run that waits, runs or stands went through them; no other step is done by a later one (D3, the details). VER-126 (i) gains a study with a bias set and nothing built, whose step is the first |
| 6 | Important | Line 264; item 1; D7 | *Reset* on a correction was undefined for a fork and through a study: `problems.py:reset` through a study writes a fork with `defaults=`, which the plan kept at the schema's `none`, and a fork that follows a source holding `none` stays off, against VER-126 (b). Confirmed | Fixed: the details hold a table of the five cases. A model that is no fork takes the validated value; a fork's own value goes back to its source's, as today; a fork that reads the value from its source holds the validated one itself; through a study, `reset` sets the validated value in the fork in place of `defaults=`; a study's override goes as today. VER-126 (b), D7 and WB-154 say the same, and the Verification row names the six models the test builds |
| 7 | Important | Line 361; items 4, 6 and 9 | Item 4's done-criterion needed `delete_study` and `first_study`, which arrive in items 6 and 9, and item 6's needed the first study's undo, which is part 2's. Confirmed | Fixed: item 4 asserts (h) for the writes that exist then, item 6 takes (g) but its first study and (h) for a study deleted, and item 9 takes (g)'s first study and (h) for the items a first study makes |
| 8 | Important | Line 275; item 4; D9 | `suites/library.py:tidy` calls `move_model`, and `follow.py:Follow._named` calls `history.forget`; item 4 named neither file. Confirmed | Fixed: item 4 names `follow.py` and the Library's suite, with `test_gui_library_side.py` and `test_gui_follow.py`, and the grounding lists all five callers. Wider than reported: the Library's `_Shown` holds a picked model, a study and ticks by name, which only `tidy` cleared, so it registers with `Opened.follows` as the other five suites do |
| 9 | Important | Line 48; items 9 and 10; D1 | No assertion of VER-126 covered the example pore, half of RUL-8.17-2. Confirmed | Fixed: (a) asserts that `structure_file` finds the shipped file, that it holds chains A to L alone and that its first study holds C12; (g) that the write `first-study` with `example` makes its study; (n) that *Use the example pore* sends that write. `first_study` builds nothing, so the whole ring costs a read |
| 10 | Important | Line 432; item 6; D6 | D6's "always asks" for *Remove the runs of deleted studies…* had no assertion. Confirmed | Fixed: (n) asserts that it asks with the confirmations off and sends nothing before the answer, in `settings.test.ts`'s test of the two removals that stand; the details name `always: true` |
| 11 | Important | Line 299; item 9; D2 | The name made from a file could still be refused: `ITEM_NAME` wants a letter or a digit first and 64 characters at most. Confirmed | Fixed: the name is the file's name less a final `.gz` and its last suffix, each character not admitted written `-`, the leading characters that are no letter or digit taken off, the rest cut to 64, and `structure` where nothing is left. VER-126 (a) asserts the three names |

**What the fixes moved besides.** Item 1 names `suites/physics.py`: its form offers *Reset* only where the model holds
the value, so the mark of an unset correction had no *Reset* there. `frame.py`'s `new_study` and `clone_study` call the
registered callbacks too, since (h) covers a study made and cloned. The refusal of a listed name says "Restore the study
from the Edit menu", because an undo of a creation lists a name as a deletion does. WB-153 and WB-154 are amended in
the fixes' commit, and VER-126 in its assertions (a), (b), (d), (e), (g), (i) and (n).

## The word targets

With the fixes the plan holds 8,152 words: 3,855 outside *Grounding* and *Implementation details*, 2,508 in the
grounding and 1,789 in the details, against targets of 3,500, 1,500 and 1,000. Before the review it held 6,642, 3,459,
2,025 and 1,158. The fixes added about 1,510 words: 480 of grounding facts, 630 of details (the table of *Reset*'s
cases, the calls of a study's deletion and the history's rule) and 400 in the decisions, the items and the
verification rows. The plan stands over its targets because it settles thirteen decisions over six inherited review
items, and each fix adds a case that the builder would otherwise have chosen; no check and no grounding fact was cut
(RUL-p988-3). The In brief is unchanged. Open: none.
