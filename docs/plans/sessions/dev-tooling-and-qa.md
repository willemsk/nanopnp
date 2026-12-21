# Development tooling and agent-driven QA for the workbench: input note

**Status: input note, written 21 December 2026 on branch `feat/dev-tooling`. It replaces the blueprint that commit
`c233eda` added under `docs/specs/` (v1.2, written outside the repository) after a review against the code. Nothing here
is ruled or built. A `/np-plan amend 8`, a `/np-chore`, or the `/np-plan project` that runs after Phase 8's close
(RUL-P8.4-13) reads it, rules where each item goes and records the ruling here.**

Planning, not requirements: `SPECIFICATION.md` governs. Every claim about today's code below cites the file that holds
it; every claim the blueprint made that this note could not verify is listed under *Unverified*.

## What the blueprint wanted

Three things, and they remain the goal:

1. **A tighter development loop** for the workbench: edit the server or the front end and see the change without
   losing the page's state, and never leave a solve running behind a reload.
2. **Comment Mode**: a development-only overlay in which a person or an agent freezes the window, pins a point or a
   region, says what is wrong, and saves a bundle (pictures, anchors, telemetry) that a coding session can act on.
3. **An exploratory QA agent** that walks the workbench like a scientist through a set of scenarios, grades each on
   function, physical sanity and look, files what it finds through Comment Mode, never edits the source, and hands its
   bundles to a separate triage session that fixes them and turns each confirmed bug into a deterministic test.

## What the blueprint assumed, and what the workbench is

The blueprint was written for a different application. Most of its Phase 1 and Phase 2 builds something the
workbench either does not use or already has.

