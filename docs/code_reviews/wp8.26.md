# Code review wp8.26: Meso's outline editor and charge probe, the plan's review

2026-12-21 · PR #933, head `c516fc6` · scope: the plan
[`docs/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md`](../plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md)
and its amendments (VER-117, Appendix A, WB-128, WB-129, WB-49's pointer, the ruling record), against
`SPECIFICATION.md`, RUL-8.26-1 to RUL-8.26-3, the inherited plans of WP8.09 and WP8.21 to WP8.23, and `np-plan/wp.md` ·
reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1);
the fixes by a fresh `np-planner`, Opus 5.5 at high, the author's choice · status: completed; the author asked the
carry to run autonomously, so every choice a finding offered was decided by the plan.

Checks run by the fixer: each finding read against the code at `c516fc6` (QR-16's NOTE on the keyboard;
`geometry/contour.py`'s `taubin` and `condition`; `gui/render.py:RenderProcess`'s `drain` and `answered`;
`gui/web/meso.py:start_render` and `_RENDERS`; `MesoSide._render`, `_poll_render`, `marks`, `residues` and `probe`;
`scenes.ProbeMark`; `views/table/view.ts`'s `shownTexts` and `chrome.ts:csv`); Desbrun, Meyer, Schröder and Barr
(1999)'s DOI resolved. The plan's words counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 9 are the review's findings, in its order. None changes an author's ruling.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | QR-16's NOTE; item 8 | The NOTE says Insert and Delete are each also a control of Outline's form, which item 8 takes away | Fixed: QR-16's NOTE is amended with item 8, naming the map's strip; the Execution brief, item 8, RUL-8.26-2's last column and its hold list it |
| 2 | Important | Verification, `test_gui_meso_side.py` | (f)'s oracle left *Align z* out, though VER-117 (f) names it | Fixed: *Align z* is one of (f)'s one-step assertions |
| 3 | Important | D9; item 2; VER-117 (e) | A share as value over the net density runs negative or past 100% where charges of both signs meet | Fixed: a share is a residue's magnitude over the sum of every residue's, within 0 to 1, the shares summing to 1; the densities stay signed. `ChargeProbe` carries each share and *Others*'; VER-117 (e) and the oracle test a near-cancelling point; WB-129 says so |
| 4 | Important | D6; item 9; VER-117 (g) | *Vertices*' cells, if formatted by `Look.text` as *Residues*' are, would not read back from *Copy CSV* | Fixed: the cells are plain decimals to 10⁻⁶ nm, the unit in the header alone (`f"{value:.6f}"`); VER-117 (g) reads the scene's header and cells, joined as the table copies them, back within 5 × 10⁻⁷ nm, and (l) still pastes the real copy; WB-128 says so |
| 5 | Important | D2; item 4; VER-117 (f), (g) | A box over two runs had no run to paste over, and an edit changing the count left indices naming other vertices | Fixed: *Paste vertices* is held with "Select one run to paste over." where two runs are selected; a write or step that changes the count leaves the chosen vertex alone selected, a paste the rows it placed; (f) and (g) test both |
| 6 | Important | Item 6; D12; VER-117 (j) | With step events, `drain` would mark a child answered at its first step, so one that died afterwards was neither reported nor kept from restarting | Fixed: `answered` is set only by `RenderedElements` or `RenderFailed`; `_poll_render` says "The drawing stopped before it finished." for a child ended unanswered, and the kept record starts no other; VER-117 (j) and both oracles test a child killed after a step |
| 7 | Important | D4; item 1; VER-117 (c), (f) | *Snap to isolevel* had no rule where the map has no line at the isolevel | Fixed: the tool is held with "No contour at this isolevel." where `isolines` gives none; `snap_to_lines` refuses no lines; (c) and (f) test both |
| 8 | Important | D9; item 5; VER-117 (h) | The probe's `value` in e nm⁻³ broke `ProbeMark`'s "value in the display unit", the map showing C m⁻² or C m⁻³ | Fixed: the mark's `value` is None, as Density's point's, its text the density; `ProbeMark`'s docstring names a probe reading another quantity; VER-117 (h) and WB-129 say so |
| 9 | Important | D3; item 1; VER-117 (a) | Stage 4 resamples before Taubin; the edited loop is simplified, so a uniform umbrella slides unevenly spaced vertices along it | Fixed: the umbrella weights each neighbour by the inverse length of its edge, the scale-dependent umbrella (Desbrun *et al.* 1999), so an unevenly spaced straight run stays put and an evenly spaced loop still gives `taubin`; resampling was not taken, since it renumbers the user's vertices. A sparse run rounds at its own spacing, which D3 states. (a) adds a run spaced 0.1, 0.1 and 1.0 nm and a vertex on its neighbour, refused |

## The caps

After the fixes: 4,528 words in the plan, 3,125 outside *Grounding* and *Implementation details*, 851 in the
grounding, 552 in the details, the In brief 273. The caps (about 3,500 and 1,500) stand waived by RUL-8.26-1, no
check left out to meet them, so nothing was trimmed.
