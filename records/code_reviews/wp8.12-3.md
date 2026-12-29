# Code review wp8.12-3: the tree of results, the author's pull-in after the review

2026-12-16 · PR #876, head `de050b9` on base `7ca20617` · scope: `git diff 7ca2061 de050b9`, the one commit `de050b9`
"fix: maps framed from r = 0, the difference to the fluid's end, a banded map icon", against the plan
[`docs/plans/phase-8/wp8.12-the-tree-of-results.md`](../plans/phase-8/wp8.12-the-tree-of-results.md) (item 19), VER-103
(c), (r), VER-112 (f), WB-22, WB-53 and REV-8.12-4 · reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt
on `de050b9` as leads (none) · status: completed.

Checks run: `uv run just web`; with `NANOPNP_REQUIRE_BROWSER=1` and the installed headless Chromium,
`uv run pytest tests/tier1/test_gui_analysis_side.py tests/tier1/test_gui_views_map.py` (79 passed) and
`tests/tier1/test_gui_views_linked.py tests/tier1/test_gui_analysis.py tests/tier1/test_gui_views_others.py` (66
passed), the last three because `fit` is shared by every map; `uv run pytest -m records` after the fix (3 passed). No
benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

The hunt found nothing; the finding is the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `docs/project/review/REV-8.12-4.md:7` | Axis 2 (the author's choice, recorded in `docs/design/reviews/2026-12-16-analysis.md`: "The difference of two runs is computed as far as the plot reaches"). `difference_grid` widens the difference's grid in r alone, so a plot taller than the close-up's proportions, or zoomed out, still shows no difference above and below it. The item's body says so, but its `ruling` said the first point was "fixed in WP8.12 as the author chose" and gave only the second and third points to WP8.16, leaving that rest with no package. Confirmed | Fixed in this report's commit: the ruling says the first point is fixed in part, the difference sampled on in r but not above and below the close-up, and gives that rest to WP8.16 with the second and third. Whether the rest is wanted, at the 5.5 MB read the item measures, is the author's at WP8.16 |

## Checked and found true

- **The frame (REV-8.12-4's first point).** `fit` (`web/plugins/views/map/view.ts:383`) keeps the scale
  `min(width/Δr, height/Δz)` and, for `r0 >= 0`, sets the centre at `r0 + width/(2·scale)`, so the plot's left edge is
  `r0` and the window's right end `r0 + Δr ≤ r0 + width/scale` stays inside. Where the width binds, the centre is
  `(r0 + r1)/2` as before. A window crossing the axis (`r0 < 0`, the mirrored pair's `[-R, R, …]` from
  `scenes.mirrored`) takes the unchanged midpoint, so it stays centred. The vertical centre is unchanged.
- **VER-103 (c) and (r) still test their clauses.** Each mark is still placed by keys alone (`p` or `r`, the arrows,
  Enter). The start is read from the page's `pending.at` after the key press, which `view.ts:1027` and `:1039` set to
  the camera's centre at that moment. The test still requires the placed probe to land on `LUMEN_NM` to 0.01 nm and
  equal `field_at` within 10⁻¹² of the largest nodal magnitude with the server's text, and the ruler's ends to land on
  the pressed offsets with `views/ruler`'s texts. A wrong start would move the mark off its target and fail. The
  clause does not say where a mark starts, so reading it from the page is no weakening.
- **The difference (VER-112 (f); WB-53).** `difference_grid` keeps the close-up's z span and extends r to
  `max(close-up r, fluid_box_nm(...)[1])`. Since `_grid` sizes square cells as `sqrt(area/cells)`, scaling `cells` by
  the r ratio keeps the close-up's spacing. `field_difference` still cuts the box to the fluids' overlap, so the
  library's own sampling is unchanged. `scenes.difference` keeps the head's `window_nm` as the close-up, so the map
  opens on the pore (WB-53). VER-112 (f)'s test compares the drawn values with `field_difference` over the same box and
  cells, exactly, and now checks that the grid's last edge is the box's end, beyond the head's window.
- **The layering (§5.1).** `post/fields.py:fluid_box_nm` is geometry over the run's fluid points, factored from
  `field_difference`'s former inline expression, which now calls it; it is public, in `__all__`, has a docstring and
  is in the changelog. `gui/web/analysis.py:difference_grid` sizes a display grid and holds no physics; `gui/` already
  imported `post.fields`, so no import edge moved.
- **The icon (WB-22).** `BANDED_SQUARE` is Lucide's `square` (ISC) with three `currentColor` bands at 0.2, 0.5 and
  0.85 opacity inside the 2 px stroke, with a provenance comment. It parses as `image/svg+xml` through `iconNode`, and
  one icon set still stands. No test asserted the old `Map` icon.
- **The test scope (§8.2.13 N1).** The diff changes three tests, each named for the clause it checks (VER-103 (c),
  (r) and VER-112 (f)), and adds none, so none is dropped.
- **Records.** The plan's item 19 and its outcome, the design record's answers, REV-8.12-4's "fixed in part" body and
  the changelog's *Added* and *Changed* lines agree with the code. The framing rule is not yet a WB row; the design
  record gives it to a follow-up chore after the merge, as the author's answer set no clause.
