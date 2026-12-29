# Code review wp8.21-2: the shared views' second pass, the package's review

2026-12-14 · PR #864, head `39d5d253` on base `c3ca9016` · scope: `git diff c3ca9016...39d5d253` against the plan
[`docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`](../plans/phase-8/wp8.21-the-shared-views-second-pass.md),
WB-26, WB-85, WB-87, WB-105, WB-106, WB-111, WB-112, RUL-P8.4-7, RUL-P8.4-8, RUL-P8.4-12, RUL-8.21-1 to RUL-8.21-3,
REV-8.06-2, REV-8.07-1, VER-102 (s), VER-103 (j), (q) to (x), VER-106 (m), QR-16 and ADR-004's *Renderers* and
*Plugins* · reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt on `39d5d253` as leads · status:
completed.

Checks run: `uv run pytest tests/tier1/test_gui_scenes.py tests/tier1/test_gui_plugins.py
tests/tier1/test_gui_continuum_side.py` (14 passed, 9 skipped); `uv run just web` (biome clean, `tsc` and the builds
pass); with `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM` set to the installed headless shell,
`tests/tier1/test_gui_views_map.py` and `tests/tier1/test_gui_views_others.py` in two workers (70 passed, 1 failed:
(j)'s click under *Move* read −0.73 nm for −1.0 nm), then (j) alone three times and the map file serially (27
passed), so the failure was a timing flake under load; `tests/tier1/test_gui_views_linked.py` (1 passed);
`MapScale.ticks` and `value_of` on typed ends of 1e308, widths of 5e-324 and 1e-300 by hand. No benchmark, sweep,
`gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 8 are the hunt's leads, in its order; 9 is the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/plugins/views/map/view.ts:1652`, `:1685` | Axis 2 (D9; VER-103 (x)). A map mounted with `kept.linked` pinned itself before its first read, so `pin` applied the kind's last camera, and the first scene's `fit()` then replaced it with no `cameraMoved()`: the map showed its own window while *Link* read pressed. Mounting also said "Linked: …" in the live readout each time. Confirmed | Fixed in `395e3435`: the first scene of a map whose pin applied a camera keeps it, and `link(true, false)` on mount says nothing |
| 2 | Important | `src/nanopnp/plot/data.py:1043` | Axis 3 (WB-111). A log scale's tick loop computed `10.0**309` once 1e308 was appended, so a typed high end of 1e308 or more raised `OverflowError` and the read answered a server error. Confirmed by hand. The lead's second part, `value_of` on a symmetric log, is refuted: a finite span bounds every level's coordinate by log10 of the largest float, and a width small enough to overflow `1 + |v|/w` gives an infinite span, refused by `Bar`'s check as `InvalidValueError`, not a crash | Fixed in `395e3435`: the loop stops at `power < 309`, as the symmetric log's does |
| 3 | Important | `src/nanopnp/plot/data.py:1132`; `web/plugins/views/map/furniture.ts:559` | Axis 2 (WB-111; RUL-8.21-2: "the end marked ≤"). The bar marked both ends whenever `clipped` was set, so a log scale clipped at its low end alone also wrote "≥" on a high end that is the largest value. Confirmed. The lead's other direction is refuted: values above a typed high end go unmarked on a typed linear range too (`_linear_scale` returns `clipped` false), and WB-111 asks the log scale's low end alone to be marked | Fixed in `395e3435`: `Bar` gains `clipped_ends`, low then high; a field's log scale marks its low end alone, its linear and symmetric log percentile both, and a plane's own clipping both ends; the furniture marks each end by its flag; `scenes.d.ts` and the changelog say so, and the log test asserts the high end unmarked |
| 4 | Nit | `web/plugins/views/map/view.ts:1685` | Axis 1. A tab saved with `Kept.read` loses its colours | Refuted: `Kept.read` was offered for `surface` layers alone (`git show c3ca9016:web/plugins/views/map/view.ts:1135`), and only the gallery's `field` draws one: no suite calls `scenes.field`, so no user's tab holds it |
| 5 | Nit | `web/plugins/views/table/view.ts:293` | Axis 2 (WB-112). *Copy CSV* and *Copy LaTeX* copied rows a folded group hides, while their hints say "the rows shown" and the arrows skip them. Confirmed | Fixed in `395e3435`: `shownTexts` skips rows with `data-folded` |
| 6 | Nit | `web/plugins/views/map/furniture.ts:224` | Axis 2 (D4). `natural()` measured tick texts `spaceTicks` had hidden (`visibility: hidden` keeps their box), widening the column. Confirmed | Fixed in `395e3435`: hidden tick texts are not measured |
| 7 | Nit | `src/nanopnp/gui/workbench/scenes.py:132`, `:690`; `src/nanopnp/plot/data.py:978` | Axis 1 (§8.4.2; `.claude/rules/python.md`). `(WB-111)` in two docstrings and a comment. Confirmed | Fixed in `395e3435`: the identifiers removed |
| 8 | Nit | `src/nanopnp/gui/workbench/suites/views.py:24` | Axis 1 (§8.4.2). The new public `ViewsSide.__init__` had no docstring. Confirmed for the new class; the older suites' `__init__` methods are outside this diff | Fixed in `395e3435`: a one-line docstring |
| 9 | Important | `tests/tier1/test_gui_scenes.py:363` | Axis 1 (§8.2.13 N1; `.claude/rules/tests.md`). `test_scenes_a_bars_colours_are_refused_where_a_number_is_not_finite_or_one_end_is_alone` tested refusals of a bar's typed parameters (a NaN end, one end alone, an unknown scale), which enforce no numerical or physical gate, and no VER clause or Verification row names it. Confirmed | Fixed in `e0c04f43`: the test dropped |

