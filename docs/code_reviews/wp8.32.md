# Code review wp8.32: the project tree, the map and the Library, the plan's review

2026-12-22 · PR #963, head `4833ec5` · scope: the plan
[`docs/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md`](../plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md)
and its amendments (VER-120, Appendix A's FR-50 row, WB-134, WB-138, the ruling record and the Phase 8 plan's open
decision 15), against `SPECIFICATION.md`, RUL-8.32-1 to RUL-8.32-3, RUL-P8.6-1 to RUL-P8.6-4, RUL-8.31-1 to
RUL-8.31-4, WB-132 to WB-139, criterion 24 of the Phase 8 plan, the inherited plans of WP8.10, WP8.20, WP8.22, WP8.23
and WP8.31, and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed
head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Fable 5.2 at high, the author's choice · status:
completed.

Checks run by the fixer: each finding read against the code at `4833ec5` (`gui/workbench/suites/molecular.py`'s
`_unlinked`, `_Form.held`, `_Form.notes`, `_put_edits` and `drop`; `gui/web/molecular.py:LINKED_NOTE`;
`api/project/studies.py`'s `new`, `set_value`, `_model_path` and `_checked_study`; `api/project/folder.py:free_name`;
`api/project/runs.py`'s `sweeps` and `_points`; `gui/web/runs.py`'s `sweep_file` and `write_sweep`;
`api/project/models.py`'s `new`, `unused`, `_namings`, `_read`, `charge_case`, `molecular_for`, `built_on` and
`own_outline`; `api/project/library.py`'s `models`, `take`, `_listed`, `_opened` and `_refuse_itself`;
`api/project/transfer.py:importing`; `gui/workbench/app.py`'s `_write` and `_write_followed`;
`gui/workbench/history.py:_said`; `gui/workbench/frame.py`'s `FrameSide.project`, `_once`, `_named_model` and
`UNRECORDED`; `gui/workbench/suites/study.py`'s `SCENE_TOPICS`, `tools`, `states` and `run_state`;
`gui/workbench/suites/served.py`'s `FILE_TOPICS` and `file_changed`; `physics/registry.py` and
`physics/interface.py:ModelDeclaration`; `io/case_paths.py:schema_default`; `web/src/main.tsx`'s `showSuite` and
`start`; `web/src/platform/workspace.ts:restore`; `web/src/platform/state.ts`; `web/src/frame/Rail.tsx`'s rows and
`useToolStates`; `web/src/frame/commands.ts`'s `selectItem`, `showTool`, `layOutDefault` and its command list;
`web/src/frame/Properties.tsx`; `tests/gui/gui_server.py`'s `fixture_project` and `Servers`;
`tests/gui/gui_molecular.py:select_item`; `tests/gui/suites/test_gui_molecular.py`'s tests of VER-106 (h) and
VER-116 (q); `tests/tier1/api/test_project_library.py`'s `_tube`, `_saved` and `shelf`;
`.claude/scripts/gui/pore.py:build`; `validation/charged_tube.py:write_charged_tube`). One probe, in a process of its
own: `schema_default` gives `epnp-ns` for `physics.model`, 1.0 for the mesh's size scale, 7.5 for the pH,
`default_ladder` for `numerics.continuation`, and none for the species and the concentration; `pnp`, `pb`, `pb-linear`
and `poisson` admit the strategy `none` alone, `epnp-ns` and `pnp-ns` both, and `poisson` alone leaves the
concentration unread. The plan's words counted by section. No test and no gate: the land gates the tree.

## Findings

