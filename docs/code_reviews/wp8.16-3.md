# Code review wp8.16-3: the digests' wishes and the details, part 2 of 4

2026-12-24 · PR #1064, base `21e71538`, head `e99da11f` · scope: `git diff 21e71538...e99da11f`, items 9 to 16 of the
plan [`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`](../plans/phase-8/wp8.16-the-audit-and-polish.md), against
VER-125 (b), (c), (d), (i), (j), (k) and (l), VER-124 (p), VER-103 (x), WB-21, WB-24, WB-53, WB-73, WB-82, WB-112,
WB-148 and §5.3.5 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's three leads · status: completed.
The plan's review is [`wp8.16.md`](wp8.16.md) and part 1's [`wp8.16-2.md`](wp8.16-2.md).

Checks run: the diff of code, tests, scripts, clauses and guide read against the plan's D5 to D8. Of the 104 changed
answers, the *Record* sections of seven forms were read row by row; the rest were compared with the server by
`test_gui_answers.py`. Finding 1 rests on the shipped case's geometry, not on a run of it. Tests run on the fixes, each
file alone and all passing: `tests/tier1/gui/test_gui_analysis_side.py`, `test_gui_continuum_side.py`,
`test_gui_molecular_side.py`, `test_gui_study_side.py`, `test_gui_frame_side.py`, `test_gui_scenes.py` and
`test_gui_answers.py`; `tests/tier1/post/test_definitions.py` and `test_quantities.py`; the two cases of VER-125 (d) in
`tests/tier1/api/test_project_exports.py`, whose other 22 tests passed too; and `web/tests/views/table.test.ts`,
`plot.test.ts`, `web/tests/frame/layout.test.ts`, `web/tests/suites/molecular.test.ts` and the VER-125 tests of `map.test.ts` and `molecule.test.ts`. No browser suite, gate,
benchmark or `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 3 are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/plot/data.py:2082`; numerics axis (§5.3.5; VER-125 (d)) | Confirmed. The cells of a difference had no bound. In example 07's reservoir of 250 nm, with a lumen of about 3.5 nm, they come to about 130 million, against about 7 million before this part; §5.3.5 says about 10⁶ | Fixed: `difference_grid` gives at most `GRID_CELLS`, 10⁶, for the map, the probes' floor and the saved data. VER-125 (d) says it, and its map test, whose fixture passes the bound, checks the spacing. The bound makes the pore coarse in a large reservoir: see *Left to the author* |
| 2 | Important | `src/nanopnp/gui/workbench/suites/analysis.py:1580`, by `web/plugins/views/chrome.ts:latexText`; specification axis (VER-103 (x)) | Confirmed. *Copy LaTeX* of *Quantities* gave `Na⁺` as it stands, which pdfLaTeX refuses | Fixed on the page: a run of raised digits and signs is written as mathematics, `Na$^{+}$`, `10$^{-16}$`. VER-103 (x) says it; new test of (x) |
| 3 | Important | `src/nanopnp/core/quantities.py:82`, `:92`; specification axis (§3.1's NOTE on a definition over a solved run) | Confirmed. `definitions.py:symbol` strips each suffix of `UNITS`, so a definition that reads an extension's `tilt_deg` was refused, and `pore_nm` beside `pore_nm2` gave one name | Fixed: the two units stand in `builds.py`, which alone reads them. `symbol` gives both names as before; *Record*'s rows are unchanged |
| 4 | Minor | `src/nanopnp/gui/web/numbers.py:shown`; specification axis (WB-21) | Confirmed. *Record* showed `0.0000000008598 fm` and `−0.002202 fm` for round-off lengths, where no prefix fits | Fixed: a number under the least prefix takes a power of ten, `8.598 × 10⁻²⁵ m`. Two answers of `molecular/pore` recorded again |
| 5 | Minor | `web/src/frame/Properties.tsx:104`; standards axis (WB-73) | Confirmed. Each draw of the pane measured the page's layout, also with no press to follow | Fixed: it measures only after a press |

## Left to the author

- **The pore's resolution in a difference over a large reservoir** (confirmed by geometry, important; finding 1's other
  half). With the bound, a reservoir of 250 nm is sampled at 0.35 nm everywhere, about 25 cells across the close-up's
  radius, where the map before this part took 0.03 nm and some 7 million cells. No uniform grid of 10⁶ cells
  holds both the pore and the overlap. *Recommendation:* settle it before the stack merges: sample the close-up at its
  own spacing and the reservoirs at about 1 nm, some 0.7 million cells. That needs cells of two sizes in
  `difference_grid`, in the saved `r_nm` and `z_nm` and in `scenes.py:_edges_of`, and `map/draw.ts:cutsOf` cut only
  where the size changes. It is more than a small edit and changes the saved data's grid.
- **Minus signs and thin spaces in *Copy LaTeX*** (doubt, minor; older code). A table that writes U+2212, U+2009 or
  U+202F, as *Points* does, still puts them in its `tabular`, and pdfLaTeX may refuse them too. *Quantities* writes
  none. Not tried in a LaTeX run. *Recommendation:* a review item: write them as `$-$` and `\,` in `LATEX_ESCAPES`.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped: each is named by VER-125, VER-124 (p) or VER-103 (x).
- **VER-125 (c).** The rows hold each leaf of the summary; an ångström reads in metres, a unit named above a leaf
  reaches it, and Density lists its two stages under their own hashes. The tips read what the states already read.
- **VER-125 (d).** The ends of the bar and of the saved figure come from the close-up's cells alone, a relative
  difference's percentile too, and its floor stays the library's.
- **VER-125 (i) to (l).** The menu follows WAI-ARIA's pattern and removes its listeners as it closes; an icon that the
  strip lacks falls back to the label; the contour's two widths hold in both themes; the views hold still at 320 px.
- **VER-124 (p).** The grace counts towards the bound, and a call that comes ends it.
- **Physics.** No form, flux, boundary condition, gate or tolerance changes.
