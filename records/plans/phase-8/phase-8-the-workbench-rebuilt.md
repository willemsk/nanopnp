# Phase 8 (The workbench rebuilt): the kit tried, then the workbench rebuilt on it, one plugin at a time

**Status: closed, 27 December 2026 (the close's merge takes `v0.9.0`). Delivered: WP8.01 to WP8.32. Amended on 6 December 2026 to plan the rebuild, after
the author's ruling on the trial and Phase 7's close (RUL-P8.3-1 to RUL-P8.3-7): WP8.03 to WP8.19 planned, WP8.03
delivered. Amended at WP8.04's plan for the look's reference (RUL-8.04-1) and the install pages' release
(RUL-8.04-3). Amended at WP8.11's plan for the comparison item's leaving (RUL-8.11-1). Amended on 13 December 2026
to fold in the workbench audit (RUL-P8.4-1 to RUL-P8.4-13), and at its review (RUL-P8.4-14 to RUL-P8.4-17):
WP8.20 to WP8.29 added, WP8.12 and WP8.14 to WP8.18 amended, the phase plan's cap waived for this plan, by Opus
5.5 at `xhigh` effort. Amended on 16 December 2026 at WP8.12's measures for four pieces pulled into it
(RUL-8.12-7 to RUL-8.12-10), and at its ship for four of its review items (RUL-8.12-12 to RUL-8.12-15); at WP8.13's plan for the two
things of today's Settings it keeps (RUL-8.13-1, RUL-8.13-2). Amended on 17 December 2026 to add WP8.30, the workbench's tests made fast and steady, after WP8.23
(RUL-P8.5-1 to RUL-P8.5-4), by Opus 5.5 at high effort, and at WP8.30's plan for the browser's cache and the
page's count of requests (RUL-8.30-1, RUL-8.30-2), and at WP8.30's build for the tests' reorganisation folded into it
(RUL-8.30-3 to RUL-8.30-6) and its macOS check (RUL-8.30-8). Amended on 18 December 2026 at WP8.25's plan for its script, its
views and its console (RUL-8.25-1 to RUL-8.25-3). Amended on 20 December 2026 at WP8.14's plan for its two additions,
its layer list and a new model's first structure (RUL-8.14-1 to RUL-8.14-5). Amended on 21 December 2026 to schedule
the design round on the project tree and the library (RUL-P8.6-1 to RUL-P8.6-4): WP8.31 and WP8.32 added after WP8.27,
WP8.17 and WP8.28 amended, by Opus 5.5 at `xhigh` effort, the author's choice against the recommendation of Fable 5.2 at
high. Amended on 21 December 2026 at WP8.31's plan for the user's library, the presets and an update's list
(RUL-8.31-1 to RUL-8.31-3), and on 22 December 2026 at WP8.32's plan for its three details (RUL-8.32-1 to
RUL-8.32-3). Amended on 23 December 2026 at WP8.29's plan for a sample's starts, a CSV's two ways and the estimate's
words (RUL-8.29-1 to RUL-8.29-3). Amended on 24 December 2026 at WP8.16's plan for the *Units* setting, built inside
it (RUL-8.16-1 to RUL-8.16-8). Amended on 26 December 2026 at WP8.18's plan for the composer's reach
and its design round (RUL-8.18-1, RUL-8.18-2), and at WP8.19's plan for the close's wider scope, the open review
items fixed and one attempt at the card (RUL-8.19-1 to RUL-8.19-8). Written by Fable 5.2 at high effort (RUL-P8.1-1 to RUL-P8.1-9;
RUL-P8.2-1 to RUL-P8.2-14). Release: v0.9 (`v0.9.0`).**

## In brief

**What changes.** The rebuilt workbench now holds every suite, the tree of results, undo, plugins, the console and
the structure's layers. Left are the second pass of Continuum and Physics; then, as you ruled on 21 December, a
library of models and the screens over it: the list on the left by study, a click opening the screen that edits what
you clicked, a map of the project's studies, and a Library with a chooser, holding this project's models, your own
library shared by your projects and presets shipped with nanopnp. After them come Study's runs, the sweep
generators, speed, polish, the guided route, the composer and the close.

**Cost.** The library work adds about 5 sessions, 24 to 46 agent hours and 18 times you act; with this amendment and
the 17 December tests, Phase 8 is now about 47 sessions, 191 to 349 agent hours and 254 times you act. The release
moves back by as much.

**What could go wrong.** The screens' step is large, about three sessions, since you chose two steps rather than four;
a problem in one screen holds the others. Your own library lives outside any project, so a model taken from it is
copied in, and a project never changes by itself when your library does: an update is offered with its differences.
The console and notebooks run your code beside the workbench, and the structure fetch reaches the internet only once
you switch it on.

**Your call.** Will you merge this amendment, so the library's step can be planned after Continuum and Physics?
*Recommendation:* yes, as reviewed; each step stays yours to change or drop.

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

True of the rebuilt workbench at the audit ([the audit](../../design/reviews/2026-12-13-workbench-audit.md), checked
against the code at `b4703a0`; [the ledger](audit-ledger.md)):

- **The left chrome takes 604 px**: `web/src/frame/frame.css`'s grid holds a 76 px suite bar, `store.ts`'s
  `FRAME_DEFAULTS` 240 and 280 px panes, and a folded tree adds a 44 px strip (`App.tsx`).
- **A mark on Continuum's mesh sends every triangle again**: `suites/continuum.py` `mesh` never passes `plane.py`'s
  `mesh_held`, and `views/map/draw.ts` deletes no vtk.js object but the window, renderer and context.
- **A molecule's camera resets at every look change**: `web/plugins/views/molecule/view.ts` calls `load` only
  when the scene's key, its document and files, differs from `shownKey`, so `load`'s
  `keepCamera: key === shownKey` is always false.
- **A plugin's server side is handed four things**, `project`, `topics`, `look` and `changed()`
  (`gui/workbench/interface.py` `Context`), and eight lists name the suites and their kinds (`commands.ts`,
  `Rail.tsx`, `io/project.py` and five more).
- **A lost connection goes unsaid**: `platform/server.ts` handles no error or reopening of its event stream, and
  `Opened.switch` (`gui/workbench/opened.py`) keeps one queue across projects without its lock.

Risks: RSK-20, Lumino's maintainers, stays open, and no other dock is tried (RUL-P8.4-12); QR-13 and the close's
audit hold RSK-15, which the audit's ten packages raise (RUL-P8.4-1). Excluded: a remote or shared server, views in
notebooks, a desktop application, a 3D case and a stable plugin interface, each when the author asks (RUL-P8.2-5 to
RUL-P8.2-7; RUL-P8.3-6); the mutator, the sketcher and the analyte's forces, Phases 9 to 11; the audit's multiscale
workflow, its trajectory datasets, inverse design and a trial of Dockview, to
[the project re-plan's input note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-1), a re-plan that
runs after the close (RUL-P8.4-13).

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
| The audit of 13 December | Every finding inside v1's scope, with the plugin interface opened, undo and redo, a console and notebooks; the multiscale workflow, inverse design and another dock to the project's re-plan, after the close | RUL-P8.4-1, RUL-P8.4-13 |
| Its packages | Ten new, WP8.20 to WP8.29, the frame and its robustness first and in one, in the order of *Work packages* | RUL-P8.4-2, RUL-P8.4-11 |
| Undo | Every edit, in one history per project for the session | RUL-P8.4-3; WB-107 |
| The frame | Wireframe A: a 52 px suite bar of icons carrying the folded tree's marks, a folding properties pane, a focus mode; a drawer from 768 to 960 px | RUL-P8.4-4 to RUL-P8.4-6; WB-103, WB-104 |
| A chosen mark moved by clicks | A *Move* mode; a click on empty canvas deselects | RUL-P8.4-7; WB-105 |
| Mesh's part sizes | One table, the groups its sub-headers | RUL-P8.4-8; WB-106 |
| The averaged net charge against pH | Drawn in Phase 8 for display alone, its physics PHY-16 step 3's NOTE | RUL-P8.4-9 |
| Reaching the internet | One fetch by PDB ID, off until the user enables it | RUL-P8.4-10; WB-109 |
| The audit's corrections | Thirteen, each keeping a standing rule | RUL-P8.4-12 |
| The project tree and the library of models | Built next, after WP8.27, in two packages, the library of models and then every screen, with no second design round | RUL-P8.6-1 to RUL-P8.6-3; WB-132 to WB-139; FR-50 |
| Study's graph | The map narrowed to one study, with *Change…* and *Clone study*, built with the screens; WP8.28 keeps *Runs*, *Outputs* and the pre-flight summary | RUL-P8.6-4; WB-138 |

## Conventions established by earlier phases

- **A front-end dependency meets CON-09**, pinned at an exact release by the package that first ships it. **No
  request leaves the server's origin** (VER-78). **The page computes no physical number** (QR-13; RSK-15).
- **A capability is built and tested in the library first** (BC11). **A mark is registered before its number is
  known, and a miss is fixed or put to the author** (RUL-P7.1-8). **A design must not depend on a graphics card.**
- **The author marks rendered screens through `/np-gui`** (AJ8). **A package that builds a screen reads the
  *leaves* lists of Phase 7's plans that name it, and writes it by WB-52's wording** (REV-269).

## Work packages

Each is carried (`/np-carry wp <n>`) and takes `v0.9.0-alpha.N` in merge order. They are built in the order of the
sections below (RUL-P8.4-11): WP8.20, WP8.21, WP8.22, WP8.12, WP8.13, WP8.23, WP8.30, WP8.24, WP8.25, WP8.14,
WP8.26, WP8.27, WP8.31, WP8.32, WP8.28, WP8.29, WP8.15 to WP8.18, and WP8.19 last; the packages added on 13 December
keep the numbers from WP8.20 on, WP8.30, added on 17 December, follows WP8.23 one package at a time (RUL-P8.5-1), and
WP8.31 and WP8.32, added on 21 December, follow WP8.27 (RUL-P8.6-1). Every
finding of the audit has its line in [the ledger](audit-ledger.md), which its package ticks and the close walks
(criterion 14). A package that builds a screen ends with its digest (§8.4.4).

### Delivered

| Package | Live |
|---|---|
| [WP8.01](wp8.01-the-kits-trial.md), the kit's trial, 5 December 2026 | [The report](../../design/trial/report.md): fifteen marks pass; C2 and K4 miss on Plotly alone. [The plugin interface](../../design/trial/plugin-interface.md) as built and its eight gaps; the measures in `.claude/scripts/gui/`; the trial's screen at `2da6e04d`. The verdict's two notes are REV-273's points 5 and 6 |
| [WP8.02](wp8.02-the-alternative-measured.md), the alternative measured, 6 December 2026 | [The report](../../design/trial/map-report.md): vtk.js meets every mark in software; on the T4 the drag meets 33 ms and the zoom takes 47 ms on every route, floor or cost unknown. Its *What none of it shows*: the keyboard's map actions ran on Plotly, and a map 320 px wide draws nothing |
| [WP8.03](wp8.03-the-ground.md), the ground, 6 December 2026 | `nanopnp gui --next` opens the host; `WorkbenchApi` version 0 until v1.0, a plugin's kinds and ids `<plugin>:`; `Registrar.workbench_plugin`; `uv run just web` and Node 22.12 in the gate and CI; `window.__nanopnp`, the scripts' contract; the state's `layout` kept, not saved, for WP8.04. [The guide's page](../../../docs/guide/plugins.md) and `examples/plugin/` |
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

