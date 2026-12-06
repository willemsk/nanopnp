# Code review wp8.02: the alternative, measured

2026-12-06 · PR #758, head `7d682b5` on base `30f0520` · scope: the package's diff, `git diff 30f0520...7d682b5`
(128 files; the package's own code is `git diff 6548774 7d682b5`, 25 files, the rest restored whole from
`2da6e04d`), against the plan [`docs/plans/phase-8/wp8.02-the-alternative-measured.md`](../plans/phase-8/wp8.02-the-alternative-measured.md),
QR-16, QR-13, VER-78, WB-57, RUL-P8.2-12, RUL-8.02-1, RUL-8.02-2, REV-8.01-1, REV-8.01-2 and §8.2.13 N1, with the
report [`map-report.md`](../design/trial/map-report.md) and the walk [`map-criteria.md`](../design/trial/map-criteria.md).
Item 10 (the ruling round, WB-57 amended, `spikes/wp8.02/` removed) is not in it · reviewer: `np-reviewer`, Opus
5.5 at high effort, with the session's `/code-review` hunt (8 findings) as input · status: completed.

Checks run: `tsc --noEmit` and `npm run build` of the `fields` plugin before and after the fixes; ruff over
`server.py`, which was imported to check `frozen_name` and the cache. The fixed and the reviewed builds, each in turn
copied over the installed plugin's `index.js` (restored after), served by `server.py` over the fixture on port 8833
and driven by Playwright 1.63.0 in the container's Chromium, 1440 × 900: a drag of 60 px and 30 px, then a full draw
(the next route, or the Mesh layer unticked), on `canvas` then `vtk`, `heatmap` then `canvas` and `canvas` alone;
the canvas route at device pixel ratio 1 and 20; the canvas route with `Worker` and `OffscreenCanvas` throwing, then
`heatmap`; and `canvas`, `vtk` and `canvas` again in a Chromium with WebGL turned off. No `kit.sh`, `frames.cjs`,
`colab.sh`, benchmark or sweep; no pytest beyond the commit hook's Tier 1, no `gate.sh run`, no `--nightly`. The
diff adds no test, so none was dropped. Line numbers are from the reviewed head; the hunt's `canvas-route.ts:285`,
`:293` and `:383` lie past that 177-line file, and the lines below are its.

## Findings

1 to 8 are the hunt's findings, in its order; 9 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `spikes/wp8.02/plugins/fields/src/index.tsx:85`, `:100` | Axis 2 (D6; the page the author tries, RUL-8.02-2; a regression of wp8.01's finding 1). A gesture moves the renderer's range alone, and a full draw passed `MapView.range`, the range before the gesture: unticking a layer, changing the scale or the theme, or choosing another route snapped the map back. The seam deleted `follow()`, so Plotly's routes lost it too, and `shown()` ignored the renderer on screen while a route change was pending. Confirmed: on the reviewed build, `r` went from [0, 10] to [−2.33, 7.67] by the drag and back to [0, 10] by each of the three full draws | Fixed (`093fcad`): a full draw starts from `shown()` where no key asked a move, before the old renderer is disposed, and `shown()` reads the renderer on screen, `mesh3d` apart. On the fixed build all three cases keep [−2.33, 7.67], with no page error |
| 2 | Important | `spikes/wp8.02/plugins/fields/src/canvas-route.ts:69`, `:122`; `raster.worker.ts:47`, `:63` | Axis 3 (a gate that never answers). A raster that throws in the worker is posted again on the main thread, where a second throw went uncaught in the `setTimeout`: the waiters never settled, `MapView`'s queue waited for ever and `wb.drawn` never fired. The bitmap was `3 × box × dpr` a side, unbounded. Confirmed: at device pixel ratio 20, `ImageData` failed with "Out of memory" and the map never drew; with `OffscreenCanvas` throwing, the map then refused `heatmap` too | Fixed (`093fcad`): the main thread's raster is caught and fails the draws waiting on it, which `MapView` logs and passes; `later()`'s request logs its own; the side is capped at 8,192 device px, the stroke widths scaled with it. At ratio 20 the map draws (crisp in 521 ms); with the raster throwing, the failure is logged and `heatmap` draws; at ratio 1 the cap does not bite, and the crisp draw took 39 ms, the report's 40 |
| 3 | Nit | `spikes/wp8.02/plugins/fields/src/canvas-route.ts:137`, `:167` | Axis 1. After the main-thread fallback, `dispose()` left `last` set, so a raster scheduled before it still ran, kept a bitmap never closed and painted detached furniture. Confirmed by reading | Fixed (`093fcad`): `dispose()` clears `last` and marks the renderer, and `answer()` closes a bitmap that arrives after it |
| 4 | Nit | `spikes/wp8.02/plugins/fields/src/index.tsx:79`, `:110` | Axis 1. `renderer` was nulled with `drawing` kept, so after a renderer failed to construct, choosing the previous route skipped `create()` and threw on `null.draw`: the map stayed blank. Confirmed: with WebGL off, `canvas`, then `vtk` (no WebGL2 context), then `canvas` logged "Cannot read properties of null (reading 'draw')" and drew nothing | Fixed (`093fcad`): `drawing` is reset wherever `renderer` is nulled; the same run then draws `canvas` again. The hunt's second part, a message on the map when a draw fails, is not taken: the failure is a console error, which the kit's scripts count, and a message is a design the trial does not hold |
| 5 | Nit | `spikes/wp8.02/plugins/fields/src/canvas-route.ts:77`; `shared/web/api.ts:83` | Axis 1. Each data post copies the mesh answer's whole buffer once per view | Refuted. Structured clone serialises an `ArrayBuffer` once per message through its memory map, and the three views share one buffer, so a post copies it once, about 4 MB for `trial`; the lines are buffers of their own. The post runs once per `Prepared` (`sent !== p`), not per request |
| 6 | Nit | `spikes/wp8.02/server/server.py:180`; `shared/web/api.ts:51` | Axis 2 (RUL-8.02-2; REV-8.01-1). The frozen names are many to one: `c_Na+_mol_m3` and `c_Na__mol_m3` both freeze to `quantity_c_Na__mol_m3_run_trial`, so a static build could replay one answer for another. Confirmed as a mapping (checked on `frozen_name`); no two answers the trial serves collide, since the server refuses a quantity outside its six, whose names stay distinct, and a number's characters map apart. A doubt | Fixed (`093fcad`): `--freeze` keeps each name's query and raises where a second query names the same file, so a collision fails the freezing run aloud. The mapping is the plan's (item 7) and stays |
| 7 | Nit (restored) | `spikes/wp8.02/server/server.py:325` | Axis 1. `revolved` was cached for each `(run, quantity, n)` without bound, up to 33 MB a grid at `n` 160 | Fixed (`093fcad`): `lru_cache(maxsize=8)`. The page asks `n` 64 alone, so the volume's measures keep their one entry |
| 8 | Nit (restored) | `spikes/wp8.02/host/scripts/static.mjs:13` | Axis 1. The static build stops where a plugin cannot describe itself | Refuted. The scenario does not hold: the failcheck `broken` plugin describes itself; its module throws in the page (`failcheck/broken/nanopnp_trial_broken/__init__.py`). No trial plugin's entry point raises, and `kit.sh` and `failcheck/run.sh` uninstall the three failcheck wheels. Where one were left installed, `npm run static` stops with an error, never a page built wrong |
| 9 | Nit | `spikes/wp8.02/plugins/fields/src/vtk-route.ts:66` | Axis 1. A `VtkRenderer` that failed to start (no WebGL) had already put its furniture on the plot element, and left it there under the next route. Confirmed in the run of finding 4 | Fixed (`093fcad`): the renderer removes its furniture before the error goes on; one furniture remains after `canvas`, `vtk`, `canvas` with WebGL off |

