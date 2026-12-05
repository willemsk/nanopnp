# Phase 8 (The workbench rebuilt): the kit the author ruled, tried on its hardest view before anything is built on it

**Status: planned, not started; amended on 5 December 2026 for the author's ruling on the kit. WP8.01, the kit's
trial, is planned in full; WP8.02 on a miss alone; the rest provisional, for a later `/np-plan amend 8`. Written
by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9; RUL-P8.2-1 to RUL-P8.2-14).
Release: v0.9 (`v0.9.0`).**

## In brief

**What changes.** You chose a new foundation for the rebuilt workbench: a thin platform of our own, in which
every view is a plugin that an installed workbench loads without being rebuilt. Phase 8 starts by trying it on
the hardest screen the design asks for: a tree of results, a properties pane, and views that split and hold
tabs, with a map of a hundred thousand cells, a line along a cut, the molecule viewer moved between panes and an
outline's point dragged. Seventeen pass marks are fixed before any run: accessibility, the keyboard alone, a
state for each browser tab, plugins added and refused safely, speed, exact values and the look. You see the
result before anything else is planned. The screen is thrown away; the scripts, the report and the
written plugin interface stay. Today's workbench keeps shipping, and Phase 7 goes on beside it.

**Cost.** One session, 5 to 10 agent hours and 6 to 9 times you act; a few Colab compute units a run.

**What could go wrong.** The dock or the plugin loader could miss a mark; then its alternative is measured and you choose.
The chart library could be slow on a large map; then the map is drawn another way and you choose. The
graphics-card run could fail; the software number then decides. No person tries it with a screen reader.