### The frame and the views, again (from the audit)

- **WP8.20 — The frame tightened and made robust.** Delivered 14 December 2026, [the plan](wp8.20-the-frame-tightened-and-made-robust.md). Live: the panes at 188 and 230 px, narrowed to keep the views 420 px and grown above 1440 px (WB-103); the drawer from 768 to 960 px (WB-104); a tree's level set in by 12 px; `ProjectModels.rename` and `delete`, and `typed_number`, for every later screen that names or types; a number field's `set` and a served write receive the text typed, and a served tool's `states` answers for every item, plugin interface version 0; a queue per project (REV-8.07-2); `Command.hidden` and a note's `verdict`.
- **WP8.21 — The shared views' second pass.** Delivered 14 December 2026, [the plan](wp8.21-the-shared-views-second-pass.md). Live: a map read's colours from `scenes.colours_of`, a bar asked by `<bar>.palette`, `.scale`, `.low` with `.high` and `.width`, its values and levels in the bar's coordinate and a range typed from its greater end reversing the colours (WB-111); a map's `values` read answered by `scenes.hovered`, for every later map, WP8.26's charge map among them; the shared read `views/ruler`; a table scene's `values`, a form row's `group`; a molecule scene's `framing`, `axis` and `empty`; *Link* for maps and molecules; *Copy CSV*, *Copy LaTeX*, *Save PNG* and a plot's *Save SVG* (WB-26, WB-112), all plugin interface version 0. REV-8.21-1 and REV-8.21-2 wait for WP8.16.
- **WP8.22 — Undo and redo.** Delivered 15 December 2026, [the plan](wp8.22-undo-and-redo.md). Live: one history per project folder in the server's memory, shared by its tabs, records every served write but `export` and `quit` through `History.recording`, a plugin's too, so a later package's write is undoable with no inverse of its own; a tool's unsaved values join it only through a holder (WP8.23 adds a plugin's own, WP8.26 the outline editor's tools); a change from the console or a notebook is refused at the undo, not recorded (WP8.25); the results tree's edits are recorded once WP8.12 writes them; `Command.outsideText`, the frame's `history`, `undo` and `redo`, the topic `frame:history` and `app:show-item`, plugin interface version 0; an action the history reverses asks nothing (RUL-8.22-2); a project's writes run one at a time.
- **WP8.12 — The tree of results.** Delivered 16 December 2026, [the plan](wp8.12-the-tree-of-results.md). Live: the Analysis suite as a plugin, its tree of results over `results.yaml` (`trees.register`, plot `picks` with `{said}`, `views:revolved`, editable table cells, `app:reopen-views` and a write that names its undo step through `Context.named`, plugin interface version 0); plot groups `map`, `line`, `point` and `global` with their defaults (§5.3.5); a map framed from r = 0 with a difference sampled to the fluid's end; a moved or exported project's inputs and sweep members named at their place in the copy (§5.3.3, §5.3.5); `shown` reserved as the shown run's id; every number with a true minus and raised powers of ten, every ion with its raised charge (WB-21). REV-8.12-7 is a package of its own; REV-8.12-4 waits for WP8.16.

### The results, and today's shell

- **WP8.12 — The tree of results** (FR-32; WB-54 to WB-63, WB-103; REV-267, REV-268, REV-273's point 1, REV-275's
  point 2, REV-7.18-1, REV-8.09-1; RUL-P8.4-4). Opens with its design round, the audit's Wireframe B and its
  grouping of *Data* among the boards; then Analysis as a plugin: *Data* grouped by the shown run, the project's runs
  and sweeps, comparisons and revolutions (REV-273's point 1, at the round); a plot group for every output a run
  registers (WB-62); arrows, and the revolution with a quarter cut away (WB-56); axial and radial cuts; a sweep
  scrubber on a locked scale; a comparison mirrored, side by side or as a difference, named by what differs (WB-63);
  a current–voltage plot that never joins unrelated runs into one line. A folded results tree hides (WB-103).
  Pulled in after its measures (RUL-8.12-7 to RUL-8.12-10): a probe's r and z edited in its row of *Probes*
  (REV-8.12-2), a moved or exported project's run reading the inputs copied into it (REV-8.12-1), a comparison
  redrawn as its view is chosen, and a picked point that says the run it shows.
  Pulled in at its ship (RUL-8.12-12 to RUL-8.12-15): an exported project's sweep reading the copy's runs
  (REV-8.12-5), `shown` reserved as the shown run's id (REV-8.12-6), each undo step named by its write (REV-8.12-3),
  and the true minus, raised powers of ten and raised ion charges (REV-8.12-4's point 2).
- **WP8.13 — Today's workbench leaves.** Delivered 16 December 2026, [the plan](wp8.13-todays-workbench-leaves.md). Live: `nanopnp gui` opens the rebuilt workbench alone and refuses `--classic`, so a library change that moves a screen is made there alone; the `gui` extra is `fastapi`, `matplotlib` and `uvicorn[standard]`, with Mol* and KaTeX vendored once under `web/vendor/`; the self-test, and each CI leg running it, needs the built front end (`uv run just web`); a user's own themes are served from `gui/web/theme.py` and applied through `state.setTheme`, and *The store* ends Settings' *Runs*; VER-78's `test_gui_states_*.py` draw every tool row of `empty`, `charged-tube`, `uncharged` and `refused`, a later package's tools among them; the project file's `layout` is dropped as it is read and never written, under `nanopnp/project/v0.9`; `states.legacy_comparison` writes an earlier release's comparison for tests; the view-models stay in `gui/web/` until the re-plan (RUL-P8.4-13). REV-8.13-1 waits for the package that next changes each screen, or a chore of its own.

### The platform and the results extended (from the audit)

- **WP8.23 — The plugin interface opened.** Delivered 17 December 2026, [the plan](wp8.23-the-plugin-interface-opened.md). Live: `Registrar.workbench_plugin`'s `title`, `suites`, `kinds`, `settings=`, `terms=` and `holders=`, the suite bar, *Go* and the tree's branches drawn from the listing alone, so a later suite declares itself there; a plugin's items are files `plugins/<plugin>/<noun>/<name>.yaml` indexed in `library.plugins`, undone, exported and moved, and kept unshown when no plugin names their kind (RUL-8.23-1); `Context.queue` and `Context.send` with the page's `server.stream`, and `bottom.register`, for WP8.25's console; a file sent as a multipart part, `interface.Upload`, of any size (RUL-8.23-2), for WP8.14's trajectory; `Command.menu`, `Command.items`, `bus`, `views.retitle` and the fields `slider`, `range`, `multi`, `code` (a plain fixed-width box, RUL-8.23-3) and `colour`, all plugin interface version 0; `Command.group` removed; `frame.states.json`'s `plugin-suite`, `plugin-tab` and `plugin-menu` over the gallery plugin, the measures' contract for these parts.
- **WP8.24 — The results extended.** Delivered 18 December 2026, [the plan](wp8.24-the-results-extended.md). Live: `results.yaml`'s new keys under `nanopnp/results/v0.9`, each with its default (a cut's `axis: points` with `ends_nm`, a map's `layers.streamlines`, `relative` and `relative_floor`, the `set` and `dataset` data entries, the `section` group, `residuals` and each group's `export`), so a later key follows the same rule; the current through a section between the membrane's faces alone, by the indicator form, and never in a reservoir until the author rules (RUL-8.24-2); a figure drawn by Matplotlib on the server through `Project.results.export_figure`, and the data through `export_data`, shared by the form and `nanopnp project figure` and `data` (RUL-8.24-3), for WP8.25's *Copy Python*; `post.streamlines.trace`, `post.sections`, `post.datasets` and `api.results.quantity_differences` as the library's reads; `pore_window` in `plot.data`; a plot series' `errors` and `joined`, plugin interface version 0. REV-8.24-1 is the build review's; REV-8.24-2, a language polishing package, and REV-8.24-3, Export's expansion, are the author's.
- **WP8.25 — Python beside the workbench.** Delivered 18 December 2026, [the plan](wp8.25-python-beside-the-workbench.md). Live: *Copy Python* and *Open in Marimo* on Analysis's plot groups alone (RUL-8.25-2), so another view offers them only by the author's ruling; the script and the notebook name a group by its id and ask the library, through `Project.results.data`, `figure`, `script` and `notebook` (RUL-8.25-1); a notebook is `notebooks/<group>.py`, never written over and copied by `Project.export`, served by one loopback `marimo edit` per project folder whose token stays off its command line; `follow.Follow` reads the stamps of the project's files each second and before each served write, so a later kind of project file joins its list (D4); the plugin `console`, one process per project, IPython where the extra `console` is installed and a plain prompt otherwise (RUL-8.25-3), within D6's limits, its changes refused at the undo and never recorded; the host's `app:show-bottom`, an action's `symbol` and a scene's `commands`, plugin interface version 0; the tokens `--code-keyword`, `-string`, `-number`, `-comment`, `-builtin` and `-name`. REV-8.24-3 now also holds *Export*'s buttons as toolbar icons, the author's note at WP8.25's digest; the console's `project` is read again before a source where its project file changed, and REV-8.25-1 (a write waits behind a slow one) and REV-8.25-2 (a Marimo server outlives a killed workbench) are the author's.

### The workbench's tests made fast and steady (17 December)

- **WP8.30 — The GUI tests made fast and steady.** Delivered 17 December 2026, [the plan](wp8.30-the-gui-tests-made-fast-and-steady.md). Live: the browser tests are `tests/gui/` (`frame/`, `states/`, `suites/`, `views/`), marked `gui` by their folder, outside the tiers, run by the PR's legs `tests (gui-suites)` and `tests (gui-frame)` and never by the push gate (RUL-8.30-4), so a later package's browser test goes there and runs locally under `NANOPNP_REQUIRE_BROWSER=1`; its page comes from pytest-playwright's fixtures over one server per state per worker, which a test resets on entry and never closes outside the plugin (RUL-8.30-6); a browser or server test waits on a condition (`gui_server.until`, `expect(...)`, the page's `state().pending`, RUL-8.30-1), never the clock, which ruff's TID251 and `test_fixed_waits.py` refuse (RUL-P8.5-4); Tiers 1 and 2 sit in folders named after the library's subpackages, every folder a package imported absolutely, no two test modules of one name, and VER-79 (d) holds each test path the records name to the tree (RUL-8.30-5); CI caches Playwright's browser download keyed on the locked version, kept at item 14 (RUL-8.30-2); the plan's caps were waived for it alone (RUL-8.30-3). RUL-8.30-7's chore and REV-8.30-2, owned by Continuum's next change, are open.