The fix commit is `093fcad` (`fix: close the review gaps in the map's renderers`). This report is its own commit.
None of the fixes touches a path C1 or C2 times: a drag and a wheel step still paint through `Gestures` and the
renderer alone, the cap does not bite at 1440 × 900, and the report's numbers stand on `c3103a8`, as it says. Open:
none.

## Checked and found true

- **The scope.** Nothing under `src/`, `tests/`, `data/` or `examples/` changes; no test and no requirement identifier
  is added (§8.2.13 N1). `@kitware/vtk.js` 38.2.2 (BSD-3-Clause) joins the spike's `fields` plugin alone, as
  `plugins/volume` already held it; nothing shipped imports it, and no backend is imported (CON-07, CON-09, CON-10).
  The 100 restored files match `2da6e04d`'s `spikes/wp8.01/` but for the folder's name in the comments of four
  (`env.sh`, `failcheck/run.sh`, `fixture/fixture.sh`, `server.py`); the fixture's path stays.
- **The raster (D2, D4).** The barycentric weights are the sub-triangles' signed areas over the triangle's, with
  their x-steps, and sum to one; a pixel is drawn where its centre lies within the closed triangle; the value is
  interpolated before the table, mapped by `(f − min)·255/(max − min)` and clamped, as the colour bar's strip and
  `colours.ts:entry` read it; a triangle wholly outside the request is skipped. The cached bitmap is drawn at the
  range shown with the request's own range, its top edge at `z[1]`. The colour stops are Plotly 4.3.1's.
- **The vtk route (D5).** The points are `(r, z, 0)`, the polys `[3, a, b, c]`, the scalars the server's values
  interpolated before mapping over `min` to `max`; the camera is parallel, down z at the range's centre, its scale
  half the z range; the interactor is unbound.
- **The furniture and gestures (D3, D6).** Ticks step by 1, 2 or 5 times a power of ten about one in 80 px; the
  colour bar's ends are the server's `min` and `max`; the text is HTML, the lines and marks SVG, `aria-hidden`. A
  drag pans from its first move, the content following the pointer; a wheel step zooms by 0.8 or its inverse about
  the pointer.
- **The frozen names (REV-8.01-1).** `frozenName` and `frozen_name` agree: the route, the query sorted by key with
  every character outside `[A-Za-z0-9._-]` made `_`, then `.json`, `.b64.txt` or `.txt`, the server choosing the
  ending by the media type and the page by the call. The six copies of `api.ts` equal `shared/web/api.ts`.
- **The scripts.** `frames.cjs` gains the two routes alone. `kit.sh` passes `NANOPNP_KIT_ROUTES` as `--routes`,
  keeps the smoke's `--pages 1`, skips C1 and C2 where it is set and empty (the results step then reads "not
  measured"), and runs K7, P2 and each `kit.cjs` phase on `NANOPNP_KIT_ROUTE` where set. `np-gui/render.md` and
  `publish.md` say so.
- **The report and the walk.** C1's and C2's medians, p95s and unchanged steps for the five routes on both machines,
  the zoom's 41 to 48 ms on `canvas` and 56 to 83 ms on `vtk` in the container, `contour`'s 204 ms, K1, K2, K7, P2,
  P3 and `chosen` match the three results files. The walk holds 29 pass and 1 not applicable on each route. Its
  1.4.10 pass at 320 px reads one group as holding everything, as `criteria.md` reads Plotly's routes; the new
  routes' 0 × 0 drawing in two groups, where `heatmap` keeps 35 × 88 px, is stated in both documents for the
  author's ruling.
