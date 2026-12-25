# Code review wp8.17-2: new models and safe deletion, part 1 of the stack

2026-12-25 · PR #1084, base `9b80261c`, head `da1d9dec` · scope: `git diff 9b80261c...da1d9dec`, against items 1 to 8 of
the plan
[`docs/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md`](../plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md),
VER-126 (b) to (h) and (n), FR-25, FR-32, FR-34, §5.3.1's NOTE on model files, §5.3.5, WB-152 to WB-155 and RUL-8.17-3
to RUL-8.17-6 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads · status: completed. The plan's
review is [`wp8.17.md`](wp8.17.md).

Checks run: the Python and TypeScript diffs, the specification, the guide and the tests read against the plan's
decisions. The recorded answers under `web/tests/answers/` were not read one by one. The new tests of findings 1 to 5
and 7 fail on the reviewed head's code; findings 6 and 8 to 10 have no test that failed there. The tests run are
listed at the end.

## Findings

Line numbers are the reviewed head's. Findings 1 to 8 are the hunt's leads, all confirmed; 9 to 11 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/frame.py:1371`; specification axis (§5.3.5; WB-153) | After the clean-up, an undone deletion brought the study back with the queue's entries of its removed runs, which *Runs* listed as runs with no record. The queue's lines still led to the removed folders | Fixed in the commit that holds this report: the clean-up takes the ended entries from each study that it is done with, and names `frame:queue` |
| 2 | Important | `src/nanopnp/gui/workbench/suites/meso.py:259`; specification axis (VER-126 (h)) | The case text that a measure is compared with holds the model's name, so a rename ended the verdict, or replaced it by "The outline or the model changed during the measure" | Fixed in the same commit: the texts are compared without the name. A change of the case still ends the verdict |
| 3 | Important | `web/src/frame/RowStates.tsx:41`; specification axis (WB-152) | A fork or a clone of a PQR model was shown before the tree had read its states, so it opened on the held *Prepare structure*, and the tree kept that as its last tool | Fixed in the same commit: a copy takes its source's states until its own are read |
| 4 | Important | `src/nanopnp/api/project/problems.py:146`; specification axis (§5.3.5's `Project.reset`) | A reset read the whole physics model first, so a file with a refused value refused the reset that would repair it | Fixed in the same commit: only a reset of a validated correction asks which ones the equations read, and only a fork is read with its source |
| 5 | Important | `src/nanopnp/gui/workbench/suites/library.py:723`, `suites/molecular.py:1077`, `frame.py:1008`; specification axis (the plan's D9; VER-126 (h)) | A model taken, used or forked in the Library, saved as a variant, or brought in by a case import kept what was held of an earlier model of its name. The hunt called it older code; D9 asks for it wherever the workbench creates an item, so it is in scope | Fixed in the same commit by `held.py:making`, which forgets what is held for each model that a write adds. A model that the project already held keeps it |
| 6 | Minor | `src/nanopnp/gui/workbench/frame.py:1375`, `api/project/storage.py:122`; specification axis (WB-153) | The clean-up's question and its log counted a run that stays because another study's sweep names it, and the log one whose folder could not be removed | Fixed in the same commit: `ProjectRuns.removable` gives the question's count and size, and the log counts the folders that went |
| 7 | Minor | `web/src/frame/commands.ts:842`; specification axis (WB-153) | A study whose sweep left no run folder was deleted with "It has no runs.", while its name stayed taken | Fixed in the same commit: the write answers its sweeps too, and the dialog says that the sweep's record stays. The clean-up's question then reads "Removes what is left of 1 deleted study" |
| 8 | Minor | `src/nanopnp/api/project/runs.py:393`; standards axis (`.claude/rules/python.md`) | `os.path.normpath` in place of `pathlib` | Fixed in the same commit: a point's run is matched to its place under `runs/` by its resolved path |
| 9 | Minor | `src/nanopnp/gui/workbench/suites/library.py:158`; specification axis (VER-126 (h)) | A rename left the ticks held under the new name, where every other table drops them | Fixed in the same commit |
| 10 | Minor | `src/nanopnp/gui/workbench/suites/library.py:9`, `web/src/frame/Settings.tsx:287`; standards axis | `Path` was imported twice, and a comment gave the settings' section by its old name | Fixed in the same commit |
| 11 | Doubt, minor, older code | `src/nanopnp/gui/workbench/frame.py:991`; specification axis (the plan's D9) | *New project* from a case file, in a folder where this server had an earlier project open that was since emptied, keeps what is held by that project's folder and its items' names. Read, not run | **Left to the author**, as a review item. *Recommendation:* a chore that forgets everything held for a project's folder when a project is created there |

## Checked and found true

- **The clean-up removes a deleted study's own runs alone (§5.3.5).** A run and a sweep are matched by the last two parts
  of the file that their record names. The list's names are checked as item names on reading, so none leads out of the
  project. A busy store refuses before anything is removed, and the store's gate is taken once.
- **The history.** The list is in no step, so a clean-up between a deletion and its undo empties no history.
- **The corrections (FR-25; RUL-8.17-5).** The six names and values come from `_VALIDATED_DEFAULTS`; no coefficient or
  name is written a second time. A correction that the equations do not read is neither listed nor written.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or tolerance.
- **The test scope (§8.2.13 N1).** No test is dropped: VER-126 names each new one.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** What is deleted, kept and counted is the library's answer; no
  new dependency.

## Tests run

All passed with the fixes, one file at a time.

- **Tier 1, the workbench:** `test_gui_frame_side.py`, `test_gui_history.py`, `test_gui_library_side.py`,
  `test_gui_analysis_side.py`, `test_gui_meso_side.py`, `test_gui_molecular_side.py`, `test_gui_physics_side.py`,
  `test_gui_study_side.py` and `test_gui_follow.py`.
- **Tier 1, the library:** `test_project.py`, `test_project_deleted.py`, `test_project_forks.py`,
  `test_project_library.py`, `test_store.py` and `test_models.py`.
- **Component:** `project`, `robust`, `settings` and `dialogs` of `web/tests/frame/`.
- **Browser:** `test_gui_tree.py` and `test_gui_molecular.py`, over the page built with the fixes.

No benchmark, no sweep, no gate, no `--nightly`.