### Each suite's second pass, the library of models, Phase 5's residuals, and the composer

- **WP8.14 — The structure's layers and Molecular's second pass.** Delivered 20 December 2026, [the plan](wp8.14-the-structures-layers-and-moleculars-second-pass.md). Live: the project file's `layers` under `nanopnp/project/v0.9`, one list for each molecular model read and written by `ProjectModels.layers` and `set_layers`, which every molecule view draws through `gui/web/layers.py:components`, so a later view of a structure draws the same list (RUL-8.14-4; WB-125); `ProjectModels.set_values`, several values in one checked write; a new molecular model's first file takes C*n* from its chains, and a new model that reads a PQR file stays WP8.17's (RUL-8.14-5; WB-126); `charge.dielectric_transition_nm` the continuum model's, a study's own an override (RUL-8.14-6); the fetch by PDB ID off until switched on, so the workbench reaches no outside address by default, and `NANOPNP_STRUCTURE_SERVER` names its server (WB-109); a `choice` field's `search`, `scenes.molecule(drop=)` and a plot's `Chart(key="above")`, plugin interface version 0; the fixture state `pore-frames` and the browser tests' `EMPTY_PROJECT`. REV-8.14-1 waits for the project's re-plan, REV-8.14-2 for the next change of `Form.tsx`, and REV-8.14-3 is the author's; REV-8.24-2's language polishing package now also holds the digest's rule for keys and names (RUL-p801-5).
- **WP8.26 — Meso's outline editor and charge probe.** Delivered 21 December 2026, [the plan](wp8.26-mesos-outline-editor-and-charge-probe.md). Live: the outline editor's selection held by the server, by project and model, shown and never a step of the history, every vertex tool's press one step (WB-107); `geometry.contour.smooth_vertices`, `isolines` and `snap_to_lines`, `geometry.profile.vertices_from_text` and `plot.data.ResidueCharges.probe` with `ChargeProbe` as the library's reads, so a later tool smooths, snaps, pastes or probes through them (criterion 18); a map's marks' `vertices.selected` and `tools`, drawn as icons alone after *Move* on the strip, the writes `select`, `shift`, `tool` and `paste`, a map scene's `places` under *Zoom to*, a table's `TableWrites.paste` and a view's `beside: "tab"`, plugin interface version 0; a probe mark whose `value` is None where its text names another quantity than the map's; the drawing's `RenderStep`s and *Cancel drawing*, the drawing still off the queue (§5.3.2); the token `--canvas-plot-isolevel`; a narrow form's rows of several fields starting their boxes at one edge, and a pointer's tooltip hidden by Escape wherever the focus is. Meso's pick and probe sending no grid stay WP8.15's (ledger 4.2-9); REV-8.05-2's solver stays Phase 10's. REV-8.26-1 and REV-8.26-2 are the author's; REV-8.26-3's chore folds the digest's two rules, a label standing whole and a form's boxes at one edge, into `docs/design/workbench.md` and the GUI reviewer's checklist (RUL-p801-5).
- **WP8.27 — Continuum and Physics, a second pass.** Delivered 21 December 2026, [the plan](wp8.27-continuum-and-physics-a-second-pass.md). Live: `mesh.quality.worst_elements`, `plot.data.CorrectionCurves.wall_factor`, `materials.corrections.parse_corrections` and `own_sets` as the library's reads, so a later tool ranks elements, draws a wall factor or reads a set's text through them (criterion 18); the history tracks the project's own parameter sets in `inputs/` and no other input (RUL-8.27-2; WB-130); a form section's `folds` and `folded`, a section the model reads none of folded under one sentence (RUL-8.27-3; WB-131); a map pick's answer `{item, field}`, `Context.tab` with Physics' pick, shown study and *Show mesh* held per browser tab, `HandleMark.relative`, a plot series' `muted`, `EquationBlock.unverified` and `scenes.from_plane(..., choosers=)`, plugin interface version 0; a form one of whose labels would be cut beside its box standing them all above (`useLabelsAbove`). REV-249's mark of a new model stays WP8.17's. REV-8.26-3's chore folds the label rule into `docs/design/workbench.md`, amending WB-79, and the GUI reviewer's checklist, and extends the `cut` mark to labels (RUL-p801-5).
- **WP8.31 — The library of models.** Delivered 22 December 2026, [the plan](wp8.31-the-library-of-models.md). Live: `Project.models.used_by`, `built_on`, `studies_of`, `unused` and `impact`, `Project.runs.staleness` and `stale`, and `Project.library`, which WP8.32's screens call and never compute again (QR-13); `tidy`, `fork_for_study` and `send_back`, each one call, so one step of the history (WB-107), `send_back(check=True)` and `impact(values=)` writing nothing; a fork is `variant_of` with `linked: true` on any kind, following one source that is no fork, and a caller that removes a value to mean its default writes the default there (WB-136); `renames.yaml` beside the project file, which no history tracks, so an undone rename keeps its runs current; the user's library at `core/paths.py:library_root` (RUL-8.31-1), its setting and *Open my library* WP8.32's; the shipped models in `data/library/`, which no call writes and whose changed value raises its `version` (RUL-8.31-2); a taken model's `origin`, and an update that lists what its source changed alone (RUL-8.31-3); a study over `pnp-nacl` sets `numerics.continuation: none` itself, so WP8.32's and WP8.17's making of a study sets it. The molecular screens hold a linked variant's other fields until WP8.32.
- **WP8.32 — The project tree, the map and the Library.** Delivered 22 December 2026, [the plan](wp8.32-the-project-tree-the-map-and-the-library.md). Live: `app:show-item`, `app:show-tool` and `app:back` move between screens and the tab's trail of 50 places, so a later way in calls them (WB-133); `gui/web/map.py:ProjectMap` works out the project map and Study setup's one column, whose *Runs* cell WP8.28 extends and which WP8.15 measures; `gui/workbench/outdated.py`, WP8.31's staleness kept and watched, words a run out of date for every screen; `Project.library.differences`, `Project.studies.clone` and `ladder_off`, and `take(study=)`, are the library's reads and writes behind *Change…*, *Clone study* and the ladder's note (QR-13); a study made over a model solved in one step takes `numerics.continuation: none`, kept when its model changes (RUL-8.32-5), so WP8.17's first study does too; a model is made from the Library, and one no study uses stands in the tree only while selected (RUL-8.32-4); the setting *library_folder*; a tree node's `stale` and `app:dialog`, plugin interface version 0; and the browser tests' and the kit's project `shared`. REV-p961-3 is closed.
- **WP8.28 — Study's runs and setup.** Delivered 22 December 2026, [the plan](wp8.28-studys-runs-and-setup.md). Live: `ProjectRuns.sweep_points`, a sweep's points from its folder, `api.results.manifest_differences` and `ProjectStudies.preflight`, what a run builds, reuses and took last time, are the library's reads behind the screens, so WP8.29's sweep form and its estimate read a sweep and a run to come through them (QR-13); `gui/web/runs.py:queue_points` queues chosen points of a sweep on disk, by wave, and `queue_sweep` is written over it, so a new kind of sweep needs no action of its own (WB-140); a run record is read through `gui/web/study.py:record_of` alone, once while its file stands; a sweep opened is read again as each point lands, which WP8.15 measures; a table scene's `levels`, `opens` and `fold`, `pace_ms` and `fit`, its columns dragged to resize in every shared table (WB-143; RUL-8.28-6), a form note's `quiet` and a `multi` field's `columns`, plugin interface version 0; a form table's labels stand above their boxes in a pane under 280 px (WB-82). REV-8.10-5 and REV-8.28-1 are fixed; REV-8.28-2 to REV-8.28-7 are open, REV-8.28-3 WP8.15's and REV-8.28-6 WP8.16's.
- **WP8.29 — The sweep's generators and the cluster script.** Delivered 23 December 2026, [the plan](wp8.29-the-sweeps-generators-and-the-cluster-script.md). Live: an axis's `generate:`, `sample:` and `csv:`, read through `load_sweep`, whose `read_linked=False` reads a sweep whose CSV is gone, and written through `Axis.written`; `SweepDocument.imported`, `sweep.estimate.estimate` and `words`, `ProjectRuns.stage_times` and `sweep.cluster`'s `slurm` and `shell` are the library's reads behind the command line and Sweep (QR-13), so a later screen that times or scripts a sweep calls them; each point of a sample is one warm-start component, so a sample is one wave (RUL-8.29-1), and *Points* draws samples of any count, which WP8.15 measures; the points recorded for seed 7 hold SciPy's engines, a miss put to the author as a VER-62 miss is (criterion 18); a run record's `built_seconds`, the time a stage taken from the store took to build; the workbench's follow watches a linked CSV wherever it lies; a form table's field with no column named by its own label, and a served form's `tips`, plugin interface version 0, which draws each explanation behind an (i) symbol and stands names above their boxes under 400 px. Sweep alone sets `tips`: REV-8.29-1's chore, right after the merge, gives every form both rules and removes it (RUL-8.29-5, RUL-8.29-6; RUL-p801-5), and settles REV-8.26-3's label rule.
- **WP8.15 — The performance package.** Delivered 24 December 2026, [the plan](wp8.15-the-performance-package.md); its measure on the graphics card (criterion 7) has left the package for a chore, after one refused attempt (RUL-8.15-5; REV-258). Live: every array of an `Arrays` answer carries a key, and `Source` names the keys it holds, so a view that reads through it is sent no array twice (criterion 16); a view kind that draws on a graphics context gives its handle `rest` and `wake`, plugin interface version 0, or stays outside the eight kept alive (WB-146); a store's file `cleaned` and the topic `frame:store`, which every screen that says what is built listens on (WB-147); served reads work one at a time through `gui/web/turn.py`, so long work beside the page calls `TURN.make_way` between its steps; `outline_plan` lists a sweep's points before its plan is known, and a write or a script waits for the whole check (REV-8.15-1, kept by the author); a kept answer is dropped by the stamps of what it depends on, each held by VER-124 (k) to (r). The close runs `frames.cjs`'s marks `bytes`, `redraw`, `cold`, `control` and `big` again, on the kept projects `fine` and `big`. The big project meets RUL-8.15-4's targets but for one change in twenty on the project map (REV-8.15-2, WP8.16's).
- **WP8.16 — The audit and polish.** Delivered 24 December 2026, [the plan](wp8.16-the-audit-and-polish.md). Live: VER-88 (e) reads every literal text of two words or more under `gui/`, and the kit's mark `words` every state, so a later screen's texts are held as they are written (WB-52); a library message reaches a screen through `gui/web/fields.py:plain` with the look, which puts a field's label for its case path and each number in the unit shown; every number a screen shows goes through `Look.text`, `Look.unit` or `Look.display`, and every form through `ServedForm.shown_in`, so WP8.17's and WP8.18's screens follow *Units* (WB-149); a box of a case path in M or e names in `reads` the unit a bare number is read in; `core.quantities.in_si` holds the conversions (QR-13); a stage recorded with new figures shows them in *Record* with no further code, a unit read from the key's suffix (WB-148); a strip's tool with a `menu`, a scene's switch with an `icon` and an action's `beside`, plugin interface version 0; a difference of two runs is a `DifferenceGrid` of cells of two sizes, at most 750,000, its colours centred on zero by `plot.data.map_scale`'s `centred` on the map and in a saved figure (§5.3.5; RUL-8.16-16). The audit's 203 states and the ledger's walk are in `docs/design/audit/wp8.16.json`, `wp8.16-criteria.md` and `wp8.16-ledger.md`, which the close reads (criteria 4 and 14). REV-8.15-2 is changed and measured again by the close; REV-8.16-2 waits for the next change of Analysis's maps, REV-8.16-3 for a chore, and REV-8.16-6, a typed number that a key may lose in a tool's form, for Phase 8. REV-8.16-4, customising every aspect of a plot, is the author's and has no package yet; REV-8.24-3 is beside it. REV-8.16-5, a difference on a logarithmic scale, is the author's too.
- **WP8.17 — The guided route and the full guide.** Delivered 26 December 2026, [the plan](wp8.17-the-guided-route-and-the-full-guide.md). Live: `gui/web/route.py` reads each step's control, state and refusal from the project, so a later change of a lit control changes its step there, and VER-126 (i) and (l) fail where the control is gone; `Project.first_study` is the one call behind every start from a structure (WB-151), and `structure.orient.chain_group` gives a file's point group; an empty table, plot, map or molecule holds the button of its scene's `leads_to` or its form's, and `test_gui_scenes.py:NOTHING_MISSING` lists the ones that ask for nothing, so WP8.18's screens do so too; a suite registers what it holds by an item's name through `Opened.follows` and by a folder through `Opened.forgets`, which the tests walk; `ProjectFile.deleted` lists the deleted studies whose runs are kept, and `ProjectStorage.clear_deleted` alone removes them (WB-153); `io.defaults.VALIDATED_CORRECTIONS` is what a new physics model and *Reset* write (WB-154); a tool state's `held`, plugin interface version 0; every write of a page carries the mark of the project that it laid out, in `X-Nanopnp-Made` (RUL-8.17-9); `structure.read.load_universe` alone turns a reader's error into a refusal; the guide's pages under `docs/guide/workbench/`, to which WP8.18 adds the composer's; and the kit's project `empty`. REV-240, REV-241, REV-242, REV-249, REV-8.08-1 and REV-8.08-3 are fixed.
- **WP8.18 — The composer's tool.** Delivered 26 December 2026, [the plan](wp8.18-the-composers-tool.md), a stack of two. Live: `physics.terms` names a coupled model's terms, keyed only when set, and a list equal to its base is the base; `physics/registry.py`'s `controls` and `composed` hold the rules once, and the solve, the chips and the refusals read them (QR-13), so a new term or switch gets its chip with no code in a screen; `Registrar.term` is the door for a single term, one name one term across packages, and a variant whose added term can never fit its base is refused (RUL-8.18-3); a composed model takes `numerics.continuation: none` alone (NUM-18); each switch of terms stands at the equation it changes and in no form (WB-157), so a link to one goes through `data-control` in the view; every force that the solve applies is named under the momentum (WB-158); `scenes.equations`' chips, offers and unsolved cards, plugin interface version 0; the renderer's servers marked `terms` hold a package of two terms (`composer_terms.py`). A term that the user writes is REV-8.18-1, the project's re-plan's; the form's hidden status, which keeps the words of a note that has gone, is REV-8.18-2, a chore's.
- **WP8.19 — The close.** Delivered 27 December 2026, [the plan](wp8.19-the-close.md), a stack of four (RUL-8.19-5). 42 of the 56 open review items fixed, each mark measured again in [the audit](../../design/audit/wp8.19.json), criterion 7 met on the card (RUL-8.19-9; REV-258), and the *End-of-phase report* below. Live: a saved figure follows *Charge colours* through `positive` (RUL-8.19-3); a difference offers two scales (RUL-8.19-6); the undo history holds 1 GB (RUL-8.19-7); a plugin's `state.get` is held by project, and `state.shared` for them all; Lumino's repair is `web/patches/`, applied at each install, until its pull request is taken (REV-8.16-3); a box that finds its choice by typing goes through `Form.tsx:SearchControl`, which holds a value read while a text is typed (VER-125 (q)); a map's marks are read before the molecule beside it; `nanopnp prepare --keep-height` and a file from OPM keep the file's height (RUL-8.19-8). `/np-ship phase 8` adds the platforms, QR-07's whole solve and the fold, and its merge takes `v0.9.0`. Then `/np-plan project` (RUL-P8.4-13).

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The trial: its reach, the kit, the marks, a miss | **Settled by the author, 4 to 6 December 2026** (RUL-P8.1-1 to RUL-P8.2-14; RUL-8.02-3) |
| 2 | The rebuild's seven decisions, as *Design decisions* has them | **Settled by the author, 6 December 2026** (RUL-P8.3-1 to RUL-P8.3-7) |
| 3 | REV-273's points 2 to 6; REV-235's and REV-237's questions | **Settled by the author, 7 December 2026, at WP8.04's design round**: points 2 to 6 as proposed, with the tree, a properties pane and a split, tabbed view area side by side (WB-65, WB-67), and REV-235's and REV-237's questions as the boards drew them (WB-66, and WB-68 for the folded tree) |
| 4 | REV-273's point 1, every run in Data | **Settled by the author, 15 December 2026, at WP8.12's design round**: *Data* grouped by study, *Shown run* following the project's newest run (WB-115; RUL-8.12-6) |
| 5 | The server's interface to the page, its transport and its names; the build's tools, each vetted and pinned; the release the install pages name before `v0.9.0`; how a digest pairs today's screen with the new | The server's interface and the build's tools **settled at [WP8.03's plan](wp8.03-the-ground.md), 6 December 2026**: five routes behind one guard, events sent by the server, a plugin's Python side as named functions, and Vite, TypeScript and Lumino pinned (its D1, D2, D5); the release **settled by the author** at WP8.04's plan, the release's package first and the source beneath it (RUL-8.04-3); the digest **settled by WP8.06's plan**: a detail card's *before* is today's screen in the same state |
| 6 | REV-262's two questions | **Settled by the author, 8 December 2026** (RUL-8.06-2, RUL-8.06-3) |
| 7 | The composer's tool, its screens and what it may compose | What it may compose **settled by the author at [WP8.18's plan](wp8.18-the-composers-tool.md), 26 December 2026**: a registered coupled model's terms, each kept or left out, and single terms that installed packages register, mixed freely (RUL-8.18-1); the round shows one working cut and two drawn boards (RUL-8.18-2). Its screens **settled by the author, 26 December 2026, at WP8.18's design round**: the model put together from its chips, with a column of the terms that can be added beside them, and each switch of terms at the equation it changes (WB-156, WB-157; RUL-8.18-5, RUL-8.18-6) |
| 8 | Whether a version of the plugin interface is kept stable | **Carried**: the author, when asked for; not before (RUL-P8.3-6) |
| 9 | The audit of 13 December 2026: its scope, its packages and their order, undo, the frame's three changes, a click on a map, Mesh's parts, the curve against pH, the fetch, the corrections and when the project re-plans | **Settled by the author, 13 December 2026** (RUL-P8.4-1 to RUL-P8.4-13) |
| 10 | The audit's Wireframe B for Analysis, and how *Data* groups runs and sweeps | **Settled by the author, 15 December 2026, at WP8.12's design round**: layout B opens, tiles one command away, a run chosen in each view's strip (WB-113, WB-114; RUL-8.12-4, RUL-8.12-5), and *Data* as decision 4 |
| 11 | The fetch's and the cluster script's command names; the console's process and its limits; Marimo's pin; the relative difference's floor | Each package's plan: WP8.14, WP8.29, WP8.25 and WP8.24. The fetch's **settled at [WP8.14's plan](wp8.14-the-structures-layers-and-moleculars-second-pass.md), 20 December 2026**: `nanopnp project fetch PROJECT PDB_ID`, the entry as deposited. The console's and Marimo's **settled at [WP8.25's plan](wp8.25-python-beside-the-workbench.md), 18 December 2026**: IPython's prompt where it is installed, by the author (RUL-8.25-3), one process per project folder with the plan's D6 for its limits, and the pin kept at `marimo>=0.26.0`. The cluster script's **settled at [WP8.29's plan](wp8.29-the-sweeps-generators-and-the-cluster-script.md), 23 December 2026**: `nanopnp sweep script PLAN --scheduler slurm` or `shell`. The floor's **settled at [WP8.24's plan](wp8.24-the-results-extended.md), 18 December 2026**: 10⁻³ of the first run's largest magnitude, unless the plot group sets its own (its D6) |
| 12 | The audit's multiscale workflow, its trajectory datasets, inverse design and a trial of another dock | **Carried** to the `/np-plan project` after Phase 8's close (RUL-P8.4-13), from [the input note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-1) |
| 13 | How a shared server resets the state a test reads; the solved fixtures' key and lock; which polling helper, if any, keeps a `noqa` | **Settled by [WP8.30's plan](wp8.30-the-gui-tests-made-fast-and-steady.md), 17 December 2026**: a reset at each test's entry, built once per run under a lock by name, `gui_server.until` alone (its D2 to D4) |
| 14 | Where the user's library lives and how it is reached; which presets ship; the keys of a recorded source and of a fork | **Settled at [WP8.31's plan](wp8.31-the-library-of-models.md), 21 December 2026**: by the author, the user's nanopnp folder, a project folder that `NANOPNP_LIBRARY` moves (RUL-8.31-1), three physics models and a starter pore (RUL-8.31-2), and an update that lists what its source changed (RUL-8.31-3); by the plan, the keys `version` and `origin`, a fork keeping `variant_of` (its D4, D9) |
| 15 | The screens' details the boards leave open: the Library table's columns, the chooser's layout, the map with many studies | **Settled by the author at [WP8.32's plan](wp8.32-the-project-tree-the-map-and-the-library.md), 22 December 2026**: five columns, with a line nanopnp writes (RUL-8.32-1), the board's three columns (RUL-8.32-3), and a map that scrolls sideways (RUL-8.32-2); its digest the verdict (RUL-P8.6-3) |
| 16 | The library round: when and in how many packages it is built, a second design round, and what moves from WP8.28 and to WP8.17 | **Settled by the author, 21 December 2026** (WB-132 to WB-139; RUL-P8.6-1 to RUL-P8.6-4) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Verdicts at three design rounds (AJ8) | WP8.04, WP8.12, WP8.18 | The package waits |
| A verdict on each package's digest of its screens (§8.4.4), a suite's beside today's (RUL-P8.3-5) | WP8.04 to WP8.10, WP8.12, WP8.14 to WP8.18, WP8.20 to WP8.29, WP8.32 | The package waits |
| A measured current–voltage file, if the author wants one beside the paper's measured currents already kept | WP8.24 | The paper's measured currents serve, and a made-up file tests the residuals |
| A ruling on each thing today's shell does that the rebuilt one lacks | WP8.13 | Today's shell stays |
| The stored Google login, `NANOPNP_COLAB_ADC`, still valid (RUL-8.01-1), and the author's word that their other Colab session has ended | WP8.19, which makes WP8.15's card measure in one attempt (RUL-8.19-2) | Given while WP8.19 was built, with up to three runs more to check a fix (RUL-8.19-9). The card was measured on 27 December in two runs, and criterion 7 is met (REV-258) |
| Merges | Each package | It waits |
| Nothing more for WP8.30: no screen changes, so no digest | WP8.30 | — |
| Rulings at WP8.31's plan: where your own library lives, and which presets ship | WP8.31 | Given on 21 December 2026 (RUL-8.31-1 to RUL-8.31-3) |
| No second design round: the boards of 21 December stand, and WP8.32's plan asks its details (RUL-P8.6-3) | WP8.32 | — |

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
| WP8.20 to WP8.29 | 1 | VER-78 on the rebuilt workbench; each package's own claims |
| WP8.22 | 1 | An undone edit restores the files (criterion 17) |
| WP8.14, WP8.24, WP8.29 | 1 | The new library numbers (criterion 18); VER-116 (a) to (g) for WP8.14's; VER-123 (a) to (i) for WP8.29's, (b) the sample planned again from its seed |
| WP8.23 | 1 | The kept plugin test, extended (criterion 19) |
| WP8.25 | 1 | VER-115: a change from the console or a notebook reaches the workbench (criterion 20) |
| WP8.30 | 1 | The guard test, reading `tests/gui/` and `tests/tier1/gui/` at any depth from the source tree, refuses a fixed wait; VER-79 holds each test the knowledge base and the specification name to the tree; the five steady runs are read from the pull request's checks on one head and recorded in WP8.30's plan, not a test (criterion 21) |
| WP8.31 | 1 | FR-50 in the library: VER-119 (a) to (j), criteria 22 and 23 |
| WP8.32 | 1 and the browser suite | VER-120 (a) to (m), criterion 24 and each write's undo among them; VER-78 on the new tree; VER-108 (f) on the study's map |
| WP8.15 | 1 and the component tests | VER-124 (a) to (r); criteria 6, 7 and 16 by the kept scripts, on the card as RUL-P8.3-7 rules (the card's measure by WP8.19, RUL-8.19-2) |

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

   > **Outcome (WP8.15) — met on every view in software.** On 108,052 to 438,776 triangles a map first draws in 0.6 to
   > 2.0 s, the slowest the first page of a fresh server; the drag and the zoom together take at most 47 ms, a typed cut
   > 93 ms and a vertex 31 ms, each at the 95th percentile, and Mol* and the 3D view are built once
   > ([the audit](../../design/audit/wp8.15.json), `after`, taken after the package's reviews).
7. **Speed on a Colab T4** (RUL-P8.3-7): the drag within 33 ms; the zoom within 33 ms where the empty page's
   is, else reported; the charge map's redraw within 200 ms (WB-23; REV-258) (WP8.15; WP8.19 makes the measure, in
   one attempt and up to three runs more to check a fix, RUL-8.19-2 and RUL-8.19-9). Predicted: the drag
   passes; the zoom and the redraw unknown.

   > **Outcome (WP8.15) — not measured.** Of the two attempts that WP8.15's D10 allows, Colab refused the first on 24
   > December 2026, before anything was uploaded, and the second is left for a chore (RUL-8.15-5). No speed on a card is known, so
   > this is neither a pass nor a miss (REV-258). In software, on the same steps, the drag takes 29 ms and the zoom
   > 47 ms where the empty page's takes 32, and the charge map's redraw 122 ms at the median and 1,548 ms at the 95th
   > percentile ([the audit](../../design/audit/wp8.15.json), `after`).

   > **Outcome (WP8.19) — met on the card, on 27 December 2026.** At the 95th percentile the drag takes 28.8 ms and the
   > charge map's redraw 92.8 ms. The zoom takes 46.3 ms where the empty page's takes 45.3, so it is reported and gates
   > nothing. The drag and the zoom were drawn through Vulkan and the redraw through OpenGL, because through Vulkan the
   > browser takes the molecule's graphics context (REV-8.19-6). A first run that day had found the redraw at 814.5 ms and
   > the empty page's zoom timed 16 ms short; both were mended before this one (REV-258).
8. **Every number shown is the library's**: a probe, a cut, a table's and the pointer's value equal its read within
   10⁻¹² (C3), by `exact.py`, a probe's check that WP8.05 extends to a cut and a table and WP8.21 to the pointer's
   value, at each package that shows one; QR-13 by review.
9. **FR-32**: the results file read back equal, a v0.8 project's comparisons read once, a definition's variable
   equal to its closed form at sampled points, Tier 1 (WP8.11); each plot type of the tree reads what the
   library samples (WP8.12).
10. **FR-36**: the route runs from a clean project to a conductance, by a smoke test and review (WP8.17).
    **FR-40**: a model composed from a registered model's terms equals it by content hash, Tier 1; the tool by
    review (WP8.18).
11. **REV-274's five details are shown**, and each review item the phase owns is fixed or ruled (§8.4.6).
12. **The guide is whole**: each suite, the route, the composer, the install and the plugin page, in the strict
    build (VER-45).
13. **Tiers 1 and 2 pass on Linux, macOS and Windows** on the close's own run (AY4). For v0.9.0, macOS is waived where
    GitHub gives no machine (RUL-8.19-11).
14. **The audit is folded in** (RUL-P8.4-1): each finding of [the ledger](audit-ledger.md) is fixed in its package or
    dropped by the author's ruling, walked by review at WP8.16 and at the close. A line still open is carried as a
    review item on the author's word.
15. **The views get the width** (WB-103): at 1280 × 800, with the tree and properties at their default widths, the
    view area is at least 760 px wide (676 px at the audit), and at least 1,200 px in focus mode, measured by
    `render_workbench.py --kit` on a 1280 × 800 state that WP8.20 adds to `frame.states.json`, with the view area's
    width a measure WP8.20 adds to `kit.cjs`'s frame phase (WP8.20). Predicted: 802 px and 1,228 px.
16. **A mark moves without the mesh**: a probe, a cut or a pick on Continuum's mesh of 100,000 triangles sends no
    triangle again, by the bytes of its reads on a state of that size that WP8.15 adds to `continuum.states.json`
    (WP8.15); a molecule keeps its camera through a change of its look, and not through a change of its files, by a
    kept test (WP8.21). Predicted: both pass once the mesh is held and the camera is kept while the files are
    unchanged.

    > **Outcome (WP8.21) — the molecule's half passes, keyed on its framing, not its files.** A change of look renames
    > the colours' file, so the camera is kept while the scene's `framing` and the document's own `camera` node are
    > unchanged; VER-103 (w)'s two camera tests pass ([the plan](wp8.21-the-shared-views-second-pass.md), item 9).

    > **Outcome (WP8.15) — the mesh's half passes.** On 108,052 triangles a probe reads 1,159 bytes where it read
    > 2,281,491, and no scene; a part or a band picked reads the scene with no array the page holds, 35 kB in all. Meso's
    > pick reads 26 kB for 1.06 MB, and Analysis's cut 35 kB for 141 kB
    > ([the audit](../../design/audit/wp8.15.json), `bytes`).
17. **Undo restores**: an undone edit restores the project file, the results file and each item's and each sweep's
    file byte for byte, and a redone one restores the edit; an input file the edit added stays (RUL-8.22-4), Tier 1
    (VER-111; WP8.22). Predicted: passes.
18. **Each new library number is tested**, Tier 1: streamlines of an analytic axisymmetric flow within 10⁻⁶,
    relative, of its closed form, the integrator's tolerance set below it (WP8.24); the current through every
    cross-section between the membrane's faces, by the indicator form with its band there (NUM-24), equal to the
    run's within 10⁻⁶ of the largest species current, the solve's own tolerance (WP8.24; RUL-8.24-2; VER-114 (d)); residuals
    against a made-up dataset within 10⁻¹² of their hand values, as C3's exact reads (WP8.24); the averaged net
    charge against pH within 10⁻¹² of PHY-16 step 3's NOTE, each group's fraction rounding to the solve's charge
    (WP8.14); a sampled sweep planned again identically from its seed (WP8.29). Predicted: each passes; a miss of the
    streamlines is fixed in the integrator, not argued.
19. **The plugin interface is open**: a plugin built apart adds a suite, an item kind, a bottom-panel tab and a queue
    job, by the kept test on `examples/plugin/` (K9, K10) (WP8.23). Predicted: passes.
20. **Python reaches the workbench through the library**: a change made in the console or a notebook goes through
    `nanopnp.api` and the workbench shows it, Tier 1 (WP8.25). Predicted: passes.
21. **The GUI tests wait on conditions and run steadily** (RUL-P8.5-3, RUL-P8.5-4; RUL-8.30-3): no `time.sleep`,
    `wait_for_timeout` or `networkidle` in the browser suite, `tests/gui/`, or Tier 1's GUI tests, `tests/tier1/gui/`,
    refused by ruff's TID251 and a guard test, a `noqa` with its reason the only exception; and the pull request's CI
    passing on five consecutive runs of one head, the package's last that changes more than prose, with no rerun of
    a failing test (WP8.30). Recorded in WP8.30's plan, gating nothing: the Tier 1 shard's `tests (tier1)` time in the
    step summary, the median of three runs before; the same of the converted suite before the tests move; and each
    test leg's median after, the slowest set against the first. Predicted: both pass; 14 to 17 min before, 10 to 12
    min after. A run that fails is a flake to fix in the package, never a rerun.

    > **Outcome (WP8.30) — no fixed wait stands in the GUI tests, and five runs in a row pass.** Ruff's
    > TID251 bans `time.sleep` in `tests/gui/` and `tests/tier1/gui/` at any depth, and `test_fixed_waits.py`
    > refuses `wait_for_timeout`, `networkidle` and a `time.sleep` off a `noqa: TID251` line over the 55 files it
    > reads; a planted wait fails both. The `tests (tier1)` median was 931 s before and 1,083 s converted, on two
    > workers and runners whose speed varied by up to twice. The PR's run 50172301117 on `9b8870d`, its tree beyond
    > prose the package's last, passed every leg on five whole attempts with no rerun of a failing test. The medians
    > after, over attempts 1 to 3: `tests (tier1)` 338 s, `tests (tier2)` 280 s, and the browser legs `tests
    > (gui-suites)` 639 s and `tests (gui-frame)` 397 s, side by side; the slowest, 639 s, is 31 % under the first's
    > 931 s and within the predicted 10 to 12 min. Each attempt's seconds are in
    > [the plan](wp8.30-the-gui-tests-made-fast-and-steady.md), item 23. Both pass.

22. **The library answers for its models** (WP8.31; FR-50; RUL-P8.6-4), Tier 1, on a fixture project whose users of
    each model are listed by hand in the test: *used by* names exactly those studies, sweeps, linked forks and
    pairings, for each kind, and `ProjectModels.delete` refuses on each; a run reads stale exactly when a model file it
    recorded now gives other values than its record, a sweep's point against its own member, so that a fresh sweep
    reads no point stale and a study's own value alone makes none stale, and an edit's impact names those runs before
    it is made; a study naming a fork of each kind keys as the same study naming the fork's merged body written whole,
    the fork follows its source in the project at the next read, and *Send back* writes the source's values it names
    and no other; *Tidy unused* deletes no model that a study, sweep, fork or pairing names. Predicted: passes.
23. **A project stays whole** (WP8.31; FR-32, FR-50; §8.2.17 S11; RUL-P8.6-4), Tier 1: a model taken from the user's
    library or a preset keys the same with the user's library folder, a temporary one the test names, removed, and an
    export holds it; an offered update lists each value it changes, old and new, taking it writes exactly those values,
    and ignoring it writes nothing; a preset's file is never written. Predicted: passes.
24. **A row brings up its screen** (WP8.32; WB-132, WB-133, WB-138; RUL-P8.6-4), in the browser suite: in each fixture
    state, selecting each row of the project tree brings up its suite at its tool, and *Back* returns to the earlier
    one; a project opens on the map; the tree's, the map's and the Library's lists and counts equal the library's
    answers, and each number shown equals its read within 10⁻¹² as criterion 8 has it. Predicted: passes.

## End-of-phase report

Measured on the close's own tree on 27 December 2026, in Playwright's Chromium 159.0.8154.112 on SwiftShader, on the
sessions' container of four cores, at 1440 × 900 unless a state names its own size. Every mark's number, by view and by
file, is in [the audit](../../design/audit/wp8.19.json); no solve was timed for a mark, and QR-07's whole solve was run
on its own at the ship. The commits:

- K1, K2, `cut`, `words` and the view area's width: `1b56aeb`. No markup, style or word changed between it and `f7e094f`.
- C1, C2, K7, P2, `bytes`, `redraw`, `cold` and `big`: `633ae41`, with nothing else running.
- K3, K11, and Analysis's C3 and P3: `f7e094f`. Item 60 changed code after it, and the marks that it reaches were taken
  again.
- The card's: `633ae41`, on a Colab Tesla T4.

The ship's screen fixes and the review of part 4 changed styles, words and the drawing of a map's key after these, so
the marks below are the later takes where one was made (the audit's `after_the_ship`):

- K1, K2, `cut`, `words`, K3, K11 and Analysis's C3, on the 84 states of Analysis, Meso, Molecular and the shared views:
  the review's code. Analysis has one state more since, so the states are now 229.
- K1, K2, `cut`, `words`, K3 and K11 on the other 145 states, and C1, C2, K7, P2, the redraw and the empty page's
  control in software: `e503172a5`, the speed marks alone on the machine. Continuum's keys missed one action at their
  first take, beside three other measures, and met alone: the script checked a build before it had ended (mended in
  `68a3d09eb`). From `e503172a5` up to and including the fix of REV-8.19-13, no file under `web/` changed. Under `src/`
  three things did: the text of two log lines, the refusal of a damaged structure file, and how the server reads the
  queue, a study's runs and a model's stages while a run or a build ends (REV-8.19-13). No mark was taken again after
  these.
- Not taken again: the card's measure, P1, P3, the bytes, the cold views, the big project and the shared views' C3.

A number that only a record holds names its record. The three platforms ran at the ship (criterion 13;
`np-ship/phase.md`, steps 3 and 4).

- **QR-07's whole solve** (`docs/project/speed-up.json`, `whole`; recorded, not gated; RUL-7.16-2), on `a3d7a382a` with
  nothing else running: 1,499 s of wall against 2,000 s, 1,469 s of it the solve, and a peak of 8,205 MiB (8.0 GiB)
  against 9.6 GiB; 108,512 cells and 1,000,560 unknowns, with UMFPACK. The container's processor was an Intel Xeon at
  2.10 GHz, 4 cores and 15.7 GiB, not the 2.30 GHz one that QR-07's NOTE names for its two bounds.

- **The trial's marks** (a record: [the trial's report](../../design/trial/report.md); WP8.01, 5 December). The trial's
  screen left the tree at WP8.01's ship, so its seventeen marks were not run again. Fifteen passed. C2 missed on Plotly:
  its pan and zoom took 172 ms at the 95th percentile against 100 ms in software, and 266 ms against 33 ms on the T4. K4
  missed on Plotly's `mesh3d` route alone, as the author ruled (REV-8.01-2). The machines were the container
  (`ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`) and the T4
  (`ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA Tesla T4 (0x00001EB8)), NVIDIA)`).

