# The kit's trial: the report

5 December 2026. WP8.01 built the hardest screen of the rebuilt workbench once, on the thin platform the author
chose (RUL-P8.2-10), and measured it against the seventeen pass marks registered before any run
([the phase plan's marks](../../plans/phase-8/phase-8-the-workbench-rebuilt.md#the-pass-marks);
[the package's plan](../../plans/phase-8/wp8.01-the-kits-trial.md), whose *protocols* table says how each was
measured). The screen holds a results tree, a properties pane and a dock of views that split and hold tabs,
with five plugins, each an installed wheel: `fields` (the map of `trial`'s potential, 109,694 triangles of a real
solve of the ClyA pore, and its cut line), `table`, `molecule` (Mol*), `outline` (2WCD's protein outline, its
points dragged) and `volume` (vtk.js). The source was `spikes/wp8.01/`, removed at the ship after the verdict; the last commit that holds it is
`2da6e04d3a11ed859cb99599c88e728d2b772d5f` (`git show 2da6e04d:spikes/wp8.01/`), with the fixture's case and
`fixture.sh`, and K3's `keyboard.json`, which `kit.sh` reads from a trial's folder. [The interface it handed a
plugin](plugin-interface.md) stays.

**Fifteen marks pass; C2 misses, and K4 misses on `mesh3d` alone, as you ruled ([REV-8.01-2](../../project/review/REV-8.01-2.md)).** K8 passes on your verdict on the renders and the page ([the record](../reviews/2026-12-05-trial.md)). The map's pan
holds a frame within 30 ms on the raster on both machines; its zoom does not, through plotly.js's own redraw
after each wheel step.

## The machines

| Machine | What it is | Chromium | WebGL renderer |
|---|---|---|---|
| Container | The sessions' container: four cores, 15 GB, Playwright 1.63.0, 1440 × 900 | 158.0.8127.88 | `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`, software |
| T4 | A Colab VM with a Tesla T4, driver 580.82.07, Google Chrome with Google's flags, 1440 × 900 | 158.0.8127.107 | `ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA Tesla T4 (0x00001EB8)), NVIDIA)`, the card |

The numbers are in [`results/container.json`](results/container.json), the second measured run at `804dba0`, and
[`results/t4.json`](results/t4.json), the T4's run at `84cdc81`. Item 10b then changed the frame, the 3D views'
keys and the cut's hover for K4. K1, K2 and K3 were measured again after it, at `f50b49d`, and the table gives
those numbers, which [the criteria's walk](criteria.md) records and no results file holds; K11, P1 and P3 were met
again there, and the table gives `804dba0`'s. The phase's close runs every mark again on its own tree.

## The seventeen marks

| Mark | Number | Machine | Result |
|---|---|---|---|
| K1 The audit tool | 0 of 12 runs with an axe-core 4.14.1 violation of a WCAG 2.0 to 2.2 A or AA rule, six states in each theme, at `f50b49d`; the seventh state, a refused plugin listed, 0 of 2 at `804dba0` and again with the renders | Container | Pass |
| K2 The project's measures | 0 of 24 runs with a text under 4.5:1, a control, ring or colour bar under 3:1 or a target under 24 px, six states in each theme and density, at `f50b49d`; the seventh 0 of 4 at `804dba0` | Container | Pass |
| K3 Keyboard alone | 17 of 17 actions in each theme, keys alone, each with a visible ring on the topmost element; Tab and Shift+Tab, 200 presses each, reach the six regions, at `f50b49d` | Container | Pass |
| K4 The criteria | WCAG 2.2's 55 A and AA criteria: 37 pass, 1 fails, 17 not applicable ([the walk](criteria.md), its third at `f50b49d`). The fail is 1.4.5, Plotly's gl3d tick numbers drawn in the canvas on the `mesh3d` route alone, kept as you chose | Container | **Miss**, on `mesh3d` alone, which every map offers: ruled by the author at the verdict (REV-8.01-2); the fix is that route's, with WP8.02 |
| K5 A state per tab | Two pages keep `trial`'s potential and `coarse`'s Na⁺ over a reload; 0 requests in 10 s idle; both trees turn solved within 2 s of the finish | Container | Pass |
| K6 The workspace | Three groups, a tab moved, a separator moved 64 px; after a reload each group's box within 0 px of before | Container | Pass |
| K7 Response | A typed cut to its redrawn line on `heatmap`: 100 ms median, 126.6 ms p95, 0 lost, over 20 timed cuts | Container | Pass |
| K8 The look | Built at `tokens.css`, both themes and densities; 0 patches; one number computed in the page, fixed; the gaps below closed by the trial's own code through each library's own renderers, sheets and trace options. The author's verdict, round 1 of the digest: 7 of 8 picks kept, 1 changed for where a view's settings and the tree's icons stand, which the kit leaves to the design ([the record](../reviews/2026-12-05-trial.md); REV-273) | Container | Pass, on the verdict |
| K9 Plugins at run time | The host's `dist/` hash equal before and after four more wheels (`225318c6…`); 21 commands with `fields` alone, 33 with all five; `table` bundles no framework, `fields` its own React; no Node on the server's `PATH`; one origin, `127.0.0.1:8822` | Container | Pass |
| K10 A failed plugin | `broken` (throws as it is evaluated), `future` (interface 2) and `missing` (no module) each refused and named; the five load and a map opens; no page error | Container | Pass |
| K11 The dock's structure | 2 of 2 tabs wired to their panels, 1 of 1 separator named, focusable and valued, 2 of 2 close controls; no control inside a tab; the separator moved by its keys from 50 to 57 | Container | Pass |
| C1 Scale | The map's first draw with four layers, five fresh pages: `heatmap` 0.66 to 1.04 s, `contour` 0.72 to 0.96 s, `mesh3d` 2.89 to 4.12 s | Container | Pass |
| | The same: `heatmap` 0.67 to 1.15 s, `contour` 0.85 to 1.46 s, `mesh3d` 2.56 to 4.71 s | T4 | Pass |
| C2 Smoothness | Pan and zoom, 93 timed steps (94 on `mesh3d`), median and p95 against 100 ms: `heatmap` 27.4 and 172.3 ms, `contour` 27.5 and 288.4 ms, `mesh3d` 333.1 and 861.9 ms | Container | **Miss** |
| | The same against 33 ms: `heatmap` 28.9 and 266 ms, `contour` 66.6 and 441.3 ms, `mesh3d` 31.8 and 115.6 ms | T4 | **Miss** |
| C3 Exact values | 20 probes placed by command; each value equals `field_at`'s in its own process, largest difference 0 relative to the largest nodal magnitude, 0.4305 V | Container | Pass |
| P1 Mol* moved | Split right, moved to the next group, hidden, shown: `mounts` 1, `builds` 1, one canvas, context kept, `draws` 22 hidden and 25 shown | Container | Pass |
| P2 A vertex dragged | 30 steps of 4 px on `heatmap`: 58.7 ms median, 64.9 ms p95, none missed; arrows and typed values move it (K3) | Container | Pass |
| | The same: 75 ms median, 89.1 ms p95 | T4 | Pass |
| P3 A 3D view kept | The vtk.js volume beside the map and the molecule, moved, hidden, shown: built once, same canvas, context kept; 25.7 frames a second while playing; two WebGL contexts made, both live | Container | Pass |

## C2, the miss

| Route | Machine | Drag, median and p95 (ms) | Zoom, median and p95 (ms) | Steps that left the range unchanged |
|---|---|---|---|---|
| `heatmap` | Container | 26.5, 30 | 121.4, 190.7 | 1 |
| `contour` | Container | 26.5, 43.9 | 235.1, 300.2 | 1 |
| `mesh3d` | Container | 28.5, 912.5 | 348.5, 473.8 | 0 |
| `heatmap` | T4 | 28.2, 29.5 | 46.9, 293.4 | 1 |
| `contour` | T4 | 57, 77.4 | 299.3, 455.9 | 1 |
| `mesh3d` | T4 | 24.1, 121.1 | 65, 80.7 | 0 |

The drag on the raster meets both lines, 55 of its 56 timed steps within 33 ms on the T4. Two things of
plotly.js 4.3.1 that no option sets make the miss:

- **The zoom.** Plotly redraws a trace 50 ms after a wheel step (`REDRAWDELAY`). Where the next step comes after
  that, the redraw runs inside it: on the raster in the container 18 of 37 zoom steps take 44 ms and 19 take 121
  to 213 ms; measured alone before the run, every step took about 45 ms.
- **The drag's first step.** Plotly takes a move under 8 px for a click (`MINDRAG`), so the drag's first 4 px
  step leaves the range unchanged, which the protocol counts as a miss.

No route passes both C1 and C2, so none was chosen (D4); K7, C3 and P2 ran on `heatmap`. The trial's own faults
were fixed before these numbers: the mesh's edges, the contours and the cut's line are drawn by the plugin on a
canvas over the plot (item 8).

**What follows a C miss** (RUL-P8.2-12): WP8.02 draws the map by vtk.js or a canvas of the project's own and
measures it the same way, and you rule WB-57.

## K8, the gaps and how each was closed

No file of a library was changed, and no patch is kept. Each gap below was closed by the trial's own code,
named here so that you can judge whether that meets the mark's "a library's own options":

- **Mol* 5.13.1:** its empty viewport's link to molstar.org has no name and `Viewer.create` no option to drop
  it, so the view hides the logo by a rule of its own sheet; its task bar's cancel button, told apart by a fill
  1.05:1, gets an edge 3.3:1; its buttons get a two-band focus ring, white and `#0d0f13`, 19.18:1 apart; its
  highlight toast is hidden and its label shown in a line above the viewport.
- **plotly.js 4.3.1:** the cut draws no hover label, which stayed after Escape; the point under the pointer,
  the server's value, is shown in a line above the plot. `REDRAWDELAY` and `MINDRAG`, above, are not closed.
- **Lumino 2.11.0:** five repairs through its own renderers and layout, in `dock-a11y.ts`: tabs wired to their
  panels; the close icon hidden, with Delete on a tab; the handles made separators; a tab made current on the
  release over it rather than the press; and Tab following the layout's tree, where Lumino's document order
  puts a later group's panel before its tab bar.
- **A number computed in the page:** the volume's isosurface level, the mid range of the field's float32
  extremes; the server now sends it (`3a63e97`).

The second half, whether the kit limits the design, was your verdict on the pictures and the page: seven picks kept and one changed, whose note asks where a view's settings belong and for icons in the tree, both the design's to place ([the record](../reviews/2026-12-05-trial.md)). No verdict names a limit of the kit.

## The renders and the page

[`renders/`](renders/) holds K1's seven states in each theme, shot by `kit.cjs --shots` on the build of
`f50b49d` in the container: the empty workbench; the map and the cut in two groups; a probe and the table; the
molecule and the outline with a vertex selected; the volume; the palette open; a refused plugin listed. The
molecule's shot waits for its structure, which K1's state does not. The page to try, the static build, 19 MB,
replays the answers one session froze (the tree, `trial`'s mesh, raster and outline, and the protein's outline)
and is published privately beside the renders' digest (D9); its address is in the pull request's
*Verification*. The page published is a copy of the build with its frozen files renamed and the fetch mapped to
match, as the host refuses `%` in a path and serves only listed extensions
([REV-8.01-1](../../project/review/REV-8.01-1.md)). It answers only what one session asked: no probe at a new
point, no new cut, no structure and no 3D field. Your verdicts on the digest's eight picks, collected on
5 December 2026, are [the record](../reviews/2026-12-05-trial.md).

## The Colab route

It worked, failing at no step: a T4 session by `google-colab-cli` 0.8.1 under the stored login, the driver's
packages 45 s, Chrome 21 s, `frames.cjs` 177 s. It cost 0.03 compute units (600.00 before, 599.97 after). The
plan's item 9 records where it left Google's guide.

## Versions measured

React and React DOM 19.3.1, React Aria Components 1.23.0, `@lumino/widgets` 2.11.0 and `@lumino/commands`
2.3.4, plotly.js-dist-min 4.3.1, Mol* 5.13.1 (the files the workbench ships), `@kitware/vtk.js` 38.2.2, Vite
8.4.1, TypeScript 7.0.2, axe-core 4.14.1, Playwright 1.63.0, Chromium 158.

## Lines and sizes

Lines of each part's files at `f50b49d`, blank lines and comments included, the shared copies counted once:

| Part | Lines | Built |
|---|---|---|
| Host (`host/src`, its scripts) | 1,632, of which the platform 967 | `dist/` 719 kB, its scripts and sheets 207 kB gzip |
| Shared interface and data layer (`shared/web`) | 454 | |
| Server (`server/server.py`) | 404 | |
| `fields` | 834 | wheel 1.48 MB |
| `molecule` | 327 | wheel 1.53 MB, Mol*'s files within |
| `outline` | 307 | wheel 1.41 MB |
| `volume` | 334 | wheel 234 kB |
| `table` | 79 | wheel 2.9 kB |
| `failcheck`'s three plugins | 42 | |

## What none of it shows

- No person with a screen reader tried the screen; the walk read the accessibility tree and the code. Two
  points stand untried: the volume's alert gets its role after its text, and the molecule's viewport moves
  17 px in a group about 350 px wide as its hover line changes length.
- The container draws in software: its frame times say what a machine with no graphics card gets. The T4 is
  one card on one VM.
- 1.4.5 fails on `mesh3d`, a route no mark chose; K4 misses on it all the same, as you ruled.
- The screen was built once, by one builder.