| The blueprint assumed | The workbench has | Consequence |
|---|---|---|
| Preact with Signals, Three.js, in `frontend/` | React 19, React Aria Components, Lumino's dock, vtk.js maps, Plotly plots and a vendored Mol*, in `web/` (`web/package.json`; `docs/design/workbench.md`, *Organisation*), loaded as plugins at run time (`web/src/platform/loader.ts`; RUL-P8.3-6) | Every front-end item is redesigned: no Signals store, no `@preact/preset-vite`, no `preact/debug` source lookup, no Three.js raycaster |
| A Vite dev server with HMR proxying `/api` and `/ws` | No dev server: `web/build.mjs` uses Vite as a build library into `src/nanopnp/gui/workbench/static/`, which FastAPI serves; the only npm script is `build` | The HMR, Signals-preservation and multi-tab re-sync machinery has nothing to attach to; dropped |
| A new `nanopnp dev` command, `--isolated` on ephemeral ports | `nanopnp gui --dev` reloads the server under uvicorn's `watchfiles` (`src/nanopnp/gui/web/server.py:376-433`); `--port 0` picks a free port; the ready line `nanopnp-gui ready http://127.0.0.1:<port>/?token=<token>` and `--json` are VER-78 (d); `--detach` and `--stop` manage a background server | No new command. The gaps are narrower (G1 below) |
| Move the solve into a spawned process | Done: `SolverProcess` spawns with `multiprocessing.get_context("spawn")` and cancels through an `Event` checked per rung and per Newton iteration (`src/nanopnp/gui/solver.py:289-430`; `src/nanopnp/solve/stage.py:390,417`) | Only the hard stop is missing (G2) |
| `/api/dev/*` routes behind a `Host` regex, an `Origin` check and a constant `X-Nanopnp-Dev: 1` header | A `Guard` middleware on every route refuses a foreign `Host` and requires the launch token, by query or by an `HttpOnly`, `SameSite=Strict` cookie (`server.py:102-170`; VER-78 (f)); a plugin reads and writes through `/api/read/<plugin>/<name>` and `/api/write/<plugin>/<name>`, multipart included (`src/nanopnp/gui/workbench/app.py:425-526`) | No dev routes and no second security scheme: Comment Mode is a plugin and writes through the plugin API, behind the existing token |
| JSON cases, `PUT /api/case`, one active case, a Paste/Copy Case JSON modal | YAML case files (`nanopnp/case/v0.8`, IF-03) imported into project folders of models and studies (FR-31, FR-32; `docs/design/workbench.md`, *The project folder*) | No case modal; an agent opens a project folder or a fixture state |
| JSON fixtures under `.agents/e2e/fixtures/` and a `generate_e2e_refs` script writing padded bounds | Fixture states booted by `nanopnp gui --state` (`empty`, `charged-tube`, `uncharged`, `refused`, and `solved`: the charged tube solved at 0.05 V with a bias sweep over ±0.05 V and comparison `tube-bias`; `src/nanopnp/gui/web/states.py:56-62,203-245`), shared with VER-78 and the browser suite; the quickstart cylinder (`examples/01-quickstart/quickstart.case.yaml`, about 9 s to solve, `docs/project/speed-up.json`) | No new fixture files and no reference generator: the run's own record on disk is the reference (D5) |
| ΔV = V_cis − V_trans; positive current from cis to trans | PHY-09 grounds cis and applies `bias_V` on trans; NUM-24 references the current to cis, positive from trans to cis, so that `G = I/V_bias > 0` at either sign (VER-17); under `ground: trans` every quantity records the cis-referenced bias `−bias_V` (NUM-24's NOTE; `src/nanopnp/post/qoi.py:380-389`) | The blueprint's convention inverted every sign check; the QA rubric cites PHY-09 and NUM-24 instead of defining its own |
| A cylindrical fixture "axisymmetric or 3D" | 3D is in benchmarks alone (N4; BL4) | 2D-axisymmetric only |
| Screenshots composed by a new same-task WebGL grab | Each view saves its own picture: vtk.js `captureImages` (`web/plugins/views/map/draw.ts:354-358`), Plotly `toImage` (`plot/view.ts:669`); the np-gui renders shoot WebGL views with Playwright under SwiftShader (`.claude/scripts/gui/render_workbench.py`) | The window picture is a composition of what exists (D2) |
| `window.__NANOPNP_DEV__.getSceneSummary()` | `window.__nanopnp` exposes `execute`, `probe`, `measure` and `state()` for the kept scripts and tests (`web/src/main.tsx:32-72`) | The agent reads the existing hook; no second bridge |
| Playwright smoke tests to graduate bugs into | The browser suite (`tests/gui/`, VER-78, VER-101 to VER-114) runs on every pull request in CI's browser legs, with rules for waits, resets and budgets (`.claude/rules/tests.md`) | A confirmed bug becomes a test there, under those rules |
| `.agents/skills` usable by Claude Code | Claude Code reads `.claude/skills/` and `.claude/agents/`; the repository already has `np-gui` (render, review, publish, collect, grill), the `gui-reviewer` agent and the author-run protocol of `docs/user-testing/` | Overlap to resolve (open decision 2) |

## The gaps worth filling

- **G1, the development loop.** `--dev` watches only `src/nanopnp/gui/workbench/**.py` (`reload_dirs` at
  `server.py:428`), so a change to `gui/web/*.py` or `gui/solver.py` does not reload. It never rebuilds `web/`; a
  front-end change needs `uv run just web` and a page reload by hand. The page is not told that the server restarted:
  the event stream reconnects and re-runs its listeners (`web/src/platform/server.ts:106-123`), and `/api/health`
  returns no boot identity. The queue lives in memory, so a run in flight at a reload vanishes without a word.
- **G2, the hard stop.** `SolverProcess.cancel` only sets the event, and nothing terminates a worker that does not
  return. A long direct factorisation between two checks holds a cancel until it ends. Whether this matters in
  practice is unmeasured; VER-78 (g) bounds a server stop at 10 s but no clause bounds a cancel. It is a product
  behaviour (FR-27), not development tooling, and is listed here only because the blueprint raised it.
- **G3, a picture of the window.** The plugin interface (`web/src/workbench-api.d.ts`) offers no picture of the window
  or of another plugin's views, so no plugin can freeze the window with its WebGL content.
- **G4, a feedback channel.** Findings from a person at the screen reach the project only by hand: a review item
  (`docs/project/review/REV-*.md`), a design-round verdict, or a user-testing row (`docs/user-testing/findings.md`).
  Nothing captures the screen, the place and the state together.
- **G5, an exploratory QA pass.** The browser suite checks contracts deterministically, and np-gui renders screens for
  the author's verdicts; neither walks a task as a scientist would and judges whether the numbers are physically sane.

## Design

### D1, Comment Mode as a development plugin

Comment Mode is a workbench plugin in a separate distribution, built as `examples/plugin` is (its own `pyproject.toml`
with a `nanopnp.extensions` entry point and its own Vite configuration) and registered through
`Registrar.workbench_plugin` (§5.5; `docs/guide/extensions.md`). It lives outside `web/plugins/`, so the release wheel
never carries it and `web/build.mjs`'s licence gate never sees it; CON-07 and CON-09 are untouched, though its own
dependencies are still chosen permissive. It is installed into the development environment only, and its `register`
returns without registering unless `NANOPNP_DEV_TOOLS=1`, so that the browser suite, the np-gui renders and a
developer's ordinary session see the workbench exactly as a user does.

- **Activation.** A command bound by default to `Accel Shift K` (free: `Accel K` is the palette,
  `web/src/frame/commands.ts:387`), rebindable through the `keys` setting, and a small pill at the status line.
- **Freeze.** At activation, before its own toolbar draws, the plugin asks for a picture of the window (D2) and shows
  it as a frozen surface. Hit-testing runs through the surface: `document.elementsFromPoint` with the overlay filtered
  out gives the element below.
- **Anchors in the workbench's own terms**, which a coding session can act on without a source map:
  the suite, the tool row (`[data-tool-row]`), the item open, the view's id and `window.__nanopnp.probe(viewId)`;
  for a form field, the case path it edits (the path every refusal already names, WB-12); for a point on a field map,
  its `(r, z)` in nm and the field's value there through the map's existing probe; for the molecule view, the residue
  Mol* picks. The blueprint's JSX `file:line` lookup is dropped: it relied on Preact's dev metadata, and React 19's
  equivalent is not known to survive (see *Unverified*).
- **Annotations** keep the blueprint's design: point, region or whole view; a tag (`bug`, `physics`, `ux`, `polish`); a
  status (`pending`, `acknowledged`, `resolved`, `dismissed`); several per frozen picture; *Copy Markdown*; *Save*,
  which stays open with *Retry* on a failed write.
- **Telemetry**: the last 50 console warnings, errors and unhandled rejections; the last 25 failed requests and event
  stream drops; `window.__nanopnp.state()`; the project folder, the open item and the queue's entries; the viewport and
  device pixel ratio. Never a field's arrays.
- **Writes** go through `/api/write/comments/<name>` as multipart (raw and annotated PNG, payload JSON), behind the
  launch token. The plugin's Python side keeps the blueprint's guards: a slug matching `^[a-z0-9][a-z0-9-]{0,63}$`, a
  session id matching `^\d{8}-\d{6}-[a-z0-9][a-z0-9-]{0,63}$`, every resolved path inside the feedback root, atomic
  writes, and a deterministic `REPORT.md`.
- **The bundle** keeps the blueprint's layout (`<root>/<YYYYMMDD-HHMMSS>-<slug>/` with `session.json`, `REPORT.md`,
  `captures/NN-raw.png`, `captures/NN-annotated.png`), with the anchor fields above in place of `source_location`,
  `component_path`, `camera` and `world_xyz`. The root is `$NANOPNP_FEEDBACK`, else `.nanopnp/feedback/` under the
  folder the server was started from; `.gitignore` lists `.nanopnp/feedback/` (open decision 5).
