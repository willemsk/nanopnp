# The trial's pass marks, as registered

The seventeen marks of the kit's trial, moved here from [the Phase 8 plan](../../plans/phase-8/phase-8-the-workbench-rebuilt.md#the-pass-marks)
on 6 December 2026, when that plan was amended to plan the rebuild (RUL-P8.3-4). No word of a mark changed.
K1 to K7, C1 to C3, P1 and P2 were registered on 4 December 2026, before any run (RUL-P8.1-8); K8 as it reads
here, K9 to K11 and P3 on 5 December (RUL-P8.2-13). The trial measured them ([the report](report.md);
[the map's report](map-report.md)), and the rebuild's criteria hold each on the workbench's own screens, as
that plan's *The phase is complete when* says, C2's line on a graphics card as RUL-P8.3-7 rules it.

The container is the sessions', four cores, Chromium drawing in software. A percentile is the 95th.

| # | Mark | Passes when | Argued by | Predicted |
|---|---|---|---|---|
| K1 | The audit tool | axe-core reports no violation of an A or AA rule of WCAG 2.0 to 2.2, in each state, light and dark | QR-16 | Passes |
| K2 | The project's measures | No text under 4.5:1, no control, focus ring or colour bar under 3:1, no target under 24 px | WB-24; WB-31 | Passes |
| K3 | Keyboard alone | A script completes every action of the plan's list (pan, zoom, a probe, the cut, a vertex, a split, a tab moved, a resize); focus visible and unobscured, no trap | QR-16 | The canvas needs paths the trial writes |
| K4 | The criteria | Each A and AA criterion is pass or not applicable, with its evidence | QR-16 | As K1 |
| K5 | A state per tab | Two tabs hold different selections and shown runs, each kept over a reload; an idle page sends no request for 10 s | The survey's seam 4 | Passes |
| K6 | The workspace | A split each way, a tab moved between groups, the sizes restored after a reload | WB-33 | Passes |
| K7 | Response | A typed cut position redraws its line within 200 ms, over 20 changes | WB-23 | 100 to 140 ms |
| K8 | The look | Built at `tokens.css` in both themes and densities; each gap closed by a library's own options, or by a patch kept, sent upstream and counted, none to an LGPL or MPL file; no physical number computed in the page; and the author's verdict that the kit does not limit the design | RUL-P8.2-9; CON-09; QR-13 | No patch |
| K9 | Plugins at run time | Each view arrives in a wheel built apart; installing one adds its views and commands, the host's built files unchanged by hash; one plugin uses no framework and one its own React; no Node where it is served; no request leaves the origin | RUL-P8.2-4; CON-07; VER-78 | Passes |
| K10 | A failed plugin | A plugin that throws when started, one for another interface version and one whose file is missing are each refused and named; the others work | RUL-P8.2-5 | Passes |
| K11 | The dock's structure | In the accessibility tree: each tab names its panel and each panel its tab; each split handle is a named, focusable separator with its value, moved by the arrow keys; each close control is named and reachable, or hidden with a key that closes; no control sits inside a tab | QR-16 | Passes |
| C1 | Scale | The map of at least 100,000 triangles, with surface, contours, outline and mesh, first draws within 5 s | AF4's spike: 1.6 to 10.2 s | Unknown |
| C2 | Smoothness | Its pan and zoom hold 100 ms a frame in the container, and 33 ms on a Colab T4 where the renderer string names the card | RUL-P8.1-5 | A raster passes; WebGL may not |
| C3 | Exact values | A probe's value at 20 points equals `post.fields.field_at`'s within 10⁻¹² | QR-13 | Passes |
| P1 | Mol* moved | Moved between two groups of the dock, its scene is built once | The survey | As P3 |
| P2 | A vertex dragged | A vertex of 2WCD's outline follows the pointer within 100 ms, and moves by the arrow keys and typed values | As C2 | Unknown |
| P3 | A 3D view kept | A vtk.js view of a made-up 3D field, moved, hidden and shown, is built once and keeps its canvas and WebGL context | RUL-P8.2-7 | Passes |

## On a miss, as it was ruled

Spent: the trial's two misses, C2 and K4, both the chart library's, were measured again by WP8.02 and ruled
by the author on 6 December 2026 (RUL-8.02-3). A miss of a rebuild criterion is fixed in its package or put
to the author before the merge (RUL-P7.1-8).

**On a miss** (RUL-P8.2-12). A fault in the project's own code is fixed in the trial. A dock mark (K6, K11, or
K1, K3 or K4 where the fault is the dock's): WP8.02 builds the view on FlexLayout, and the author rules. A loader mark (K5, K9, K10) the trial cannot fix: WP8.02 runs the plugins on JupyterLab's framework, and
the author rules ADR-004. A C mark: WP8.02 draws the map by vtk.js or a canvas of the project's own, and the
author rules WB-57. P1 or P3: that view keeps a fixed pane. P2: the outline editor keeps its canvas, and the
author rules WB-57's reach. Any other miss is put to the author (RUL-P7.1-8). No number is argued again once it is known.