- **WP8.02's marks** (a record: [its report](../../design/trial/map-report.md); 6 December). A canvas of the project's own
  and vtk.js both met every mark in software. On the T4 the drag met 33 ms on both, at 29.7 and 29.9 ms, and the zoom took
  about 47 ms on every route that did not redraw inside a step.

- **The audit marks** (criterion 4), over the 229 states of the nine states files:

  | Mark | Runs | Failing |
  |---|---|---|
  | K1, no axe-core violation of an A or AA rule | 456 | 0 |
  | K2, the project's measures of contrast and target size | 912 | 0 |
  | `cut`, no text cut in its box | 912 | 0 |
  | `words`, no refused word on a screen | 229 | 0 |
  | K3, every action by keys alone, in both themes | 440 | 0 |
  | K11, the dock's structure and its keys, by file | 9 | 0 |

  K3's 440 actions are those of all nine files, each in its later take. At its first taking, at `1b56aeb`, it missed one: a
  residue typed in Molecular's *Charge edit* was taken wrongly, once in twelve runs, because the box kept the residue that
  it held. This was a fault of the workbench, and it could have changed a solved field unseen. Item 60 found the cause and
  fixed it for every box that finds its choice by typing (REV-8.19-7; VER-125 (q)). K3 was then taken again on Molecular
  and Study, the two suites that have such a box, and all 114 actions hold.

