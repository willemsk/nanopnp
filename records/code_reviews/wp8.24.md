# Code review wp8.24: the results extended, the plan's review

2026-12-18 · PR #902, head `4387067` · scope: the plan
[`docs/plans/phase-8/wp8.24-the-results-extended.md`](../plans/phase-8/wp8.24-the-results-extended.md) and its
amendments (VER-114, Appendix A, the ruling record), against `SPECIFICATION.md`, RUL-8.24-1 to RUL-8.24-3, the
inherited plans of WP8.11, WP8.12, WP8.21 and WP8.23, and `np-plan/wp.md` · reviewer: the main session of
`/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Opus 5.5 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `4387067` (`post/fields.py:SolutionFields`, its
`CELL_NODES`, its refusal of order 3 on six-node cells and its ten-node order; `test_analysis.py:runs` and
`_populated`; `test_field_read.py`'s hand-built cell; `scenes.CutMark`, `Marks`, `Vertices` and `LinesLayer`;
`map/view.ts`'s vertex write and its `context`; `suites/analysis.py:marks`, `cut`, `_cut_label`, `_set_mark`,
`_validated`, `_at_probes` and the global read; `gui/web/analysis.py:cut_chart`, `cut_extremes`, `global_chart`,
`point_chart`, `pore_window` and `difference_grid`; `io/results.py:_check_group`; `api/project/results.py:_runs_of`;
`api/project/inputs.py:ProjectInputs.add`; `interface.Upload` and `suites/molecular.py:_take`); the plan's words
counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 6 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Verification, VER-114 (b) and (c) | The cubic fields were to be built as `test_analysis.py` builds its quadratic, through ngsolve on `mesh_cylinder_pore`'s six-node cells, which `SolutionFields` refuses at order 3, and a cylinder pore is no annulus; VER-114 says no mesh | Fixed: the row builds `SolutionFields` by hand, rectangles cut along a diagonal into ten-node cells in its node order, the whole set a box and the fluid an annulus over part of z, at `FieldInfo(3)`; VER-114 (b) says the cells are laid out by hand; the Tests grounding states the refusal and the hand-built cell |
| 2 | Important | Verification, VER-114 (a) | A direction not normalised traces the same streamline, so the invariants `r² z` and r stay within tolerance and that mutant could not fail | Fixed: on `u_z = 1 − (r/R)²` over a window within r < R/2, where RK4 is exact and each step is accepted and doubled, successive vertices stand a quarter, a half, then a whole cell apart outward from the seed within 10⁻¹² of s; the raw velocity spaces them by 1 − (r/R)², between 0.75 and 1, and fails |
| 3 | Important | D2; items 10 to 12 | `scenes.CutMark` holds `axis` `r` or `z` and a float `at_nm`, so a two-point cut sent as a mark fails the marks' validation and `_cut_label` raises; `Marks` has no layers | Fixed: `_layered` draws each two-point cut as a `LinesLayer` `cut/<id>`; `marks` sends the `r` and `z` cuts alone, so `CutMark`, `scenes.d.ts`, `furniture.ts` and `view.ts` are unchanged, and the file's last two-point cut's ends as `vertices` with that layer; `_cut_label` names its ends; the `cut` write and `_set_mark`'s `axis` and `at_nm` refuse one; the `ends` write takes the cut's id from the marks' `context`. D2's grips are the file's last two-point cut, the server holding no selection; grounding D2 states the marks and the vertex write |
| 4 | Important | Item 8; grounding D10 and D11 | The export was to reuse "the samplers its screen reads", which sit in `gui/web/analysis.py` and the suite, so `api` would import `gui` or copy them | Fixed: item 8 first moves `pore_window`, `difference_grid` and `sweep_lines` (the lines per sweep group at the cis-referenced bias) to `plot/data.py`, and item 3 adds `cut_samples`, the samples `cut_chart` chooses; the screens call them, and `api/project/exports.py` names each function it reads a group by and imports nothing of `gui`; the grounding states where the sampling sits |
| 5 | Important | Item 1 | `_check_group` was to refuse a line group over a revolution, which a file may hold today, against D12 and RUL-8.11-1 | Fixed: the check refuses only what the new keys bring, and a line group over a revolution still draws its run's cut; VER-114 (h) reads such a file back, its row adds one to `_every_kind`'s file |
| 6 | Important | Item 7; items 10 to 12 | `add_dataset` copied the file into `inputs/` before reading it, so a refused file stayed there and blocked a corrected one of its name | Fixed: `add_dataset` reads the file where it lies, then copies it and writes the entry, deleting a copy it made if the entry is refused; the `dataset` write saves its `Upload` under `upload.name` in a temporary folder, as Molecular's `_take` does; VER-114 (h) and its row take a refused file, then a corrected one of its name |

The fixes are one commit; this report is part of it. Open: none.

## Checked and found true

- **The rulings.** No fix changes RUL-8.24-1 to RUL-8.24-3: the section current, the figure's route and the one
  package stand. D2's grips on the file's last two-point cut is a plan decision.
- **The caps.** After the fixes the plan holds 4,733 words, 2,492 outside its Grounding and Implementation details,
  whose Implementation details hold 1,305 against 1,100; the In brief 268. The fixes add about 460 words, each a
  named function, a refusal or an assertion a finding asked for; RUL-8.24-1 keeps the package whole with its plan
  over the caps, and no check is dropped to meet them.