- **Clean-up** is a recipe, `just clean-feedback`, with the blueprint's rules (age by the newest file's `mtime`, a 10
  minute guard on active sessions, `--resolved-only`, `--dry-run`), not a subcommand of the user's CLI.

### D2, the window picture

Two routes; the choice is open decision 3.

- **(A, recommended) A host capability.** The plugin interface gains a call that returns a picture of the window: the
  DOM rasterised, with each open view's own saved picture composed at its box and the device pixel ratio respected.
  Each view already renders on request for its *Save picture*, so the WebGL content is never blank and no view needs
  `preserveDrawingBuffer`. It is useful beyond development (a *Copy picture of the window* command, a bug report from a
  user), it extends the plugin interface while its version is still 0 (RUL-7.07-3), and it needs a DOM rasteriser in
  the host, whose licence the build's gate checks. SnapDOM (`@zumer/snapdom`, MIT) is a candidate; the plan measures
  it against what the views already do.
- **(B) No capability; pictures from outside.** An agent captures with its browser tool (Playwright's screenshot shows
  WebGL under SwiftShader, as np-gui's renders prove), and a person's Comment Mode records anchors and text with no
  picture, or a picture of the DOM with the views blank. Cheaper, but a person's bundle loses the evidence the
  blueprint valued most.

### D3, the development loop

- **Reload scope.** Widen `reload_dirs` to `src/nanopnp/gui/` with `static/*` still excluded, so a change to the
  server's routes or the solver's bridge reloads too, unless a reason recorded with WP8.13's D4 keeps it narrow.
- **Front-end rebuild.** `--dev` also runs `web/build.mjs` in a watch mode that rebuilds the plugin or host that
  changed, then sends an event on the stream that the page answers with the existing `app:reload` command
  (`web/src/frame/commands.ts:499`). The layout already persists in the project file (WB-13), so a reload loses only the
  selection. The blueprint's Signals store and HMR are not needed.
- **Restart notice.** `/api/health` gains a boot identity, the stream's first event carries it, and a page that sees a
  new one says *Server restarted* in the status line and re-reads; a run that was running is shown as interrupted, not
  left spinning. This is a small change to the workbench itself (VER-78 and ADR-004's NOTEs are restated with it).
- **Dropped**: a `nanopnp dev` command, a Vite dev server, `--isolated` (`--port 0` is that), `BroadcastChannel` leader
  election, the schema-drift banner (a model the schema refuses after a reload is already a problem the project lists,
  WB-12), and the dev step-delay control (a product knob for a test; D5 uses a finer mesh instead).

### D4, the hard stop

`SolverProcess` terminates a worker that has not ended a grace period after its cancel, ending the whole tree as the
console already does on Windows (`src/nanopnp/gui/workbench/console.py:297-305`), and the queue marks the run
cancelled. Measure first: record how long a cancel takes on the quickstart and on the 16,562-cell charged tube
(`docs/guide/running.md:101-104`). If no case holds a cancel beyond a few seconds, record that and drop the item.
Either way it is FR-27's and the queue's, planned apart from the tooling.

### D5, the QA loop

**The agent** is a read-only explorer: it reads, runs a fixed list of commands, drives a browser, files bundles
through Comment Mode, and writes only its run summary under the feedback root.

- **Read-only by construction, then checked.** Its tools are reading, a browser, and writing confined to the feedback
  root. A `PreToolUse` hook denies a file write or edit whose path is outside the feedback root (a structured path,
  which a hook checks reliably) and denies any shell command outside an allowlist (`nanopnp gui …`, `nanopnp project import` into the run's folder, `nanopnp run` with its store there, `git status`,
  `git diff`, `git rev-parse`, `ls`, `sha256sum`, `curl` to the loopback address). It fails closed: any error denies.
  Claude Code's hooks deny by printing `permissionDecision: "deny"` and exiting 0, as `.claude/hooks/gate.sh` does. The
  blueprint's working-tree fingerprint before and after the run stays as the second check; a difference outside the
  feedback root fails the run.
- **The server.** Each scenario starts its own `nanopnp gui --state <s> --port 0 --no-browser --json` (or
  `nanopnp gui <project folder> …`) with `NANOPNP_DEV_TOOLS=1` and a temporary `NANOPNP_CONFIG`, reads the ready line,
  keeps the server's input open while it runs (a closed input stops it, VER-78 (g)), and closes it at the end. It never
  uses `--detach`, which would reuse a server the author has running.
- **Scenarios** follow the guided route (`docs/design/workbench.md`, *The guided route*) over states that already
  exist, so the QA pass and VER-78 exercise the same projects:

  | Scenario | State or project | What it walks |
  |---|---|---|
  | 01 Open and orient | `empty`, then `uncharged` | The start page, opening a project, each suite's tools drawing, the changed-value count and the glossary |
  | 02 Values and refusals | `refused`, then `charged-tube` | The listed problem for the refused model, typed out-of-range and non-numeric values in Physics and Continuum, each refusal naming rule, value, case path and remedy (WB-12, WB-25), undo and redo |
  | 03 Region and mesh | the quickstart imported into a project | Continuum's Region and Mesh, the quality report, and the mesh's element count against the 392 elements the idealised-pore recipe gives this pore (`specification/05-software-design/02-pipeline-stages.md:555-567`) |
  | 04 Run, progress and cancel | the quickstart, then a finer copy (`numerics.mesh.size_scale` below 1, calibrated to a solve of 20 to 40 s) | A run through the queue to its result, progress as rungs (WB-23), the convergence view (WB-45); then a cancel mid-run, the queue's state after it, and a fresh run after the cancel |
  | 05 Results and physical sanity | `solved` | Analysis: Quantities, the field map, a cut and a probe, and comparison `tube-bias` |
  | 06 Project round trip | a project the scenario edits | Quit, reopen, values and layout restored; a finished run's resolved case file executed by `nanopnp run` reproduces the recorded quantities (FR-25, WB-11) |

- **The rubric** keeps the blueprint's three tiers (functional fails, physical sanity fails, look warns), with
  physical sanity redefined against the run's own record rather than padded bounds: every quantity the screen shows
  equals the run record's value under `runs/<study>/<run>/` to the displayed figures; currents and fields are finite;
  concentrations are non-negative; `G = I/V_bias > 0` at both biases of `tube-bias` and the current changes sign with
  the bias (NUM-24's NOTE, VER-17); an uncharged pore's centreline potential is monotonic between 0 and `bias_V`
  (PHY-09); the screen's units agree with the record's (`currents_A`, `conductance_S`, displayed as nA and nS). Values
  against literature are Tier 2 and 3's work, not the agent's.
- **Reports.** `summary.json` and `SUMMARY.md` under `<root>/qa-<YYYYMMDD-HHMMSS>/` with the blueprint's schema (run
  id, git state and fingerprints, per-scenario status, rubric, bundle paths, notes).

**Triage** is a coding session's skill. It reads a bundle or a QA summary, groups findings (P0 functional, P1 physical,
P2 look and use, P3 polish), and then follows the project's own doors: a fix inside a work package in flight belongs to
that package; any other fix is a `/np-chore`; a finding not fixed now becomes a review item
(`docs/project/review/REV-<unit>-<k>.md`). Each confirmed P0 or P1 gains a test in `tests/gui/` or a `*_side` test
under `.claude/rules/tests.md`, never a weakened one. The session marks the bundle's annotations resolved, with the
commit, through the plugin's write or on disk.

## Decisions taken in this rework

| The blueprint's choice | Kept, changed or dropped | Why |
|---|---|---|
| Clean process restarts over in-process Python reloading (`uvicorn-hmr` rejected) | Kept | `--dev` already does it; NGSolve's pybind11 types make in-process reloading unsafe |
| Spawned solver processes, never `fork` | Kept, already built | `src/nanopnp/gui/solver.py` |
| Loopback hardening | Kept as the existing `Guard`; the extra header dropped | The token is stronger than a constant header and already covers every route; adding an `Origin` check to `Guard` is a separate, small question |
| Signals store and HMR, `BroadcastChannel`, schema-drift banner, case JSON modal | Dropped | No dev server, no Signals, projects are folders (see the table above) |
| Freeze-at-toggle without `preserveDrawingBuffer` | Kept as D2 (A) | Each view already renders on request |
| Agentation not adopted | Kept, for a different reason | Its React-only argument no longer applies; it still has no pictures and no WebGL anchors, and the workbench's anchors are its own |
| Annotation status lifecycle, *Copy Markdown*, multi-pin staging | Kept | Useful as designed |
| `file:line` source anchors | Dropped for workbench anchors | Unverifiable on React 19; case paths and view ids are more actionable here |
| Camera preset buttons for agents | Dropped as a dev feature | The views' own controls are the product's; a missing preset is a design-round question (np-gui) |
| Agents file through Comment Mode, never around it | Kept under D2 (A); relaxed under D2 (B) | The rule only exercises the tool; it is not a product check |
| JSON fixtures, reference generator, padded bounds | Dropped | Fixture states and the run record are stronger and shared with VER-78 |
| `.agents/workflows` replaced by Agent Skills | Kept for Antigravity; open for Claude Code | Open decision 2 |
| Commands as `python -m`, bare `pytest`, `npm run typecheck` | Replaced by `uv run …` and `uv run just web` | `CLAUDE.md`, *Setup*; `web/package.json` has only `build` |

## Unverified

Carried from the blueprint and not checked in this rework; none of them may enter a plan as fact.

- Antigravity's agent frontmatter (`mainAgent`, `subagent`, `commandExecutionPolicy`, `model: pro`, `skills`), its tool
  identifiers, its hook file's schema and output (`{"decision": "deny"}`), the claim that its hooks fail open, the
  browser subagent, MP4 recording "in CLI v1.5.9+", the App browser "v2.30.0+", and that `.agents/workflows` is
  deprecated.
- CVE-2026-39364 and the Vite versions it names (moot: Vite is pinned at 8.4.1).
- That React 19 dropped the development source metadata (`_debugSource`) a `file:line` lookup would read.
- SnapDOM's fidelity and speed claims.

## Open decisions (Your call)

1. **Where it goes.** As a Phase 8 amendment after WP8.14 (RUL-P8.4-11 fixes the order), as chores, or into the
   re-plan after Phase 8's close (RUL-P8.4-13). The recommendation: D3's restart notice and reload scope as one chore
   now, since they help every package left in Phase 8; D1, D2 and D5 to the re-plan, since they add a plugin-interface
   capability and an agent with its own records.
2. **The agent's home.** Claude Code (`.claude/agents/`, `.claude/skills/`, the hook in `.claude/settings.json`),
   Antigravity (`.agents/`), or both from one source. The recommendation: Claude Code first, since every other workflow
   of the project runs there and its hook format is known; `.agents/` mirrors it once Antigravity's schema is checked.
3. **The window picture.** D2 (A), a host capability, or (B), pictures from outside.
4. **The hard stop.** Measure now as a chore, or leave it to the queue's next package.
5. **The bundle's home.** `.nanopnp/feedback/` under the starting folder, as here, or the user's configuration folder
   beside `workbench.yaml`, which survives a clone.

## Packages, for a plan to size

| Package | Contents | Touches the product |
|---|---|---|
| The restart notice | D3: boot identity, *Server restarted*, interrupted runs, reload scope, front-end watch | Yes: `/api/health`, the stream, the status line; VER-78 restated |
| The hard stop | D4: measurement, then termination after a grace if it is needed | Yes: FR-27, the queue |
| The window picture | D2 (A) | Yes: the plugin interface and `docs/guide/plugins.md` |
| Comment Mode | D1, as a development distribution, and `just clean-feedback` | No |
| The QA agent | D5: agent, skills, hook, scenarios calibrated on the fixture states, triage | No |

The files under `.agents/` on this branch are reworked to this note's design and stay `status: planned`; they are
drafts for the package that builds D5, not instructions to run.