- **The speed marks in software** (criterion 6). Each time is a 95th percentile, except C1, which is the slowest of five
  fresh pages, and the view named is the slowest:

  | Mark | Line | Slowest view | Number |
  |---|---|---|---|
  | C1, a map first draws | 5,000 ms | Continuum, 109,694 triangles | 1,769 ms |
  | C2, the drag and the zoom together | 100 ms | Physics and the fine Continuum | 44.3 ms |
  | K7, a typed cut redraws | 200 ms | the shared views | 112.1 ms |
  | P2, a vertex follows | 100 ms | Continuum | 29.4 ms |
  | P1 and P3, Mol* and a 3D view built once through a move | once | every view that draws one | once |

  On the shared views' map of 438,776 triangles the first draw takes at most 1,614 ms and the drag with the zoom 44.2 ms.
  Against the take of `633ae41`, the first draws and the typed cut are slower (K7 then 77.6 ms) and the drag is a little
  faster; every line holds. The difference is the machine's: at the ship `633ae41` and `33a6874a4`, whose `src/` and
  `web/` are those of `bdac41e88`, were measured in turn, alone, twice each. K7 took 115.1 and
  113.6 ms on the older code against 109.5 and 99.9 ms, and the software redraw 122.5 and 107.4 ms against 111.1 and
  114.5 ms. The map's key drawing therefore costs nothing that can be measured there, and the card was not measured
  again for it: its 92.8 ms is of `633ae41`.
  Two further measures gate nothing. The big project, of 1,000 solved points and 50 studies, is ready within 5.6 s, opens
  a view within 1.2 s and answers a change within 595 ms, inside each of RUL-8.15-4's targets.

