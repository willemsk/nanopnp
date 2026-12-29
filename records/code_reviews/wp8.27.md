# Code review wp8.27: Continuum and Physics, a second pass, the plan's review

2026-12-21 · PR #942, head `3a74bfa` · scope: the plan
[`docs/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md`](../plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md)
and its amendments (VER-118, Appendix A, WB-130, WB-131, RUL-8.22-4's pointer, the ruling record), against
`SPECIFICATION.md`, RUL-8.27-1 to RUL-8.27-3, the inherited plans of WP8.06, WP8.07 and WP8.21 to WP8.26, and
`np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting
only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `3a74bfa` (`gui/workbench/history.py:History.tracked`;
`gui/geometry.py`'s `hand-edit-<digest>.yaml`; `validation/charged_tube.py`'s `profile.yaml`; every `criterion=` and
`gate=` of `RegionGateError`, `WallSizeGateError`, `MeshQualityError` and `ContourGateError` under `geometry/` and
`mesh/`, read by `ast`, each matched against `gui/web/checks.py:CHECKS` by `said`'s `re.fullmatch`, all matching and
each stage-5 and stage-6 entry matched; `declaration("pnp-ns").unread` against `gui/web/physics.py:STERIC` and
`PhysicsModel.held`; `tests/tier1/mesh/test_mesh_generate.py`'s fresh processes; `web/plugins/continuum/index.ts`'s
`VIEWS` and `views()` against `meso/index.ts`). The plan's words counted by section. No test and no `gate.sh run`:
the land gates the tree.

## Findings

1 to 5 are the review's findings, in its order. None changes an author's ruling: the first brings the plan to
RUL-8.27-2 and WB-130, which already track the project's own parameter sets alone.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | D7; item 4; VER-111's row | `History.tracked` was to add every `inputs/*.yaml`, though RUL-8.27-2 and WB-130 track only the project's own parameter sets, so a saved outline edit (`inputs/hand-edit-<digest>.yaml`) or a profile would become undoable | Fixed: `materials.corrections.own_sets(folder)`, new, gives each `*.yaml` that `load_corrections` reads; D6's choice lists them and `History.tracked` adds them alone; D7 says every other input stays untracked (RUL-8.22-4); `test_gui_history.py`'s row and VER-118 (g) test a saved outline edit's file left untracked |
| 2 | Important | D5; item 2; the grounding; VER-118 (f) | The REV-8.30-2 test left out `geometry/shapes.py`'s stage-5 criteria, the grounding called one criterion an f-string where six are, and the reverse check over every `CHECKS` entry would fail on stages 1, 4 and 7 | Fixed: the test reads each `RegionGateError`, `WallSizeGateError` and `MeshQualityError` call under `geometry/*.py` and `mesh/*.py` (`criterion=`, or `gate=` for `MeshQualityError`, whose loop's name is listed by hand), an f-string's placeholders as `x`; each fullmatches a pattern of its class, and each stage-5 and stage-6 entry one criterion; `contour.py` is stage 4's and leaves the list. The grounding names the six f-strings and the stage blocks; VER-118 (f) says stages 5 and 6 of the table |
| 3 | Important | D8; item 4; VER-118 (i) | `pnp-ns` leaves steric flux's `model` unread but not its diameters, so *Steric flux* would stay open with live fields | Fixed: a correction's leaf counts as unread where its `model` is (`PhysicsModel.unread`, read by `held` and `unread_section`), the declaration left as the pipeline's checks read it; VER-118 (i) and its row assert exactly *Corrections*, *Steric flux* and *Wall distance* folded under `pnp-ns`, the diameters held |
| 4 | Important | VER-118 (e)'s row | `gmsh` absent from `sys.modules` after `pane` depended on the worker's earlier tests | Fixed: the test drops `gmsh` from `sys.modules` by `monkeypatch.delitem(..., raising=False)` before `pane`, so only the form's own import could put it back |
| 5 | Important | Item 8; the grounding | `VIEWS`' type has no `beside`, and `views()` drops it, so `beside: "down"` alone fails to compile or does nothing | Fixed: item 8 widens `VIEWS`' element type with `beside?` and has `views()` spread it into each `ViewRef`, as `meso/index.ts` does; the grounding says so |

## The caps

After the fixes: 5,531 words in the plan, about 3,210 outside *Grounding* and *Implementation details*, 1,497 in the
grounding, 818 in the details, the In brief 271. The caps (3,850; 1,650; 1,100) stand waived by RUL-8.27-1, no check
left out to meet them, so nothing was trimmed.