The fix commits are `395e3435` and `e0c04f43`; this report is its own commit. Open: none.

## Checked and found true

- **WB-111's scales.** `MapScale.coordinate` is the value, log10 of the value at least the low end, or
  sign(v)·log10(1 + |v|/w), each keeping a NaN; `value_of` inverts each; a symmetric log's default width is
  `SYMLOG_SHARE` (10⁻³) of the larger end's magnitude; ticks stand at powers of ten within the ends, or at 0 and
  ±w·10^k, halved until at most nine. A log scale's low end is the typed one above zero, else the least value above
  zero, and with none it stays linear and the scene says so. The surface's values, the cells' and the grid's values,
  the contour levels and the ticks are all in the coordinate, the levels evenly spaced in it and texted by
  `value_of`; the furniture places ticks and levels over `span`. The tests would fail on a scale applied twice, a
  linear array under a log bar, or a tick texted from its coordinate.
- **The reversed range.** `BarColours.typed` orders the ends, `reversed` flips both tables, and the furniture keeps the
  lesser end at the foot while its button focuses *Colours to*, as WB-111's amendment and VER-103 (t) say.
- **The value under the pointer.** Continuum's `value` reads the element of `mesh_element_at` and the quality array the
  map colours by, or the material's legend name; Meso's reads the shown picture's grid through the same `meso.kept`
  key as the map, in raw values while the map draws the coordinate; `Grid.at` gives the far edge to the last quad.
  Coordinates pass through `point_nm`, refused in words where not finite.
- **The ruler.** `views/ruler` answers Δr, Δz and `math.hypot` through `look.text` in nm, from the ends sent.
- **Copies.** `csv` quotes a field holding a comma, a quote or a line break and doubles its quotes (RFC 4180), numbers
  by `String`, the shortest round-trip form; `tabular` escapes `\ ^ ~ { } & % # _` outside `$…$`.
- **The plot.** Each axis's kept range is stored in its own values and mapped to Plotly's positions (log10, roots); a
  typed end on a log axis must be above zero and the ends ordered.
- **The layers and the backends.** `suites/views.py` imports `served` alone; `plane.mesh_material` and
  `molview.extent_a` stay within `gui/`; no `gmsh` import and no new front-end library (CON-09, CON-10).
- **Physics and numerics.** The package changes no form, flux, boundary condition, solver gate or tolerance; its
  numerical paths are the colour scales and the hover's lookups, checked above.
