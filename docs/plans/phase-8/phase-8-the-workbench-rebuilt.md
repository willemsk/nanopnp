# Phase 8 (The workbench rebuilt): the kit tried on its hardest view before anything is built on it

**Status: planned, not started. One package planned in full, WP8.01, the kit's trial; WP8.02 on a miss alone;
every other package provisional, for `/np-plan amend 8` (RUL-P8.1-1). Planned on 4 December 2026 by Fable 5.2 at
high effort (RUL-P8.1-1 to RUL-P8.1-9), beside Phase 7 in flight. Release: v0.9 (`v0.9.0`).**

## In brief

**What changes.** Phase 8 rebuilds the workbench, and starts by testing what the rebuild would stand on. One
package builds the hardest screen the design asks for: a tree of results, a properties pane, and views that
split and hold tabs, with a map of a hundred thousand cells, a line along a cut, the molecule viewer moved
between panes and an outline's point dragged. It is built with today's kit and chart library and measured
against thirteen pass marks fixed today: an accessibility audit, every action by keyboard alone, a state of its
own in each browser tab, speed, exact values and the look. You see the result before anything else is planned.
The screen is then thrown away; the scripts and the report stay. Phase 7 goes on beside it.

**Cost.** One session, 5 to 10 agent hours and 6 to 9 times you act. A few Colab compute units for each run on
a graphics card.

**What could go wrong.** The kit could miss a mark; then a second package builds the
same screen as a TypeScript application, measured the same way, and you choose. The chart library could be too
slow on a large map; then the map is drawn another way and you choose. The graphics-card run could fail on
login or drivers; the report says so and the software number decides.

