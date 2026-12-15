# Code review wp8.22-2: undo and redo, the package's review

2026-12-15 · PR #869, head `06bade1a` on base `a6010e7b` · scope: `git diff a6010e7b...06bade1a` against the plan
[`docs/plans/phase-8/wp8.22-undo-and-redo.md`](../plans/phase-8/wp8.22-undo-and-redo.md), WB-107, WB-110, FR-31,
FR-32, FR-34, RUL-P8.4-3, RUL-8.22-1 to RUL-8.22-5, VER-111 (a) to (g), VER-102 (t) and (u), VER-107 (k), VER-108
(g), QR-16 (K1 to K4, K11), ADR-004's *Plugins* and the Phase 8 plan's criterion 17 · reviewer: `np-reviewer`, Opus
5.5, with the `/code-review` hunt on `06bade1a` as leads · status: completed.

Checks run: `uv run pytest tests/tier1/test_gui_history.py tests/tier1/test_gui_frame_side.py
tests/tier1/test_gui_workbench.py` (55 passed after the fixes), `tests/tier1/test_gui_history.py` after each dropped
test (47 passed), `tests/tier1/test_meso.py` (15 passed); `tests/tier1/test_gui_meso.py -k "ver107_i or ver107_k"`
skipped, as no browser launches here. A script outside the tree checked each fix by hand on `boot("charged-tube")`:
the first sweep axis added and undone leaves `study/charged-tube` current, the step reads "Change of study
charged-tube", the frame's reset reads "Temperature of physics model charged-tube" with its field, and a recording
around a half-typed project file keeps nothing, empties the history and names `frame:history`. No benchmark, sweep,
`gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 8 are the hunt's leads, in its order; 9 to 11 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/history.py:306`, `:408`, `:324` | Axis 2 (D4: "an item whose file goes leaves the open items"; RUL-P8.4-3). `item_of` maps `sweeps/<s>.sweep.yaml` to `study/<s>`, and `_apply` counted every file set to None as a removed item: undoing the first axis, or redoing the removal of the last, closed the study's views and open entry, refused while the study's runs were queued, and cleared its failed runs' Retry, though its file stays. `_named` likewise called a first axis "New study s", and a study renamed with its sweep read "New study t and study t" rather than a rename. Confirmed | Fixed in `36828f1f`: `History.is_sweep`, new; a sweep file made or gone is no removed item and no creation or deletion in a label, so it reads as a change of its study |
| 2 | Important | `src/nanopnp/gui/workbench/history.py:263`, `:161`, `:181` | Axis 2 (D1; WB-107). `Recording.__enter__` parsed the project file and read every tracked file, so a project file half-typed in an editor made every recorded write, `open-project` and `new-project` too, answer a server error before its handler ran; the same in `__exit__` masked the handler's own answer. Confirmed | Fixed in `36828f1f`: a reading that fails (`OSError`, `yaml.YAMLError`) runs the write unrecorded, empties the history and names `frame:history`; an undo whose project file cannot be read is refused in words and empties the history |
| 3 | Important | `src/nanopnp/gui/workbench/history.py:177`, `:423` | Axis 2 (D4). An undo or a redo that failed while writing (a later `atomic_write_bytes`, `write_project`, `reload`, a holder's `hold`) left `turns` unchanged, so the surrounding recording kept the half-undo as a new step on top of the original and emptied the redo. Confirmed | Fixed in `36828f1f`: the writing moves to `_set`; a failure there bumps `turns`, so the recording keeps nothing, and empties the history, whose steps no longer match the files |
| 4 | Nit | `src/nanopnp/gui/workbench/suites/meso.py:240` | Axis 2 (D5: Meso's buttons run the same history). Outline's *Undo* and *Redo* take their state from the project's history, but its form did not follow `frame:history`, so another suite's write or an emptied history left them stale. Confirmed | Fixed in `36828f1f`: Outline's tool entry also names `frame:history`; the other Meso tools hold no such button and are not read again |
| 5 | Nit | `src/nanopnp/gui/workbench/history.py:321` | Axis 2 (RUL-8.22-3: *Show* "opens that item and its field"). The frame's `reset` names its field `path`, so a reset from the changed values was labelled "Change of …" and *Show* opened the item only. Confirmed | Fixed in `36828f1f`: `_named` reads `path` where `field` is absent; the value must still be a key of `FIELDS` |
| 6 | Nit | `src/nanopnp/gui/workbench/history.py:259`; `LIMIT` | Axis 2 (D8). Each recorded write, window writes included, reads every tracked file twice under the lock, and a step keeps whole files' bytes, so 1,000 steps over a large `results.yaml` hold much memory. Confirmed as a cost, not a wrong answer | Left to the author: D1 and D8 (one step per write, 1,000 steps, whole files compared) are the plan's ruled design. *Recommendation:* a follow-up bounds the history by bytes as well as by steps, and skips the reading for the frame's window-only writes (`open-item`, `save-workspace`, `setting`), which can never make a step |
| 7 | Nit | `web/src/platform/commands.ts:62` | Axis 2 (D5). A box typed in keeps Ctrl+Z after its value is committed by Enter; if the form then sets the box's value, the browser's own undo has nothing left, and the chord does nothing. Doubt: it holds only where a commit rewrites the box's text, which this review could not drive without a browser | Left to the author: D5's outcome, ADR-004's *Plugins* and VER-102 (t) state "typed in since it took the focus". *Recommendation:* forget the box typed in once a write commits its value, and amend D5, ADR-004 and VER-102 (t) with it |
| 8 | Nit | `web/src/frame/BottomPanel.tsx:604` | Axis 1 (§8.4.2). The reset's doc comment still said it asks "first where the setting says so". Confirmed | Fixed in `36828f1f`: the comment says it acts at once and Ctrl+Z brings the value back |
| 9 | Nit | `tests/tier1/test_gui_history.py:446` | Axis 2 (VER-111 (f): "an undo leaves the store's entries and the run folders as they were"). The test listed the store's paths alone, not the run folders, and not their bytes. Confirmed | Fixed in `36828f1f`: `_stored` compares every file of the store and of `runs/` by its bytes; the test's two function-level imports moved to the module's head (`.claude/rules/python.md`) |
| 10 | Important | `tests/tier1/test_gui_history.py:489` | Axis 1 (§8.2.13 N1; `.claude/rules/tests.md`). `test_ver111_a_a_step_is_named_by_its_field_else_by_the_files_it_changed` tested a step's words, which are the Edit menu's and the notice's (RUL-8.22-3, verified by review and VER-102 (t)); VER-111 names no label. Confirmed | Fixed in `94fe8ebe`: the test dropped |
| 11 | Nit | `tests/tier1/test_gui_history.py:481` | Axis 1 (§8.2.13 N1). `test_ver111_the_sweep_file_is_tracked` repeated VER-111 (a)'s case "sweep axis added", which compares every sweep file byte for byte, and named no letter. Confirmed | Fixed in `de3d11ed`: the test dropped |

The fix commits are `36828f1f`, `94fe8ebe` and `de3d11ed`; this report is its own commit. Open: 6 and 7, the
author's.

## Checked and found true

- **The recording (D1).** `_call` enters the recording around the handler alone, in the threadpool's thread, so
  `frame:history` is in the answer's topics and the lock never blocks the loop; the route takes the history of the
  project open when the write arrives, skips `UNRECORDED` (`export`, `quit`), and publishes the topics of a step kept
  or a history emptied whatever the status. `frame/undo` and Meso's `undo` run inside a recording that `turns` empties.
- **What is tracked (D2).** `tracked` reads `results.yaml`, each item folder's `*.yaml` and `sweeps/*.sweep.yaml`,
  never `inputs/`, the store or the runs; a step needs a file, a held value or a key outside `WINDOW_KEYS`, and
  carries every changed key but `schema`. `ProjectWindow.close_item` writes only where the file named the item.
- **Undo and redo (D4).** The check compares each file and non-window key with what the history last left, empties
  the history and names its topic on a refusal; a window key is set back only where it still holds the step's value;
  a busy item refuses with the history kept; `move_held` and `dismiss_held` forget what the server held. No build,
  run or store entry is touched, and a stage's state is read from the files as before.
- **The holders (D3).** Each holder answers frozen states or private copies (`EditorState`, `replace` of a typed
  `Draft`, deep copies of staged edits and the model chosen, tuples of a range's ends), keyed by model, and sets them
  back without comparison; `ProfileEditor.changed` is `seeded or vertices != start`. No lock order inverts: the pump
  calls `_traced` holding no queue lock, and `Opened._lock` is released before a history's lock is taken.
- **The questions (D7).** *Reset*, *Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit* lost their
  `confirm`; deletion, *Cancel all*, *Reset the layout* and *Quit* still ask; VER-102 (u), VER-107 (k) and VER-108
  (g) state the new behaviour, and the setting's description matches RUL-8.22-2.
- **The specification.** WB-107, ADR-004's *Plugins*, VER-111 and the changelog state the recorded write,
  `outsideText`, the `history` read and the `undo` and `redo` writes as built; the example plugin's
  `workbench-api.d.ts` matches the host's.
- **Physics and numerics.** The package changes no form, flux, boundary condition, solver gate or tolerance.
