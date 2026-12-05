# The trial's plugin interface, as built

5 December 2026. The interface a workbench plugin was handed in WP8.01's trial, and the server's to the page,
as the trial built and measured them ([the plan](../../plans/phase-8/wp8.01-the-kits-trial.md); RUL-P8.2-4,
RUL-P8.2-5; QR-13). It stays after the trial's view leaves the tree (RUL-P8.2-11), as the record the rebuild
packages start from. It is not a specification: `SPECIFICATION.md` governs, and the later `/np-plan amend 8`
rules the interface's status. The source was `spikes/wp8.01/shared/web/workbench-api.ts` and `api.ts`, and
`server/server.py`, at `2da6e04d`, the last commit that holds them.

## How a plugin is found and loaded

1. **A wheel.** A plugin is a Python package built apart, with an entry point in the group
   `nanopnp_trial.plugins`. The entry point is a function that returns `name`, `version`, `path`, the folder of
   its prebuilt front-end files, and `manifest`, which the server passes to the page unread:
   `{"module": "index.js", "api": 1}`, with `styles`, a list of style sheets, where the plugin has any.
2. **The server.** `/api/plugins` lists each installed plugin with its manifest and its base,
   `/plugins/<name>/`, where the server serves its folder. The server knows nothing else of a plugin. A plugin
   whose entry point fails to load or to describe itself is listed with the error and no folder, and the page
   refuses it. No Node runs where the page is served (K9).
3. **The loader.** The page imports every plugin's module at once and activates them one by one in the
   server's order, each within 10 s. It refuses and names a plugin whose manifest names another interface
   version (unloaded), whose module is missing, fails as it is evaluated, exports no `Plugin`, calls itself by
   another name, or whose activation throws or times out; the others carry on (K10).
4. **A plugin's module** is an ES module whose default export is a `Plugin`: `name`, `api: 1`, and
   `activate(workbench)`. It imports the interface's file with `import type` alone, so nothing of the host is
   bundled into it, and builds its views with whatever tools its author likes: `table` with none, `fields` with
   its own React and Plotly, `volume` with vtk.js, `molecule` with Mol*'s prebuilt script (K9).

## What the host hands a plugin: `WorkbenchApi`, version 1

| Part | Members | What it does |
|---|---|---|
| `version` | `1` | The interface's version; a plugin states the one it was written for |
| `data` | `tree`, `map`, `cut`, `field3d`, `mesh`, `raster`, `outline`, `probe`, `contour`, `structure` | The server's reads, each a promise of typed arrays or JSON. `probe` returns the server's float64 at one point, the value a view shows (D5); the arrays a view draws may be float32 |
| `views` | `register(kind)`, `open(kind, run, quantity)`, `active()`, `changed(viewId)` | A `ViewKind` has `kind`, `title(context)` and `mount(element, context)`, called once: the host owns the element and moves it between groups, the plugin owns its content. A view's id is `<kind>:<run>:<quantity>` |
| A view's handle | `resize`, `probe`, `properties`, `dispose` | `dispose` alone is required, and is called only when the view is closed for good, never on a move, a split or a hidden tab (P1, P3). `probe()` gives the measures' numbers; `properties()` the numbers the host's properties pane shows and sets |
| `commands` | `register`, `execute`, `list` | A command is `<owner>:<verb>` with a label, default key chords, a group (`view`, `workspace`, `app`) and `enabled()`; the palette and the properties pane list them |
| `state` | `cut`, `setCut`, `theme`, `selection`, `on` | The state of one browser tab (K5): a run's cut position, shared by every view of it, the theme, the selected tree item, and events for each |
| `drawn(viewId)` | | A view says it finished a draw; the measures read it, and the host counts mounts itself |

## What the server hands the page

| Route | Answer |
|---|---|
| `GET /api/tree` | Both runs, each quantity with its label and unit, and the views' window, r 0 to 10 and z −10 to 15 nm |
| `GET /api/mesh` | Binary: vertices in nm, corner triangles, values at vertices, the range and unit |
| `GET /api/raster` | Binary: `field_grid` at 250,000 cells over the window |
| `GET /api/outline`, `/api/contour` | The fluid's outline as segments; the outline as a polygon, in nm |
| `GET /api/cut` | `field_at` at 400 values of r at one z |
| `GET /api/probe` | `field_at`'s float64 at one point, or `null` outside the domain |
| `GET /api/structure` | The prepared structure as PDB text |
| `GET /api/field3d` | Binary: the solved field turned about the axis on an n³ grid, its range, the isosurface's level and the unit. Its `frame`, 0 to 7, scales the field by (frame + 1)/8 for the volume's playback (P3): only the last frame is the solved field, and the others carry the quantity's unit without being a value of it |
| `GET /api/plugins` | The installed plugins, as above |
| `GET /api/events` | Server-sent events: `run-finished`, and `command`, a named command a script asks the page to run |
| `POST /api/dev/finish`, `/reset`, `/command` | The measures' stand-ins for a solver finishing and for a script |

A binary answer packs a JSON head and little-endian arrays, so that `--freeze` keeps one file a response; the
static build replays the answers a session asked for and has no server. `window.__trial`, `{ready, state,
execute}`, is the measures' only reach into the page (D7).

## What each lacked

Each gap the build found, and what the trial did:

- **Version 1 had no properties seam.** The outline's *r (nm)* and *z (nm)* are numbers the host's own field
  shows and sets. The trial added `ViewHandle.properties()` and `views.changed(viewId)`, both optional, so the
  version stayed 1 (item 5).
- **The 3D field had no level of its own.** The volume computed its isosurface's level in the page, the mid
  range of the field's float32 extremes, and showed it in its caption: a number computed in the page, against
  D5 and K8. The server now sends `iso`, and the volume shows it (item 11).
- **A command's keys cannot be global.** Lumino binds a chord on `body`, where an arrow, or Shift with one,
  would take the keys of a focused field. The trial's view commands carry no global chord: each view takes its
  keys while it has focus, and its labels name them (item 4).
- **A plugin's assets have no base given.** Vite inlines `new URL(…, import.meta.url)` for an asset of the
  build, so a plugin names its base by `import.meta.url` held in a variable (item 5).
- **The server's reads are slow cold.** `field_grid` of `trial`'s potential at 250,000 cells took 32 to 53 s,
  the 64³ grid 17.5 s, `field_at` locating each point in the pore's small cells. The server computes both for
  each run in a thread at start, 58 s (item 3).
- **A plugin with no folder stopped the server.** It is now listed, refused and served nothing (item 7). One
  whose entry point raised stopped `/api/plugins` for every plugin, until the review.
- **A refused plugin is not unloaded.** The loader refuses a plugin whose activation throws or takes over 10 s,
  but what it registered before the throw stays registered, and an activation that runs on after its 10 s can
  still register views and commands. Version 1 gives the host no way to undo a plugin's registrations.
- **The interface states no accessibility duty for a view.** The walk's first fails in the plugins, a canvas
  whose camera has no key path and a focusable 3D box of role `img`, were the plugins' own; nothing in the
  interface asks a view for a key path, a role or a name ([the walk](criteria.md): 2.1.1, 2.5.7, 4.1.2). Item
  10b closed them in the plugins: each 3D view is a named `application` whose keys its description gives, and
  each camera move is a command of the group `view`, which the properties pane shows as a button, so that a
  single pointer moves it too. The interface still asks none of it; a refused read, such as a 3D field the
  server lacks, has no channel of its own, and the volume writes the reason in an alert in its own panel.
- **The static build answers only what was asked.** It holds the frozen answers of one session: no probe at a
  new point, no new cut, no structure and no 3D field.
