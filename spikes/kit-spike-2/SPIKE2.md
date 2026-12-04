# The second kit spike: a workbench made of plugins, built two ways

4 December 2026. Informal, asked for by the author, outside the project's workflow. It follows the
author's answers on the kit question and three desk-research reports (`../kit-research/`). It
changes no ruling; its results feed the session's recommendation for the author's ruling on the kit.

## The question

The first spike showed that three client-side stacks can all build a results workspace. This one asks
what reading could not settle: **can the workbench be made of plugins loaded at run time, with an
accessible dock, a 3D view and the designed frame, and what does each way of doing it cost to keep?**

## The two candidates

| Directory | What it is | Port |
|---|---|---|
| `jlab/` | **Jupyter's framework.** The project's own shell on JupyterLab's application layer: `@jupyterlab/application` and `@lumino/*`, its plugin system, and its prebuilt ("federated") extensions as the plugin mechanism. Served by `shared/server.py`, not by a Jupyter server | 8821 |
| `thin/` | **Our own thin platform.** A React shell, Lumino's `DockPanel` (`@lumino/widgets`) for the workspace, and a plugin loader, command registry and settings the candidate writes itself: plugins are plain ES modules, loaded by dynamic `import()` | 8822 |

Both use Lumino's dock, the only docking library with institutional backing, and both use **React Aria
Components** for their own controls (tree, fields, buttons, dialogs), which the first spike found needs
no accessibility repair. TypeScript, strict. No other UI library.

## What is shared, and not to be changed

- `shared/server.py`: the fixture over HTTP, a 3D field as binary, server-sent events, **plugin
  discovery** and the candidate's built `dist/` on the same origin. Its docstring says how a plugin is
  found: an installed Python package with an entry point in the group `kitspike.plugins`.
- `shared/plugin-template/`: the Python packaging of a plugin, to copy.
- `shared/web/`, copied unchanged into `src/shared/` wherever it is used: `api.ts` (the data layer),
  `plots.ts` (the Plotly drawings), `fixture.ts`, `plotly.d.ts`, `tokens.css`, and
  **`workbench-api.ts`, the interface a host hands to a plugin**. Read it closely: it is the contract.
- `measure/run2.cjs`, `measure/size2.cjs`, `measure/spike2.sh`: the measures.
- Each candidate has its own Python environment, `<dir>/.venv`, with exactly
  `fastapi==0.165.0 opentelemetry-api==1.45.2 uvicorn==0.55.0 numpy` (the repository's pins: the
  newest FastAPI fails with the newest opentelemetry) and the plugin wheels. Nothing needed only to
  *build* may be in it: build tools go in `<dir>/.build-venv` or `node_modules`.

## What a candidate builds

### 1. The host: a shell that is only a shell

The frame of the project's design document, for the Analysis suite. Read
`/home/user/nanopnp/docs/design/workbench.md`, *Organisation* (the frame) and *Look and feel*, and open
`/home/user/nanopnp/docs/design/mockups/a/05-results.html` and
`/home/user/nanopnp/docs/design/concepts/tree/t3-project-tree.html` for how it looks. Six regions, each
with `data-region`:

- **`title`**: the title bar: the project's name, the **command palette** (a searchable list of every
  registered command, the host's and the plugins', run by Enter), the theme toggle, a list of key
  bindings, and in the demo build a "Simulate: run finishes" button.
- **`activity`**: the activity bar: the six suites in their two groups, *Build* (Molecular, Meso,
  Continuum, Physics) and *Use* (Study, Analysis), each an icon with its name. Only Analysis is live;
  the others are shown and say they are not part of this spike.
- **`tree`**: the project rail: the results tree (project, run, quantity), a WAI-ARIA tree. Run `p2-r3`
  starts `running` and turns `solved` on the server's push.
- **`workspace`**: Lumino's dock: groups of tabbed views that split either way.
- **`properties`**: for the active view: its run and quantity, **Cut position z (nm)** (−10 to 10,
  commits on Enter), and a button for each registered command of group `view` that is enabled.
- **`bottom`**: the bottom panel folded to one line: how many runs are running, and the last event.

The host draws **no view of its own**. It owns the frame, the dock, the command registry with key
bindings, the per-tab state (as the first spike: theme, selection, open views, layout with sizes,
active view, each run's z, in `sessionStorage`, restored after a reload), and the plugin loader. It
registers these commands: `workspace:split-right`, `workspace:split-down`, `workspace:move-next` (the
active view to the next group; an emptied group closes), `workspace:close`, `workspace:activate`
(`{view}`), `app:toggle-theme`, `app:palette`. A command asked for by the server (`api.onCommand`) is
executed like any other.

### 2. The plugin mechanism

At start the host asks `api.plugins()`, loads each plugin from `base` by what its manifest says,
checks the interface version, and calls `activate(workbench)` with an object that satisfies
`WorkbenchApi`. Installing a plugin's wheel and restarting the server must be all it takes: the
host's built files do not change, which `spike2.sh` checks by hash.

- `jlab/`: a plugin is a prebuilt JupyterLab extension, loaded by the framework's own federation
  loader from the files the server serves. Its `JupyterFrontEndPlugin` receives the workbench service
  through a token and passes it to the plugin's portable `activate`. Find out and report what it takes
  to load federated extensions without Jupyter Server: the page config, the listing, the shared scope.
- `thin/`: a plugin is an ES module whose default export is a `Plugin`. Decide and report how a
  plugin's dependencies are handled (bundled into the plugin, or shared through an import map), and
  what happens with two copies of React on one page.

**A plugin's source is portable**: under `plugins/<name>/src/`, it imports only its own libraries and,
as types, `workbench-api.ts`. Where a candidate needs a wrapper to fit its mechanism, the wrapper is a
separate small file, and its lines are counted.

### 3. Three plugins, each its own wheel in `<dir>/wheels/`

| Plugin | Stands for | Written with | Gives |
|---|---|---|---|
| `fields` | The project's own suite, shipped as a plugin | React, with its own copy bundled, and Plotly through `plots.ts` | View kinds `map` and `cut`; commands `fields:open-map` (`{run, quantity}`; Enter on a tree's quantity runs it) and `fields:open-cut` (group `view`) |
| `table` | A third party's small panel | No framework: plain DOM | View kind `table`: a real table of 20 rows of the cut, with a caption; command `table:open` (group `view`) |
| `volume` | A third party's renderer | **vtk.js** (`@kitware/vtk.js`), no framework | View kind `volume`: `api.data.field3d` as image data, an isosurface at mid-range and the grid's outline, with mouse rotation; commands `volume:open`, `volume:play` (steps the eight frames in a loop, redrawing each) and `volume:stop` (group `view`). Its handle's `probe()` returns `{ frames, contextLost, canvasCreated, renderer }`: draws completed, whether the WebGL context was lost, a timestamp taken when its canvas was created, and WebGL's unmasked renderer string |

