# Code review wp8.05-3: the shared views, the pulled-in REV-8.05-4 and REV-8.05-5

2026-12-08 · PR #787, head `3320a5f` on base `a8ba45e` · scope: a diff review at medium effort (BF5, BF8) of
`git diff a8ba45e 3320a5f` over `scenes.py`, `test_gui_scenes.py`, `scenes.d.ts`, the map's `draw.ts`,
`furniture.ts`, `scene.ts`, `view.ts` and `map.css`, the plugin guide, the example plugin, `changelog.d/wp8.05.md`
and REV-8.05-4 and REV-8.05-5, against the plan [`docs/plans/phase-8/wp8.05-the-shared-views.md`](../plans/phase-8/wp8.05-the-shared-views.md)
and [the second report](wp8.05-2.md)'s finding 3 and 16 · reviewer: `np-reviewer`, Opus 5.5 at medium effort; the
hunt does not run for a diff review · status: completed.

Checks run: `uv run pytest tests/tier1/test_gui_scenes.py` (5 passed); `tsc --noEmit -p web` after the fixes. No
benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `web/plugins/views/map/draw.ts:523` | Axis 2 (REV-8.05-4: the map draws a plane's layers as the classic view does). With a picked material and a quality band both set, which `plane.py` allows for a field or quality colouring, `cellColours` greyed the band's cells outside the focus; `plane.js` fills each band cell again in its own colour over the focus's grey. Confirmed by reading both | Fixed: the band's cells take back their own colours after the focus |
| 2 | Nit | `web/plugins/views/map/draw.ts:376` | Axis 2 (REV-8.05-4; `CellsLayer`'s and `scenes.d.ts`' "stand edged over the rest"). Every cell kept its edges at full ink, so the washed cells' edges stood as strongly as the band's and the band was not edged over the rest; `plane.js` washes the rest's edges with their cells and strokes the band alone. Confirmed by reading | Fixed: with a band, the mesh's actor draws no edges and a wireframe actor over the band's triangles, in the mesh role's colour, edges them alone |
| 3 | Nit | `web/src/scenes.d.ts:172` | Axis 2 (REV-8.05-5: the six names are imported from `scenes` and from nowhere else). `PlotScene`'s comment still named `nanopnp.gui.web.chart.Chart`. Confirmed | Fixed: it names `nanopnp.gui.workbench.scenes.Chart` |

The fixes are one commit, with this report. Open: none.

## Checked and found true

- **REV-8.05-4.** `from_plane` carries a filled domain's `fill` with the triangles of its area: the rings'
  polygons folded by symmetric difference, which is even-odd for rings that do not cross, then
  `constrained_delaunay_triangles` (shapely ≥ 2.2 is pinned). A picked domain takes the `picked` role, which
  `view.ts` draws in the accent at width 3, as `plane.js` strokes it over the domain's own. A mesh's `focus` is
  the triangles whose `material` is the focus's index, `outlined` the band's triangle indices `plane.py` sends;
  a titled line is `keyed`. `draw.ts` fills a region opaque at 0.55, 0.9 where picked, over the canvas, half a
  step under its rings, as `plane.js`' `globalAlpha` over a canvas with nothing beneath; the grey and the wash
  (0.7 of the canvas) are `plane.js`' own. `mapped` matches the lookup table's linear, clamped map over
  `[low, high]`, with `high == low` widened by one as `coloured` does. The key keys each titled line and each
  filled region; it dedups a line by title and colour where `plane.js` dedups by title alone, which shows more
  only where one title is drawn in two colours. A picked material's legend rows recede as `plane.js`' do.
  `field()`'s maps are unchanged: no line of `field` moved, and its layers carry none of the new fields.
- **`scenes.d.ts` against `scenes.py`.** `focus`, `outlined`, `keyed`, `fill`, `points`, `triangles` and
  `pick` match the models' names and optionality.
- **REV-8.05-5.** `scenes` imports the six names at run time and lists them in `__all__`; the example and the
  guide's snippet import `Axis`, `Chart`, `Panel` and `Series` from it, and the guide names the six as the
  interface's surface for a plot.
- **The test.** `test_scenes_a_plane_keeps_a_regions_fill_a_meshs_picked_material_and_band_and_the_key` fails
  on a dropped `fill`, `focus`, `outlined` or `keyed`, and on an area filled other than even-odd: the triangles'
  area is the outline's 16 nm² less the hole's 1 nm², with no centre in the hole, so a filled hole (16) or a
  dropped outline fails. It tests the scene builder's carriage and triangulation, a core mechanism of the plugin
  interface, in a module of its kind: within §7.1 and N1.
- **The records.** REV-8.05-4 and REV-8.05-5 read `status: fixed` with a **Fixed** paragraph that says what was
  done; the changelog's entry names the re-exports and the map's new fields as the code has them.