- **The speed on a graphics card** (criterion 7; a Tesla T4, driver 580.82.07). At the 95th percentile:

  | Step | Number | Line | Beside it |
  |---|---|---|---|
  | The drag | 28.8 ms | 33 ms | the empty page's drag, 28.7 ms |
  | The zoom | 46.3 ms | none: the empty page's zoom is over 33 ms (RUL-P8.3-7) | the empty page's zoom, 45.3 ms |
  | The charge map's redraw | 92.8 ms | 200 ms | in software, 92.6 ms; 117.4 ms at `e503172a5` |

  The drag, the zoom and the empty page were drawn through Vulkan and the redraw through OpenGL, because through Vulkan
  the browser takes the molecule's graphics context (REV-8.19-6). The two runs of the day took 0.04 and 0.05 of a Colab
  compute unit. The first gave a redraw of 814.5 ms, whose cause was mended before the second (REV-258). Two of the runs
  that RUL-8.19-9 allows were not used.

- **Exact values** (criterion 8, C3). The largest difference is 0 over the shared views' 20 probes, 20 points under the
  pointer and three cuts of 400 points, and over Analysis's 20 map probes, its cut of 400 points, 100 probe values, 5
  quantities and 45 section values. Each text, name and unit is equal too.

- **The bytes a mark sends** (criterion 16). On 108,052 triangles, whose scene is 2.24 MB, a probe reads 1.2 kB and no
  scene, and a part or a band 41 kB. A pick on Meso reads 36 kB of 1.04 MB, and a cut on Analysis 36 kB of 110 kB. No step
  sends an array of the mesh again.