All sixteen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the code.
None changes one of the author's three choices (RUL-8.32-1 to RUL-8.32-3). Two fixes rested on a choice that is the
author's, 2 and 13, and are written as ruled (RUL-8.32-4, RUL-8.32-5); 15 is fixed otherwise than proposed.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 206; item 10; D8's grounding | `_unlinked` also refuses a write to a PQR model and to a model with no structure yet, and the suite's writes call it, so removing it whole would let those writes reach the model file. Confirmed | Fixed: item 10 removes the linked branch of `_unlinked` and of `_Form.held` alone, with `LINKED_HELD` and the note `linked`, and keeps the other two guards; the grounding names all three; VER-120 (g) asserts that both refusals stand |
| 2 | Important | Line 40; item 6; D1 | VER-116 (q) presses the + of *Molecular models*, which D1 removes, and VER-106 (h) reads the rows of a variant no study uses, which WB-137 keeps out of the tree. Confirmed, and wider than reported: a user reaches a tool by its row alone, so no model without a study's row could be edited past its first tool, and the fixture `pore`, on which the Molecular suite's browser tests run, and the user's library hold no study | Fixed as ruled: the row amends WB-137, so the choice was put to the author, who took the recommendation (RUL-8.32-4). The selected model that stands under no study has a row at the tree's foot, with its tools' rows, until the selection moves (D1, item 6, WB-137, VER-120 (i)). Item 6 takes VER-106 (h), VER-116 (q), `tests/gui/gui_molecular.py` and `tests/gui/suites/` in its done-criterion, with a Verification row |
| 3 | Important | Line 202; item 8; D3 | The dock keeps an arrangement for each suite and restores the suite last shown, and Study setup's own view is a `study:map` too, so "none naming the map" did not make a project open on it. Confirmed | Fixed: the root row shows Study and brings the map with no study forward, and a page that starts with no place kept for the project's root does the same once its layout is restored, whatever suite and views it saved; a reload keeps its own (D3, item 8, VER-120 (j)) |
| 4 | Important | Line 187; item 6; D2 | A place held no suite, and the suite bar sets the suite alone, so *Back* from the Library or Analysis skipped the place left. Confirmed | Fixed: a place is `{suite, study, item, tool}`, pushed when any of the four changes (D2, item 6); VER-120 (i) asserts *Back* from both suites |
| 5 | Important | Line 141; item 1; D9 | `ProjectRuns.sweeps` finds a study's sweeps by the plan's `name`, written from the sweep file's own, so a clone whose sweep kept the name listed its points under the first study. Confirmed | Fixed: the clone's sweep has its `name` and `base` both rewritten (D9, item 1, the grounding); VER-120 (a) asserts both |
| 6 | Important | Line 141; item 1 | The clone wrote the sweep before any check of the name, so a clone under a taken name overwrote, then deleted, that study's sweep. Confirmed | Fixed: `clone` calls `free_name` first and writes the study before the sweep; an error after the first write removes the study and puts back whatever stood at the sweep's path. VER-120 (a) asserts a taken name and a sweep's file left under a free one |
| 7 | Important | Line 177; item 3; D5 | *Open my library* opens a project with no study, where `models.unused()` returns every model, so *Tidy unused* offered the whole library, ticked. Confirmed | Fixed: in a project with no study no model counts as unused: `tree`'s `unused` is None, *Unused*, *State* and the foot show no count, and `tidy` refuses with its reason (D5, items 2 and 3, VER-120 (c) and (e)) |
| 8 | Important | Line 155; item 2 | `models.unused()` and `studies_of` raise where a study or sweep file is not YAML, so one such file refused the whole `tree`. Confirmed | Fixed: `tree` lists every study of the index, with `users` and `unused` None where their read raises, and `marks` leaves such a model out; VER-120 (c) asserts a broken study file and a broken sweep file |
| 9 | Important | Line 206; items 7 and 10 | Study's tools and scenes read again on `study:study` and `frame:queue` alone, and a model's write names neither. Confirmed | Fixed: `SCENE_TOPICS` gains `frame:project`, which each write of a model's file, and its undo, name; the map's scene, Runs' row and *Runs* read on it (items 7 and 10); VER-120 (m) names both places |
| 10 | Important | Line 167; item 3 | `ProjectLibrary.models()` with no source raises where the user's library's project file is refused, taking the project's and the shipped models off the Library and the chooser. Confirmed | Fixed: each source is read alone, and one that raises stands with its refusal's sentence and no model; VER-120 (e) asserts it |
| 11 | Important | Line 162; item 3 | A model just made holds no value, so a new physics model read `Poisson, no salt`. Confirmed by the probe | Fixed: an absent value is read at `schema_default`; a physics model with no species set reads `<title>, salt not set`, a concentration its declaration leaves unread is left out, and a continuum model with nothing to build on reads `no outline yet`; VER-120 (e) lists each. The line *Poisson, no salt* is gone: a case requires its species |
| 12 | Important | Line 212; item 1 | VER-120 (a) ran on the state `shared`, which item 2 adds, in a file that builds its own projects. Confirmed | Fixed: (a) and (b) run on projects the test builds with the file's `_tube`, `_saved` and `shelf`; VER-120's opening and the plan's Verification say so |
| 13 | Important | Line 143; item 1; D9 | A study given `epnp-ns` after `pnp` kept the `numerics.continuation: none` that nanopnp wrote, and solved the full model with no ladder. Confirmed: `epnp-ns` and `pnp-ns` admit both strategies | Fixed as ruled: it changes how a study solves, so the choice was put to the author, who kept the setting against the recommendation, which was to remove it (RUL-8.32-5). No change of model removes the key. Where a study sets `none` and its physics model admits the default ladder, Study setup carries the note "Continuation is off for this study." with *Turn the ladder on*, which removes the key in one step, and the chooser says of such a candidate that continuation stays off (D9, items 1, 3 and 8, VER-120 (a) and (k)) |
| 14 | Important | Line 196; item 7 | `built_on` names no molecular model for a continuum model with its own outline, yet `charge_case` deposits that molecule's charge under a supplied profile. Confirmed; `shared`'s first study is that case | Fixed: a molecular model is upstream of its studies' Charge map unless the study's continuum model draws its own pore or supplies its mesh, which `charge_case` refuses, and a continuum model of its studies' Charge map; VER-120 (d) lists the three cases |
| 15 | Important | Line 169; item 3; D7 | `use` was `take` then `set_value`, and a study's refusal left the copy and a step of the history. Confirmed | Fixed otherwise: neither proposal needs a second pass. `ProjectLibrary.take` gains `study=` and names the model in the study inside the import's clean-up, which removes the copy and its inputs where the study refuses it (item 1); VER-120 (a) and (f) assert the refused case |
| 16 | Important | Line 48; D1; item 6 | The new tree said nothing of the changed and blocked marks or of *Show changed values only* (WB-36). Confirmed | Fixed: a model's and a study's row take both marks from `project.items`; the filter hides a model's row with no changed value, and a study with none and no model row left (D1, item 6); VER-120 (i) asserts the marks and the filter |