**Your call.** Will you log the Colab tool in to your Google account, once, when the trial's plan says how?
*Recommendation:* yes; it replaces a run on your own machine. At the trial's
pull request: does the kit limit the design? *Recommendation:* judge on its pictures.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are this round's, RUL-P8.1-1 to
RUL-P8.1-9 ([the record](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md)), on
§8.2.53 BC13. The [architecture survey](../../project/architecture-survey.md) names the workbench's seams; the
[first spike's report](../../design/spike/report.md) chose the kit; [the input note](../sessions/phases-6-to-11.md)
gathered the phase's content.

This plan answers one question: **do NiceGUI and Plotly carry the workbench's hardest view, accessibly and at a
production size, before about fifteen packages are built on them?** Its gate is §8.1's, whose first clause is
the trial. Phase 7 is in flight (WP7.12 to WP7.17 remain), and Phase 8 opens beside it with the trial alone
(RUL-P8.1-2).

True of the codebase today:

- **Every browser tab shares one state.** `gui/web/server.py` `build_app` makes one `Shell` (`shell.py`) for the
  server; no code reads NiceGUI's per-tab storage.
- **The view region is four fixed hosts.** `gui/web/frame.py` `Views` has `show_molecule`, `show_chart`,
  `show_plane` and `show_pair`; no view splits or holds tabs.
- **Changes travel by polling.** `tools.py` and `analysis_tools.py` tick on a 1 s `ui.timer`, `frame.py`
  `watch_queue` on 0.5 s; a link is a boolean per page (`_AnalysisPage.linked`).
- **Plotly draws nothing.** No module of `src/` names it. `analysis.py` `field_map` rasters a field on a uniform
  grid of `MAP_CELLS` (250,000) through `post.fields.field_grid`; `assets/plane.js` paints a 2D canvas, uPlot the
  charts, NGSolve's `webgui` the meshes. plotly.js has no 2D trace for a filled triangle mesh.
- **No audit exists.** `.claude/scripts/gui/shoot.cjs` measures contrast and target size; three tests of
  `tests/tier1/test_gui_screens.py` press keys; `plane.js`'s canvas takes keys that no test presses.
- **The pin has moved.** `uv.lock` holds NiceGUI 4.1.0, whose bundle holds plotly.js 4.2.0; the design document
  names NiceGUI 3.18 and plotly.js 3.1.1.

Risks: the trial is RSK-15's mitigation at work, a measure before a screen is built; none is retired.

Excluded, each to `/np-plan amend 8` after the author's verdict and Phase 7's close (RUL-P8.1-1, RUL-P8.1-2): the
workbench's foundations, the tree of results and the results file, the structure's layers, the performance
package, the polish pass, the guided route with the full guide, the composer's tool. REV-273's four points stay
the tree's design round's (AX2).

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| When | Now, a second stream; no shipped code and no rebuild package before Phase 7 closes | The trial needs nothing Phase 7 still builds (RUL-P8.1-2) |
| The hardest view | The results workspace, with two probes | Where the survey says today's spine stops (RUL-P8.1-3) |
| The trial's code | Thrown away; scripts and report kept | A trial must not argue for its own survival (RUL-P8.1-4; AF3) |
| Smoothness | Software always gates; a Colab T4 gates too where the run proves the card | A gate on the author's machine stalled once (RUL-P8.1-5; REV-258) |
| The audit | axe-core, a keyboard script, a walk of each A and AA criterion | The first spike measured none (RUL-P8.1-6) |
| A miss | Kit marks and chart marks judged apart, each with its alternative | Two rulings chose them (RUL-P8.1-7; ADR-004; WB-57) |

## Conventions established by earlier phases

- **JavaScript is a renderer's bridge and nothing else; a renderer is served unmodified, as separate files**
  (ADR-004's NOTE; CON-09). **No request leaves the server's origin** (VER-78).
- **A screen is ready when its viewer has built and drawn once** (ADR-004's NOTE).
- **The shell computes no physical number**; a view draws what the library samples (QR-13; RSK-15).
- **A mark is registered before its number is known, and a miss is fixed or put to the author** (M2; AZ6;
  RUL-P7.1-8).
- **A design must not depend on a graphics card**: Mol* alone takes about 800 ms a repaint in software (the
  spike's report).
- **The author marks rendered screens through `/np-gui`** (AJ8). **A trial adds no test**: its measures are
  outside the test scope (§8.2.13 N1).

## Work packages

WP8.01 is carried (`/np-carry wp 8.01`) and its merge takes the next alpha of the open series (§8.4.1). It needs
nothing unmerged from Phase 7's stream: the fields read by a cell's own basis (WP7.04), `RunData` (WP7.03 to
WP7.06) and a model's field names (WP7.18) are on `main`.

### WP8.01 — The kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-8)

1. **Its plan, before any build**, starts from [the round's survey](phase-8-survey.md), fixes each mark's
   protocol and changes no number: the script, the states, the
   counts, the list of keyboard actions (K3). It vets axe-core and Google's Colab command-line tool as
   development tools, with the tool's price in compute units, and names the fixture: a run the library solved on
   a mesh of at least 100,000 triangles, from example 07's 2WCD, whose default mesh has about 52,000; which
   model, and its machine time, are registered there.
2. **The view**, in `spikes/wp8.01/`, on the locked NiceGUI: a tree of results, a properties pane and a view area
   of Quasar's splitter and tabs (WB-33); a state per browser tab and an event bus in place of polling; the
   field map, its contours, outline and mesh in Plotly, each drawing route Plotly offers measured (a 3D mesh seen
   from above, a raster, contours), and the line along a cut. The layout assumes REV-273's proposals and rules
   none.
3. **The probes**: Mol* moved between two slots; an outline's vertex dragged, stepped by the arrow keys and typed.
4. **The measures**, kept under `.claude/scripts/gui/`: the audit, the keyboard run, the frames, the response,
   the two tabs, and the same run on a Colab T4, which records the renderer string.
5. **The report**, `docs/design/trial/report.md`: thirteen lines, each with its number, machine and renderer; the
   criteria's table; what the build taught; the renders, published for the author's verdict (K8).
6. **After the author's ruling**: the view leaves the tree, its last commit named in the report; REV-284 and
   REV-287 are fixed or ruled; the design document's renderer row and the knowledge base's note take the
   versions measured; Appendix A's QR-16 row names the audit.

No `VER-` or `VAL-` is proposed and no Tier 3 leg: the trial ships nothing.

### WP8.02 — The alternative, measured (provisional; on a miss alone; RUL-P8.1-7)

On a kit mark's miss, the same view as a TypeScript application with React; on a chart mark's miss, the same map
by another renderer inside NiceGUI, vtk.js or the workbench's own canvas. Each is measured by WP8.01's scripts,
and the author rules. It waits on WP8.01's report; with every mark passed it is not built.

### Provisional, for `/np-plan amend 8`

Each waits on the author's verdict on the trial and on Phase 7's close; the amendment numbers, orders and
estimates them and registers their criteria.

- **The workbench's foundations**: the survey's steps, a state and a link bus per browser client, view hosts with
  Plotly, one form, the workspace, the views moved suite by suite, the style in the shared parts.
- **The tree of results**, with the project's results file and its facade, after its design round.
- **The structure's layers.**
- **The performance package**: the 200 ms line on a graphics card, by the trial's route if it works.
- **The polish pass**: the keyboard gaps and the wording.
- **The guided route and new models**, with the full guide.
- **The composer's tool** over the kernel.

### The close (provisional; last)

It resolves or carries each open decision, runs the end-of-phase numbers again on its own tree, writes the
report, folds the notes and sets the release; its pull request is a draft until three platforms pass
(RUL-P7.1-5). `/np-ship phase 8` ships it, and the repository tags the merge.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | What this plan covers, and when it runs | **Settled by the author, 4 December 2026**: the trial, now, beside Phase 7; an amendment the rest (RUL-P8.1-1, RUL-P8.1-2) |
| 2 | The hardest view; the trial's code | **Settled**: the results workspace with two probes; thrown away, measures kept (RUL-P8.1-3, RUL-P8.1-4) |
| 3 | The marks: smoothness, the audit, a miss, the table | **Settled**: RUL-P8.1-5 to RUL-P8.1-8 |
| 4 | The sequence | **Settled**: one trial package (RUL-P8.1-9) |
| 5 | Each mark's protocol; the fixture's model and machine time; the two tools' vetting | WP8.01's plan, before any build |
| 6 | Whether a session can log in to Colab as the author, and the card is truly used | WP8.01, by trying; a failure is reported and carried with REV-258 |
| 7 | The kit, on a kit mark's miss; the chart library, on a chart mark's; whether trame is measured | The author, on WP8.01's report and WP8.02's |
| 8 | Every package after the trial: numbers, order, grouping, estimate and criteria | `/np-plan amend 8`, after the verdict and Phase 7's close |
| 9 | REV-273's four points | The author, at the tree's design round (AX2) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| A Google login for the Colab tool, by the route WP8.01's plan settles, and Colab's hosts allowed | WP8.01's measures | The software mark gates alone; the card's measure is carried (REV-258) |
| The verdict on the trial's renders: does the kit limit the design? | WP8.01's pull request | The package waits (BC13) |
| The ruling on a miss | After WP8.02 | The rebuild is not planned |
| Merges | Each package | The stream waits |
| Verdicts at each design round (AJ8) | The amendment's packages | That package waits |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

| Package | Tier | Identifiers |
|---|---|---|
| WP8.01 | none new | No test in scope (N1): the marks are measured by the kept scripts and reported; the gate passes unchanged |
| WP8.02 | none new | As WP8.01, on a miss |

### The pass marks

Registered on 4 December 2026, before any run (BC13; RUL-P8.1-8). The container is the sessions', four cores,
Chromium drawing in software. A percentile is the 95th.

| # | Mark | Passes when | Argued by | Predicted |
|---|---|---|---|---|
| K1 | The audit tool | axe-core reports no violation of an A or AA rule of WCAG 2.0 to 2.2, in each state, light and dark | QR-16 | Faults in the kit's tree and splitter, fixed through its options |
| K2 | The project's measures | No text under 4.5:1, no control, focus ring or colour bar under 3:1, no target under 24 px | WB-24; WB-31 | Passes |
| K3 | Keyboard alone | A script completes every action of the plan's list (pan, zoom, a probe placed, the cut moved, a vertex moved, a split, a tab moved, a resize); focus visible and unobscured, no trap | QR-16 | The canvas actions need paths the trial writes |
| K4 | The criteria | Each A and AA criterion is pass or not applicable, with its evidence; none fails | QR-16 | As K1 |
| K5 | A state per tab | Two tabs hold different selections and shown runs, each kept over a reload; an idle page receives only the kit's heartbeat for 10 s | The survey's seam 4 | Passes |
| K6 | The workspace | A split each way, a tab moved between groups, the sizes restored after a reload | WB-33; REV-273 | Passes |
| K7 | Response | A typed cut position redraws its line within 200 ms, over 20 changes, in the container | WB-23 | 50 to 100 ms; the spike's front end took 26 ms |
| K8 | The look | Built at `tokens.css` in both themes and densities; no file of NiceGUI, Quasar or Plotly modified; JavaScript in a renderer's bridge alone; and the author's verdict that the kit does not limit the design | ADR-004's NOTE; CON-09; BC13 | The author's |
| C1 | Scale | The map of at least 100,000 triangles, with surface, contours, outline and mesh, first draws within 5 s in the container | The spike's screens, ready in 1.6 to 10.2 s there | Unknown |
| C2 | Smoothness | Its pan and zoom hold 100 ms a frame in the container, and 33 ms on a Colab T4 where the renderer string names the card | RUL-P8.1-5: half of WB-23's line for motion; 30 frames a second on a card | A raster or contour route passes in software; a WebGL route may not |
| C3 | Exact values | A probe's value at 20 points equals `post.fields.field_at`'s within 10⁻¹² | QR-13; RUL-P7.1-8's read | Passes |
| P1 | Mol* moved | Moved between two slots, its scene is built once | The survey's inferred point | Unknown |
| P2 | A vertex dragged | A vertex of 2WCD's outline follows the pointer within 100 ms, and moves by the arrow keys and typed values | The survey's inferred point; as C2 | Unknown |

**On a miss.** A K mark: WP8.02 builds the TypeScript application, and the author rules ADR-004's NOTE. A C mark:
WP8.02 draws the map by another renderer, and the author rules WB-57. P1: Mol* keeps a fixed pane in the
workspace's design. P2: the outline editor keeps its canvas, and the author rules WB-57's reach. No number is
argued again once it is known; a mark is changed only by a ruling before a run.

**The phase is complete when** (§8.1's gate):

1. **Each of the thirteen marks is reported**, pass or miss, with its number, machine and renderer (WP8.01).
2. **On a miss, the alternative is measured by the same scripts and the author has ruled** (WP8.02; RUL-P8.1-7).
3. **The author has seen the result before a rebuild package is planned** (BC13), and Phase 7 has closed
   (RUL-P8.1-2).
4. **The trial's view has left the tree**; its scripts and report stay (RUL-P8.1-4).
5. **The rebuild's criteria**, §8.1's remaining clauses (VER-78 on every fixture state; FR-32's tree, FR-36 and
   FR-40's tool; QR-16's keyboard gaps and REV-274's details; REV-258), are registered by the amendment before
   their packages, each with its test, tolerance and fallback.
6. **Tiers 1 and 2 pass on Linux, macOS and Windows** on the close's own run (AY4).

## End-of-phase report

The close fills it from the trial's report, each number run again on its own tree by the kept scripts:

- the thirteen marks, each with its number, machine and renderer string, and WP8.02's if it ran;
- the criteria's table: passes, fails and not applicable, and the faults fixed through the kit's options;
- the drawing route chosen for a field map, with each route's first draw and frame times;
- whether the Colab route worked, its compute units a run, and the card's numbers;
- the versions measured: NiceGUI, plotly.js, Chromium;
- the trial's hand-written lines, Python and JavaScript;
- the author's rulings on the kit and the chart library;
- what the amendment adds: each rebuild criterion's number;
- the platform legs' tests and times;
- the phase's cost, from the pull requests' **Measured** lines, against the estimate.