**Your call.** Will you log the Colab tool in to your Google account when the trial's plan says how?
*Recommendation:* yes; it replaces a run on your own machine. At the trial's pull request: does the kit limit
the design? *Recommendation:* judge on its pictures.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are two rounds':
[RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md) and
[RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md).
[The kit's report](../../design/spike/kit-report.md) holds the research and the two spikes behind the kit's ruling;
[the record](phase-8-record.md) keeps the text this amendment replaced.

This plan answers one question: **does the kit the author ruled carry the workbench's hardest view, accessibly
and at a production size, before about fifteen packages are built on it?** The spikes showed it on a small
screen with made-up data: no molecule viewer, no dragged outline, no map of 100,000 triangles, no graphics card.
The gate is §8.1's. Phase 8 runs beside Phase 7, with the trial alone (RUL-P8.1-2).

True of the codebase today:

- **Every browser tab shares one state**: `gui/web/server.py` `build_app` makes one `Shell` for the server.
- **The view region is four fixed hosts**, `gui/web/frame.py` `Views`; none splits or holds tabs.
- **Changes travel by polling**, on timers of 1 s (`tools.py`) and 0.5 s (`frame.py` `watch_queue`).
- **Plotly draws nothing**: `analysis.py` `field_map` rasters a field on 250,000 cells through
  `post.fields.field_grid`; a canvas, uPlot and `webgui` draw the rest.
- **No audit exists**: `.claude/scripts/gui/shoot.cjs` measures contrast and target size; three tests press keys.
- **No front end is built**: no `package.json`, no Node step in the gate or CI; today's shell is about 18,400
  lines of Python on NiceGUI 4.1.0, with 1,700 of JavaScript by hand.

Risks: none is retired. The kit adds RSK-20, Lumino's three or four maintainers (RUL-P8.2-10).

Excluded, to the later `/np-plan amend 8` (RUL-P8.1-1, RUL-P8.1-2): every provisional package below. Not built before the author asks (RUL-P8.2-5 to
RUL-P8.2-7): the interface published to third parties, a remote or shared server, views in notebooks, a desktop
application, 3D views.

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| When | Now, a second stream; nothing shipped before Phase 7 closes | RUL-P8.1-2 |
| The kit | The project's own thin platform: a React shell, React Aria's controls, Lumino's dock and commands, a loader of its own | A solid upstream first (RUL-P8.2-2, RUL-P8.2-3, RUL-P8.2-10) |
| Plugins | Every view a plugin loaded at run time, written with any tools | RUL-P8.2-4, RUL-P8.2-5 |
| The hardest view | The results workspace, with three probes | RUL-P8.1-3; RUL-P8.2-13 |
| The trial's code | Thrown away, built from the second spike's; scripts, report and interface kept | RUL-P8.1-4; RUL-P8.2-11 |
| Smoothness | Software gates; a Colab T4 too where the run proves the card | RUL-P8.1-5 |
| The audit | axe-core, a keyboard script, a walk of the criteria, the dock's structure; no person's pass | RUL-P8.1-6; RUL-P8.2-14 |
| A repair; a miss | A library's own options, else a patch sent upstream; each part its own alternative | RUL-P8.2-9; RUL-P8.2-12 |

## Conventions established by earlier phases

- **A front-end dependency meets CON-09**, pinned at an exact release. **No request leaves the server's origin**
  (VER-78). **The shell computes no physical number** (QR-13; RSK-15).
- **A mark is registered before its number is known, and a miss is fixed or put to the author** (RUL-P7.1-8).
- **A design must not depend on a graphics card.**
- **The author marks rendered screens through `/np-gui`** (AJ8).

## Work packages

WP8.01 is carried (`/np-carry wp 8.01`), takes the next alpha of the open series (§8.4.1) and needs nothing
unmerged from Phase 7's stream.

### WP8.01 — The kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-6; RUL-P8.2-9 to RUL-P8.2-13)

1. **Its plan, before any build**, [written](wp8.01-the-kits-trial.md) from the round's survey, which
   it took in, and the kit's report, fixes each mark's protocol and changes no number. It vets and pins each package, axe-core and Google's Colab
   tool among them as development tools, and names the fixture: a run solved on a mesh of at least 100,000 triangles, from
   example 07's 2WCD, with its model and machine time.
2. **The view**, in `spikes/wp8.01/`, from the second spike's thin build. A shell that draws no view: the
   design's frame, Lumino's dock with its three repairs, the commands, a state per browser tab, the loader. A
   small FastAPI server over the library's reads pushes changes as events. The views are plugins, each a wheel
   built apart: the field map with its contours, outline and mesh and the line along a
   cut, in Plotly, each drawing route measured; the molecule in Mol*; the outline's editor, in Plotly; a table in plain
   DOM; a 3D volume in vtk.js. The layout assumes REV-273's proposals and rules none.
3. **The probes**, P1 to P3, reported apart.
4. **The measures**, kept under `.claude/scripts/gui/`, from the spike's script and `redraw.cjs`, and run again
   on a Colab T4.
5. **The report**, `docs/design/trial/report.md`: seventeen lines, each with its number, machine and renderer;
   the criteria's table; each repair; the renders, published for the author's verdict. Beside it
   `plugin-interface.md`: the interface handed to a plugin and the server's to the page, as built, with what
   each lacked.
6. **After the author's ruling**: the view leaves the tree, its last commit named in the report; REV-284 and
   REV-287 are fixed or ruled; the design document and the knowledge base take the versions measured; Appendix
   A's QR-16 row names the audit.

### WP8.02 — The alternative, measured (provisional; on a miss alone; RUL-P8.2-12)

The part that missed, swapped and measured by WP8.01's scripts, as *On a miss* says, and the author rules. It
waits on WP8.01's report; with every mark passed it is not built.

### Provisional, for `/np-plan amend 8`

Each waits on the author's verdict and on Phase 7's close; the amendment numbers, orders and estimates them and
registers their criteria.

- **The workbench's foundations**: the shell, the loader and the versioned interface a plugin is handed; the
  dock and the commands; a state and a link bus per browser tab; the server's interface to the page over the
  view-models (VER-60); the front end's build in the gate and CI, shipped prebuilt (CON-07); one form; the style.
- **Each suite moved into a plugin**, and today's shell removed with its browser tests.
- **The tree of results**, with the results file, after its design round. **The structure's layers.**
- **The performance package. The polish pass. The guided route**, with the full guide. **The composer's tool.**

### The close (provisional; last)

It resolves or carries each open decision, runs the end-of-phase numbers again, writes the report and sets the
release; its pull request is a draft until three platforms pass (RUL-P7.1-5). `/np-ship phase 8` ships it.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The plan's reach and time; the view; the trial's code; the audit; the sequence | **Settled by the author, 4 and 5 December 2026** (RUL-P8.1-1 to RUL-P8.1-6, RUL-P8.1-9; RUL-P8.2-11, RUL-P8.2-14) |
| 2 | The kit, and what it must carry | **Settled, 4 December 2026**: the thin platform, of plugins loaded at run time (RUL-P8.2-1 to RUL-P8.2-10) |
| 3 | The marks; a miss | **Settled, 5 December 2026** (RUL-P8.2-12, RUL-P8.2-13) |
| 4 | Each mark's protocol; the fixture; each package's vetting and pin | **Settled, 5 December 2026**, by [WP8.01's plan](wp8.01-the-kits-trial.md) |
| 5 | Whether a session can log in to Colab as the author, and the card is used | WP8.01, by trying; a failure is carried with REV-258 |
| 6 | The dock, the loader's host or the chart library, on that part's miss | The author, on WP8.01's report and WP8.02's |
| 7 | Every later package, its estimate and criteria; the plugin interface's status at v0.9; whether today's shell leaves suite by suite or at once; where the built front end is kept | The later `/np-plan amend 8`, after the verdict and Phase 7's close |
| 8 | REV-273's four points | The author, at the tree's design round (AX2) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| A Google login file for the Colab tool, stored as the sessions' secret `NANOPNP_COLAB_ADC` (RUL-8.01-1) | WP8.01's measures | The software mark gates alone; the card's measure is carried (REV-258) |
| The verdict on the trial's renders and its page to try (RUL-8.01-2) | WP8.01's pull request | The package waits (BC13) |
| The ruling on a miss | After WP8.02 | The rebuild is not planned |
| Merges; verdicts at each design round (AJ8) | Each package | It waits |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

WP8.01 and WP8.02 ship nothing and add no test, `VER-`, `VAL-` or Tier 3 leg (N1): the kept scripts measure the
marks, and the gate passes unchanged.

### The pass marks

Registered before any run (BC13): K1 to K7, C1 to C3, P1 and P2 on 4 December 2026 (RUL-P8.1-8); K8 as it reads
here, K9 to K11 and P3 on 5 December (RUL-P8.2-13). The container is the sessions', four cores, Chromium drawing
in software. A percentile is the 95th.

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

**On a miss** (RUL-P8.2-12). A fault in the project's own code is fixed in the trial. A dock mark (K6, K11, or
K1, K3 or K4 where the fault is the dock's): WP8.02 builds the view on FlexLayout, and the author rules. A loader mark (K5, K9, K10) the trial cannot fix: WP8.02 runs the plugins on JupyterLab's framework, and
the author rules ADR-004. A C mark: WP8.02 draws the map by vtk.js or a canvas of the project's own, and the
author rules WB-57. P1 or P3: that view keeps a fixed pane. P2: the outline editor keeps its canvas, and the
author rules WB-57's reach. Any other miss is put to the author (RUL-P7.1-8). No number is argued again once it is known.

**The phase is complete when** (§8.1's gate):

1. **Each of the seventeen marks is reported**, with its number, machine and renderer (WP8.01).
2. **On a miss, the alternative is measured the same way and the author has ruled** (WP8.02).
3. **The author has seen the result before a rebuild package is planned** (BC13), and Phase 7 has closed.
4. **The trial's view has left the tree**; its scripts, report and written interface stay (RUL-P8.2-11).
5. **The rebuild's criteria**, §8.1's remaining clauses, are registered by the amendment, each with its test,
   tolerance and fallback.
6. **Tiers 1 and 2 pass on Linux, macOS and Windows** on the close's own run (AY4).

## End-of-phase report

The close fills it from the trial's report, each number run again on its own tree by the kept scripts:

- the seventeen marks, each with its number, machine and renderer string, and WP8.02's if it ran;
- the criteria's table: passes, fails and not applicable, and each repair, by option or by patch;
- the drawing route chosen for a field map, with each route's first draw and frame times;
- whether the Colab route worked, its compute units a run, and the card's numbers;
- the versions measured: React, React Aria Components, Lumino, plotly.js, Mol*, vtk.js, Chromium;
- the trial's hand-written lines, the host's, each plugin's and the server's, and each built size;
- the author's verdict on the trial, and a ruling on a miss;
- what the amendment adds: each rebuild criterion's number;
- the platform legs' tests and times;
- the phase's cost, from the pull requests' **Measured** lines, against the estimate.
