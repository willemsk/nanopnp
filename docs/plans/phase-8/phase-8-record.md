# Phase 8 plan: the record

The amended text of [the Phase 8 plan](phase-8-the-workbench-rebuilt.md), quoted as it stood before each amendment
restated it to its current scope (§8.2.16 R4). Read it on demand; the plan states what holds now. A later amendment
appends a dated section below.

**Status: a record of replaced text, last added to on 26 December 2026 (RUL-8.19-1 to RUL-8.19-8); it states nothing that holds now.**

---

## Amended 5 December 2026 (RUL-P8.2-1 to RUL-P8.2-14)

Before the plan's pull request merged, the author ruled the kit of the rebuilt workbench, the project's own thin
platform in place of NiceGUI ([the record](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)).
The plan as planned on 4 December tried NiceGUI on thirteen marks. Its In brief opened:

> **What changes.** Phase 8 rebuilds the workbench, and starts by testing what the rebuild would stand on. One
> package builds the hardest screen the design asks for: a tree of results, a properties pane, and views that
> split and hold tabs, with a map of a hundred thousand cells, a line along a cut, the molecule viewer moved
> between panes and an outline's point dragged. It is built with today's kit and chart library and measured
> against thirteen pass marks fixed today: an accessibility audit, every action by keyboard alone, a state of its
> own in each browser tab, speed, exact values and the look. You see the result before anything else is planned.
> The screen is then thrown away; the scripts and the report stay. Phase 7 goes on beside it.
>
> **Cost.** One session, 5 to 10 agent hours and 6 to 9 times you act. A few Colab compute units for each run on
> a graphics card.
>
> **What could go wrong.** The kit could miss a mark; then a second package builds the
> same screen as a TypeScript application, measured the same way, and you choose. The chart library could be too
> slow on a large map; then the map is drawn another way and you choose. The graphics-card run could fail on
> login or drivers; the report says so and the software number decides.

Its question read:

> This plan answers one question: **do NiceGUI and Plotly carry the workbench's hardest view, accessibly and at a
> production size, before about fifteen packages are built on them?** Its gate is §8.1's, whose first clause is
> the trial. Phase 7 is in flight (WP7.12 to WP7.17 remain), and Phase 8 opens beside it with the trial alone
> (RUL-P8.1-2).

Its last line of *True of the codebase today* read:

> - **The pin has moved.** `uv.lock` holds NiceGUI 4.1.0, whose bundle holds plotly.js 4.2.0; the design document
>   names NiceGUI 3.18 and plotly.js 3.1.1.

Its *Design decisions* closed with:

> | The audit | axe-core, a keyboard script, a walk of each A and AA criterion | The first spike measured none (RUL-P8.1-6) |
> | A miss | Kit marks and chart marks judged apart, each with its alternative | Two rulings chose them (RUL-P8.1-7; ADR-004; WB-57) |

Its first convention read:

> - **JavaScript is a renderer's bridge and nothing else; a renderer is served unmodified, as separate files**
>   (ADR-004's NOTE; CON-09). **No request leaves the server's origin** (VER-78).

The WP8.01 entry read:

> ### WP8.01 — The kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-8)
>
> 1. **Its plan, before any build**, starts from [the round's survey](wp8.01-the-kits-trial.md), fixes each mark's
>    protocol and changes no number: the script, the states, the
>    counts, the list of keyboard actions (K3). It vets axe-core and Google's Colab command-line tool as
>    development tools, with the tool's price in compute units, and names the fixture: a run the library solved on
>    a mesh of at least 100,000 triangles, from example 07's 2WCD, whose default mesh has about 52,000; which
>    model, and its machine time, are registered there.
> 2. **The view**, in `spikes/wp8.01/`, on the locked NiceGUI: a tree of results, a properties pane and a view area
>    of Quasar's splitter and tabs (WB-33); a state per browser tab and an event bus in place of polling; the
>    field map, its contours, outline and mesh in Plotly, each drawing route Plotly offers measured (a 3D mesh seen
>    from above, a raster, contours), and the line along a cut. The layout assumes REV-273's proposals and rules
>    none.
> 3. **The probes**: Mol* moved between two slots; an outline's vertex dragged, stepped by the arrow keys and typed.
> 4. **The measures**, kept under `.claude/scripts/gui/`: the audit, the keyboard run, the frames, the response,
>    the two tabs, and the same run on a Colab T4, which records the renderer string.
> 5. **The report**, `docs/design/trial/report.md`: thirteen lines, each with its number, machine and renderer; the
>    criteria's table; what the build taught; the renders, published for the author's verdict (K8).
> 6. **After the author's ruling**: the view leaves the tree, its last commit named in the report; REV-284 and
>    REV-287 are fixed or ruled; the design document's renderer row and the knowledge base's note take the
>    versions measured; Appendix A's QR-16 row names the audit.
>
> No `VER-` or `VAL-` is proposed and no Tier 3 leg: the trial ships nothing.

The WP8.02 entry read:

> ### WP8.02 — The alternative, measured (provisional; on a miss alone; RUL-P8.1-7)
>
> On a kit mark's miss, the same view as a TypeScript application with React; on a chart mark's miss, the same map
> by another renderer inside NiceGUI, vtk.js or the workbench's own canvas. Each is measured by WP8.01's scripts,
> and the author rules. It waits on WP8.01's report; with every mark passed it is not built.

The foundations' provisional entry read:

> - **The workbench's foundations**: the survey's steps, a state and a link bus per browser client, view hosts with
>   Plotly, one form, the workspace, the views moved suite by suite, the style in the shared parts.

Open decisions 3, 4 and 7 read:

> | 3 | The marks: smoothness, the audit, a miss, the table | **Settled**: RUL-P8.1-5 to RUL-P8.1-8 |
> | 4 | The sequence | **Settled**: one trial package (RUL-P8.1-9) |
> | 7 | The kit, on a kit mark's miss; the chart library, on a chart mark's; whether trame is measured | The author, on WP8.01's report and WP8.02's |

*The pass marks* held thirteen marks. Twelve keep their numbers and their passing clauses; K5's idle clause and
K8 read:

> | K5 | A state per tab | Two tabs hold different selections and shown runs, each kept over a reload; an idle page receives only the kit's heartbeat for 10 s | The survey's seam 4 | Passes |
> | K8 | The look | Built at `tokens.css` in both themes and densities; no file of NiceGUI, Quasar or Plotly modified; JavaScript in a renderer's bridge alone; and the author's verdict that the kit does not limit the design | ADR-004's NOTE; CON-09; BC13 | The author's |

P1's passing clause read "Moved between two slots, its scene is built once". Its *On a miss* read:

> **On a miss.** A K mark: WP8.02 builds the TypeScript application, and the author rules ADR-004's NOTE. A C mark:
> WP8.02 draws the map by another renderer, and the author rules WB-57. P1: Mol* keeps a fixed pane in the
> workspace's design. P2: the outline editor keeps its canvas, and the author rules WB-57's reach. No number is
> argued again once it is known; a mark is changed only by a ruling before a run.

Its predictions for K1, K3 and K7 read "Faults in the kit's tree and splitter, fixed through its options", "The
canvas actions need paths the trial writes" and "50 to 100 ms; the spike's front end took 26 ms"; P1's read
"Unknown".

## Amended 6 December 2026 (RUL-P8.3-1 to RUL-P8.3-7)

After the trial's two packages, the author's ruling on its misses (RUL-8.02-3) and Phase 7's close, the author
ruled how the rebuild runs ([the record](../../../specification/history/phase-8.3-the-rebuild-planned.md)), and
the plan's provisional list became WP8.03 to WP8.19. The plan as amended on 5 December planned the trial alone.
Its title read:

> # Phase 8 (The workbench rebuilt): the kit the author ruled, tried on its hardest view before anything is built on it

Its status read:

> **Status: in progress. Delivered: WP8.01, WP8.02. Amended on 5 December 2026 for the author's ruling on the kit.
> WP8.01, the kit's trial, was planned in full; WP8.02, which C2's and K4's misses call for, was planned on 6 December
> (RUL-8.02-1, RUL-8.02-2); the rest provisional, for a later `/np-plan amend 8`. Written
> by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9; RUL-P8.2-1 to RUL-P8.2-14).
> Release: v0.9 (`v0.9.0`).**

Its In brief read:

> **What changes.** You chose a new foundation for the rebuilt workbench: a thin platform of our own, in which
> every view is a plugin that an installed workbench loads without being rebuilt. Phase 8 starts by trying it on
> the hardest screen the design asks for: a tree of results, a properties pane, and views that split and hold
> tabs, with a map of a hundred thousand cells, a line along a cut, the molecule viewer moved between panes and an
> outline's point dragged. Seventeen pass marks are fixed before any run: accessibility, the keyboard alone, a
> state for each browser tab, plugins added and refused safely, speed, exact values and the look. You see the
> result before anything else is planned. The screen is thrown away; the scripts, the report and the
> written plugin interface stay. Today's workbench keeps shipping, and Phase 7 goes on beside it.
>
> **Cost.** One session, 5 to 10 agent hours and 6 to 9 times you act; a few Colab compute units a run.
>
> **What could go wrong.** The dock or the plugin loader could miss a mark; then its alternative is measured and you choose.
> The chart library could be slow on a large map; then the map is drawn another way and you choose. The
> graphics-card run could fail; the software number then decides. No person tries it with a screen reader.
>
> **Your call.** Will you log the Colab tool in to your Google account when the trial's plan says how?
> *Recommendation:* yes; it replaces a run on your own machine. At the trial's pull request: does the kit limit
> the design? *Recommendation:* judge on its pictures.

Its question read:

> This plan answers one question: **does the kit the author ruled carry the workbench's hardest view, accessibly
> and at a production size, before about fifteen packages are built on it?** The spikes showed it on a small
> screen with made-up data: no molecule viewer, no dragged outline, no map of 100,000 triangles, no graphics card.
> The gate is §8.1's. Phase 8 runs beside Phase 7, with the trial alone (RUL-P8.1-2).

Its *True of the codebase today* and the two paragraphs after it read:

> True of the codebase today:
>
> - **Every browser tab shares one state**: `gui/web/server.py` `build_app` makes one `Shell` for the server.
> - **The view region is four fixed hosts**, `gui/web/frame.py` `Views`; none splits or holds tabs.
> - **Changes travel by polling**, on timers of 1 s (`tools.py`) and 0.5 s (`frame.py` `watch_queue`).
> - **Plotly draws nothing**: `analysis.py` `field_map` rasters a field on 250,000 cells through
>   `post.fields.field_grid`; a canvas, uPlot and `webgui` draw the rest.
> - **No audit exists**: `.claude/scripts/gui/shoot.cjs` measures contrast and target size; three tests press keys.
> - **No front end is built**: no `package.json`, no Node step in the gate or CI; today's shell is about 18,400
>   lines of Python on NiceGUI 4.1.0, with 1,700 of JavaScript by hand.
>
> Risks: none is retired. The kit adds RSK-20, Lumino's three or four maintainers (RUL-P8.2-10).
>
> Excluded, to the later `/np-plan amend 8` (RUL-P8.1-1, RUL-P8.1-2): every provisional package below. Not built before the author asks (RUL-P8.2-5 to
> RUL-P8.2-7): the interface published to third parties, a remote or shared server, views in notebooks, a desktop
> application, 3D views.

Its *Design decisions* read:

> | Decision | Choice | Why |
> |---|---|---|
> | When | Now, a second stream; nothing shipped before Phase 7 closes | RUL-P8.1-2 |
> | The kit | The project's own thin platform: a React shell, React Aria's controls, Lumino's dock and commands, a loader of its own | A solid upstream first (RUL-P8.2-2, RUL-P8.2-3, RUL-P8.2-10) |
> | Plugins | Every view a plugin loaded at run time, written with any tools | RUL-P8.2-4, RUL-P8.2-5 |
> | The hardest view | The results workspace, with three probes | RUL-P8.1-3; RUL-P8.2-13 |
> | The trial's code | Thrown away, built from the second spike's; scripts, report and interface kept | RUL-P8.1-4; RUL-P8.2-11 |
> | Smoothness | Software gates; a Colab T4 too where the run proves the card | RUL-P8.1-5 |
> | The audit | axe-core, a keyboard script, a walk of the criteria, the dock's structure; no person's pass | RUL-P8.1-6; RUL-P8.2-14 |
> | A repair; a miss | A library's own options, else a patch sent upstream; each part its own alternative | RUL-P8.2-9; RUL-P8.2-12 |

Its *Work packages* read, the delivered entries with what was live then and the rest by scope alone:

> WP8.01 is carried (`/np-carry wp 8.01`), takes the next alpha of the open series (§8.4.1) and needs nothing
> unmerged from Phase 7's stream.
>
> ### WP8.01 — delivered
>
> | Package | Live |
> |---|---|
> | [WP8.01](wp8.01-the-kits-trial.md), the kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-6; RUL-P8.2-9 to RUL-P8.2-13; RUL-8.01-1, RUL-8.01-2), 5 December 2026 | [The report](../../design/trial/report.md): fifteen marks pass, K8 on the author's verdict ([the record](../../design/reviews/2026-12-05-trial.md)); C2 misses on the zoom (RUL-P8.2-12: WP8.02 and WB-57); K4 misses on `mesh3d` alone, as the author ruled, its fix with WP8.02 (REV-8.01-2). REV-284 and REV-287 fixed. The measures stay in `.claude/scripts/gui/`; [the plugin interface](../../design/trial/plugin-interface.md) as built; the trial's screen left the tree, its last commit `2da6e04d`. The verdict's change note is REV-273's points 5 and 6, for the tree's design round. A frozen page for the author is named within the artifact host's limits (REV-8.01-1) |
>
> ### WP8.02 — delivered
>
> | Package | Live |
> |---|---|
> | [WP8.02](wp8.02-the-alternative-measured.md), the alternative measured (QR-16; RUL-P8.2-12; RUL-8.02-1, RUL-8.02-2; REV-8.01-1, REV-8.01-2), 6 December 2026 | [The report](../../design/trial/map-report.md): the map drawn by `canvas`, a canvas of the project's own, and `vtk`, vtk.js, beside Plotly's three. In the container both new routes meet every mark; on the T4 no route meets C2's 33 ms line, the drag meeting it on `canvas` and `vtk` alone, and the zoom's 47 ms may be a wheel step's floor. The walk: 29 pass, 1 not applicable on each new route. The frozen names fit the host (REV-8.01-1). Item 10 runs at the ship: the author rules WB-57 and K4's route (REV-8.01-2), then `spikes/wp8.02/` leaves the tree |
>
> ### Provisional, for `/np-plan amend 8`
>
> Each waits on the author's verdict and on Phase 7's close; the amendment numbers, orders and estimates them and
> registers their criteria.
>
> - **The workbench's foundations**: the shell, the loader and the versioned interface a plugin is handed; the
>   dock and the commands; a state and a link bus per browser tab; the server's interface to the page over the
>   view-models (VER-60); the front end's build in the gate and CI, shipped prebuilt (CON-07); one form; the style.
> - **Each suite moved into a plugin**, and today's shell removed with its browser tests.
> - **The tree of results**, with the results file, after its design round. **The structure's layers.**
> - **The performance package. The polish pass. The guided route**, with the full guide. **The composer's tool.**
>
> ### The close (provisional; last)
>
> It resolves or carries each open decision, runs the end-of-phase numbers again, writes the report and sets the
> release; its pull request is a draft until three platforms pass (RUL-P7.1-5). `/np-ship phase 8` ships it.