**What the fixes moved besides.** `ProjectLibrary.take(study=)` is a fourth call the library gains, so item 1 names
`api/project/__init__.py`, where `Project` hands the library its studies. D12's estimate rose from 480 to about 520
minutes; lanes still save under a quarter (45 of 520). Item 6's done-criterion runs `tests/gui/suites/` whole, since
its helpers select rows.

## The caps

With the fixes and the three rulings written in, the plan holds 4,348 words, 1,888 outside *Grounding* and
*Implementation details*, 1,046 in the grounding and 1,414 in the details, against caps of 3,850, 1,650 and 1,100 with
their allowance. The sixteen fixes and the rulings added about 1,080 words, of which 430 are grounding facts. Before
the review the plan stood 3 words under its cap outside the grounding and details, so no fix that adds a decision's
clause or an item's step fitted, and a further cut would have dropped a grounding fact or a check. By `np-plan/wp.md`
the package is then split or its caps waived, which was put to the author as it was for WP8.26, WP8.27 and WP8.31
(RUL-8.26-1, RUL-8.27-1, RUL-8.31-4): the author kept WP8.32 one package over its caps (RUL-8.32-6). The question
gave about 4,200 words; the ruling to keep the setting added the note and the chooser's line, about 70 words of the
details, and telling item 6 what its two amended clauses say another 25. The In brief holds 273 words. Open: none.