Views are linked as before: one z per run; committing z redraws the cut on every map of the run and
every cut line and table of it. A view's content is built once: a move, a split or a hidden tab never
rebuilds it, and the 3D view keeps its canvas and its WebGL context through all three.

### 4. The dock's accessibility, repaired

Lumino's dock has three known gaps: a tab's close icon is an unnamed, unreachable `div`; split handles
cannot be reached or moved by keyboard; tabs carry no `aria-controls`. Close them, in this order of
preference, and say which you used for each: Lumino's own options and renderers (`TabBar`'s and
`DockPanel`'s `renderer`); your own code around it; a carried patch to Lumino (`patch-package`), with
the patch written as it would be sent upstream. `run2.cjs` checks: every tab's `aria-controls` names a
`tabpanel` that is labelled by it; every split handle is a named, focusable `role="separator"` with
`aria-orientation` and `aria-valuenow` that the arrow keys move; a close control in a tab is focusable
and named, or hidden from assistive technology with a key that closes; no interactive control is
nested in a tab. WCAG 2.2 AA throughout, as the first spike.

## The contract the measures read

`window.__spike = { ready, state, execute }`. `execute(id, args)` runs a registered command and
returns its promise. `state()` is cheap, has no side effect, and returns the truth:

```ts
{
  theme: "light" | "dark",
  selection: string | null,
  activeView: string | null,
  groups: { id: string, views: string[], active: string | null, box: [x, y, width, height] }[],
  cut: Record<string, number>,
  runs: Record<string, "running" | "solved">,
  mounts: Record<string, number>,    // per view id: times the host called its kind's mount()
  revs: Record<string, number>,      // per view id: times its plugin called workbench.drawn()
  plugins: { name: string, version: string }[],   // those activated
  commands: string[],                // every registered command's id
  probes: Record<string, Record<string, unknown>>,  // per view id: its handle's probe(), if it has one
}
```

`keyboard.json`, as in the first spike (`press`, `type`, `wait`; no mouse), with these actions, played
in this order on one page: `open-map`, `open-cut`, `split-right`, `set-cut` (its last step the
committing key; `$Z` the value), `move-tab`, `split-down`, `resize`, `open-table`, `close-view` (closes
the table), `open-volume` (opens `volume:p1-r1:potential`; it has drawn within 30 s), `toggle-theme`;
and `open-map-b` from a fresh page. The palette is a fair way to reach a command.

`measure/spike2.sh <dir> <port>`, from the spike's directory, runs both phases: with `fields` alone,
then with all three wheels, and writes `results-base.json`, `results-full.json`, `size.json`, `shots/`.

## What each candidate hands back, in its directory

- The host: `src/`, `index.html`, `package.json` with exact versions, its build configuration,
  `dist/`. `npm run build` builds it.
- `plugins/<name>/`: its `src/`, its build, its Python package from the template with the built files
  in `static/`; `npm run plugins` (or one documented command) builds the three wheels into `wheels/`.
- `.venv/` set up as above, `keyboard.json`, the results, `shots/`.
- `demo/`: a server-free build for publishing as one interactive page: the host with `DEMO` on, the
  three plugins' built files under `demo/plugins/<name>/`, and `demo/plugins.json` listing them with
  **relative** `base` paths. It must open from `python3 -m http.server`, load its plugins at run time
  as the measured build does, make no request beyond its own files, tolerate a missing
  `sessionStorage`, and use no `alert`, `confirm`, `prompt` or `window.open`.
- `NOTES.md`, at most 700 words: exactly how a plugin gets from a wheel to the page; what the platform
  gave and what you wrote, in lines; how each dock gap was closed; what broke or surprised you; how
  much of the platform the host drags in; what a plugin author must install and know; each check
  that does not pass and why; each package's vetting.

## Rules

- Write only inside your own directory. `shared/`, `measure/` and the other candidate are read-only; a
  defect in a shared file is reported, and if it blocks you, patch a copy and say exactly what changed.
- For each package, open the upstream project's own documentation, use the install command published
  there, pin the current release exactly, and run `npm audit signatures`. A mismatch is a stop: report
  it. No package under a commercial or source-available licence.
- A check that cannot pass honestly is reported as not passing. Nothing in the page detects the
  measuring script. The numbers in `state()` are true.
- If the candidate's central mechanism cannot be made to work in the time you have, stop and say
  exactly where it failed and what you tried: that is a result. Do not replace it with another
  mechanism and call it the same.
- Keep it small. No tests, no extra features.
