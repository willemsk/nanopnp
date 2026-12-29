# Code review wp8.16-5: the audit and polish, part 4 of 4

2026-12-24 · PR #1071, base `9e69c236`, head `3d7f76bc` · scope: `git diff 9e69c236...3d7f76bc`, items 23 to 32 of the
plan [`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`](../plans/phase-8/wp8.16-the-audit-and-polish.md), against
VER-88 (e), VER-102 (q) and (r), VER-103 (a), (x) and (aa), VER-112 (f), VER-116 (h), VER-120 (k), VER-122, VER-124 (h),
VER-125 (d), (e), (g), (h), (o) and (p), WB-53, WB-103, WB-150, QR-16, §5.3.5 and RUL-8.16-9 to RUL-8.16-16 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's three leads, which ran before the last fix, that a difference is
centred on zero · status: completed. The plan's review is [`wp8.16.md`](wp8.16.md), and the other parts' are
[`wp8.16-2.md`](wp8.16-2.md), [`wp8.16-3.md`](wp8.16-3.md) and [`wp8.16-4.md`](wp8.16-4.md).

Checks run: the diff of `src/`, the page's code, the tests, the clauses, the guide and the kit's scripts read; the
recorded answers and the shots not read one by one, but the answers compared with the server by `test_gui_answers.py`.
Findings 1 to 4 were reproduced, the first three on the reviewed head. Tests run on the fixes, each passing:
`tests/tier1/physics/test_analysis.py` and `test_field_read.py`, `tests/tier1/api/test_project_exports.py`,
`tests/tier1/mesh/test_gates.py`, `tests/tier1/gui/test_gui_scenes.py`, `test_gui_analysis_side.py` and
`test_gui_answers.py`, `tests/tier1/validation/test_error_base.py`, the folders `tests/tier1/charge` and
`tests/tier1/architecture`; the component tests of `web/tests/frame/`, `web/tests/views/map.test.ts` and
`web/tests/suites/{analysis,continuum,meso}.test.ts`; and the browser tests of `tests/gui/views/`,
`tests/gui/frame/test_gui_frame.py` and `tests/gui/suites/test_gui_analysis.py`. The kit's chunk `analysis-2`, which
holds the states `relative` and `differences`, was measured again: no failure of K1, K2, `cut` or `words`, and no page
error. No gate, benchmark, sweep or `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 3 are the hunt's leads in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/post/fields.py:423`, `src/nanopnp/mesh/locate.py:73`; numerics axis (VER-125 (d); RUL-8.16-9) | Confirmed. The buckets that locate a difference's points were sized over the whole box, so the 250,000 points of the close-up fell in a few of them, and `LOCATE_CHUNK` bounded buckets, not point-triangle pairs. On a synthetic mesh of 34,160 triangles, one location peaked at 0.61 GB for a reservoir of 250 nm, 1.41 GB for 1 µm and 3.70 GB for 2 µm; for 20 µm, on the new test's mesh, it ran out of 12 GB | Fixed: `DifferenceGrid.sample` locates each block of equal cells by itself, `_parents` sizes the buckets by the points' own box, and a chunk is bounded by its pairs. The peak is 0.27 to 0.33 GB from 250 nm to 20 µm, in 1.4 to 1.8 s. No value changes: a bucket's size alters the cost alone. New test, which samples a reservoir of 20 µm |
| 2 | Important | `web/src/platform/workspace.ts:410`; specification axis (VER-102 (q)) | Confirmed, both ways. 5 typed in one view's box and not sent went to the second view as that was pressed, and was lost where the second had no such box | Fixed: a press in the dock takes the focus from the properties before the view becomes active, so that the box sends to its own view, and a row of a view's form is keyed by its view, or its box kept the text 5 beside the second view's 1. New test of a press in a view with the box, in one without, and on a tab |
| 3 | Important | `web/plugins/views/map/draw.ts:652`; numerics axis (VER-124 (h)) | Confirmed. For the lead's pore in a reservoir of 12 nm, `cutsOf` gave 517 × 1,035 = 535,095 rectangles, and in one of 14 nm 727,821 | Fixed: a part that is not even is cut at the edge furthest from its even place, which is where two sizes meet however little they differ. Both draw 6 rectangles, as the larger reservoirs did and do. New test of sizes 0.3 % apart |
| 4 | Important | `web/src/platform/workspace.ts:235`; specification axis (VER-102 (q); WCAG 2.2 2.4.3) | Confirmed, no lead. *Next group*, run with a number typed and not sent, kept the box for the next view as in 2 (older code), and with 2's keys lost the number and the focus | Fixed: any change of the active view takes the focus from the view's form first, and the pane keeps it, on the same field, where no press moved it. The test gains the case |
| 5 | Minor | `src/nanopnp/plot/data.py:1191`; standards axis | Confirmed. `map_scale`'s docstring said that a centred scale with no typed range is signed whatever the values' signs, which a log scale is not | Fixed in the docstring. The behaviour is under *Left to the author* |
| 6 | Minor | `web/tests/browser.ts:61`; standards axis | A comment's line of some 200 characters | Fixed |

VER-102 (q), VER-124 (h) and VER-125 (d) say what findings 1 to 4 now hold.

## Left to the author

- **A difference on a logarithmic scale is not centred** (doubt, minor). A user who chooses *Log* for a difference gets
  the sequential colours from the least value above zero, every value below it in the low end's colour, which the bar's
  end marks; a difference with no value above zero is drawn linear, centred, and says so. RUL-8.16-16 says *always*, and
  a log scale holds no zero. *Recommendation:* say in §5.3.5 that a log scale is the exception, or offer a difference
  *Linear* and *Symmetric log* alone. The saved figure draws no log scale at all, which REV-p973-1 holds.
- **A number typed in a tool's form and not sent, as a key brings another item's view forward** (doubt, minor; older
  code, read and not run). The tool's form goes with its item, and the box may go with its text. A press now sends it
  first. *Recommendation:* a review item: have `setActive` take the focus from the whole pane where the item changes.

## Checked and found true

- **A difference centred on zero, which no hunt had read (RUL-8.16-16).** `map_scale` was run over values of one sign,
  of both and of none, on each scale, with no range typed, one that crosses zero and one that does not. The map and the
  saved figure take one function, one close-up and one percentile, and a group's range reads as a fraction in both. No
  other caller passes `centred`, so a map of one run and a mirrored pair are as they were.
- **The value under the pointer (WB-150).** Each half of a mirrored pair, each side, and a difference read the runs their
  map draws, at the point. The largest value that a relative one's floor counts from is kept by the two runs' identity,
  the quantity and the cells.
- **A swept variable's unit (VER-125 (g)).** It is read from the plan alone, for the axis, the lines, the points and the
  tree, and two sweeps are drawn together only where their axis reads in one unit.
- **Copy LaTeX (VER-103 (x)).** A run of raised and lowered signs has one brace open at a time, and no exponent follows
  another on one sign. No `pdflatex` was at hand here either.
- **The drag of a scrolled tab bar, *Save prepared structure* at the usual width, and the sign that is blue** are ruled
  or open already, and are no finding.
- **The test scope (§8.2.13 N1).** No test is dropped: each new one is named by a clause above, and no two test modules
  share a name (VER-79).