- **The views' width** (criterion 15): 802 px at 1280 × 800 and 1,228 px in focus mode, against 760 and 1,200 px.

- **The criteria's walk** (K4; [the walk](../../design/audit/wp8.19-criteria.md)): of WCAG 2.2's 55 A and AA criteria 46
  pass, none fails and 9 are not applicable. The walk found eight faults, on 1.4.4, 1.4.10, 1.4.12 and 2.4.7 and in the
  changed values' table, each mended with a test in the workbench's own code. One gap in a dependency is repaired by a
  patch: Lumino's drag of a tab in a scrolled bar (`web/patches/@lumino+widgets+2.11.0.patch`; REV-8.16-3), whose pull
  request is the author's to send. The trial's report gives the repairs made by a library's own options.

- **What the workbench before it did** (criterion 3; a record: [the list](what-todays-workbench-does.md), WP8.13's D1).
  Of its 52 lines, 44 were present in the rebuilt workbench. Three were restored: the licence in *About*, *Modified only*,
  and a suite's message that its plugin did not load. Two were kept by the author, the user's own colour themes
  (RUL-8.13-1) and the store's size with its clean-ups (RUL-8.13-2). One was built by WP8.27, and two left by a ruling.
  The older workbench has left the tree.

- **The audit's ledger** (criterion 14; [the walk](../../design/audit/wp8.19-ledger.md)): of 125 lines 111 hold, 12 hold by
  a ruling that takes the place of a fix or moves it, and 2 were fixed in the walk. None is open.

- **The versions shipped:** React 19.3.1, React Aria Components 1.23.0, Lumino's widgets 2.11.0 with the patch above,
  plotly.js 4.3.1, Mol* 5.13.1 and vtk.js 38.2.13, measured in Chromium 159.0.8154.112.

- **The sizes,** on `bdac41e88`. The wheel is 6,263,247 bytes and the built page 13,149,501. The host has 18,751
  hand-written lines (`.ts`, `.tsx` and `.css` under `web/src`), and each plugin:

  | Plugin | Lines | Built bytes |
  |---|---|---|
  | views | 11,983 | 10,879,791 |
  | study | 1,065 | 21,524 |
  | library | 987 | 19,269 |
  | console | 950 | 20,014 |
  | analysis | 437 | 6,583 |
  | about | 127 | 3,588 |
  | molecular | 84 | 1,163 |
  | meso | 69 | 873 |
  | continuum | 66 | 814 |
  | physics | 54 | 783 |

- **The plugin interface** is version 0, and may change until v1.0 (RUL-P8.3-6). The changelog's notes name each break
  since WP8.03 under **Changed** or **Removed**: `Form` and what it writes (WP8.04), `Tool.pane` (WP8.06), a number field's
  `set` and a served tool's `states`, which answers for every item (WP8.20), a map's bar and its values, which are in the
  bar's coordinate (WP8.21), and a field's help behind its (i) symbol, with a served form's `tips` gone (pull request
  1044). Every other change adds to it.