Its *Open decisions* read:

> | # | Decision | Owner and status |
> |---|---|---|
> | 1 | The plan's reach and time; the view; the trial's code; the audit; the sequence | **Settled by the author, 4 and 5 December 2026** (RUL-P8.1-1 to RUL-P8.1-6, RUL-P8.1-9; RUL-P8.2-11, RUL-P8.2-14) |
> | 2 | The kit, and what it must carry | **Settled, 4 December 2026**: the thin platform, of plugins loaded at run time (RUL-P8.2-1 to RUL-P8.2-10) |
> | 3 | The marks; a miss | **Settled, 5 December 2026** (RUL-P8.2-12, RUL-P8.2-13) |
> | 4 | Each mark's protocol; the fixture; each package's vetting and pin | **Settled, 5 December 2026**, by [WP8.01's plan](wp8.01-the-kits-trial.md) |
> | 5 | Whether a session can log in to Colab as the author, and the card is used | WP8.01, by trying; a failure is carried with REV-258 |
> | 6 | The dock, the loader's host or the chart library, on that part's miss | The author, on WP8.01's report and WP8.02's |
> | 7 | Every later package, its estimate and criteria; the plugin interface's status at v0.9; whether today's shell leaves suite by suite or at once; where the built front end is kept | The later `/np-plan amend 8`, after the verdict and Phase 7's close |
> | 8 | REV-273's four points | The author, at the tree's design round (AX2) |

Its *What the author supplies* read:

> | Item | Needed by | If it does not arrive |
> |---|---|---|
> | A Google login file for the Colab tool, stored as the sessions' secret `NANOPNP_COLAB_ADC` (RUL-8.01-1) | WP8.01's measures | The software mark gates alone; the card's measure is carried (REV-258) |
> | The verdict on the trial's renders and its page to try (RUL-8.01-2) | WP8.01's pull request | The package waits (BC13) |
> | The ruling on a miss | After WP8.02 | The rebuild is not planned |
> | Merges; verdicts at each design round (AJ8) | Each package | It waits |

Its *Verification* opened, before the table of the pass marks, which moved unchanged, with its *On a miss*, to
[the trial's marks](../../design/trial/marks.md):

> WP8.01 and WP8.02 ship nothing and add no test, `VER-`, `VAL-` or Tier 3 leg (N1): the kept scripts measure the
> marks, and the gate passes unchanged.

Its completion criteria read:

> **The phase is complete when** (§8.1's gate):
>
> 1. **Each of the seventeen marks is reported**, with its number, machine and renderer (WP8.01).
> 2. **On a miss, the alternative is measured the same way and the author has ruled** (WP8.02).
> 3. **The author has seen the result before a rebuild package is planned** (BC13), and Phase 7 has closed.
> 4. **The trial's view has left the tree**; its scripts, report and written interface stay (RUL-P8.2-11).
> 5. **The rebuild's criteria**, §8.1's remaining clauses, are registered by the amendment, each with its test,
>    tolerance and fallback.
> 6. **Tiers 1 and 2 pass on Linux, macOS and Windows** on the close's own run (AY4).

Its *End-of-phase report* read:

> The close fills it from the trial's report, each number run again on its own tree by the kept scripts:
>
> - the seventeen marks, each with its number, machine and renderer string, and WP8.02's if it ran;
> - the criteria's table: passes, fails and not applicable, and each repair, by option or by patch;
> - the drawing route chosen for a field map, with each route's first draw and frame times;
> - whether the Colab route worked, its compute units a run, and the card's numbers;
> - the versions measured: React, React Aria Components, Lumino, plotly.js, Mol*, vtk.js, Chromium;
> - the trial's hand-written lines, the host's, each plugin's and the server's, and each built size;
> - the author's verdict on the trial, and a ruling on a miss;
> - what the amendment adds: each rebuild criterion's number;
> - the platform legs' tests and times;
> - the phase's cost, from the pull requests' **Measured** lines, against the estimate.

## Amended 6 December 2026 (RUL-8.04-1)

With `/np-plan wp 8.04`, the author ruled that today's workbench is not the reference for the rebuild's look and
that a comparison digest asks whether the new screen is good
([the record](../../../specification/history/wp8.04-the-frame.md)). The plan's *Design decisions* had no row on
the look's reference, and its row on a moved suite's verdict read:

> | A moved suite's verdict | A comparison digest, the new screen beside today's; no prototype round | RUL-P8.3-5 |

*The suites moved* opened:

> Each moves one suite's tools into a plugin over its view-models, fixes the review items named, and ends with
> the author's comparison digest (RUL-P8.3-5). A design wish from a digest is a review item for WP8.16. Until
> WP8.13 a library change that moves a screen is made in both shells.

## Amended 13 December 2026 (RUL-8.11-1)

With `/np-plan wp 8.11`, the author ruled that a project's comparisons move into the results file when its results
are first opened, so that today's workbench keeps its Comparison screen, the comparison item and `Project.runs`'
three comparison methods until it leaves ([the record](../../../specification/history/wp8.11-the-results-file.md)).
WP8.13's entry read:

> - **WP8.13 — Today's workbench leaves** (VER-78; RUL-P8.3-1). The list of what it does, each line present or
>   dropped by the author's ruling; then NiceGUI, uPlot, `webgui`, the canvas and `--classic` leave with their
>   tests, and VER-78 is restated.

## Amended 13 December 2026 (RUL-P8.4-1 to RUL-P8.4-13)

With `/np-plan amend 8`, the author ruled how the audit of the rebuilt workbench of 13 December 2026
([the audit](../../design/reviews/2026-12-13-workbench-audit.md)) is folded into the phase: every finding inside
v1's scope, with the plugin interface opened, undo and redo, and a Python console and notebooks, in ten new packages
built among the eight left ([the record](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
[the ledger](audit-ledger.md)). The plan as amended on 6 December, and at the plans of WP8.04 and WP8.11, planned
sixteen packages and the close.

Its status read:

> **Status: in progress. Delivered: WP8.01 to WP8.11. Amended on 6 December 2026 to plan the rebuild, after
> the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
> delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Written by Fable 5.2 at high effort
> (RUL-P8.1-1 to RUL-P8.1-9; RUL-P8.2-1 to RUL-P8.2-14).
> Release: v0.9 (`v0.9.0`).**

Its In brief read:

> **What changes.** The trial is done: the new foundation carried the hardest screen, and you chose how maps are
> drawn. The workbench is now rebuilt on it in sixteen steps. Three lay the foundations: the build and the plugin
> loader, the frame every suite sits in, and the shared views for maps, plots and the molecule. Five move the
> suites, each fixing its screens' known faults. Then come the results file, the tree of
> results, the removal of today's workbench, the structure's layers, speed, an audit of the whole, the guided
> route with the full guide, and the composer's tool. From the frame's step the workbench command opens the new
> one, growing suite by suite; today's stays one flag away until removed. The workbench then installs
> from a release's ready-made package, not the source. Others can write plugins from a guide page.
>
> **Cost.** About 20 sessions, 70 to 130 agent hours and about 130 times you act: three design rounds, a verdict
> on each step's new screens, beside the old ones for a suite, and the merges. A user who installs from the
> source needs a build tool for the new workbench.
>
> **What could go wrong.** For about nine steps the default workbench lacks suites; the flag opens the complete
> one. A ruling at the tree's round could rework the frame. Outside plugins break while the interface settles;
> each is refused by name. The zoom on a graphics card may be unmeasurable by this test; the report says so.
>
> **Your call.** Will you merge this plan, so the first step can be planned? *Recommendation:* yes, as reviewed;
> each later step stays yours to change.

The last paragraph of its *Context* read:

> Risks: RSK-20, Lumino's maintainers, stays open; QR-13 and the close's audit hold RSK-15. Excluded: a remote or
> shared server, views in notebooks, a desktop application, a 3D case and a stable plugin interface, each when the
> author asks (RUL-P8.2-5 to RUL-P8.2-7; RUL-P8.3-6); the mutator, the sketcher and the analyte's forces, Phases 9
> to 11.

*Work packages* opened:

> Each is carried (`/np-carry wp <n>`), takes `v0.9.0-alpha.N` in merge order and is built in this order.

Its entries from WP8.12 to WP8.18 read:

> ### The results, and today's shell
>
> - **WP8.12 — The tree of results** (FR-32; WB-54 to WB-63; REV-267, REV-268, REV-273's point 1, REV-275's
>   point 2, REV-7.18-1). Opens with its design round; then Analysis as a plugin.
> - **WP8.13 — Today's workbench leaves** (VER-78; RUL-P8.3-1; RUL-8.11-1). The list of what it does, each line
>   present or dropped by the author's ruling; then NiceGUI, uPlot, `webgui`, the canvas and `--classic` leave with
>   their tests, the comparison item and `Project.runs`' three comparison methods with them, and VER-78 is restated.
>
> ### Phase 5's residuals, and the composer
>
> - **WP8.14 — The structure's layers** (WB-49; REV-240's variation view, REV-243, REV-265, REV-274's points 1
>   and 3).
> - **WP8.15 — The performance package** (WB-23; REV-258; RUL-P8.3-7). The speed marks on every (r, z) view; the
>   server's cold reads; on the T4, the control, then the map and the charge map's redraw.
> - **WP8.16 — The audit and polish** (QR-16; WB-52; REV-269, REV-274's point 5). The audit marks on the whole
>   workbench; the wording; the digests' wishes.
> - **WP8.17 — The guided route and the full guide** (FR-36; REV-240's safeguards, REV-241's PQR, REV-242's
>   points 1 and 2, REV-249; AW3).
> - **WP8.18 — The composer's tool** (FR-40; S3; BC6). Opens with its design round; the library's side first,
>   with its Tier 1 test.

The WP8.19 entry ended:

> (RUL-P7.1-5). `/np-ship phase 8` ships it, and its merge takes `v0.9.0`.

*What the author supplies* had this row on the digests:

> | A verdict on each package's digest of its screens (§8.4.4), a suite's beside today's (RUL-P8.3-5) | WP8.04 to WP8.10, WP8.12, WP8.14, WP8.16 to WP8.18 | The package waits |

## Amended 14 December 2026 (RUL-8.21-1 to RUL-8.21-3)

With `/np-plan wp 8.21`, the author ruled that a drag across a plot draws a zoom box, that a map's colour scale is
set in the properties pane, and that each view copies and saves what it has content for, a plot also as SVG
([the record](../../../specification/history/wp8.21-the-shared-views-second-pass.md)). WP8.21's entry read:

> - **WP8.21 — The shared views' second pass** (WB-26, WB-85, WB-105, WB-106; REV-8.06-2, REV-8.07-1; QR-13; C3;
>   RUL-P8.4-7, RUL-P8.4-8). `views:map`: the value under the pointer and a ruler's Δr, Δz and distance, each read
>   from the server; the palette, the range and a log or symmetric-log scale on every layer (REV-8.07-1); a pan by the
>   middle button; a legend as wide as its text; *Move* (WB-105); the probe's `clear` write sent when a probe is
>   cleared. `views:plot`: zoom, pan and reset, drawn for approval and built (WB-85; REV-8.06-2), a legend entry that
>   hides or isolates its series, and a test that pins its redraw on a change of theme. `views:table`: sorting, tabular
>   figures, the scroll kept over a read, sub-header rows (WB-106).
>   `views:molecule`: the camera kept through a look change, *Front*, *Top (cis)*, *Bottom (trans)*, *Orthographic*
>   and *Focus picked*, its switches in one strip, an empty state that says what to load. Every view: an empty strip
>   hidden; two maps' or two molecules' cameras linked on request; *Copy CSV*, *Copy LaTeX* and *Save PNG* on its strip.
>   C3 extends to a hover value; criterion 16's camera.

The plan's criterion 8 read:

> 8. **Every number shown is the library's**: a probe, a cut and a table's value equal its read within 10⁻¹²
>    (C3), by `exact.py`, a probe's check that WP8.05 extends to a cut and a table, at each package that shows
>    one; QR-13 by review.

## Amended 15 December 2026 (RUL-8.22-1 to RUL-8.22-5)

With `/np-plan wp 8.22`, the author ruled that undo reaches every value a tool holds before it is saved, that the
workbench asks first only where undo cannot bring an action back, and that an undo says what it undid, with a link;
at the plan's review, that an input file an undone write copied in stays and that a setting is no edit
([the record](../../../specification/history/wp8.22-undo-and-redo.md)). WP8.22's entry read:

> - **WP8.22 — Undo and redo** (WB-107; RUL-P8.4-3). One history per project in the server's memory, over every
>   served write, an item's creation, rename and deletion, and an outline's edit, Meso's own history merged into it;
>   Ctrl+Z and Ctrl+Shift+Z outside a text box, the Edit menu and the palette; a reset with no dialog; an undone value
>   marks its builds stale. Criterion 17.

The plan's criterion 17 read:

> 17. **Undo restores**: an undone edit restores a project's files byte for byte, and a redone one restores the edit,
>     Tier 1 (WP8.22). Predicted: passes.

## Amended 16 December 2026 (RUL-8.12-7 to RUL-8.12-11)

After WP8.12's measures, the author pulled four pieces into the package before its records: an editable number cell
in `views:table`, so that a probe's row edits its r and z (REV-8.12-2); a moved or exported project's run reading
the inputs copied into it (REV-8.12-1); a comparison redrawn as its view is chosen; and a picked point that says the
run it shows. A fifth, each write of the tree named as its own undo step, stays REV-8.12-3
([the record](../../../specification/history/wp8.12-the-tree-of-results.md)). WP8.12's entry read:

> - **WP8.12 — The tree of results** (FR-32; WB-54 to WB-63, WB-103; REV-267, REV-268, REV-273's point 1, REV-275's
>   point 2, REV-7.18-1, REV-8.09-1; RUL-P8.4-4). Opens with its design round, the audit's Wireframe B and its
>   grouping of *Data* among the boards; then Analysis as a plugin: *Data* grouped by the shown run, the project's runs
>   and sweeps, comparisons and revolutions (REV-273's point 1, at the round); a plot group for every output a run
>   registers (WB-62); arrows, and the revolution with a quarter cut away (WB-56); axial and radial cuts; a sweep
>   scrubber on a locked scale; a comparison mirrored, side by side or as a difference, named by what differs (WB-63);
>   a current–voltage plot that never joins unrelated runs into one line. A folded results tree hides (WB-103).

## Amended 16 December 2026 (RUL-8.12-12 to RUL-8.12-16)

At WP8.12's ship, the author pulled four of its review items into the package before its merge: an exported
project's sweep members (REV-8.12-5), the id `shown` reserved (REV-8.12-6), each undo step named by its write
(REV-8.12-3, superseding RUL-8.12-11) and REV-8.12-4's minus and ion labels; REV-8.12-7 stays a package of its own
([the record](../../../specification/history/wp8.12-the-tree-of-results.md)). The entry had been marked delivered by
the ship's records, and goes back in flight for items 20 to 26. WP8.12's entry read:

> - **WP8.12 — The tree of results** (FR-32; WB-54 to WB-63, WB-103; REV-267, REV-268, REV-273's point 1, REV-275's
>   point 2, REV-7.18-1, REV-8.09-1; RUL-P8.4-4). Opens with its design round, the audit's Wireframe B and its
>   grouping of *Data* among the boards; then Analysis as a plugin: *Data* grouped by the shown run, the project's runs
>   and sweeps, comparisons and revolutions (REV-273's point 1, at the round); a plot group for every output a run
>   registers (WB-62); arrows, and the revolution with a quarter cut away (WB-56); axial and radial cuts; a sweep
>   scrubber on a locked scale; a comparison mirrored, side by side or as a difference, named by what differs (WB-63);
>   a current–voltage plot that never joins unrelated runs into one line. A folded results tree hides (WB-103).
>   Pulled in after its measures (RUL-8.12-7 to RUL-8.12-10): a probe's r and z edited in its row of *Probes*
>   (REV-8.12-2), a moved or exported project's run reading the inputs copied into it (REV-8.12-1), a comparison
>   redrawn as its view is chosen, and a picked point that says the run it shows.

## Amended 16 December 2026 (RUL-8.13-1, RUL-8.13-2)

At WP8.13's plan, the author kept the two things of today's Settings that the rebuilt workbench lacked, a user's own
colour themes and the store's size with its two clean-ups, each built in WP8.13
([the record](../../../specification/history/wp8.13-todays-workbench-leaves.md)). WP8.13's entry read:

> - **WP8.13 — Today's workbench leaves** (VER-78; RUL-P8.3-1; RUL-8.11-1). The list of what it does, each line
>   present or dropped by the author's ruling; then NiceGUI, uPlot, `webgui`, the canvas and `--classic` leave with
>   their tests, the comparison item and `Project.runs`' three comparison methods with them, and VER-78 is restated.

## Amended 17 December 2026 (RUL-P8.5-1 to RUL-P8.5-4)

After chore PR #893 researched the GUI tests' slowness and flakiness, the author added WP8.30, the GUI tests made
fast and steady, after WP8.23 and one package at a time
([the record](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)). No package entry
was amended; the plan's status line and its order of packages read:

> **Status: in progress. Delivered: WP8.01 to WP8.13 and WP8.20 to WP8.22. Amended on 6 December 2026 to plan the rebuild, after
> the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
> delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release
> (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Amended on 13 December 2026
> to fold in the workbench audit (RUL-P8.4-1 to RUL-P8.4-13), and at its review (RUL-P8.4-14 to RUL-P8.4-17):
> WP8.20 to WP8.29 added, WP8.12 and WP8.14 to WP8.18 amended, the phase plan's cap waived for this plan, by Opus
> 5.5 at `xhigh` effort. Amended on 16 December 2026 at WP8.12's measures for four pieces pulled into it
> (RUL-8.12-7 to RUL-8.12-10), and at its ship for four of its review items (RUL-8.12-12 to RUL-8.12-15); at WP8.13's plan for the two
> things of today's Settings it keeps (RUL-8.13-1, RUL-8.13-2). Written by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9;
> RUL-P8.2-1 to RUL-P8.2-14). Release: v0.9 (`v0.9.0`).**

> Each is carried (`/np-carry wp <n>`) and takes `v0.9.0-alpha.N` in merge order. They are built in the order of the
> sections below (RUL-P8.4-11): WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.24, WP8.25, WP8.14, WP8.26 to
> WP8.29, WP8.15 to WP8.18, and WP8.19 last; the packages added on 13 December keep the numbers from WP8.20 on. Every
> finding of the audit has its line in [the ledger](audit-ledger.md), which its package ticks and the close walks
> (criterion 14). A package that builds a screen ends with its digest (§8.4.4).

## Amended 17 December 2026 (RUL-8.30-1, RUL-8.30-2)

At WP8.30's plan the author ruled that the page's test hook counts its requests in flight and that the browser's
download is cached only where that is measured to pay
([the record](../../../specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md)). The plan's status line
read:

> **Status: in progress. Delivered: WP8.01 to WP8.13 and WP8.20 to WP8.23. Amended on 6 December 2026 to plan the rebuild, after
> the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
> delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release
> (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Amended on 13 December 2026
> to fold in the workbench audit (RUL-P8.4-1 to RUL-P8.4-13), and at its review (RUL-P8.4-14 to RUL-P8.4-17):
> WP8.20 to WP8.29 added, WP8.12 and WP8.14 to WP8.18 amended, the phase plan's cap waived for this plan, by Opus
> 5.5 at `xhigh` effort. Amended on 16 December 2026 at WP8.12's measures for four pieces pulled into it
> (RUL-8.12-7 to RUL-8.12-10), and at its ship for four of its review items (RUL-8.12-12 to RUL-8.12-15); at WP8.13's plan for the two
> things of today's Settings it keeps (RUL-8.13-1, RUL-8.13-2). Amended on 17 December 2026 to add WP8.30, the workbench's tests made fast and steady, after WP8.23
> (RUL-P8.5-1 to RUL-P8.5-4), by Opus 5.5 at high effort. Written by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9;
> RUL-P8.2-1 to RUL-P8.2-14). Release: v0.9 (`v0.9.0`).**

WP8.30's entry read:

> - **WP8.30 — The GUI tests made fast and steady** (CON-13; VER-78; §7.6; RUL-P8.5-1 to RUL-P8.5-4). After WP8.23
>   merges, so that its new tests are converted with the rest. Measured first: the pull request's Tier 1 shard, which
>   runs the browser tests, by its `tests (tier1)` time in the step summary, the median of three runs, with `--durations=30` added to every CI test job. Then one Chromium per test worker with
>   a fresh context per test, and one `nanopnp gui` server per state per worker, each test resetting the state it reads;
>   every `time.sleep`, `wait_for_timeout` and read-then-assert in the GUI tests replaced by a wait on a condition or an
>   `expect(...)` assertion, the idle test on Playwright's fake clock; `--dist worksteal` and `test_gui_frame.py` split;
>   solved fixture projects shared across files under a lock, and the Playwright browser download cached in CI;
>   `process_alive` reading a macOS zombie as ended (`knowledge/07-software-stack/`, *A zombie child reads as alive
>   on macOS*). Ruff's TID251 and a guard test then refuse a fixed wait in the GUI tests, and *Determinism and speed*
>   in `.claude/rules/tests.md` names them. Measured last: the same median, recorded against the first. No screen
>   changes, so no digest. Criterion 21.

## Amended 17 December 2026 (RUL-8.30-3 to RUL-8.30-8)

At WP8.30's build, after its item 12, the author folded the tests' reorganisation into it, its plan over its limits:
the browser tests a suite of their own, folders for Tiers 1 and 2 that mirror the library, and pytest-playwright; and
ruled its macOS check retried at its end and owed if no runner takes it. Windows and macOS move from each push to
`main` to the nightly run by a chore (RUL-8.30-7), which amends no package entry
([the record](../../../specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md)). The plan's status line
read:

> **Status: in progress. Delivered: WP8.01 to WP8.13 and WP8.20 to WP8.23. Amended on 6 December 2026 to plan the rebuild, after
> the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
> delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release
> (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Amended on 13 December 2026
> to fold in the workbench audit (RUL-P8.4-1 to RUL-P8.4-13), and at its review (RUL-P8.4-14 to RUL-P8.4-17):
> WP8.20 to WP8.29 added, WP8.12 and WP8.14 to WP8.18 amended, the phase plan's cap waived for this plan, by Opus
> 5.5 at `xhigh` effort. Amended on 16 December 2026 at WP8.12's measures for four pieces pulled into it
> (RUL-8.12-7 to RUL-8.12-10), and at its ship for four of its review items (RUL-8.12-12 to RUL-8.12-15); at WP8.13's plan for the two
> things of today's Settings it keeps (RUL-8.13-1, RUL-8.13-2). Amended on 17 December 2026 to add WP8.30, the workbench's tests made fast and steady, after WP8.23
> (RUL-P8.5-1 to RUL-P8.5-4), by Opus 5.5 at high effort, and at WP8.30's plan for the browser's cache and the
> page's count of requests (RUL-8.30-1, RUL-8.30-2). Written by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9;
> RUL-P8.2-1 to RUL-P8.2-14). Release: v0.9 (`v0.9.0`).**

WP8.30's entry read:

> - **WP8.30 — The GUI tests made fast and steady** (CON-13; VER-78; §7.6; RUL-P8.5-1 to RUL-P8.5-4; RUL-8.30-1,
>   RUL-8.30-2). After WP8.23
>   merges, so that its new tests are converted with the rest. Measured first: the pull request's Tier 1 shard, which
>   runs the browser tests, by its `tests (tier1)` time in the step summary, the median of three runs, with `--durations=30` added to every CI test job. Then one Chromium per test worker with
>   a fresh context per test, and one `nanopnp gui` server per state per worker, each test resetting the state it reads;
>   every `time.sleep`, `wait_for_timeout` and read-then-assert in the GUI tests replaced by a wait on a condition or an
>   `expect(...)` assertion, the idle test on Playwright's fake clock; `--dist worksteal` and `test_gui_frame.py` split;
>   solved fixture projects shared across files under a lock, and the Playwright browser download cached in CI, kept
>   only where its step's median falls by 5 s or more (RUL-8.30-2); the page's test hook counting its requests in
>   flight (RUL-8.30-1);
>   `process_alive` reading a macOS zombie as ended (`knowledge/07-software-stack/`, *A zombie child reads as alive
>   on macOS*). Ruff's TID251 and a guard test then refuse a fixed wait in the GUI tests, and *Determinism and speed*
>   in `.claude/rules/tests.md` names them. Measured last: the same median, recorded against the first. No screen
>   changes, so no digest. Criterion 21.

Criterion 21 read:

> 21. **The GUI tests wait on conditions and run steadily** (RUL-P8.5-3, RUL-P8.5-4): no `time.sleep`,
>     `wait_for_timeout` or `networkidle` in `tests/tier1/test_gui_*.py` or the GUI test helpers, refused by ruff's
>     TID251 and a guard test, a `noqa` with its reason the only exception; and the pull request's CI passing on five
>     consecutive runs of one head, with no rerun of a failing test (WP8.30). The Tier 1 shard's `tests (tier1)` time in
>     the step summary, the median of three runs before and after, is recorded in WP8.30's plan and gates nothing. Predicted: both pass;
>     14 to 17 min before, 10 to 12 min after. A run that fails is a flake to fix in the package, never a rerun.

WP8.30's verification row read:

> | WP8.30 | 1 | The guard test, reading `tests/tier1/test_gui_*.py` and `tests/tier1/gui_*.py` from the source tree, refuses a fixed wait; the five steady runs are read from the pull request's checks on one head and recorded in WP8.30's plan, not a test (criterion 21) |

---
## Amended 18 December 2026 (RUL-8.24-1 to RUL-8.24-3)

At WP8.24's plan the author ruled the package one, the current through a section offered between the membrane's
faces alone, and a saved figure drawn by the plotting library
([the record](../../../specification/history/wp8.24-the-results-extended.md)). WP8.24's entry read:

> - **WP8.24 — The results extended** (FR-28, FR-32, FR-44; WB-56; BC11; RUL-P8.4-1). Library first, each number with
>   its Tier 1 test (criterion 18): streamlines of a flow field, integrated by RK4 and sent as lines with arrowheads; a
>   cut between two points; averages and integrals over a cross-section, the current through it by the indicator form
>   with its band at the section (NUM-24), never a cross-section integral of the CG flux (FR-23); sets of
>   runs overlaid on a cut or a sweep's plot; the relative difference beside the absolute and the mirrored; a strip of
>   the quantities' differences; experimental datasets in `results.yaml`, a CSV's columns mapped with their units and
>   error bars, and their residuals. Then their screens, and the export: a figure as SVG, PDF or PNG at 300 or 600 dpi,
>   on white at a journal's 85 or 175 mm, with the manifest's hashes; the data as CSV, NPZ or VTU. Each new key of
>   `results.yaml` has its default (RUL-8.11-1's rule for the file).

Criterion 18's second mark read:

> the current through every
>     cross-section, by the indicator form with its band there (NUM-24), equal to the run's within the tolerance of the
>     library's conservation check (WP8.24);

## Amended 18 December 2026 (RUL-8.25-1 to RUL-8.25-3)

At WP8.25's plan the author ruled the script of *Copy Python* short and named by its plot, the two actions offered by
Analysis's plots alone, and the console IPython's prompt where it is installed
([the record](../../../specification/history/wp8.25-python-beside-the-workbench.md)). WP8.25's entry read:

> - **WP8.25 — Python beside the workbench** (WB-10, WB-108; ADR-004's NOTE; CON-09; RUL-P8.4-1). *Copy Python*, a
>   `nanopnp.api` script that reproduces the shown view; *Open in Marimo*, a reactive notebook in the project's
>   `notebooks/` bound to its project, study and run, Marimo an optional extra, vetted and pinned; a watcher that
>   publishes a changed file's topics; a console docked in the bottom panel through WP8.23's tabs. The console's and a
>   notebook's code run in processes of their own and change a project only through `nanopnp.api`. Criterion 20.

Decision 11's row read "Each package's plan: WP8.14, WP8.29, WP8.25 and WP8.24" for the console's process, its limits
and Marimo's pin, and the tests' row for WP8.25 named criterion 20 with no `VER-`.

## Amended 20 December 2026 (RUL-8.14-1 to RUL-8.14-5)

At WP8.14's plan the author added a + on *Molecular models* and the solid permittivities' fault to the package, kept
it one package over its plan's caps, ruled the layer list one for each molecular model and saved in the project, and
ruled that a new model's first structure takes its point group from the count of its file's chains
([the record](../../../specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md)). WP8.14's
entry read:

> - **WP8.14 — The structure's layers and Molecular's second pass** (WB-49, WB-109; FR-37, FR-38, FR-43's display;
>   REV-240's variation view, REV-243, REV-265, REV-274's points 1 and 3; RUL-P8.4-9, RUL-P8.4-10). The structure's
>   layers; Prepare's view following its draft (REV-243); a `.pdb.gz` or `.cif.gz` read and any other `.gz` refused;
>   the trajectory's file picker, and a scrubber in Ensemble with the frames' RMSD from the library; Charge edit's
>   residue found by typing, with the change of the net charge across the copies from the library; Protonation's pKa
>   spread over the frames and the averaged net charge against pH (PHY-16 step 3's NOTE; criterion 18), each step
>   leading to its residue in Charge edit; a drop zone on an empty molecule (RUL-P8.4-15); the fetch by PDB ID, the library and the
>   command line first, off until enabled (WB-109); a pane's read that writes no state; the audit's wording.

WP8.17's entry named "REV-242's points 1 and 2", and the tests' row for WP8.14 named criterion 18 with no `VER-`.
Decision 11's row left the fetch's command name to WP8.14's plan.

## Amended 21 December 2026 (RUL-P8.6-1 to RUL-P8.6-4)

After the design round on the project tree and the library ruled WB-132 to WB-139, the author scheduled its work
next, after WP8.27, in two packages, the library of models (WP8.31) and every screen (WP8.32), with no second design
round; Study's graph moved from WP8.28 into WP8.32, and a first study from a dropped structure joined WP8.17
([the record](../../../specification/history/phase-8.6-the-library-of-models-scheduled.md)). The plan's status line, its
In brief, its order of packages and the two amended entries read:

> **Status: in progress. Delivered: WP8.01 to WP8.14, WP8.20 to WP8.26 and WP8.30. Amended on 6 December 2026 to plan the rebuild, after
> the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
> delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release
> (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Amended on 13 December 2026
> to fold in the workbench audit (RUL-P8.4-1 to RUL-P8.4-13), and at its review (RUL-P8.4-14 to RUL-P8.4-17):
> WP8.20 to WP8.29 added, WP8.12 and WP8.14 to WP8.18 amended, the phase plan's cap waived for this plan, by Opus
> 5.5 at `xhigh` effort. Amended on 16 December 2026 at WP8.12's measures for four pieces pulled into it
> (RUL-8.12-7 to RUL-8.12-10), and at its ship for four of its review items (RUL-8.12-12 to RUL-8.12-15); at WP8.13's plan for the two
> things of today's Settings it keeps (RUL-8.13-1, RUL-8.13-2). Amended on 17 December 2026 to add WP8.30, the workbench's tests made fast and steady, after WP8.23
> (RUL-P8.5-1 to RUL-P8.5-4), by Opus 5.5 at high effort, and at WP8.30's plan for the browser's cache and the
> page's count of requests (RUL-8.30-1, RUL-8.30-2), and at WP8.30's build for the tests' reorganisation folded into it
> (RUL-8.30-3 to RUL-8.30-6) and its macOS check (RUL-8.30-8). Amended on 18 December 2026 at WP8.25's plan for its script, its
> views and its console (RUL-8.25-1 to RUL-8.25-3). Amended on 20 December 2026 at WP8.14's plan for its two additions,
> its layer list and a new model's first structure (RUL-8.14-1 to RUL-8.14-5). Written by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9;
> RUL-P8.2-1 to RUL-P8.2-14). Release: v0.9 (`v0.9.0`).**

> **What changes.** The rebuilt workbench now holds every suite but the results. An audit on 13 December found a cramped
> frame, repetitive forms, a camera that resets, a mesh resent at every click and missing tools; you asked for all of it. Phase 8 now does so in ten more steps among the eight left. First the frame is
> tightened: a slim icon bar carries the tree's counts, the properties pane folds, a focus mode clears the screen, and a
> lost connection recovers. Better maps, plots and tables and undo for every edit follow,
> before the tree of results. After today's workbench leaves come plugins that can add suites, streamlines,
> experimental data and figure export, a Python console with notebooks, a second pass of each suite, sweep generators
> with a cluster script, then speed, the audit, the guided route and the composer. Right after the plugins step, one
> more step makes the workbench's own tests faster and steadier, as you asked on 17 December.
>
> **Cost.** About 19 more sessions: Phase 8 is now about 41 sessions, 163 to 299 agent hours and about 228 times you
> act, a verdict on each new step's screens among them. The release and validation move back by as much.
>
> **What could go wrong.** The frame's step is large and may take three sessions. Each new step could slip and delay
> the release; any later step can be dropped by an amendment. The console and notebooks run your code beside the
> workbench, and change a project only through the library. The structure fetch reaches the internet only once you
> switch it on.
>
> **Your call.** Will you merge this amendment, so the frame's step can be planned? *Recommendation:* yes, as
> reviewed; each step stays yours to change or drop.

> Each is carried (`/np-carry wp <n>`) and takes `v0.9.0-alpha.N` in merge order. They are built in the order of the
> sections below (RUL-P8.4-11): WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.30, WP8.24, WP8.25, WP8.14,
> WP8.26 to WP8.29, WP8.15 to WP8.18, and WP8.19 last; the packages added on 13 December keep the numbers from WP8.20
> on, and WP8.30, added on 17 December, follows WP8.23 one package at a time (RUL-P8.5-1). Every
> finding of the audit has its line in [the ledger](audit-ledger.md), which its package ticks and the close walks
> (criterion 14). A package that builds a screen ends with its digest (§8.4.4).

> - **WP8.28 — Study's runs and graph** (WB-98, WB-99, WB-102; REV-8.10-5; RUL-8.10-7, RUL-P8.4-16). *Runs* filtered, sorted and
>   virtualised; a sweep's points folded under its row, each a row when unfolded and its queue line unfolding it, and
>   sweeps found on disk listed after a restart (RUL-P8.4-16); an ended point's cells kept by its record's time
>   (REV-8.10-5); repaints throttled and the live region
>   quiet; *Cancel sweep*, *Retry failed*, a manifest's inspector and *Diff two runs*. The graph: each box's state and
>   overrides, a model swapped in place, *Clone study*, the physics edge routed clear, *Outputs* as checkboxes in two
>   columns, and a pre-flight summary under it.

> - **WP8.17 — The guided route and the full guide** (FR-36; REV-240's safeguards, REV-241's PQR, REV-242's point 2,
>   REV-249, REV-8.08-1, REV-8.08-3; AW3). A new molecular model's + and its first structure are WP8.14's (RUL-8.14-1). From the audit: an empty or unbuilt state with its next action in every
>   suite, and the route led for an experimental user first.

## Amended 21 December 2026 (RUL-8.31-1 to RUL-8.31-3)

At WP8.31's plan, the author ruled where the user's library lives, which presets ship and what an offered update
lists, the three points open decision 14 left to it. The entry read:

> - **WP8.31 — The library of models** (FR-50, FR-25, FR-32, FR-38; QR-13; WB-134 to WB-137, WB-139; §8.2.39 AO3;
>   RUL-P8.6-1, RUL-P8.6-2). The library and the command line, Tier 1, with no screen (BC11). Which studies, sweeps,
>   forks and pairings use a model and what it is built on, as public reads (today only `ProjectModels.delete`'s
>   refusal knows, through `_naming`); a run stale where a model file it recorded now gives other values than its
>   record, a sweep's point against its own member and not the study's base, a change of the study's own value leaving
>   none stale (WB-139); an edit's impact, the studies and finished runs it would leave stale; a fork of every kind,
>   holding the values it changes over its source and following a source in the project at once (today `variant_of` is
>   a molecular model's `charge.edits` alone, `io/models.py`), with *Fork for this study* and *Send back*, asked with
>   each study named, and a fork of a preset saved to the user's library as a new model (WB-136); *Tidy unused*, one
>   write, which WP8.32 records as one step of the history (WB-107); the user's library, model files shared by the
>   user's projects, and read-only presets shipped in the wheel, *ePNP-NS, NaCl* among them; a model taken from outside
>   copied in with its source and version recorded, a newer version offered with each value it changes, taken or
>   ignored, never applied unasked; the command line's model commands. It amends §5.3.1's NOTE on model files and
>   §5.3.5's on the project. Its plan asks where the user's library lives and which presets ship (open decision 14).

## Amended 22 December 2026 (RUL-8.28-1 to RUL-8.28-3)

At WP8.28's plan, the author ruled what cancelling and retrying a sweep do, where a run's manifest and two runs'
differences show, and what the summary before a run says, the points the entry left open; the plan also takes *Run
all not run*, which WP8.32 left to it. The entry read:

> - **WP8.28 — Study's runs and setup** (WB-98, WB-102; REV-8.10-5; RUL-8.10-7, RUL-P8.4-16, RUL-P8.6-4). *Runs*
>   filtered, sorted and virtualised; a sweep's points folded under its row, each a row when unfolded and its queue line
>   unfolding it, and sweeps found on disk listed after a restart (RUL-P8.4-16); an ended point's cells kept by its
>   record's time (REV-8.10-5); repaints throttled and the live region quiet; *Cancel sweep*, *Retry failed*, a
>   manifest's inspector and *Diff two runs*. *Outputs* as checkboxes in two columns, and a pre-flight summary under the
>   study's map. The graph's states, a model swapped and *Clone study* are WP8.32's, and the map draws no line to route
>   (WB-138).

## Amended 23 December 2026 (RUL-8.29-1 to RUL-8.29-3)

At WP8.29's plan, the author ruled how a sample's points start, that a CSV of points is both linked and imported, and
what the time estimate says, the points the entry left open; the plan names the command, `nanopnp sweep script`. The
entry read:

> - **WP8.29 — The sweep's generators and the cluster script** (FR-25, FR-39; CON-07; RUL-P8.4-12). Library and
>   command line first: linear, logarithmic and symmetric steps; Latin hypercube and Sobol samples, each with its seed
>   in the sweep file (criterion 18); a CSV of points through `Axis.assignments`; the axis's origin, the workers and
>   each point's warm start shown; a wall-time estimate from the project's run times; a command that writes a Slurm or
>   shell array over `nanopnp sweep run --index`, with no scheduler dependency. Then Sweep's form.

## Amended 23 December 2026 (RUL-8.15-1 to RUL-8.15-3)

At WP8.15's plan, the author ruled that the first read after start-up and a big project's reads are measured and
reported and gate nothing, that a hidden view gives up its graphics memory only under pressure, and that the store
says when it was cleaned, with a setting that also looks through its folders; the plan sends a map's arrays once by
their keys, where the entry named the mesh alone. The entry read:

> - **WP8.15 — The performance package** (WB-23; REV-258, REV-8.28-3; RUL-P8.3-7). The speed marks on every (r, z) view; the
>   server's cold reads; on the T4, the control, then the map and the charge map's redraw. From the audit: the mesh
>   sent once and a map's marks on a topic of their own (criterion 16), every vtk.js object deleted, the grid drawn as
>   a texture, no array made per triangle, a hidden suite's graphics contexts released, the molecule's text kept by
>   its hash and frame, and Meso's pick and probe sending no grid.

## Amended 23 December 2026 (RUL-8.15-4)

While WP8.15 was built, the author widened it: the big project's clear slow causes are fixed in the package, towards
targets that gate nothing, where the entry measured and reported them alone. The entry read:

> - **WP8.15 — The performance package** (WB-23, WB-146, WB-147; REV-258, REV-8.28-3; RUL-P8.3-7; RUL-8.15-1 to
>   RUL-8.15-3), [the plan](wp8.15-the-performance-package.md). The speed marks on every (r, z) view; on the T4, the
>   control, then the map and the charge map's redraw. The first read after start-up, and on a project with a sweep of
>   1,000 points, 50 studies and a sample of 5,000 points the reads of *Runs*, the project map and *Points*, measured
>   and reported, gating nothing, a slow one a review item for WP8.16 (RUL-8.15-1). From the audit: a map's arrays sent
>   once, by their keys, and Continuum's marks on a topic of their own (criterion 16), every vtk.js object deleted, the
>   grid drawn as a texture, no array made per triangle, a hidden view's graphics context released past eight kept
>   alive (RUL-8.15-2), the molecule's text kept by its hash and frame, and Meso's pick and probe sending no grid. A
>   store cleaned by another program is followed by the mark it writes, and its folders by a setting (RUL-8.15-3).

## Amended 24 December 2026 (RUL-8.15-5)

The author left WP8.15's measure on the graphics card to a chore, after the package was built. The delivered entry read:

> - **WP8.15 — The performance package.** Delivered 24 December 2026, [the plan](wp8.15-the-performance-package.md); its measure on the graphics card (criterion 7) is open, one attempt refused and one left (REV-258). Live: every array of an `Arrays` answer carries a key, and `Source` names the keys it holds, so a view that reads through it is sent no array twice (criterion 16); a view kind that draws on a graphics context gives its handle `rest` and `wake`, plugin interface version 0, or stays outside the eight kept alive (WB-146); a store's file `cleaned` and the topic `frame:store`, which every screen that says what is built listens on (WB-147); served reads work one at a time through `gui/web/turn.py`, so long work beside the page calls `TURN.make_way` between its steps; `outline_plan` lists a sweep's points before its plan is known, and a write or a script waits for the whole check (REV-8.15-1); a kept answer is dropped by the stamps of what it depends on, each held by VER-124 (k) to (r). The close runs `frames.cjs`'s marks `bytes`, `redraw`, `cold`, `control` and `big` again, on the kept projects `fine` and `big`. The big project meets RUL-8.15-4's targets but for one change in twenty on the project map (REV-8.15-2, WP8.16's).

## Amended 24 December 2026 (RUL-8.16-1 to RUL-8.16-8)

At WP8.16's plan the author ruled a *Units* setting in place of the grey SI value of REV-8.06-3, built inside the
package as a fourth pull request. The entry read:

> - **WP8.16 — The audit and polish** (QR-16; WB-52; REV-269, REV-274's point 5, REV-8.06-1, REV-8.06-3, REV-8.21-1,
>   REV-8.21-2, REV-8.28-6, REV-8.15-2). The audit
>   marks on the whole workbench; the wording; the digests' wishes; the ledger walked, each line fixed or ruled
>   (criterion 14).

## Amended 26 December 2026 (RUL-8.18-1, RUL-8.18-2)

At WP8.18's plan the author ruled what the composer may compose, single terms from installed packages among them, and
how its design round runs. The entry read:

> - **WP8.18 — The composer's tool** (FR-40; S3; BC6). Opens with its design round; the library's side first, with its
>   Tier 1 test. From the audit: *Equations*' terms as chips that show and switch a term and lead to its slot.

## Amended 26 December 2026 (RUL-8.19-1 to RUL-8.19-8)

At WP8.19's plan the author ruled that the close fixes every open review item that matches no existing phase or
package and can be fixed already, and that it makes the one attempt left at the graphics card's measure. The entry
read:

> ### WP8.19 — The close
>
> It resolves or carries each open decision and review item, runs each mark again on its own tree, writes the
> report, folds the notes and sets the release; its pull request is a draft until three platforms pass
> (RUL-P7.1-5). `/np-ship phase 8` ships it, and its merge takes `v0.9.0`. Its report names `/np-plan project` among
> the next steps, which reads [the audit's input note](../sessions/beyond-v1-the-audits-platform-vision.md)
> (RUL-P8.4-13).

The row of *What the author supplies* read:

> | The stored Google login, `NANOPNP_COLAB_ADC`, still valid (RUL-8.01-1) | The chore that makes WP8.15's card measure (RUL-8.15-5) | The software marks gate alone; the card's measure is carried (REV-258) |

The row of WP8.15's tests ended:

> on the card as RUL-P8.3-7 rules (the card's measure by a chore, RUL-8.15-5) |

Criterion 7 read, before its Outcome:

>    is, else reported; the charge map's redraw within 200 ms (WB-23; REV-258) (WP8.15; a chore makes the measure,
>    RUL-8.15-5). Predicted: the drag
