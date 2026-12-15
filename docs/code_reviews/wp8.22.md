# Code review wp8.22: undo and redo, the plan's review

2026-12-15 · PR #867, head `cf8b417` · scope: the plan
[`docs/plans/phase-8/wp8.22-undo-and-redo.md`](../plans/phase-8/wp8.22-undo-and-redo.md) and its amendments (WB-107,
VER-111, Appendix A, the Phase 8 plan's entry and criterion 17), against `SPECIFICATION.md`, RUL-8.22-1 to
RUL-8.22-3, RUL-P8.4-3, RUL-8.20-1 and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at
medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the
author's choice · status: completed, finding 7 ruled by the author (RUL-8.22-4, RUL-8.22-5).

Checks run by the fixer: each finding read against the code at `cf8b417` (`app.py:_call` and the `write` route's
`run_in_threadpool`; `opened.py:pump`'s `asyncio.to_thread`; `frame.py:TOPICS`, `_PROJECT_TOPICS`, `switched`,
`setting` and `export`; `ProjectModels.delete` and `_without_views`; `ProjectResults._forget`; `ProjectWindow`;
`io/project.py:ProjectFile` and `UPGRADED_SCHEMAS`; `settings.py`'s `confirm` and its per-project settings;
`store.ts:askFirst` and `app:ask`; `test_gui_frame.py`'s fixture plugin, `_writes` and `charged`; `gui_physics.py`'s
helpers; `test_gui_workbench.py:require_front_end`; `gate.sh run`'s front-end build and `NANOPNP_REQUIRE_BROWSER=1`);
the plan's words counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 14 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Item 3; grounding, D1 | The recording, placed around `_call` in the `async` route, would take its `RLock` on the event loop's thread: a second write re-enters unserialised, a pump recording blocks the loop, and `frame/undo`'s `History.undo` in the worker deadlocks | Fixed: `_call` gains a `recording` entered around the handler's call alone, in the threadpool's thread; grounding D1 states why |
| 2 | Important | Item 3; VER-111 (g) | `_call` builds the answer before a surrounding recording names `frame:history`, so (g) could not pass; a step kept by a 422 write was never published | Fixed: the recording wraps the handler inside `_call`, so the topic is named before the answer is built; the route publishes on a 200 or wherever the recording kept a step |
| 3 | Important | VER-102 (t), (u); item 6 | The fixture plugin's `set_value` changes no file and holds nothing, so a write there records no step and Ctrl+Z after it has nothing to undo | Fixed: (t) and (u) drive Physics' `electrolyte.temperature_K` on the `charged` server through `gui_physics.py`'s helpers, the fixture form kept only for its reset written at once; item 6 adds Ctrl+Z only to the Study and Meso tests whose writes are tracked; grounding *Tests* says so |
| 4 | Important | D4; item 1; VER-111 (e) | A key of the project file changed outside the history (the console, `ProjectResults._forget`) was skipped silently while the item files were still set back | Fixed: a key outside the window's changed since refuses the undo and empties the history, as a file does; the window's keys are still set only where they hold the step's value; (e) amended |
| 5 | Important | Item 3; VER-111 (g) | A switch names `_PROJECT_TOPICS` only, so the page kept the previous project's history | Fixed: `_PROJECT_TOPICS` gains `frame:history`; (g) checks that `open-project` names it |
| 6 | Important | D4; item 1; VER-111 (a) | An undone creation left `open`, `current` and the saved views naming the removed item, the page writing `open-item` apart | Fixed: `_without_views` moves to `window.py` and `ProjectWindow.close_item`, new, closes each item whose file an undo or a redo removes; (a) runs `open-item` between a creation and its undo and checks no key names the item |
| 7 | Important | D2; D8; criterion 17; the phase record | An input file kept through its undo and a project setting that is no edit narrow RUL-P8.4-3's "every served write" without a ruling; the record files criterion 17's change under rulings that do not cover it | Ruled: put to the author in a second call, who kept the copied file (RUL-8.22-4) and ruled a setting no edit (RUL-8.22-5), each the recommendation; D2 cites both, WB-107, VER-111, the Phase 8 entry and criterion 17 cite them, and the phase record's heading reads RUL-8.22-1 to RUL-8.22-5. `export` is no narrowing, since it writes outside the project and its recording would keep nothing; D8 says so |
| 8 | Nit | D5 | The cell attributed `outsideText` and Meso's buttons to the author | Fixed: the cell names what the author ruled and what the plan decided |
| 9 | Nit | Decisions | Ten decisions against roughly six, with no reason given | Kept, the reason given here and in the hand-off: three rows are the round's rulings, four state what RUL-P8.4-3 settles for different surfaces (recording, tracking, limits, questions), and the *Lanes* row is required (RUL-p722-1); merging them would hide a choice the implementer must not re-decide |
| 10 | Nit | Item 6 | The new description of *Ask before resetting or quitting* was wrong for today's shell and silent on a plugin's questions | Fixed: "When off, an action that asks first, such as Reset layout, Cancel all, Quit or a plugin's own, acts at once.", which holds in both shells |
| 11 | Nit | D2; item 1 | An upgraded project file rewrites `schema` at its first write, which made a phantom step | Fixed: `schema` is no key of a step; grounding D2 states `UPGRADED_SCHEMAS` |
| 12 | Nit | In brief | "Nothing runs slower" was untrue once a project's writes run one at a time | Fixed: the In brief says a long edit holds the next back |
| 13 | Nit | Appendix A | VER-111 named FR-32 but FR-32's row did not list it | Fixed: FR-32's row lists VER-111 (a), (d) and (e); the coverage note reads "under IF-09 and FR-32" |
| 14 | Nit | Verification; item 3 | (g) might pass by skipping where the front end is unbuilt | Checked: `gate.sh run` builds the front end and sets `NANOPNP_REQUIRE_BROWSER=1`, so (g) fails there rather than skips; grounding *Tests* says so |

## The caps

After the fixes: 3,845 words in the plan, 1,646 outside *Grounding* and *Implementation details*, 922 in the details,
the In brief 275: each within its cap's 10% allowance. The prose was trimmed to fit; no check or grounding fact was
dropped.
