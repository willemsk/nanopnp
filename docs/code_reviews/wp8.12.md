# Code review wp8.12: the tree of results, the plan's review

2026-12-15 · PR #873, head `c3864ab` · scope: the plan
[`docs/plans/phase-8/wp8.12-the-tree-of-results.md`](../plans/phase-8/wp8.12-the-tree-of-results.md) and its
amendments (VER-112, Appendix A, the record), against `SPECIFICATION.md`, RUL-8.12-1, RUL-8.12-2, RUL-8.11-1,
RUL-P8.4-3, RUL-8.22-1 to RUL-8.22-5 and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review`
at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the
author's choice · status: completed, finding 6 ruled by the author (RUL-8.12-3).

Checks run by the fixer: each finding read against the code at `c3864ab` (`ProjectResults.read`,
`_move_comparisons` and `_taken`; `io/results.py`'s `RunNode`, `Probe`, `Cut`, `MapGroup` and `ResultsFile`;
`AnalysisModel.fields`; `gui/render.py`'s fields request; `post/outputs.py:provided` and the outputs' `needs`;
`physics/registry.py:declaration` and its use in `pipeline/checks.py`; `plot/data.py:sweep_curves` and
`cis_referenced_bias_V`, with `plot/figures.py` and `panels.py`; `scenes.field`, `BarColours` and `display_of`;
`history.py:History._check` and `frame.UNRECORDED`; `BottomPanel.tsx:TABS` and `io/project.py:BottomTab`;
`plot/view.ts`'s Plotly handlers; `gui_study.py` and `gui_physics.py`; `test_project_results.py:solved` and
`test_meso_charge.py`'s moved project; WB-59, WB-61 to WB-63, WB-107 and VER-111 (c)); the plan's words counted by
section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 19 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Item 1; grounding D5, D6 | `_move_comparisons` test-builds a file with no probes or cuts, so once the defaults add the `axial` line over cut `axis`, every waiting comparison is refused and stays an item | Fixed: `_move_comparisons` validates the whole file with the two lists extended; grounding states today's build; VER-112 (a) checks that a comparison still moves into a file holding a `line` group |
| 2 | Important | D11; item 1; item 3 | The defaults keyed on an entry `shown`: a *Show result* before the first read lost them, and deleting `shown` rewrote them outside the history over ids already held | Fixed: `ResultsFile` gains `defaults_written`; `defaults()` runs once, sets it and skips each id the file holds; `act` refuses to delete `shown`; `show` writes the defaults in its step where they are unwritten, and `analysis:show-run` reads the tree first; VER-112 (b) amended |
| 3 | Important | Item 1; VER-112 (b) | The defaults made a map per one-dimensional array, so no flow map or arrows, and never used `provided` as WB-62 asks | Fixed: the maps follow `provided(declaration(model))`: the potential, each ion's concentration where `transport` is offered, and `u_z` with `layers.arrows` `u_m_s` where `flow` is offered and solved; grounding names `declaration`; VER-112 (b) amended |
| 4 | Important | D8; item 8; VER-112 (g) | A sweep's points at their assigned bias mirror the study's own runs at their recorded bias under `ground: trans` | Fixed: `global_chart` places sweep points at `cis_referenced_bias_V` and runs at their recorded `bias_V`; grounding names the library's figures; VER-112 (g) amended |
| 5 | Important | Verification; VER-112 (e) | Moving the module-scoped `solved` breaks later tests, and its fields file may already be written | Fixed: (e)'s oracle is a project solved in the test, its run's `FIELDS_FILENAME` deleted, then moved; grounding states `solved` is shared |
| 6 | Important | D10; D11; VER-112 (h) | Making a probe's or a cut's move, and *Shown run*, steps of the history departs from WB-107's "a probe ... no edit" without a ruling | Ruled: listing the writes in `frame.UNRECORDED` would not do, because each changes `results.yaml` and `History._check` would then refuse the next undo and empty the history; put to the author in one call, who chose "Steps of the history (Recommended)" (RUL-8.12-3). WB-107's probe that is no edit now reads as a view's unsaved probe; D10, D11 and VER-112 cite the ruling |
| 7 | Important | D10; item 2 | `panels.register` widened WP8.12 into WP8.23's entry without the author | Fixed: the three tables are tabs `BottomPanel.tsx` lists while Analysis is shown; registration by a plugin stays WP8.23's; *Out of scope* and the record say so |
| 8 | Important | Item 1; grounding D1 | `AnalysisModel.fields` returns None where no fields file is written, so the new side would keep REV-8.09-1's fault | Fixed: `AnalysisModel.fields` calls `ProjectResults.fields` where no file is written; item 1 names `gui/web/analysis.py`; grounding states today's path |
| 9 | Nit | D5 | When a derived node becomes a file entry was unsaid | Fixed: the file holds `shown`, the defaults' and what a user made or named; a derived node becomes an entry in the step that names or plots it |
| 10 | Nit | Item 8 | A sweep's locked scale had no unit | Fixed: `scale_of` returns SI, and the side multiplies it, or the group's `range`, by `display_of`'s factor into `BarColours.low` and `high`; grounding states `scenes.field`'s units |
| 11 | Nit | Item 1 | `GlobalGroup.against` could not be built, `sweep_curves` taking no axis | Fixed: `against` dropped; grounding states `sweep_curves` takes no axis |
| 12 | Nit | Decisions | Fourteen decisions against roughly six, and D5's and D12's cells ended otherwise than required | Kept, the reason given in the hand-off: three rows are rulings or required (D2, D3, D14), and the other eleven each fix a different surface an implementer must not re-decide; both cells now end `decided by the plan` |
| 13 | Nit | Work items | Items 5, 6, 7, 12, 13 and 14 named no files, and 13 and 14 no decision | Fixed: each names its files and decisions |
| 14 | Nit | In brief | "About seven times" listed six | Fixed: the seventh is this review's question |
| 15 | Nit | D9; VER-112 (f) | WB-63's tie-break by time was missing | Fixed: D9 and VER-112 (f) name it |
| 16 | Nit | D10; item 8 | A saved bottom tab not shown had no fallback | Fixed: a saved tab not listed for the shown suite opens *Queue*; with finding 7's fix no plugin's tab is saved; VER-112 (k) amended |
| 17 | Nit | Item 3 | The arrows' scale and heads were unsaid | Fixed: the longest arrow is one cell long, with a two-stroke head a quarter of it |
| 18 | Nit | Item 3 | `show` sent `{run}` alone, but `RunNode` needs `study` | Fixed: `show` carries `{study, run}` or `{study, follow: true}`, the study the queue entry's or the run record's; grounding states `RunNode` requires `study` |
| 19 | Nit | Grounding | `plot/view.ts` handles more than a hover, and `served` lives in `gui_physics.py` | Fixed: both reworded |

## The caps

After the fixes and RUL-8.12-3: 3,778 words in the plan, 1,642 outside *Grounding* and *Implementation
details*, 1,099 in the details, the In brief 268: each within its cap's 10% allowance. The prose was trimmed to fit; no check or grounding
fact was dropped.