- **The author's verdicts** ([the records](../../design/reviews/)):

  | What | Verdict |
  |---|---|
  | The frame's design round (WP8.04) | layout A preferred at both widths, B and C rejected; the 20 cards of the built frame kept |
  | Analysis's design round (WP8.12) | layout B, with tiles one command away; the built screens 10 of 13 kept, 3 changed |
  | The composer's design round (WP8.18) | the working cut and the builder's column together; the built screens 10 of 10 kept |
  | The project tree and the library's round (21 December) | the project map and the Library suite preferred, two boards borrowed from, one rejected; the built screens 6 of 6 kept |
  | The five suites moved, beside the older screens | Physics 2 of 13 kept and 11 changed; Continuum 7 and 7 of 14; Molecular 15 of 15 kept; Meso 12 of 14 kept, and the 90th percentile chosen for the charge map; Study 14 of 15 kept |
  | The guided route (WP8.17) | 16 of 16 kept |

  Every change marked was built in its package or recorded as a review item. The other digests are in the same folder. Three
  screens of this package, the map's column, Analysis's narrow tree and a long list in a table's cell, were chosen by the
  main session on the author's delegation; the author confirmed all three at [the close's
  digest](../../design/reviews/2026-12-27-close.md), with `keep` on its three other cards (RUL-8.19-10).

- **The review items** (§8.4.6). None is open. Sixteen items that this phase raised go to `/np-plan project`:
  REV-8.12-7, REV-8.14-3, REV-8.16-4, REV-8.18-1, REV-8.19-2, REV-8.19-4 to REV-8.19-6, REV-8.19-8 to REV-8.19-12, the
  screen faults found at the ship, REV-8.19-14, two faults in reading a damaged trajectory, REV-8.24-3 and REV-8.26-2.
  REV-8.19-1 waits for Phase 11, REV-8.05-2 for Phase 10, REV-p945-1 for the first change that shows a WebGL view in the
  bottom panel, and REV-p1090-1 for the author.

- **PARDISO against UMFPACK** (`docs/project/speed-up.json`, `pardiso`; a run of WP7.16, which this phase did not run
  again). The file gives no speed-up. Its `pardiso` run names a processor at 2.30 GHz and this ship's `whole` run one at
  2.10 GHz, and `nanopnp.validation.speedup` compares only the quantities of runs on two machines: they agree to
  1.3 × 10⁻¹³ relative. WP7.16's ratio, measured on one machine, stays in its records (NUM-21's NOTE).

- **The phase's cost,** from the sessions' own logs (`.claude/measures/`) and, before WP8.04,
  from the pull requests' **Measured** lines. A log is written at each land, so a ship's last minutes are in none:

  | Package | Pull requests | Sessions | Agent hours | Touches |
  |---|---|---|---|---|
  | WP8.01 | 734, 747 | 1 | 6.3 | 9 |
  | WP8.02 | 756, 758 | 1 | 3.9 | 6 |
  | WP8.03 | 765, 767 | 1 | 2.1 | 4 |
  | WP8.04 | 768, 772 | 1 | 10.6 | 15 |
  | WP8.05 | 783, 787 | 4 | 13.5 | 23 |
  | WP8.06 | 794, 796 | 2 | 7.8 | 12 |
  | WP8.07 | 802, 810 | 1 | 6.4 | 7 |
  | WP8.08 | 813, 816 | 2 | 10.6 | 12 |
  | WP8.09 | 825, 829 | 2 | 11.7 | 14 |
  | WP8.10 | 833, 835 | 2 | 6.2 | 10 |
  | WP8.11 | 847, 850 | 1 | 1.9 | 6 |
  | WP8.20 | 858, 860 | 1 | 8.0 | 8 |
  | WP8.21 | 862, 864 | 1 | 6.9 | 7 |
  | WP8.22 | 867, 869 | 2 | 8.4 | 13 |
  | WP8.12 | 873, 876 | 3 | 14.7 | 29 |
  | WP8.13 | 884, 886 | 1 | 6.6 | 11 |
  | WP8.23 | 891, 896 | 1 | 5.2 | 9 |
  | WP8.30 | 897, 899 | 2 | 9.1 | 24 |
  | WP8.24 | 902, 904 | 1 | 4.4 | 6 |
  | WP8.25 | 908, 911 | 1 | 6.2 | 7 |
  | WP8.14 | 920, 926 | 1 | 7.0 | 11 |
  | WP8.26 | 933, 935 | 1 | 5.8 | 6 |
  | WP8.27 | 942, 949 | 1 | 6.9 | 11 |
  | WP8.31 | 956, 960 | 1 | 3.5 | 6 |
  | WP8.32 | 963, 989 | 2 | 10.3 | 16 |
  | WP8.28 | 1011, 1016, 1018 | 1 | 8.2 | 11 |
  | WP8.29 | 1030, 1037, 1038 | 1 | 5.8 | 8 |
  | WP8.15 | 1047, 1049, 1050, 1052 | 2 | 12.9 | 9 |
  | WP8.16 | 1056, 1062, 1064, 1067, 1071 | 4 | 13.4 | 18 |
  | WP8.17 | 1079, 1084, 1086, 1089 | 3 | 11.2 | 13 |
  | WP8.18 | 1095, 1098, 1099 | 2 | 6.9 | 14 |
  | WP8.19 | 1103, 1104, 1105, 1107, 1108 | 3 | 17.5 | 16 |

  The packages took 53 sessions, 260 agent hours and 371 touches. The phase plan's estimate, on 21 December,
  was about 47 sessions, 191 to 349 agent hours and 254 touches. The phase's plan and its amendments took about 8 agent
  hours more, and the standalone package WP0.1015, which moved the browser tests to component tests, 14.6.

- **The next step** is `/np-plan project`, which reads
  [the audit's input note](../sessions/beyond-v1-the-audits-platform-vision.md) (RUL-P8.4-13) and the items above.

### The criteria

1. Met: WP8.01 and WP8.02 are reported and ruled, and the trial's screen has left the tree.
2. Met: VER-101, on `examples/plugin/`, in the browser suite and Tier 1.
3. Met: VER-78, over every state, and the list above.
4. Met: K1 to K4 and K11, above.
5. Met: VER-102 (b) for a state per tab, and VER-102's tests of the workspace.
6. Met in software: C1, C2, K7 and P1 to P3, above.
7. Met on the card: the drag and the redraw, above; the zoom is reported.
8. Met: C3, above; QR-13 by each package's review.
9. Met: VER-109 for the results file and VER-112 for what each plot reads.
10. Met: VER-126 for the guided route (FR-36); VER-127 and VER-128 for the composed models (FR-40).
11. Met: REV-274 is `fixed`, and each review item the phase owns is fixed or ruled. Of the last two, REV-8.19-13 is
    `fixed`, and REV-8.19-14 is `deferred` to the project's re-plan by the main session's choice, open to the author's
    change.
12. Met by VER-45, the strict build of the guide, which passed at the ship in run 52130133838.
13. Met: Tiers 1 and 2 pass on Linux, macOS and Windows, in run 52130133838 on `bdac41e88`. The close's pull request is
    made ready only once they pass again on its grouped head, macOS waived where GitHub gives no machine (RUL-8.19-11).
14. Met: the ledger's walk, above.
15. Met: 802 and 1,228 px, above.
16. Met: the bytes above, and VER-103 (w)'s camera tests for the molecule.
17. Met: VER-111.
18. Met: VER-114 for the results' numbers, VER-116 for the averaged net charge, and VER-123 (b) for the sample planned
    again.
19. Met: VER-101 and VER-113.
20. Met: VER-115.
21. Met at WP8.30: `test_fixed_waits.py` holds in every push gate, and the five steady runs are in its plan.
22. Met: VER-119, on the fixture whose users are listed by hand.
23. Met: VER-119, a project that takes a model from outside.
24. Met: VER-120 in the browser suite.
