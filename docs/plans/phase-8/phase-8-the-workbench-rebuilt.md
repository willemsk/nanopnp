# Phase 8 (The workbench rebuilt): the kit tried, then the workbench rebuilt on it, one plugin at a time

**Status: in progress. Delivered: WP8.01 to WP8.11. Amended on 6 December 2026 to plan the rebuild, after
the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release (RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Written by Fable 5.2 at high effort
(RUL-P8.1-1 to RUL-P8.1-9; RUL-P8.2-1 to RUL-P8.2-14).
Release: v0.9 (`v0.9.0`).**

## In brief

**What changes.** The trial is done: the new foundation carried the hardest screen, and you chose how maps are
drawn. The workbench is now rebuilt on it in sixteen steps. Three lay the foundations: the build and the plugin
loader, the frame every suite sits in, and the shared views for maps, plots and the molecule. Five move the
suites, each fixing its screens' known faults. Then come the results file, the tree of
results, the removal of today's workbench, the structure's layers, speed, an audit of the whole, the guided
route with the full guide, and the composer's tool. From the frame's step the workbench command opens the new
one, growing suite by suite; today's stays one flag away until removed. The workbench then installs
from a release's ready-made package, not the source. Others can write plugins from a guide page.

**Cost.** About 20 sessions, 70 to 130 agent hours and about 130 times you act: three design rounds, a verdict
on each step's new screens, beside the old ones for a suite, and the merges. A user who installs from the
source needs a build tool for the new workbench.

**What could go wrong.** For about nine steps the default workbench lacks suites; the flag opens the complete
one. A ruling at the tree's round could rework the frame. Outside plugins break while the interface settles;
each is refused by name. The zoom on a graphics card may be unmeasurable by this test; the report says so.

**Your call.** Will you merge this plan, so the first step can be planned? *Recommendation:* yes, as reviewed;
each later step stays yours to change.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are three rounds':
[RUL-P8.1-1 to RUL-P8.1-9](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
[RUL-P8.2-1 to RUL-P8.2-14](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
[RUL-P8.3-1 to RUL-P8.3-7](../../../specification/history/phase-8.3-the-rebuild-planned.md).
[The record](phase-8-record.md) keeps the text each amendment replaced.

This plan answers one question: **does the rebuilt workbench do all that today's does, accessibly and at a
production size, on the kit the trial confirmed, with Phase 5's residuals and the composer's tool?** The gate is
§8.1's. No other stream is open, and no package needs one.

True of the codebase today:

- **Half of today's shell is tied to NiceGUI**: of `gui/`'s 21,400 lines of Python, eleven modules of `gui/web/`,
  10,900 lines, import it; the suites' models, `plane.py`, `chart.py` and the view-models, 10,500 lines, do not.
- **The server answers reads already**: `gui/web/pages.py` `install` adds 20 `GET` routes under `/api/`, behind
  `server.py`'s `Guard`; every write goes through NiceGUI's socket.
- **No front end is built**: no `package.json` outside `.claude/scripts/gui/`, no Node step in the gate, CI or
  `release.yml`, which attaches a wheel to each merge's release.
- **Installed packages register through one group**, `nanopnp.extensions` (`core/extensions.py`), which the
  trial's plugins did not use.
- **The browser tests are one file**, `tests/tier1/test_gui_screens.py`: VER-78 over the four states of
  `gui/web/states.py`, and `solved` for Analysis.
- **The trial's interface is a page, not code**: `docs/design/trial/plugin-interface.md`, with its eight gaps.

Risks: RSK-20, Lumino's maintainers, stays open; QR-13 and the close's audit hold RSK-15. Excluded: a remote or
shared server, views in notebooks, a desktop application, a 3D case and a stable plugin interface, each when the
author asks (RUL-P8.2-5 to RUL-P8.2-7; RUL-P8.3-6); the mutator, the sketcher and the analyte's forces, Phases 9
to 11.

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| The kit | A React shell, React Aria's controls, Lumino's dock and commands, a loader of the project's own; every view a plugin loaded at run time | RUL-P8.2-4, RUL-P8.2-10; the trial, fifteen marks of seventeen |
| The renderers | vtk.js every (r, z) and 3D view, Plotly every plot of y against x, Mol* the molecule | RUL-8.02-3 |
| How today's shell leaves | The rebuilt workbench is the default from the frame's merge, today's at `--classic` until WP8.13 removes it | RUL-P8.3-1 |
| The layout's open points | REV-273's points 2 to 6 at the frame's design round, point 1 at the tree's | RUL-P8.3-2 |
| The built front end | Built by CI into each release's wheel; the repository holds sources alone | RUL-P8.3-3 |
| The sequence | Sixteen packages and the close; a suite's move fixes the review items that name its screens | RUL-P8.3-4 |
| A moved suite's verdict | A comparison digest, the new screen beside today's, which asks whether the new screen is good, not whether it matches; no prototype round | RUL-P8.3-5, RUL-8.04-1 |
| The look's reference | Not today's workbench: a poorly designed part of it is not copied; the trial's screens are the starting point, and neither binds a design round | RUL-8.04-1 |
| The plugin interface | Documented for others with a working example; may change until v1.0, each break listed | RUL-P8.3-6 |
| Smoothness on a card | The drag gates at 33 ms, the zoom where an empty page meets 33 ms | RUL-P8.3-7 |
| A repair | A library's own options, else a patch sent upstream | RUL-P8.2-9 |

## Conventions established by earlier phases

- **A front-end dependency meets CON-09**, pinned at an exact release by the package that first ships it. **No
  request leaves the server's origin** (VER-78). **The page computes no physical number** (QR-13; RSK-15).
- **A capability is built and tested in the library first** (BC11). **A mark is registered before its number is
  known, and a miss is fixed or put to the author** (RUL-P7.1-8). **A design must not depend on a graphics card.**
- **The author marks rendered screens through `/np-gui`** (AJ8). **A package that builds a screen reads the
  *leaves* lists of Phase 7's plans that name it, and writes it by WB-52's wording** (REV-269).

## Work packages

Each is carried (`/np-carry wp <n>`), takes `v0.9.0-alpha.N` in merge order and is built in this order.

### Delivered

| Package | Live |
|---|---|
| [WP8.01](wp8.01-the-kits-trial.md), the kit's trial, 5 December 2026 | [The report](../../design/trial/report.md): fifteen marks pass; C2 and K4 miss on Plotly alone. [The plugin interface](../../design/trial/plugin-interface.md) as built and its eight gaps; the measures in `.claude/scripts/gui/`; the trial's screen at `2da6e04d`. The verdict's two notes are REV-273's points 5 and 6 |
| [WP8.02](wp8.02-the-alternative-measured.md), the alternative measured, 6 December 2026 | [The report](../../design/trial/map-report.md): vtk.js meets every mark in software; on the T4 the drag meets 33 ms and the zoom takes 47 ms on every route, floor or cost unknown. Its *What none of it shows*: the keyboard's map actions ran on Plotly, and a map 320 px wide draws nothing |
| [WP8.03](wp8.03-the-ground.md), the ground, 6 December 2026 | `nanopnp gui --next` opens the host; `WorkbenchApi` version 0 until v1.0, a plugin's kinds and ids `<plugin>:`; `Registrar.workbench_plugin`; `uv run just web` and Node 22.12 in the gate and CI; `window.__nanopnp`, the scripts' contract; the state's `layout` kept, not saved, for WP8.04. [The guide's page](../../guide/plugins.md) and `examples/plugin/` |
| [WP8.04](wp8.04-the-frame.md), the frame, 7 December 2026 | `nanopnp gui` opens the frame and `--classic` today's workbench; `--detach` and `--stop`, reached from another computer by the user's own SSH (RUL-8.04-4). The project file `v0.9` and its `workspace`, a dock per suite; the one `Form`, `tools`, `notify` and `term` in `WorkbenchApi`; `frame`, `app` and `workspace` reserved; the glossary's one list. The frame stacks below 960 px (RUL-8.04-5). A package that changes the frame runs `render_workbench.py --kit` over `frame.states.json` and keeps the result in `docs/design/audit/` |
| [WP8.05](wp8.05-the-shared-views.md), the shared views, 8 December 2026 | The plugin `views`: `views:map`, `views:plot`, `views:molecule` and `views:equations`, opened by any plugin over a read that returns a scene of `gui/workbench/scenes.py`, typed in `scenes.d.ts`, the plugin interface version 0; every number the server's. A map's `marks` (probes, cuts, an outline's ordered vertices with `closed` and `layer`) are its opener's reads and writes. The strips are Lucide's icons with tooltips, the map's pan one *Pan* mode. `views.states.json` is the measures' contract: a package that shows a view runs `render_workbench.py --kit` over it. REV-8.05-2 (a constraint solver) waits for WP8.07 |
| [WP8.06](wp8.06-physics.md), Physics, 9 December 2026 | `nanopnp gui` shows Physics: a suite's tools are rows under its items in the tree, each form served by its plugin's Python side (a tool's `served: {read, write}`, `ServedForm`, its `paths` and `topics`); `views:table`; a map's `pick`; `app:show-field` takes a problem's or a changed value's link to its field, named by its label. No message the workbench shows names a requirement identifier (WB-78); the form's layout is WB-79. `physics.states.json` is the measures' contract. REV-8.06-1 to REV-8.06-3 wait for WP8.16 |
| [WP8.07](wp8.07-continuum.md), Continuum, 10 December 2026 | `nanopnp gui` shows Continuum: a tool's row shows its build's state (a served `states` read, `ToolState`); a form's action may be `primary` or `held`, a table may `fold`, an action may link a `field` and a note fold a `detail`; a map's `handles` moved by the write `handle`, a plot's `steps`. Region's grips rebuild the region after a pause (RUL-8.07-1); Mesh's parts each with its size box (RUL-8.07-2); a build a check stopped is said in the workbench's words from a gate's `criterion` and `numbers` (RUL-8.07-3). `plot.data.region_faces` draws the domains. All of it the plugin interface, version 0 |
| [WP8.08](wp8.08-molecular.md), Molecular, 10 December 2026 | `nanopnp gui` shows Molecular: six tools under a molecular model, one molecule read once across four, a residue keyed `<chain>:<number><insertion code>` and picked by a click, *Find a residue* or the groups' table beside it (RUL-8.08-1); the structure's seven checks worded from their `criterion` and `numbers` (RUL-8.08-2); View's look per model over the settings' (RUL-8.08-3). The interface's `file` field, a write's `select`, a view `beside`, `interface.Text`, a molecule's and a table's `picked` and `pick`, all version 0. `molecular.states.json` is the measures' contract, `pore.py` its project. REV-8.08-1 and REV-8.08-3 wait for WP8.17, REV-8.08-2 for WP8.09 |
| [WP8.09](wp8.09-meso.md), Meso, 12 December 2026 | `nanopnp gui` shows Meso: Density, Outline and Charge map under a continuum model, sharing *Structure*, cut at the axis with *One subunit*, *Map* at its right and *Residues* under the molecule (RUL-8.09-1); the overlay cut to a subunit's wedge (RUL-8.09-2); the outline's and the charge's checks worded from their `criterion` and `numbers`, their places marked (RUL-8.09-3); one polite status in the properties pane, and `beside` views as tabs under 640 px (RUL-8.09-4); the charge map opening on the 90th percentile (RUL-8.09-5). A served tool's `shown`, an action's `confirm`, a third `beside` view, a map's `chosen` vertices, a scene's `switches`, all version 0. Work off the queue is polled by `Opened.later`, whose call names its topics. `meso.states.json` is the measures' contract. REV-8.09-1 waits for WP8.12, REV-274's points 1, 3 and 5 for WP8.14 and WP8.16 |
| [WP8.10](wp8.10-study-and-the-runs.md), Study and the runs, 12 December 2026 | `nanopnp gui` shows Study: Overview, Study setup, Sweep and Runs under a study, the study drawn as a graph of buttons, a run followed while it solves and every run listed once, *New study* a plus at the head of *Studies* (RUL-8.10-1 to RUL-8.10-7). The host's `app:show-tool` and `app:ask`, a write's `tool` and a queue entry's `tool`, all version 0. A run's queue line and its row in *Runs* name it by one count. REV-8.10-2 waits for WP8.16 |

### The suites moved

Each moves one suite's tools into a plugin over its view-models, fixes the review items named, and ends with
the author's comparison digest (RUL-P8.3-5), which asks whether the new screen is good: a difference from
today's is no fault of the move for that alone, and a poorly designed part of today's screen is not copied
(RUL-8.04-1). A design wish from a digest is a review item for WP8.16. Until
WP8.13 a library change that moves a screen is made in both shells.

- **WP8.10 — Study and the runs.** Delivered 12 December 2026, [the plan](wp8.10-study-and-the-runs.md). Live: the host's `app:show-tool` and `app:ask`, a write's `tool`, version 0; a run's place one count (RUL-8.10-6); a sweep's point a row of Runs of its own (RUL-8.10-7); REV-8.10-2 waits for WP8.16; REV-8.10-5, a nit of the review of the second fix, is open (accepted unless a long sweep is slow).
- **WP8.11 — The results file.** Delivered 13 December 2026, [the plan](wp8.11-the-results-file.md). Live: `results.yaml` under `nanopnp/results/v0.9` and `Project.results`, which WP8.12's tree reads and extends, each new key with a default; a project's comparisons move at the first read of its results, and today's Comparison screen stays until WP8.13 (RUL-8.11-1); `ProjectRuns.newest_first` is the one rule of a study's newest run; a write moves no comparison.

### The results, and today's shell

- **WP8.12 — The tree of results** (FR-32; WB-54 to WB-63; REV-267, REV-268, REV-273's point 1, REV-275's
  point 2, REV-7.18-1). Opens with its design round; then Analysis as a plugin.
- **WP8.13 — Today's workbench leaves** (VER-78; RUL-P8.3-1; RUL-8.11-1). The list of what it does, each line
  present or dropped by the author's ruling; then NiceGUI, uPlot, `webgui`, the canvas and `--classic` leave with
  their tests, the comparison item and `Project.runs`' three comparison methods with them, and VER-78 is restated.

### Phase 5's residuals, and the composer

- **WP8.14 — The structure's layers** (WB-49; REV-240's variation view, REV-243, REV-265, REV-274's points 1
  and 3).
- **WP8.15 — The performance package** (WB-23; REV-258; RUL-P8.3-7). The speed marks on every (r, z) view; the
  server's cold reads; on the T4, the control, then the map and the charge map's redraw.
- **WP8.16 — The audit and polish** (QR-16; WB-52; REV-269, REV-274's point 5). The audit marks on the whole
  workbench; the wording; the digests' wishes.
- **WP8.17 — The guided route and the full guide** (FR-36; REV-240's safeguards, REV-241's PQR, REV-242's
  points 1 and 2, REV-249; AW3).
- **WP8.18 — The composer's tool** (FR-40; S3; BC6). Opens with its design round; the library's side first,
  with its Tier 1 test.

### WP8.19 — The close

It resolves or carries each open decision and review item, runs each mark again on its own tree, writes the
report, folds the notes and sets the release; its pull request is a draft until three platforms pass
(RUL-P7.1-5). `/np-ship phase 8` ships it, and its merge takes `v0.9.0`.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The trial: its reach, the kit, the marks, a miss | **Settled by the author, 4 to 6 December 2026** (RUL-P8.1-1 to RUL-P8.2-14; RUL-8.02-3) |
| 2 | The rebuild's seven decisions, as *Design decisions* has them | **Settled by the author, 6 December 2026** (RUL-P8.3-1 to RUL-P8.3-7) |
| 3 | REV-273's points 2 to 6; REV-235's and REV-237's questions | The author, at WP8.04's design round |
| 4 | REV-273's point 1, every run in Data | The author, at WP8.12's design round |
| 5 | The server's interface to the page, its transport and its names; the build's tools, each vetted and pinned; the release the install pages name before `v0.9.0`; how a digest pairs today's screen with the new | WP8.03's plan; the release **settled by the author** at WP8.04's plan, the release's package first and the source beneath it (RUL-8.04-3); the digest **settled by WP8.06's plan**: a detail card's *before* is today's screen in the same state |
| 6 | REV-262's two questions | **Settled by the author, 8 December 2026** (RUL-8.06-2, RUL-8.06-3) |
| 7 | The composer's tool, its screens and what it may compose | The author, at WP8.18's design round |
| 8 | Whether a version of the plugin interface is kept stable | The author, when asked for; not before (RUL-P8.3-6) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Verdicts at three design rounds (AJ8) | WP8.04, WP8.12, WP8.18 | The package waits |
| A verdict on each package's digest of its screens (§8.4.4), a suite's beside today's (RUL-P8.3-5) | WP8.04 to WP8.10, WP8.12, WP8.14, WP8.16 to WP8.18 | The package waits |
| A ruling on each thing today's shell does that the rebuilt one lacks | WP8.13 | Today's shell stays |
| The stored Google login, `NANOPNP_COLAB_ADC`, still valid (RUL-8.01-1) | WP8.15 | The software marks gate alone; the card's measure is carried (REV-258) |
| Merges | Each package | It waits |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

| Package | Tier | Identifiers |
|---|---|---|
| WP8.03 | 1 | The loader's kept test (K9, K10) |
| WP8.04 to WP8.13 | 1 | VER-78 on each workbench; FR-32's tests (WP8.11, WP8.12) |
| WP8.17, WP8.18 | 1 | FR-36's smoke test; FR-40's content hash |

The table is the tests in scope (N1), with a thin smoke test of each entry point; a package claims a new
`VER-` in its own plan. The kept scripts, not tests, measure the audit and speed marks.

### The pass marks

The trial's seventeen marks, K1 to K11, C1 to C3 and P1 to P3, are [as registered](../../design/trial/marks.md).

**The phase is complete when** (§8.1's gate), a miss fixed in its package or put to the author before its merge
(RUL-P7.1-8):

1. **The trial is reported and ruled**, and its screen has left the tree (WP8.01, WP8.02). Met.
2. **A plugin built apart loads**, the host's built files unchanged by hash, and one that throws, one of another
   version and one with no module are each refused by name (K9, K10), by a kept test on `examples/plugin/`
   (WP8.03). Predicted: passes.
3. **Every state loads every screen of the rebuilt workbench**, with no request off the origin and the server's
   contract kept (VER-78, restated), and each thing today's shell does is present or dropped by ruling (WP8.13).
4. **The audit marks hold on every screen and state** (QR-16): no axe-core violation (K1), the project's
   measures (K2), every action by keys alone, QR-16's three gaps among them (K3), each A and AA criterion pass
   or not applicable (K4), the dock's structure (K11). Each package measures its screens, WP8.16 and the close
   the whole. A gap in a dependency is repaired as RUL-P8.2-9 says.
5. **A state per tab and the workspace** (K5, K6) hold on the frame (WP8.04).
6. **Speed in software**, the 95th percentile on the workbench's own views: a map of 100,000 triangles first
   draws within 5 s (C1), pans and zooms within 100 ms (C2), a typed cut redraws within 200 ms (K7), a vertex
   follows within 100 ms (P2); Mol* and a 3D view are built once through a move (P1, P3), at each package that
   draws an (r, z) view and WP8.15 the whole (RUL-P8.3-7). Predicted from WP8.02: 0.6 s, 81 ms (the drag alone
   97 ms), 108 ms and 48 ms.
7. **Speed on a Colab T4** (RUL-P8.3-7): the drag within 33 ms; the zoom within 33 ms where the empty page's
   is, else reported; the charge map's redraw within 200 ms (WB-23; REV-258) (WP8.15). Predicted: the drag
   passes; the zoom and the redraw unknown.
8. **Every number shown is the library's**: a probe, a cut and a table's value equal its read within 10⁻¹²
   (C3), by `exact.py`, a probe's check that WP8.05 extends to a cut and a table, at each package that shows
   one; QR-13 by review.
9. **FR-32**: the results file read back equal, a v0.8 project's comparisons read once, a definition's variable
   equal to its closed form at sampled points, Tier 1 (WP8.11); each plot type of the tree reads what the
   library samples (WP8.12).
10. **FR-36**: the route runs from a clean project to a conductance, by a smoke test and review (WP8.17).
    **FR-40**: a model composed from a registered model's terms equals it by content hash, Tier 1; the tool by
    review (WP8.18).
11. **REV-274's five details are shown**, and each review item the phase owns is fixed or ruled (§8.4.6).
12. **The guide is whole**: each suite, the route, the composer, the install and the plugin page, in the strict
    build (VER-45).
13. **Tiers 1 and 2 pass on Linux, macOS and Windows** on the close's own run (AY4).

## End-of-phase report

The close fills it, each number run again on its own tree by the kept scripts:

- the trial's seventeen marks, each with its number, machine and renderer string, and WP8.02's;
- criteria 2 to 8 on the rebuilt workbench: each mark's number by screen, machine and renderer string;
- the criteria's walk: passes, fails and not applicable, and each repair, by option or by patch;
- the T4's control beside the map's drag and zoom, the charge map's redraw, and the compute units spent;
- the list of what today's shell did, each line present or dropped, with its ruling;
- the versions shipped: React, React Aria Components, Lumino, plotly.js, Mol*, vtk.js, and Chromium measured;
- the front end's hand-written lines, the host's and each plugin's, each built size and the wheel's;
- the plugin interface's version and its breaks since WP8.03;
- the author's verdicts: the three design rounds, the five comparison digests and the other screens' digests;
- the platform legs' tests and times;
- the phase's cost, from the pull requests' **Measured** lines, against the estimate.
