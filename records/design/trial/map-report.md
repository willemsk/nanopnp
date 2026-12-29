# The map drawn two more ways: the report

6 December 2026. WP8.01's map of `trial`'s potential missed C2, smoothness, on Plotly's three routes: its zoom
redraws the whole map inside a step ([the trial's report](report.md)). WP8.02 brought the trial's screen back as
`spikes/wp8.02/` and drew the same map two more ways in its `fields` plugin: `canvas`, a 2D canvas of the
project's own, and `vtk`, vtk.js's WebGL renderer
([the package's plan](../../plans/phase-8/wp8.02-the-alternative-measured.md)). WP8.01's scripts measured both
routes, with Plotly's three as the control, against the pass marks registered before WP8.01's first run
([the phase plan's marks](../../plans/phase-8/phase-8-the-workbench-rebuilt.md#the-pass-marks)). No mark's line
changed. Every number here stands on one tree, `c3103a8`, which holds item 8's fix to the map's text.

**Both new routes meet every mark in the container. On the T4 no route meets C2's 33 ms line.** The drag meets the
line on `canvas` and on `vtk` alone, 29.4 and 29.5 ms at the median. The zoom takes 47 ms at the median on `canvas`
on both machines and on `vtk` on the card. Plotly's three miss C2 on both machines, as in WP8.01. The container chose `canvas`
for C2. On the T4 no route passes C2, so P2 ran on `heatmap`.

## The machines

| Machine | What it is | Chromium | WebGL renderer |
|---|---|---|---|
| Container | The sessions' container: four cores, Playwright 1.63.0, 1440 × 900 | 158.0.8127.88 | `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`, software |
| T4 | A Colab VM with a Tesla T4, driver 580.82.07, `libnvidia-gl-580` 580.196.11, Google Chrome, Node v22.23.4, 1440 × 900 | 158.0.8127.107 | `ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA Tesla T4 (0x00001EB8)), NVIDIA)`, the card |

The numbers are in [`results/container-canvas.json`](results/container-canvas.json), which times C1 and C2 on all
five routes and every other mark on `canvas`; [`results/container-vtk.json`](results/container-vtk.json), every
other mark on `vtk`; and [`results/t4-map.json`](results/t4-map.json), C1, C2 and P2 from the static build on the
card. Each run exited 0 with no page error. WP8.01's own numbers stay in `results/container.json` and
`results/t4.json`.

## C1, scale

The map's first draw with four layers (surface, contours, outline, mesh), five fresh pages, the median and the
range. The line is 5 s.

| Route | Container (ms) | T4 (ms) | Result |
|---|---|---|---|
| `canvas` | 383, 369 to 392 | 764, 490 to 863 | Pass on both |
| `vtk` | 640, 553 to 714 | 936, 582 to 973 | Pass on both |
| `heatmap` | 462, 452 to 498 | 759, 686 to 1,241 | Pass on both |
| `contour` | 553, 550 to 590 | 895, 886 to 1,747 | Pass on both |
| `mesh3d` | 2,163, 2,090 to 2,234 | 3,354, 2,414 to 4,041 | Pass on both |

## C2, smoothness

A drag of 240 px in 60 moves, then 40 wheel steps in and out by turns. Each step is timed from its input event to
the first frame that shows the new range. The median and p95 pool the drag's and the zoom's steps, less the
warm-up. The line is 100 ms in the container and 33 ms on the card. A step that leaves the range unchanged counts
against the mark.

| Route | Machine | Pooled, median and p95 (ms) | Drag, median and p95 (ms) | Zoom, median and p95 (ms) | Steps unchanged | Result |
|---|---|---|---|---|---|---|
| `canvas` | Container | 30.3, 47.3 | 29.8, 30.5 | 46.9, 47.6 | 0 | **Pass**, chosen |
| `vtk` | Container | 63.9, 81.1 | 63.9, 96.7 | 65.3, 80.9 | 0 | **Pass** |
| `heatmap` | Container | 29.7, 47.3 | 29.3, 29.9 | 46.7, 47.6 | 1 | Miss, one step unchanged |
| `contour` | Container | 30.7, 48.0 | 30.4, 30.8 | 47.5, 196.2 | 1 | Miss, one step unchanged |
| `mesh3d` | Container | 266.5, 587.5 | 25.6, 833.4 | 281.4, 330.1 | 0 | Miss |
| `canvas` | T4 | 29.6, 47.1 | 29.4, 29.7 | 46.9, 47.4 | 0 | Miss: the drag passes, the zoom does not |
| `vtk` | T4 | 29.6, 47.4 | 29.5, 29.9 | 47.2, 47.4 | 0 | Miss: the drag passes, the zoom does not |
| `heatmap` | T4 | 31.4, 172.3 | 27.0, 37.6 | 46.8, 207.3 | 1 | Miss |
| `contour` | T4 | 30.1, 447.3 | 28.2, 36.3 | 345.6, 476.2 | 1 | Miss |
| `mesh3d` | T4 | 59.7, 140.0 | 25.8, 142.1 | 62.7, 75.8 | 0 | Miss |

Three things to note:

- **No step left unchanged.** Neither new route leaves a step unchanged. Their drag pans from its first move
  (D6), where Plotly takes a move under 8 px for a click.
- **No long steps.** On `canvas` on both machines and on `vtk` on the card, each zoom step lands within 40 and
  48 ms: no step waits on a redraw. On `vtk` in software the zoom's steps take 56 to 83 ms. Plotly's zoom still
  redraws inside a step on `contour` in the container, up to 204 ms. On the card it does so on `heatmap` and
  `contour`, up to 324 and 504 ms.
- **The zoom's 47 ms.** The 47 ms is the same on `canvas` (a cached bitmap scaled, D4) in software and on the
  card, and on `vtk` (the scene rendered again, D5) on the card. It is also the zoom of `heatmap`'s steps that
  miss Plotly's redraw: 46.7 ms in the container here, and 46.9 ms on WP8.01's T4. The drag on the same routes takes 29.5 ms. Nothing here tells
  whether the 47 ms is the routes' cost or the floor of a wheel step in this headless Chromium (*What none of
  it shows*).

**The crisp draw (D4).** On `canvas` a gesture moves and scales the cached bitmap. 120 ms after the gesture rests,
a worker draws the crisp bitmap again, three times the range each way. It took 40 ms in the container
(`probe().crisp_ms`, item 3). `c3103a8` changed `furniture.ts` alone, so this time stands. No run timed it on the
T4.

## Every other mark, on each new route

All in the container. `canvas` ran `kit.sh` whole. `vtk` ran with the routes step skipped (`NANOPNP_KIT_ROUTES`
empty), so C1 and C2 read "not measured" in its file and are taken from `canvas`'s run, which timed all five.

| Mark | `canvas` | `vtk` | Result |
|---|---|---|---|
| K1 The audit tool | 0 of 14 runs failing, seven states in each theme | 0 of 14 | Pass on both |
| K2 The project's measures | 0 of 28 runs failing, seven states in each theme and density | 0 of 28 | Pass on both |
| K3 Keyboard alone | 17 of 17 actions in each theme | 17 of 17 | Pass on both, but its map actions ran on `heatmap` (*What none of it shows*) |
| K5 A state per tab | Two pages kept over a reload; 0 requests in 10 s idle; solved within 2 s | The same | Pass on both |
| K6 The workspace | Three groups, a tab moved, a separator moved 64 px, every box within 0 px after a reload | The same | Pass on both |
| K7 Response | A typed cut to its line: 79.1 ms median, 95.6 ms p95, 0 lost | 80.3 ms, 107.7 ms, 0 lost | Pass on both |
| K9 Plugins at run time | `dist/`'s hash equal before and after the wheels (`51587b08…`); no Node where served | The same | Pass on both |
| K10 A failed plugin | The three refused and named; 57 commands; a map opens | The same | Pass on both |
| K11 The dock's structure | Met | Met | Pass on both |
| C3 Exact values | 20 probes; largest difference 0 relative to the largest nodal magnitude, 0.4305 V | The same | Pass on both |
| P1 Mol* moved | One mount, one build, one canvas, context kept; draws 24 hidden and 30 shown | The same; 23 and 31 | Pass on both |
| P2 A vertex dragged | 30 steps of 4 px: 47.2 ms median, 47.6 ms p95, none missed | 47.3 ms, 47.8 ms, none missed | Pass on both |
| P3 A 3D view kept | Built once, same canvas, context kept; 45.1 frames a second; 2 WebGL contexts made, both live | 48.2 frames a second; 3 contexts, the vtk map's own the third | Pass on both |

On the T4, P2 ran on `heatmap`, as no route passed C2 there: 50.1 ms median, 63.7 ms p95, none missed, a pass.

## The walk

The walk covered 30 WCAG 2.2 criteria on each new route, in both themes ([map-criteria](map-criteria.md)). These
are the 24 rows of [`criteria.md`](criteria.md) that name the map, a route or `plugins/fields`, and six that the
new routes' code bears on. On `canvas` and on `vtk` alike: 29 pass, 0 fail, 1 not applicable (1.3.5). 1.4.5,
which `mesh3d` fails, passes on both new routes: their every word and number is HTML text. 1.3.2 failed on both at
`5d6af9c`, because the map's text read every title before any number. `c3103a8` fixed it, and it passes on the
walk again.

## The renders and the page

[`map-renders/`](map-renders/) holds K1's state *the map and the cut in two groups* on `heatmap`, `canvas` and
`vtk`, in each theme. `kit.cjs --only k1 --shots` shot them on `c3103a8`'s build in the container: 0 of 12 runs
failing on each route.

| Route | Light | Dark |
|---|---|---|
| `heatmap` | [light](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/heatmap-map-and-cut-in-two-groups-light.png) | [dark](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/heatmap-map-and-cut-in-two-groups-dark.png) |
| `canvas` | [light](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/canvas-map-and-cut-in-two-groups-light.png) | [dark](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/canvas-map-and-cut-in-two-groups-dark.png) |
| `vtk` | [light](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/vtk-map-and-cut-in-two-groups-light.png) | [dark](https://github.com/willemsk/nanopnp/blob/design-rounds/trial/map-renders/vtk-map-and-cut-in-two-groups-dark.png) |

How the routes differ in the shots:

- **The drawing's shape.** The new routes draw one nm as long on both axes, so the drawing is narrower than
  `heatmap`'s.
- **The colour bar.** Theirs labels its ends with the server's `min` and `max`, −0.282 and 0.4303 V.
- **The mesh.** In the dark theme the contours, outline and mesh are drawn in light ink. On `vtk` the mesh's
  1 px WebGL lines read heavier than on `canvas`.

The page to try is the static build of `c3103a8`, 25 MB. It replays the answers one session froze: the tree,
`trial`'s mesh, raster and outline, and the protein's outline. Its frozen files are named within the host's limits
(REV-8.01-1, item 7). It answers only what that session asked: no probe at a new point, no new cut, no structure
and no 3D field. It is published privately beside the renders, and its address is in the pull request's
*Verification*.

## Versions measured

- **Libraries:** `@kitware/vtk.js` 38.2.2 (BSD-3-Clause), plotly.js-dist-min 4.3.1, React and React DOM 19.3.1,
  React Aria Components 1.23.0, `@lumino/widgets` 2.11.0.
- **Build:** Vite 8.4.1, TypeScript 7.0.2.
- **Tests:** axe-core 4.14.1, Playwright 1.63.0.
- **Browsers:** Chromium 158.0.8127.88 in the container and Google Chrome 158.0.8127.107 on the T4.

## Lines and sizes

Lines of `plugins/fields/src/` at `c3103a8`, blank lines and comments included (WP8.01's `fields` held 834 lines
in all):

| Part | Files | Lines |
|---|---|---|
| The seam and what both new routes share | `renderer.ts`, `colours.ts`, `furniture.ts`, `gestures.ts` | 406 |
| `canvas` | `canvas-route.ts`, `raster.worker.ts` | 304 |
| `vtk` | `vtk-route.ts` | 190 |
| Plotly's three | `routes.ts`, behind `PlotlyRenderer` | 410 |
| The view | `index.tsx`, `fields.css` | 496 |

**Built sizes.** The plugin's `index.js` is 5.75 MB, 1.71 MB gzip, and its wheel 1.71 MB (WP8.01's was 1.48 MB).

- **Plotly:** `plotly.min.js` alone is 4.82 MB of the bundle, and all three of its routes need it.
- **vtk.js:** it adds 0.87 MB, from 4.88 to 5.75 MB (item 4).
- **`canvas`:** it brings no library. Its worker is inlined into `index.js`.

The static build is 25 MB, WP8.01's 19 MB.

## What none of it shows

- **The zoom's floor.** Whether 47 ms is a floor of the wheel step in headless Chromium. Every route whose zoom does
  not wait on a redraw zooms in about 47 ms, `vtk` in software alone slower, and drags in about 29.5 ms. If it is the floor, no
  renderer can meet C2's 33 ms line on the card by this protocol. No run here sent a wheel step to an empty page to
  separate the two.
- **K3's map actions.** They ran on `heatmap` on every run. `keyboard.json` opens the map by keys, and a map
  opened without a route draws by `heatmap` (`plugins/fields/src/index.tsx:47`). The walk played the map's keys on
  each new route itself, in both themes.
- **The narrow screen.** At 320 px in two groups both new routes draw a 0 × 0 drawing, where `heatmap` draws
  35 × 88 px. Below 200 px the fixed margins and the colour bar's column take the whole width
  (`furniture.ts:154`). 1.4.10 passes by `criteria.md`'s reading, one group holding everything.
- **The crisp draw on the card.** The crisp draw's time on the T4, and how long a zoomed `canvas` map looks soft
  before it sharpens on a slower machine.
- **One machine each.** The container draws in software and the T4 is one card on one VM.
- **People.** No person with a screen reader tried either route, and each route was built once, by one builder.
