# Code review wp8.21: the shared views' second pass, the plan's review

2026-12-14 · PR #862, head `484ffef` · scope: the plan
[`docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`](../plans/phase-8/wp8.21-the-shared-views-second-pass.md)
and its amendments (WB-85, WB-111, WB-112, VER-103 (q) to (x), VER-102 (s), Appendix A, the Phase 8 plan's entry and
criterion 8), against `SPECIFICATION.md`, RUL-8.21-1 to RUL-8.21-3, RUL-P8.4-7, RUL-P8.4-8, RUL-P8.4-12 and
`np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting
only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `484ffef` (the gallery's `field`, `plane`, `outline`
and `regions` and their registered functions, its front end's `OPENS`; `scenes.py:_plane_layer` and `from_plane`;
`gui/web/plane.py`'s mesh layers, the Conditions view's by material; `app.py:_unbound` and `GET /api/read`;
`table/view.ts:keep`; `plot/view.ts`'s `Plotly.react` configuration; `test_ver103_j_…` in `test_gui_views_map.py`;
`test_gui_plugins.py:test_ver101_h_…`; `test_gui_scenes.py`'s NaN test; `gui/web/meso.py:scene`, `scene_key` and
`scene_stamp`, `molview.study_side_view` and `SideView.extent_a`; `test_gui_meso.py`'s `pore_served`); Plotly's
`doubleClick` configuration (Context7); the plan's words counted by section. No test and no `gate.sh run`: the land
gates the tree.

## Findings

1 to 14 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Item 2; Verification, (t) | No gallery map holds a cells layer with a bar or an `image` layer, so (t)'s cells and grid cases have nothing to check | Fixed: item 2 adds the gallery read `scales`, opened by `gallery:scales`, a mesh layer `cells` with a bar and an `image` layer `grid` with its `Grid`; the map row names it for (t); grounding D3 states the gap |
| 2 | Important | D5; VER-103 (j); WB-87 | D5 turns a click with no mode into a deselect, but (j) and its test move a handle by that click, and WB-87 says grips are "moved by clicking" | Fixed: VER-103 (j) reads "by a click under *Move*"; WB-87 "moved by a click under *Move* (WB-105)", reconciling it with RUL-P8.4-7, which already ruled this; item 5 has (j)'s test press M before its click; the map row claims (j) |
| 3 | Important | Item 7; VER-103 (u) | RUL-8.21-1 and WB-85 rule that a double click fits, but item 7 left `doubleClick: false`, and (u) checked neither the double click nor the wheel | Fixed: item 7 sets `doubleClick: "reset"` with `plotly_doubleclick` running *Fit*; D6 says so; (u) checks the wheel and the double click; grounding D6 holds Plotly's `doubleClick` values |
| 4 | Important | VER-103 (x); Verification | No test checked a table's or the equations' copies or a molecule's *Save PNG*, and nothing said how a test receives a saved file | Fixed: (x) covers the table's CSV and LaTeX, the equations' LaTeX and the molecule's PNG; both browser rows name `page.expect_download()`; the gallery's table gains a cell `a, "b" _^~\{}` for the quoting and escapes |
| 5 | Important | Item 8; VER-103 (v) | `keep()` sets every row's `hidden` after each read and keystroke, so a fold made by hiding rows comes undone, or hides its own header; the sort was not kept over a read | Fixed: folded rows carry `data-folded`, hidden by the sheet's style, which `keep()` neither sets nor counts; the sort, the folds and the scroll are applied again after `replaceChildren`; (v) checks a fold and the sort over a read and under the filter; grounding D7 states `keep()` |
| 6 | Important | Item 1 | The examples' copy of `workbench-api.d.ts` must match byte for byte, and the scenes NaN test calls the removed `typed=` | Fixed: item 1 names the example's copy and `test_gui_plugins.py` in its done-when, and the NaN test passes `colours` a NaN end; grounding D3 and D11 state both |
| 7 | Important | Grounding, D1; item 2 | The gallery's map reads do not take `**_view`, and `_unbound` answers 422 to an extra parameter | Fixed: the grounding fact corrected; item 2 gives `field`, `plane`, `outline`, `regions` and their functions `**view`, `field` losing `palette`, `low` and `high` |
| 8 | Important | Item 2 | `ruler` and the `value` reads were written as if coordinates arrive as numbers; `/api/read` passes strings | Fixed: item 2 parses each coordinate by `float()` and refuses one that is not finite in words, as `colours_of` does its numbers; grounding D1 states the route |
| 9 | Nit | Item 2 | Meso's `framing` and `axis` had no source, since `_extent_a` takes a `MolecularModel` | Fixed: Meso's `framing` is `meso.scene_key(model)` with `-alone` for one subunit (not `scene_stamp`, which moves with the colouring), its `axis` the side view's `extent_a` carried by `meso.Scene`'s new `extent_a`; grounding D8 states the symbols |
| 10 | Nit | Item 2; Verification | Item 2's done-when named no `ci` test file, and `MesoSide.value` had no test | Fixed: item 2's done-when names `test_gui_views_map.py`, `test_gui_views_others.py` and `test_gui_meso.py`; a Verification row tests Meso's hover against the map scene's `image` value at the cell, and outside |
| 11 | Nit | D9; grounding, D9; item 3 | `.np-views-top:not(:has(*))` cannot hide a table's strip, whose hidden filter label counts, and every view holds a tool after this package | Fixed: the rule dropped; D9 says every strip holds a tool, closing ledger 4.6-12 (item 13); the grounding fact corrected; item 3 no longer edits `views.css`; the Phase 8 entry reads "tools on its strip, none left empty" |
| 12 | Nit | Items 7 and 8; WB-111 | The sort's three presses, the CSV's quoting and the LaTeX escapes were unstated | Fixed: item 8 cycles ascending, descending and as read (`aria-sort`); item 3's `csv` quotes as RFC 4180 says and `tabular` escapes `\ { } & % # _ ^ ~` outside `$…$`, both shared by the plot and the table; WB-112 names RFC 4180. To fit the caps, the scales' coordinates and ticks moved from item 1 into WB-111, where they are normative |
| 13 | Nit | Item 7 | A hidden series came back after each read | Fixed: `plotly_restyle` keeps the hidden series in `workbench.state`, given back as `visible: "legendonly"`; D6, WB-85 and (u) say a read keeps it hidden |
| 14 | Nit | Decisions | Twelve decisions against roughly six, with no reason given | Fixed: the reason is given in the PR body's report and the hand-off: the package spans five views and fifteen ledger lines, and each row settles a different view's behaviour or the package's verification and lanes; merging rows would hide a choice the implementer must not re-decide |

## The caps

After the fixes: 3,702 words in the plan, 1,648 outside *Grounding* and *Implementation details*, 1,098 in the
details, the In brief 242: each within its cap's 10% allowance. The prose was trimmed to fit, the scales' definitions
moved into WB-111; no check or grounding fact was dropped.
