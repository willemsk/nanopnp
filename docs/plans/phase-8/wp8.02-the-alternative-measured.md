# WP8.02 — The alternative, measured

**Status: delivered and ruled, 6 December 2026 (RUL-8.02-3).** The trial's screen
came back as `spikes/wp8.02/` and drew `trial`'s map two more ways, `canvas`, a 2D canvas of the project's own,
and `vtk`, vtk.js's WebGL renderer, beside Plotly's three as the control, all measured by WP8.01's scripts on one
tree, `c3103a8` ([the report](../../design/trial/map-report.md)). In the container both new routes meet every
mark; on the T4 no route meets C2's 33 ms line, the drag meeting it on `canvas` and `vtk` alone, and the zoom's
47 ms may be a wheel step's floor. The walk: 29 pass, 1 not applicable on each new route; 1.4.5 passes. The
frozen names fit the host (REV-8.01-1). The renders and the page are published privately (item 9's Outcome).
D9's round ruled vtk.js for the (r, z) and 3D views; `spikes/wp8.02/` has left the tree.

**Measured cost, at the review (`usage.py --label carry`, taken whole): 1 session, 14 sub-agents, 4.3 agent hours,
6 touches; claude-fable-5-2 0.09 M out and 6 M cached, claude-opus-5-5 0.41 M out and 61 M cached, claude-sonnet-5-5
0.00 M out. The estimate was 3.5 to 5.5 agent hours and 4 to 6 touches.** The review
([report](../../code_reviews/wp8.02.md)) took nine findings: seven fixed (`093fcad4`), two of the hunt's refuted, none
left to the author, so no REV row. The ship's own cost is in the next measure, taken at the merge.
Planned 6 December 2026 under `/np-carry`: drafted by Fable 5.2 at high effort,
grounded at `1e815ec` (`main` after WP8.01's merge, pull request 747), and finished by Opus 5.5 at high, which
recorded the author's rulings (RUL-8.02-1, RUL-8.02-2). Inherits the Phase 8 plan's entry and marks, WP8.01's kept
measures and protocols, RUL-P8.2-12 and REV-8.01-2.

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers. The marks' numbers are that plan's and their protocols
[WP8.01's](wp8.01-the-kits-trial.md): this plan changes none.

## In brief

**What changes.** Nothing a user runs. The trial's field map missed one mark: its zoom is not smooth, because the
chart library redraws the whole map at each step. This package brings the trial's screen back and draws the same
map two more ways, with vtk.js, a graphics library made for science, and with a drawing of the project's own. The
trial's scripts measure both, here and on a rented graphics card, beside the chart library's three ways as the
control. You get a report with the numbers, pictures of the map drawn each way in both themes, and a private page
where you try it. Then you choose what draws the maps of the rebuilt workbench, and what becomes of the 3D route
whose axis numbers missed. The screen is deleted after.

**Cost.** One carried session, 3.5 to 5.5 agent hours and 4 to 6 touches (the trial took 5.1 hours and 8). About
65 minutes of machine time to solve the pore again and 40 for the measured runs; three hundredths of a Colab compute
unit for the graphics-card run.

**What could go wrong.** The graphics library may stutter without a graphics card: the container's numbers beside
the card's show it. Our own drawing blurs while you zoom and sharpens a moment after: the report gives that delay.
The pore's solve may stop at a check: the simpler model is then used, and the report says so. The page may outgrow
its host: you then judge from the numbers and the pictures.

**Your call.** Approve this plan by merging it? *Recommendation:* yes; it follows both of your answers.

## Execution brief

**Scope.** The Phase 8 plan's WP8.02 entry. The trial's screen comes back from its last commit as
`spikes/wp8.02/`; its `fields` plugin draws the same map by two more routes, `canvas` and `vtk`; WP8.01's scripts
measure them in the container and on the T4; the criteria that name the map are walked again; a report goes to the
author, who rules WB-57 and K4's route (REV-8.01-2); the screen leaves the tree again. Nothing changes under
`src/`, `tests/`, `data/` or `examples/`, and no test or requirement identifier is added (§8.2.13 N1).

**Dependencies.** Nothing unmerged. The fixture is solved again, about 65 minutes of machine time: its folder
under the git folder is not on this machine.

**Pointers.** QR-16, QR-13, CON-07, CON-09, VER-78; RUL-P8.2-9 to RUL-P8.2-13, RUL-P8.1-5, RUL-P8.1-8,
RUL-P7.1-8; RUL-8.02-1, RUL-8.02-2; REV-8.01-1, REV-8.01-2; the design document's WB-57.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The alternatives** | Both: vtk.js as the route `vtk` and a canvas of the project's own as the route `canvas`, beside Plotly's three, which are measured again on the same tree as the control | RUL-P8.2-12 names "vtk.js or a canvas of the project's own"; only both numbers weigh a solid upstream (RUL-P8.2-10) against the phase's bar on a design that needs a graphics card. Ruled by the author (RUL-8.02-1) |
| **D2 What a new route draws** | The corner triangles themselves, one triangle a cell, the value interpolated linearly inside each and then coloured; the four layers, the cut's line, the probes and the crosshair. No raster | C1's map is of triangles; K4's fix asks whether the new renderer draws them (REV-8.01-2). Decided by the plan |
| **D3 Words and numbers** | On a new route every word and number of the map is the page's text: tick numbers, axis titles and the colour bar's labels are HTML elements the plugin places around the drawing; lines and marks are SVG. vtk.js's own axes and scalar bar are not used. A tick labels the scale; the colour bar's ends are the server's `min` and `max` | 1.4.5, K4's miss; K2 measures HTML text and not SVG text; QR-13, K8. Decided by the plan |
| **D4 The canvas route's frames** | A 2D context, no WebGL. A step of a drag or a wheel draws one cached bitmap of the layers, moved and scaled; the crisp bitmap is drawn again 120 ms after the gesture rests, in a worker, or on the main thread where no worker starts. The report gives the crisp draw's time beside the frames | A raster of the cache's size takes about 60 ms, over a frame; Plotly's miss was a redraw inside a step. Decided by the plan |
| **D5 The vtk route's frames** | Each step renders the scene again through WebGL: the four layers are vtk.js's actors, seen in parallel projection. No cached bitmap, and vtk.js's interactor takes no event | The number is then vtk.js's own. Decided by the plan |
| **D6 Gestures** | One handler for both new routes: a drag pans from its first move, with no threshold; a wheel step zooms about the pointer; `probe().range` is the range of the last frame painted. Keys and commands stay | C2 counts a step that leaves the range unchanged; no click acts on the map. Decided by the plan |
| **D7 The measures** | WP8.01's protocols and lines, unchanged. C1 and C2 on all five routes, in the container and on the T4; every other mark of `kit.sh` once for each new route; the walk again over each criterion whose evidence names the map, on each new route. A fault of the trial's own code is fixed and measured again; a library's gap is closed by its options or left as measured | RUL-P8.2-12: "measured by WP8.01's scripts"; RUL-P8.1-8; RUL-P8.2-9. Decided by the plan |
| **D8 How the author judges** | The report's numbers, renders of the map on each route in both themes, and a page to try: the static build, published privately, its frozen files named within the host's limits | Smoothness is the mark that missed, and no picture shows it; RUL-8.01-2 gave WP8.01 such a page; REV-8.01-1. Ruled by the author (RUL-8.02-2) |
| **D9 The ruling, then the removal** | At the ship, after the review, one round goes to the author: which renderer draws (r, z) maps from the rebuild, what becomes of K4's `mesh3d` route, and Plotly's reach. Its rulings amend WB-57 where it stands, in their commit; then `spikes/wp8.02/` is removed and its last commit named | The phase's criteria 2 and 4; RUL-P8.2-11; WP8.01's D11: the review reads the code and the numbers first. Decided by the plan |
| **D10 Lanes** | Serial | Serial 255 min; lanes A (`canvas`) and B (`vtk`) 238 min: 17 saved, under RUL-p722-2's 30. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified on `1e815ec`, in the sessions' container: 4 cores, Node 22.23.5, npm 10.9.9. A path without a root is
under the trial's folder, read at `2da6e04d`.

**D1 and D2**

- `spikes/wp8.01/` is not in the tree: `b7829a9` removed its 100 files. Its tree is
  `2da6e04d3a11ed859cb99599c88e728d2b772d5f:spikes/wp8.01`, and `git fetch origin <that sha> --depth=1` brings
  the commit to a shallow clone.
- The trial's files name `wp8.01` in comments and in one path, the fixture's, `<git common dir>/wp8.01/fixture`:
  `fixture/fixture.sh`, `failcheck/run.sh` and `.claude/scripts/gui/kit.sh:fixture`. That folder is absent here,
  and `kit.sh` stops without its `run/`. WP8.01 measured `fixture.sh`'s walk at 66 minutes and `trial` at 109,694
  triangles.
- `server/server.py` imports `api.results:RunData`, `io.store:Store`, `plot.data:contour_polygon_m` and
  `fluid_outline_nm`, and `post.fields`' `field_at`, `field_grid`, `field_unit`, `field_values` and
  `quantity_name`. Each is in today's tree, and none of their files changed since the removal.
- `plugins/fields/src/routes.ts` holds `Route`, `ROUTES` and `prepare`, which returns `Prepared {data, edges,
  outline, isolines, rows, min, max}`: `edges` is each edge once, about 165,000; `isolines` is twelve levels by
  linear interpolation along the corner triangles' edges; both are `Lines {x, y}` with NaN between pieces.
  `drawMap`, `moveMap`, `markMap`, `cutMap` and `shownRange` branch on the route, and `LineOverlay` reads
  Plotly's `_fullLayout` axes.
- `index.tsx:MapView` calls those five and `LineOverlay`, branching on `route !== "mesh3d"`. `MapPane` awaits the
  mesh, the raster and the outline together before the first draw, so C1 times the raster's fetch on every route
  alike. `ROUTE_NAMES` names a route in the *Route* list; `fields:open-map {route}` and `fields:route` take any
  member of `ROUTES`.
- `shared/web/api.ts:MeshData` is `{vertices, triangles, values, min, max, unit}`: float32 (r, z) pairs in nm,
  uint32 corner triples, float32 nodal values and the server's float64 extremes (`server.py:get_mesh`).

**D3**

- `docs/design/trial/criteria.md`, 1.4.5: on `mesh3d` Plotly's gl3d draws the tick numbers into the WebGL canvas;
  `heatmap` and `contour` draw each label as SVG text.
- `@kitware/vtk.js` 38.2.2's `Rendering/Core/CubeAxesActor.js` and `ScalarBarActor.js` each draw their text on a
  canvas of their own, used as a texture.
- `.claude/scripts/gui/shoot.cjs:checkPage` puts SVG text on its `unmeasured` list, with the reason `svg text`;
  K2 reads its `contrast`, `nontext` and `targets` lists, and HTML text is measured.
- `routes.ts:tokens` reads `--canvas-plot`, `--canvas-plot-ink`, `--line`, `--accent` and `--muted`.
- The plot element is `div.fields-plot`: `tabIndex` 0, `role="application"`, named `<label>, map over r and z`;
  `MapPane:onKey` takes its keys, and `frames.cjs:c2` finds it by `[aria-label$="map over r and z"]`.

**D4**

- A bounding-box rasteriser in JavaScript, linear in each triangle through a 256-entry colour table, on a test
  mesh of 110,450 triangles, in Node 22.23.5 here, the median of eight: 10 ms into 0.63 Mpx, 46 ms into 3.78 Mpx
  and 61 ms into 5.67 Mpx.
- `LineOverlay` is the pattern: a bitmap of three times the range each way, `paint` one `drawImage`, `later`
  120 ms after the last event.
- Vite's `import W from "./x?worker&inline"` gives a worker's constructor with its script inlined; under
  `build.lib`, which `plugins/fields/vite.config.ts` uses, every asset is inlined. The plugin's manifest names
  `index.js` and `index.css` alone, and `server.py` sends no Content-Security-Policy.

**D5**

- `@kitware/vtk.js` 38.2.2 (BSD-3-Clause) is `plugins/volume`'s dependency alone. `plugins/fields/package.json`
  holds plotly.js-dist-min, react and react-dom, and `kit.sh` needs React in the `fields` bundle for K9.
- 38.2.2 has `Property.setEdgeVisibility`, `setEdgeColor`, `setLighting`, `setLineWidth` and `setOpacity`,
  `Camera.setParallelProjection` and `setParallelScale`, and the mapper's `interpolateScalarsBeforeMapping`
  (`Rendering/Core/Mapper/ScalarColoringHelper.js`), which interpolates the value before the colour.
- `plugins/volume/src/index.ts` holds the calls that work in this host: `import
  "@kitware/vtk.js/Rendering/Profiles/Geometry"`, `vtkGenericRenderWindow.newInstance({listenWindowResize:
  false})`, `setContainer`, `getApiSpecificRenderWindow().getCanvas()` and the canvas's `webglcontextlost`
  listener. P3 measured it at 25.7 frames a second in the container.
- P3 counts the page's WebGL contexts with the map open, and gates on the volume's own canvas and context: a
  `vtk` map adds one to the count.

**D6 and D7**

- `frames.cjs:ROUTES` is `heatmap`, `contour`, `mesh3d`; `parse` refuses any other route with exit 64, and without
  `--routes` C1 and C2 run on all of `ROUTES`. `c2` drags 240 px in 60 moves from 120 px left of the element's
  centre, then sends 40 wheel steps of 120, in and out by turns, at the centre. `RANGE_CHANGED` compares
  `probes[MAP].range` as JSON, and a step unchanged within 5 s counts against the mark. `choose` takes the route
  passing C1 and C2 with the lowest C2 median.
- `kit.sh` passes `--routes` in its smoke alone, runs K7, P2 and `kit.cjs` on the route chosen, `heatmap` where
  none is, and writes `results/$NANOPNP_MACHINE.json`. `kit.cjs` takes any `--route`, and `--only` selects marks.
  WP8.01's whole run took 15 minutes on three routes, its smoke 7.
- `colab.sh:frames_args` is `--marks c1,c2,p2` with no `--routes`, and it writes `results/$NANOPNP_MACHINE.json`
  from a static build. The T4's run took about 5 minutes and 0.03 compute units. `NANOPNP_COLAB_ADC` is set in
  this session.
- K3's `pan`, `zoom` and `probe` are keys on the plot element. K7 times the cut view's line, which stays
  `shared/web/plots.ts:plotCut`'s. C3's probes go by `fields:probe {r, z}` to the server. `criteria.md` names the
  map in 18 of its 55 rows.

**D8 and D9**

- `api.ts:frozenName` and `server.py:frozen_name` name a frozen answer by its URL-encoded query. The artifact
  host refuses `%` in a path and serves listed extensions, `.json` and `.txt` among them (REV-8.01-1).
  `host/scripts/static.mjs` copies `<freeze dir>/frozen` and each installed plugin's files into `host/static/`.
  WP8.01's page was 19 MB.
- `kit.cjs --shots <dir>` shoots K1's seven states in each theme on `--route`, and writes the `index.json` that
  `/np-gui publish` reads.
- WB-57 stands in `docs/design/workbench.md` (its row of the rulings' table, and the renderer table's row *Plots
  and (r, z) views*), in `specification/05-software-design/06-architecture-decisions.md` (the front end's NOTE,
  *Renderers*) and in `specification/02-product-overview.md` (§2's sentence on Plotly). `clause.py WB-57` finds
  no definition in `specification/`.
- RUL-P8.2-12's hold reads `open: WP8.02, on a miss alone`; REV-8.01-2 is `deferred` to this package; REV-8.01-1
  is `open`.
- A commit that touches `spikes/` runs Tier 1 in the hook, about 4 minutes; ruff reads `spikes/**/*.py`;
  `mkdocs.yml:exclude_docs` holds `design/trial/`.

### Implementation details

**Layout.** `spikes/wp8.02/` is `spikes/wp8.01/` moved whole; the fixture stays `<git common dir>/wp8.01/fixture`.
New files of `plugins/fields/src/`:

| File | Holds |
|---|---|
| `renderer.ts` | `interface MapRenderer { draw(p: Prepared, look: MapLook, range: Range, marks: Marks): Promise<void>; move(range: Range): Promise<void>; mark(marks: Marks): Promise<void>; cut(z: number): Promise<void>; range(): Range; resize(): void; dispose(): void }`, and `create(route, element)` |
| `colours.ts` | `table(scale): Uint8ClampedArray`, 256 RGBA entries for each of `SCALES` |
| `furniture.ts` | The drawing area's box; axes, ticks, grid and titles; the colour bar; the cut's line, the probes and the crosshair |
| `gestures.ts` | The pointer and the wheel on the plot element, as a new range (D6) |
| `canvas-route.ts`, `raster.worker.ts` | `CanvasRenderer` (D4) |
| `vtk-route.ts` | `VtkRenderer` (D5) |

`routes.ts` keeps Plotly's three behind `PlotlyRenderer`, their drawing unchanged.

**Item 1.**

```bash
git fetch origin 2da6e04d3a11ed859cb99599c88e728d2b772d5f --depth=1
git checkout 2da6e04d3a11ed859cb99599c88e728d2b772d5f -- spikes/wp8.01
git mv spikes/wp8.01 spikes/wp8.02
```

Then `wp8.01` reads `wp8.02` in the comments of `env.sh`, `fixture.sh`, `failcheck/run.sh` and `server.py`; the
fixture's path stays. The `RUN` is `bash spikes/wp8.02/fixture/fixture.sh`, its log
`<git dir>/wp8.02-fixture.log`. If a gate stops `trial`'s solve, WP8.01's D1 stands: `physics.model: pnp`, and
the report says so.

**Item 2.** `bash spikes/wp8.02/env.sh`; in `host/`, `npm ci`, `npm run build`, `npm run plugins`; `env.sh` again
installs the wheels. The server is `.venv/bin/python server/server.py --fixture <fixture> --dist host/dist --port
8822`, ready when its log holds `coarse's potential held`. `MapView` holds one `MapRenderer`; `setRoute` disposes
it and creates the next; `probe().range` is `renderer.range()`. `ROUTES` becomes the five, and `ROUTE_NAMES` gains
`canvas: "Canvas"` and `vtk: "vtk.js"`. `@kitware/vtk.js` 38.2.2 joins `plugins/fields/package.json`, its lock
written by `npm install`, and `npx --yes npm@12.2.3 audit signatures` passes there.

- *Furniture.* The drawing area keeps Plotly's 2D margins, 64, 16, 12 and 48 px, less the colour bar's column.
  One nm is as long on both axes, the area shrunk to the range asked for. Ticks step by 1, 2 or 5 times a power
  of ten, about one in 80 px. The colour bar is a strip of `table(scale)`, `aria-hidden`, with `min`, `max` and
  the ticks between as text, titled `<label> (<unit>)`. Text is 12 px, `--canvas-plot-ink` on `--canvas-plot`.
- *Gestures.* A wheel step zooms by the keys' factor, 0.8 or its inverse.
- *Scripts.* `frames.cjs:ROUTES` gains `canvas` and `vtk`, and nothing else changes there. `kit.sh` reads two
  variables: `NANOPNP_KIT_ROUTES`, passed as `--routes` where set, and where set and empty the `routes` step is
  skipped, C1 and C2 reading "not measured"; `NANOPNP_KIT_ROUTE`, the route K7, P2 and each `kit.cjs` phase run
  on, in place of the one chosen. `np-gui/render.md` names both.

**Item 3.** The worker gets the mesh's arrays and `Prepared`'s lines once, and holds an `OffscreenCanvas`. A
request names the range, three times the one shown each way, the size in device pixels, the layers and the
colours. The worker rasters the surface into an `ImageData`, each triangle by its bounding box and barycentric
weights, the value then read through the table; it strokes the edges at 0.5 px and alpha 0.35, the isolines at
0.8 px and the outline at 2 px, and answers `transferToImageBitmap()`. It skips a triangle wholly outside the
request. The renderer keeps `{bitmap, r, z}`, and `move` draws it as `LineOverlay.paint` does, then the
furniture. An answer older than the last request is dropped. `draw` resolves on the first bitmap.

**Item 4.** Points are `(r, z, 0)`; the polys are the triangles, as `[3, a, b, c, …]`; the point scalars are
`values`. The mapper takes the scalar range `min` to `max`, a lookup table of `table(scale)` and
`setInterpolateScalarsBeforeMapping(true)`; the surface's property has no lighting. The mesh layer is `edges`, an
actor of lines in `--muted` at opacity 0.35 drawn in the opaque pass (item 4's Outcome); the isolines and the
outline are two actors of lines above the surface.
The camera is parallel, looks down z at the range's centre, and its scale is half the z range. `move` sets the
camera, renders and updates the furniture.

**Item 6.** One `RUN`, its logs under `<git dir>`:

```bash
NANOPNP_KIT_ROUTE=canvas NANOPNP_MACHINE=container-canvas .claude/scripts/gui/kit.sh spikes/wp8.02 8822
NANOPNP_KIT_ROUTE=vtk NANOPNP_KIT_ROUTES= NANOPNP_MACHINE=container-vtk .claude/scripts/gui/kit.sh spikes/wp8.02 8822
```

C1 and C2 are read from `container-canvas.json`, which times all five routes. After a fix, the mark it touches
is run again, and both runs are whole on the report's tree.

**Item 7.** `frozen_name` and `frozenName` write the route, then the sorted query with every character outside
`[A-Za-z0-9._-]` made `_`, ending `.json` for a JSON answer and `.b64.txt`, base64 text, for a binary one, which
`api.ts:unpack` decodes in the static build; `LICENSE.molstar` ends `.txt`. `np-gui/publish.md`'s `live` bullet
states the host's two limits. The server runs with `--freeze <dir>` while `frames.cjs --marks c1,c2,p2 --pages 1`
and `kit.cjs --shots` ask it; `npm run static -- <dir>` builds `host/static`. The `RUN` is
`NANOPNP_MACHINE=t4-map .claude/scripts/gui/colab.sh spikes/wp8.02/host/static`. Where the route fails, the
software mark gates alone (RUL-P8.1-5).

**Item 8.** The walker takes each row of `criteria.md` whose evidence names the map, a route or `plugins/fields`,
on `canvas` and on `vtk`, in both themes, from the page and the results: one line a criterion and route, pass,
fail or not applicable, with its evidence. A fail of the trial's own code is fixed and walked again once.

**Item 9.** The report holds the machines; C1 and C2 by route and machine, the drag and the zoom apart; every
other mark for each new route; the crisp draw's time (D4); the walk's counts; the versions; the plugin's lines
and built size by route; what none of it shows. The renders are the state *map and cut in two groups* by
`kit.cjs --only k1 --shots`, on `heatmap`, `canvas` and `vtk`, in both themes, in
`docs/design/trial/map-renders/`. The page is published by `/np-gui publish`'s Artifact route.

**Item 10.** The round's previews carry the report's numbers. Its rulings join
`specification/history/wp8.02-the-alternative-measured.md` and its `.holds.yaml`; RUL-P8.2-12's hold loses its
`open:`, and RUL-8.02-1's and RUL-8.02-2's read `spent`; REV-8.01-2 and REV-8.01-1 read `fixed`.

### Work items

- [x] 1. `spikes/wp8.02/` restored from `2da6e04d`, and its fixture solved again, a `RUN`; done when
  `fixture.sh`'s log ends with `run`'s triangle count, at least 100,000. **Executor:** main

  > **Outcome — restored and solved again, no gate stopped `trial`.** 100 files, 15,360 lines, under
  > `spikes/wp8.02/`. `fixture.sh`, one run, exit 0, its walk 2,143 s (36 min, epochs 1796544851 to
  > 1796546994): `coarse`, 6,059 triangles and 12,304 nodes, solves its 19 rungs in 46 s; `trial`, 109,694
  > triangles and 220,409 nodes, in 1,941 s (32 min), the charge ramp's four rungs 79 to 88 s each, the bias
  > rungs 49 to 51 s, flow 154 s, the last six 187 to 204 s. `trial`'s current is 4.799e-11 A at 50 mV, its
  > two routes 5.2e-8 apart; its validated model stands.
- [x] 2. The seam: `renderer.ts` with Plotly's three behind it, `colours.ts`, `furniture.ts`, `gestures.ts`,
  vtk.js in the plugin's `package.json`, and the routes of `frames.cjs` and `kit.sh` (D3, D6, D7); done when the
  host and the five wheels build and `frames.cjs --marks c1 --routes heatmap --pages 1` draws.
  **Executor:** main

  > **Outcome — the seam holds Plotly's three unchanged.** `npm ci` and the host's build take 6 s, the five
  > wheels 14 s; `fields`' wheel stays 1.48 MB, vtk.js not yet imported. `npx npm@12.2.3 audit signatures`
  > verifies the plugin's 86 packages; `npm audit`'s 3 moderate advisories are vtk.js's build-time `shelljs`
  > and `glob`, as in `plugins/volume`. `frames.cjs --marks c1 --routes heatmap --pages 1` draws in 515 ms, no
  > page error. C1 and C2 on Plotly's three, one page each: 462, 563 and 2,153 ms to draw; C2's median 30 ms on
  > each, unchanged steps 1, 1 and 0, as WP8.01's container record. The route change disposes the renderer at
  > the next full draw, in the draws' queue, and creates the next.
- [x] 3. `canvas-route.ts` and `raster.worker.ts` (D2, D4); done when `frames.cjs --marks c1,c2 --routes canvas
  --pages 1` draws four layers and leaves no step unchanged. **Executor:** main

  > **Outcome — the canvas route draws `trial` as Plotly's raster does, and passes C1 and C2 on one page.**
  > `frames.cjs --marks c1,c2 --routes canvas --pages 1`, in the container's SwiftShader: four layers in 389 ms;
  > C2 no step unchanged, its median 30.5 ms and p95 47.9 ms, the drag 30.2 and 31.3 ms, the zoom 47.5 and
  > 48.0 ms; `chosen` names `canvas`; no page error. The crisp bitmap, 3 × the range each way, takes 40 ms in
  > the worker, which Vite inlines (`probe().crisp_ms`). Shot in both themes beside `heatmap`: the same surface,
  > isolines, outline, mesh and cut. The furniture writes Plotly's minus sign, and the colour bar ticks one in
  > about 80 px, as the axes do.
- [x] 4. `vtk-route.ts` (D2, D5); done when the same holds on `--routes vtk`. **Executor:** main

  > **Outcome — the vtk route draws `trial` and passes C1 and C2 on one page; its mesh is an actor of its own.**
  > `frames.cjs --marks c1,c2 --routes vtk --pages 1`, in the container's SwiftShader: four layers in 703 ms; C2
  > no step unchanged, its median 64.7 ms and p95 95.0 ms, the drag 67.5 and 95.8 ms, the zoom 64.7 and 68.1 ms;
  > no page error. The plugin's bundle grows from 4.88 to 5.75 MB. The plan's mesh layer, the surface's edge
  > visibility, has no opacity: its 1 px edges covered the pore. The polys' wireframe at opacity 0.35 drew each
  > inner edge twice, and in the translucent pass 0.1 looked as 0.35 did. The layer is now `edges`, each edge
  > once, an actor of lines at opacity 0.35 with `setForceOpaque(true)`, which vtk.js's blend applies: it reads
  > as the canvas route's, a little heavier at WebGL's 1 px. A map moved through all five routes in turn keeps
  > one furniture, no inner tab stop and no page error.
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. The measured runs in the container, a `RUN` (D7); done when `results/container-canvas.json` and
  `results/container-vtk.json` hold the marks of one tree. **Executor:** main

  > **Outcome — both new routes meet every mark in the container; Plotly's three miss C2 as before.** Measured
  > again on `c3103a8`, item 8's fix, and these numbers stand on that tree: one tree and one build; both runs
  > exit 0, no page error, SwiftShader, Chromium 158.0.8127.88, 1440 × 900
  > ([canvas](../../design/trial/results/container-canvas.json), [vtk](../../design/trial/results/container-vtk.json)).
  > C1, the median of five pages, all met: `canvas` 383 ms, `heatmap` 462, `contour` 553, `vtk` 640, `mesh3d`
  > 2,163. C2, median and p95 in ms (drag; zoom), unchanged steps: `canvas` 30.3 and 47.3 (29.8, 30.5; 46.9,
  > 47.6), 0, met; `vtk` 63.9 and 81.1 (63.9, 96.7; 65.3, 80.9), 0, met; `heatmap` 29.7 and 47.3 (29.3, 29.9;
  > 46.7, 47.6), 1, missed; `contour` 30.7 and 48.0 (30.4, 30.8; 47.5, 196.2), 1, missed; `mesh3d` 266.5 and
  > 587.5 (25.6, 833.4; 281.4, 330.1), 0, missed. `chosen` names `canvas`. Every other mark on each new route
  > (`canvas`; `vtk`): K1 14 runs and K2 28, none failing; K3 17 of 17 in each theme; K5, K6, K9, K10 and K11
  > met; K7 79.1 and 95.6 ms; 80.3 and 107.7 ms, none lost; C3 20 probes at 0 relative error; P1 one mount, one
  > canvas; P2 47.2 and 47.6 ms; 47.3 and 47.8 ms, none missed; P3 45.1 and 48.2 frames a second, WebGL
  > contexts 2 and 3, the vtk map's own the third. No fix was needed. The first runs, on `6da95a5`'s tree,
  > met and missed the same marks; `mesh3d`'s C2 median was 32.4 ms there, and `contour`'s zoom p95 48.2.
- [x] 7. The static build with its frozen names (D8; REV-8.01-1) and the T4's run, a `RUN`; done when
  `results/t4-map.json` holds the renderer string and C2 on five routes, or the report says where the route
  failed. **Executor:** main

  > **Outcome — the T4 drew every route on the card; no route meets C2's 33 ms line there, and the drag alone
  > meets it on `canvas` and `vtk`.** The frozen names are the route, then the sorted query with each character
  > outside `[A-Za-z0-9._-]` made `_`, ending `.json`, `.b64.txt` or, for the structure's PDB, `.txt`
  > (`80843d3`): the 10 frozen files hold no `%`, and Mol*'s licence is `LICENSE.molstar.txt` (REV-8.01-1). The
  > static build is 25 MB (WP8.01's 19 MB), 8.2 MB packed in 3 parts. Measured again on `c3103a8`, item 8's
  > fix, its static build made again at 25 MB, and these numbers stand on that tree. `colab.sh`, one run, exit 0,
  > no page error, no step failed ([t4-map](../../design/trial/results/t4-map.json)): Tesla T4, driver 580.82.07,
  > `libnvidia-gl-580` 580.196.11, Chrome 158.0.8127.107, 1440 × 900; the renderer `ANGLE (NVIDIA, Vulkan 1.4.312
  > (NVIDIA Tesla T4 (0x00001EB8)), NVIDIA)`, on the card. C1, the median of five pages, all met: `heatmap` 759
  > ms, `canvas` 764, `contour` 895, `vtk` 936, `mesh3d` 3,354. C2 against the card's 33 ms line, median and p95
  > in ms (drag; zoom), unchanged steps, every route missed: `canvas` 29.6 and 47.1 (29.4, 29.7, met; 46.9,
  > 47.4), 0; `vtk` 29.6 and 47.4 (29.5, 29.9, met; 47.2, 47.4), 0; `heatmap` 31.4 and 172.3 (27.0, 37.6; 46.8,
  > 207.3), 1; `contour` 30.1 and 447.3 (28.2, 36.3; 345.6, 476.2), 1; `mesh3d` 59.7 and 140.0 (25.8, 142.1;
  > 62.7, 75.8), 0. `chosen` is none, so P2 ran on `heatmap`: 50.1 and 63.7 ms, none missed, met. The zoom's
  > 47 ms on both new routes is the container's too (item 6). `colab usage`: 599.81 compute units before and
  > after. The VM's steps: unpack 0.2 s, `apt-get update` 4.4 s, the Vulkan packages 41.0 s, `vulkaninfo` 1.2 s,
  > Chrome 21.2 s, npm 2.5 s, `frames.cjs` 249.8 s. The first run, on `6da95a5`'s tree, met and missed the same
  > marks; its C1 medians were 502 to 2,997 ms, `canvas` first.
- [x] 8. The walk (D7), `docs/design/trial/map-criteria.md`; done when each criterion that names the map has a
  line for each new route. **Executor:** `np-reviewer`, a worker

  > **Outcome — 30 criteria walked on each new route, both themes: 29 pass, 0 fail, 1 not applicable (1.3.5)
  > on `canvas` and on `vtk`.** The 24 rows of `criteria.md` naming the map, a route or `plugins/fields`, and
  > 1.3.2, 1.4.12, 2.1.1, 2.4.7, 2.4.11 and 2.5.2, which the new routes' code bears on
  > ([map-criteria](../../design/trial/map-criteria.md), `a3e1a51`). 1.3.2 failed on both routes at `5d6af9c`:
  > the furniture read the three titles, then all 28 numbers in one run (F1). `c3103a8` gives each axis its own
  > group, title then numbers, in `furniture.ts` alone; walked again, it passes on both routes and themes. 1.4.5,
  > `mesh3d`'s miss, passes: the map's every word and number is HTML text. K3's map actions ran on `heatmap`
  > (`index.tsx:47`), so the walker played the map's keys on each new route itself. At 320 px in two groups both
  > new routes draw 0 × 0, where `heatmap` draws 35 × 88 px (`furniture.ts:154`'s fixed margins); 1.4.10 passes
  > by `criteria.md`'s one-group reading. The fix touches K1, K2, C1, C2 and P2, which are measured again on its
  > tree (D7), with K1's shots and the static build made again.
- [x] 9. `docs/design/trial/map-report.md`, the renders and the page (D8); done when the report holds C1 and C2
  for five routes on both machines and every other mark for each new route, and `uv run just docs` passes.
  **Executor:** main

  > **Outcome — [the report](../../design/trial/map-report.md): both new routes meet every mark in the container;
  > on the T4 no route meets C2, the drag meeting 33 ms on `canvas` and `vtk` alone.** The zoom's 47 ms median is
  > the same on `canvas` on both machines, `vtk` on the card and `heatmap`'s unredrawn steps; the report names it
  > as what no run separates from a wheel step's floor. [The renders](../../design/trial/map-renders/): the map and
  > the cut in two groups on `heatmap`, `canvas` and `vtk`, both themes, six shots with their `index.json`.
  > `uv run just docs` passes. The page and the digest published: <https://claude.ai/artifact/HCMihNnasYVf8uqCNnNVK6>,
  > one private page with the `verdicts` collection; the digest of three picks at its root, the static build of
  > `c3103a8` under `static/` (the page to try, `static/index.html`), 26 MB.
- [x] 10. At the ship, after the review (D9): the round, its rulings recorded and WB-57 amended where it stands;
  `spikes/wp8.02/` removed, its last commit named in the report; the numbers in
  `knowledge/07-software-stack/05-gui-and-packaging.md`; done when the code and review say so.
  **Executor:** main

  > **Outcome: ruled 6 December 2026 (RUL-8.02-3).** The author: "OK. That makes the choice for WebGL obvious. I also
  > see clear use for more 3D graphics acceleration down the slide for rendering movies etc." He chose to drop the
  > `mesh3d` route, vtk.js for every (r, z) view, Plotly for every plot of y against x, and vtk.js as the 3D views'
  > renderer too. WB-57 is amended in the design document, ADR-004 and §2.6's NOTE; RUL-P8.2-12, RUL-8.02-1 and
  > RUL-8.02-2 are spent; REV-8.01-1 and REV-8.01-2 read `fixed`. `spikes/wp8.02/` left the tree; its last commit
  > is `093fcad4`. The numbers are in `knowledge/07-software-stack/05-gui-and-packaging.md`.

### Verification

No test is in scope (§8.2.13 N1; the Phase 8 plan's *Verification*): the kept scripts measure the marks, and the
gate passes unchanged. `uv run just docs` passes with the report.

### Out of scope

- The rebuild's map and its settings' place (REV-273's points 5 and 6): the tree of results' design round.
- A measure on the author's machine: the performance package (REV-258). A person's pass with a screen reader: a
  later package may ask one (RUL-P8.2-14).
- Every other package of Phase 8: the next `/np-plan amend 8`.

### Open questions

None: D1 and D8 are ruled (RUL-8.02-1, RUL-8.02-2).
