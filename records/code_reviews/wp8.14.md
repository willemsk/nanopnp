# Code review wp8.14: the structure's layers and Molecular's second pass, the plan's review

2026-12-20 · PR #920, head `7c0b5d9` · scope: the plan
[`docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md`](../plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md)
and its amendments (VER-116, Appendix A, WB-125 and WB-126, the ruling record), against `SPECIFICATION.md`,
RUL-8.14-1 to RUL-8.14-6 and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on
the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the author's
choice · status: completed.

Checks run by the fixer: each finding read against the code at `7c0b5d9` (`tests/tier1/gui/test_meso_charge.py:charged`;
`tests/tier1/post/test_deployed.py:charged_run` and `DELTA_AND_SHELL`; `api/project/models.py:charge_case`,
`_build_layer`, `BUILD_LAYER` and `molecular_for`; `io/models.py:OWNERS` and its refusal of a leaf a model does not
own; `post/deployed.py:deployed_coefficient`; `gui/render.py:render_charge_elements`; `gui/web/meso.py`'s
`MesoModel.molecular`, `charge_record`, `held_atoms`, `scene_key` and `representation`; `gui/web/states.py:boot`;
`tests/gui/gui_server.py`'s `Servers._start` and `fixture_project`; `gui/workbench/suites/molecular.py`'s `PQR_HELD`,
`NO_STRUCTURE`, `_unlinked` and its callers, and `_Form.held`; `tests/tier1/structure/test_structure_axis.py`'s
`_tilted_ring_pdb`; `tests/conftest.py:DEPOSITED_2WCD`). One probe: `states.boot("charged-tube", …)`'s project holds
the molecular model `charged-tube`, a PQR model, which its continuum model's `MesoModel.molecular()` names. No tests and
no gate.

## Findings

All five are the review's, in its order; line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Verification, (o), line 385 | The `charged` fixture writes no `charge:` block, so its record holds no `eps_r`; only `test_deployed.py:charged_run` writes `DELTA_AND_SHELL`. Confirmed | Fixed: (o)'s drawn case renders `charge` and `chi` on `charged_run`, the held case stays on `charged`. Fixing it found more: `charge.dielectric_transition_nm` is the study's (§5.3.1), a model file refuses it, and `charge_case` layers only the models, so no record Meso writes holds a solid fraction and D11's layer would always be held in the workbench. Put to the author, who gave the width to the continuum model (RUL-8.14-6): D11, item 19 and (o) now import it there, and (o) draws the layer on a `MesoModel` at 0.2 nm. Grounded under D11 |
| 2 | Important | Verification, (q), line 387 | No servable state is an empty project: `boot("empty")` opens none, and `Servers._start` copies only `solved` and `pore`. Confirmed | Fixed: item 9 adds `gui_server.EMPTY_PROJECT`, a project `Project.create` makes, served as the pore's copy is; (q)'s row names it. Grounded under D13 |
| 3 | Important | Verification, (a), line 376 | The row's oracle was the synthetic ring; VER-116 (a) names chains of the kept 2WCD file. Confirmed | Fixed: the row runs chains A to L of `DEPOSITED_2WCD` (WP8.08's 1.5 s) and keeps the ring; the clause stands |
| 4 | Important | Item 8, line 260 | Dropping the PQR hold from an empty model left its other writes to reach `set_value` or the draft. Confirmed: `_chain`, `prepare.*` and a tool's field each pass `_unlinked` alone | Fixed: D5 and item 8 hold every value but the file with `NO_STRUCTURE` (*Name a structure file first.*), `_unlinked` taking `source=True` for the file's own writes; (h)'s row and VER-116 (h) assert it with the file byte for byte; WB-126 says it |
| 5 | Important | D2, line 56 | Meso's *Layers* is keyed by molecular model and `MesoModel.molecular()` may be None. Confirmed in part: the `charged-tube` state's continuum model names its PQR molecular model (the probe), so its list is that model's; `molecular()` is None only for a pore or mesh of the continuum model's own, or a project with no molecular model, where `charge_case` refuses and Meso draws no atoms | Fixed: D2 and item 11 say Meso draws the named model's list, a PQR model's too, and hold *Layers* as *Structure* is held where none is named; (i)'s row adds the `charged-tube` project's list, its cartoon drawn as spheres; VER-116 (i) and WB-125 say it |

The fixes are two commits, the second recording RUL-8.14-6; this report is part of both. Open: none.

## Checked and found true

- **The rulings.** No fix changes RUL-8.14-1 to RUL-8.14-5, and RUL-8.14-6 is new: the empty model still takes its first file at once with
  C*n* (RUL-8.14-5), and Meso still draws the model's one saved list (RUL-8.14-4).
- **The caps.** After the fixes the plan holds 6,431 words, 1,485 of them Grounding and 1,382 Implementation details;
  the In brief 285. Over its caps as ruled (RUL-8.14-3).
