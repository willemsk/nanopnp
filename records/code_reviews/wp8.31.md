# Code review wp8.31: the library of models, the plan's review

2026-12-21 · PR #956, head `928ac93` · scope: the plan
[`docs/plans/phase-8/wp8.31-the-library-of-models.md`](../plans/phase-8/wp8.31-the-library-of-models.md) and its
amendments (VER-119, Appendix A's FR-50 row, the ruling record, the Phase 8 plan's entry and open decision 14),
against `SPECIFICATION.md`, RUL-8.31-1 to RUL-8.31-3, RUL-P8.6-1 to RUL-P8.6-4, criteria 22 and 23 of the Phase 8
plan, the inherited plans of WP8.20, WP8.22 and WP8.27, and `np-plan/wp.md` · reviewer: the main session of
`/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Fable 5.2 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `928ac93` (`io/models.py:_resolve`, `_prune`,
`_compare`, `differences`, `study_layer`, `ModelRecord.carried` and `_read_model_file`; `io/case_paths.py:substitute`;
`api/project/models.py`'s `physics_case`, `choose_physics`, `set_values`, `set_exposed`, `save_variant`, `derive`,
`rename`, `delete`, `_naming` and `_checked_write`; every raw `_body` read under `api/project/`;
`api/project/problems.py:changes` and `reset`; `api/project/folder.py`'s `index`, `put_item`, `write_item` and
`free_name`; `api/project/transfer.py`'s `import_case`, `_Importer` and `_write_export`; `api/project/inputs.py:add`;
`api/project/runs.py`; `api/project/scripts.py:_study`; `sweep/plan.py`'s `Point`, `build_plan` and `_member`;
`sweep/collect.py:read_members`; `api/sweep.py:_run_point`; `pipeline/run.py`'s `read_run`, `input_files` and
`_manifest`; `core/hashing.py:file_hash`; `gui/workbench/history.py`'s `step_of`, `_set`, `_check` and `tracked`;
`gui/workbench/suites/molecular.py:_put_edits`; `gui/web/molecular.py`'s `edits`, `in_place` and `parent`;
`gui/web/builds.py:_read_body`; `gui/web/physics.py`'s `choose`, `undo` and `own`), and VER-111 (a) with RUL-8.22-4.
Three probes on a project made from the charged tube: under the registered model `poisson`, the study holding
`numerics.continuation: none` and `outputs: [fields]`, a first solve took 1.4 s and each next 0.2 s; a two-point
sweep of the bias took 1.3 s, its runs stood in `runs/<study>-<point id>/` with none listed by
`ProjectRuns.of(study)`, the point at the physics model's own bias recorded no override, and no member recorded a
case file; `schema_default` gave `[]` for `charge.edits`, 0.0 for the wall charge and an empty mapping for the solid
permittivities. One timing: `tests/tier1/api/test_project.py`'s `solved_tube`, two solves under the full model, 20 s.
The plan's words counted by section. No gate: the land gates the tree.

## Findings

All fifteen are the review's, in its order; line numbers are the reviewed head's. None changes one of the author's
three choices (RUL-8.31-1 to RUL-8.31-3). Two are fixed otherwise than proposed, 4 and 13, for the reason 13 gives.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 225; item 5's step 4; D2 | The study was rebuilt from `inputs.overrides` alone, which holds only the leaves that differ from the model's, so a value the study or a sweep's point sets at the model's own value read as the model's, and a later edit of the model made that run stale. Confirmed by the probe | Fixed: step 4 pins, at the recorded case's value, each path a recorded kind owns among `inputs.overrides`, the leaves of the run's study file as written now and a sweep member's `assignments`. D2 says such a value is the study's; VER-119 (b) asserts both cases, on a sweep of the bias with a point at the model's own value. Grounded |
| 2 | Important | Line 53; D4; item 3 | `choose_physics` reads the file's raw body and removes a refused value by deleting it, so on a fork the source's refused values stay. Confirmed | Fixed: item 3 takes `choose_physics`, which reads the merged body and writes through `set_values`, on a fork giving each value it would remove its schema default. D4 states the rule for every caller that removes a value to mean its default; VER-119 (d) asserts it |
| 3 | Important | Line 268; item 3; the grounding | `physics_case` reads `own_outline` from the raw file, which lacks what a fork reads from its source. Confirmed | Fixed: item 3 has it read the merged body; VER-119 (d). The other raw reads were checked: `derive` and `save_variant`'s copy lost a fork's exposed list, fixed in item 3; `problems.reset`, `_naming`, `ProjectFolder.bodies` and `transfer.py`'s copies act on the file's own keys, as a fork needs. Grounded |
| 4 | Important | Line 190; item 1 | Only `free_name` removed a key of `renamed`; an import, a take and a file dropped in never call it, so runs of the new model of an old name were compared with the renamed one. Confirmed | Fixed otherwise: there is no key to clear. `ProjectFolder.now_named` takes a held name first, so a model imported, taken or dropped in under an old name is itself. VER-119 (b) asserts a rename followed by an import of the old name |
| 5 | Important | Line 54; D5; VER-119 (f) | By D1 a molecular model paired only with an unused continuum model is unused, yet `tidy` refused on any pairing, so `tidy(unused())` could never succeed there. Confirmed | Fixed: D5 and VER-119 (f) refuse on a fork or a pairing of a model not listed; `tidy` deletes a continuum model before its paired molecular one; VER-119 (a) lists that molecular model as unused and (f) asserts `tidy(unused())` |
| 6 | Important | Line 230; step 6 | `file_hash` raises on a missing file, so a deleted or renamed parameter set failed the read for the whole study. Confirmed | Fixed: step 6 counts a set that is gone as changed; `Staleness.sets`, D2 and VER-119 (b) say so. Grounded |
| 7 | Important | Line 227; step 5 | Nothing said what to merge for a model in `missing`, nor what a merge `validate_mapping` refuses returns; `_checked_write` checks leaf by leaf, so two models that each read can form no case. Confirmed | Fixed: step 2 takes the kind of a missing or unreadable model out of `kinds`, so the study keeps its recorded values, and step 5 returns a refused merge as one change, the refusal's sentence as `now`. D2 says no such read raises; VER-119 (b) |
| 8 | Important | Line 172; D3 | A sweep's point runs in `runs/<study>-<point id>/`, which `ProjectRuns.of(study)` does not list, so `stale` and `impact` would miss every point. Confirmed by the probe | Fixed: the grounding names where a point runs and what reaches it; `ProjectRuns` takes `scripts.py:_study`'s walk, and `stale` and `impact` list by `of` and by each sweep's members. D3 and VER-119 (c) name the points |
| 9 | Important | Line 58; D9 | A taken row whose value is an input path wrote the path without the file, so the project was no longer whole (FR-32). Confirmed | Fixed: `take_update` brings such a file in through `_Importer.rebase`, inside the import's clean-up. D9 says an update never carries the contents of a file changed under its name, and brings in a file a taken row newly names; the record's consequence of RUL-8.31-3 notes it; VER-119 (h). The author's choice, what the list holds, stands |
| 10 | Important | Line 199; D9 | A model made in the opened library has no `version`, which `origin.version` required positive, and a hand edit raises no version, so `newer` by version hid an update. Confirmed | Fixed: a library model with none reads as version 0, which `origin.version` may be; `LibraryModel.newer` is true where `update` lists a row, by values. D9; VER-119 (g) and (h) |
| 11 | Important | Line 55; D6 | `save` wrote the merged values with their input paths and not the files. Confirmed | Fixed: `save` brings each input into the library's `inputs/` through `_Importer.rebase`; a different file of that name refuses the save, as `ProjectInputs.add` does, with nothing written. D6; VER-119 (g) saves a model with an input and takes it into a second project |
| 12 | Important | Line 279; Verification | With one solved run, (c)'s "exactly the finished runs" passed for a read that returned every run of the model. Confirmed | Fixed: VER-119's opening lists the runs a test of stale runs holds, a study's, a fork's study's, a sweep's points, an unsolved one and one of a study that names other models, each solved under `poisson` at about 0.2 s; (c) names which are listed and which are not. The plan's Verification points to it |
| 13 | Important | Line 192; item 1; D2 | The history restores the project file's changed keys, so an undone rename took its pair out of `renamed` while the runs made under the new name kept it, and those runs read stale. Confirmed | Fixed otherwise: both proposals leave the project file different after an undo, which VER-111 (a) holds byte for byte. The record is `renames.yaml`, a list beside the project file that no history tracks, the export copies and `rename` appends to; `now_named` searches it forwards, then either way. VER-119 (b) asserts the undone rename, and `test_gui_history.py` that the undo leaves the file |
| 14 | Important | Line 53; D4; the grounding | The Molecular suite writes an emptied list of edits as `None`, which on a fork now means the source's edits. Confirmed | Fixed: `_put_edits` writes `[]` on a linked variant, and `set_values` drops it where the source holds none, `[]` being the schema's default. The grounding's "so no screen changes" is gone; VER-119 (j), in `test_gui_molecular_side.py` |
| 15 | Important | Line 173; D6 | The clean-up of a refused import is `import_case`'s own, around the importer, so a refused `take` left copied inputs and a source's file. Confirmed | Fixed: `take`, `save` and `take_update` run inside that clean-up, made a context manager in `transfer.py`; D6 says each leaves every file as it was; VER-119 (g) asserts a refused save and a refused take |

**What the fixes moved besides.** The record of renames left the project file, so `io/project.py:ProjectFile` gains
no key and an earlier release still reads the project; the ruling record's paragraph on what the plan decided says
so. D11's estimate rose from about 490 to about 550 min, and the lanes still do not pay (80 min of 550). Items 3 and
5 each name a test file under `tests/tier1/gui/`, with no browser. *Out of scope* gains one line: a run recorded
under a name that another model has since taken reads against that model.

## The caps

After the fixes and one tightening pass, which moved each list of what makes a run stale from D2 into VER-119 (b)
and cut repeated words, the plan held 4,115 words, 1,737 outside *Grounding* and *Implementation details*, 1,235 in
the grounding and 1,143 in the details, against caps of 3,850, 1,650 and 1,100 with their allowance. The fifteen
fixes added about 570 words, of which 290 are grounding facts, and a further cut would have dropped a grounding fact
or a check. By `np-plan/wp.md` the package is then split or its caps waived, which was put to the author as it was
for WP8.26 and WP8.27 (RUL-8.26-1, RUL-8.27-1): the author kept WP8.31 one package over its caps (RUL-8.31-4). With
the ruling named in it the plan holds 4,137 words, 1,759 outside its grounding and details, the In brief 274. The
caps stand waived by RUL-8.31-4, no check left out to meet them. Open: none.
