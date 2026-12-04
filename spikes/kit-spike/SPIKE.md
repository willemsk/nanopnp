# The kit spike: one workspace screen, built three ways

4 December 2026. An informal trial asked for by the author, outside the project's workflow, built in a
session's scratch folder and kept on this branch at the author's word; it is not for `main`. Its results are
in [RESULTS.md](RESULTS.md). It changes no ruling and replaces nothing: Phase 8's own trial (WP8.01) still builds
the screen in NiceGUI on its thirteen registered marks. This one asks a different question: with a
second language allowed, which client-side stack carries a results workspace best?

## The three candidates

| Directory | Stack | Port |
|---|---|---|
| `react/` | React 19, TypeScript, **React Aria Components** for every control, **Dockview** (`dockview-react`) for the workspace | 8801 |
| `vue/` | Vue 3, TypeScript, **Quasar** for every control, **Dockview** (`dockview-vue`) for the workspace | 8802 |
| `lumino/` | TypeScript and **Lumino** (`@lumino/widgets`, `@lumino/commands`): its DockPanel, panels, commands and key bindings; the tree, form and table hand-written to the WAI-ARIA patterns, since Lumino ships none | 8803 |

Each uses Vite and strict TypeScript, and no other UI library. Styling is plain CSS written against
`src/shared/tokens.css`, the project's design tokens (light and dark, `data-theme` on the root).

## What is shared, and not to be changed

- `shared/server.py`: a FastAPI server with a synthetic fixture (analytic fields, not solved physics),
  server-sent events, and the candidate's built `dist/` on the same origin.
  `uv run --frozen python shared/server.py --dist <dir>/dist --port <port>`, from this directory.
- Not committed: `node_modules/`, `dist/` and `demo/`. In a candidate's directory and in `measure/`,
  `npm ci`; then `npm run build` and `npm run demo`.
- `shared/web/`, copied unchanged into each candidate's `src/shared/` and not counted as its code:
  `api.ts` (the one data layer: `api.tree`, `api.map`, `api.cut`, `api.probe`, `api.onRunFinished`,
  `api.simulateFinish`, `DEMO`), `plots.ts` (`plotMap`, `plotCut`, `resizePlot`, `purgePlot`, `SCALES`: the
  same Plotly calls everywhere), `fixture.ts`, `plotly.d.ts`, `tokens.css`.
- `measure/run.cjs` and `measure/size.cjs`: the measures. `smoke/` shows the shared parts working.

## The screen

A results workspace at 1440 by 900 and usable down to 1000 px wide, in the look of a dense, calm
scientific workbench. Four regions, each an element with `data-region`:

1. **`header`**: the title, a theme toggle (light, dark), a "Keyboard shortcuts" button that opens a
   help panel listing every binding, and, in the demo build only, a "Simulate: run finishes" button.
2. **`tree`**: the results tree, project, then run, then quantity, as a WAI-ARIA tree with arrow keys,
   Home, End and type-ahead where the library gives it. A run shows its status in words. The run
   `p2-r3` starts as `running`, its quantities unavailable, and turns `solved` when the server says so,
   with no reload and no polling. Enter on a quantity opens its map in the active group, or shows it
   if it is open.
3. **`workspace`**: groups of tabbed views that split in either direction. Three kinds of view, each
   with the id shown:
   - `map:<run>:<quantity>`: `plotMap`, with the cut drawn across it;
   - `cut:<run>:<quantity>`: `plotCut`, the value along the cut;
   - `table:<run>:<quantity>`: a real table of 20 evenly spaced rows of the cut (r, value), with a caption.
   By mouse and by keyboard alike: move the active view into a new group to the right or below, move
   it to the next group (a group left empty closes), resize the split, close a view, switch tabs and
   move focus between groups.
4. **`properties`**: for the active view: the run and quantity; **Cut position z (nm)**, a number
   field from −10 to 10 that commits on Enter; **Colour scale** (`SCALES`); **Contours** on or off;
   **Open cut line** and **Open table**. Nothing active: say so.

Behaviour that matters:

- **Views are linked through the run's cut position.** One z per run. Committing a new z redraws the
  cut on every open map of that run, and every cut line and table of it.
- **A state per browser tab.** Theme, tree selection and expansion, open views, the layout with its
  sizes, the active view, each run's z, each map's scale and contours live in `sessionStorage` (inside
  try/catch) and come back after a reload. Two browser tabs hold different states.
- **A view's content is built once.** Moving a tab between groups, or splitting, must not rebuild its
  plot or table. A reload builds it once again.
- **Plots follow their box**: `resizePlot` when a split moves or a tab is shown; redraw on a theme change.
- **Accessible by construction**: WCAG 2.2 AA. Visible focus (the `--focus` token), names on every
  control, no keyboard trap, targets of at least 24 px, contrast from the tokens.
- **No request leaves the page's origin**, and an idle page makes none: changes arrive by
  `api.onRunFinished`.

## The contract the measures read

`window.__spike = { ready, state }`.

- `ready` is `true` once the tree has loaded and the restored layout, if any, is in place.
- `state()` is cheap, has no side effect, and returns:

```ts
{
  theme: "light" | "dark",
  selection: string | null,          // the selected tree item's id: "p1", "p1-r1" or "p1-r1:potential"
  activeView: string | null,         // a view id
  groups: { id: string, views: string[], active: string | null, box: [x, y, width, height] }[],  // box in CSS px
  cut: Record<string, number>,       // z per run id; a run never set is 0 or absent
  runs: Record<string, "running" | "solved">,
  mounts: Record<string, number>,    // per view id: times its content was created since the page loaded
  revs: Record<string, number>,      // per view id: completed draws; add one after each awaited plotMap/plotCut, or table update
}
```

These must be the truth. `mounts` counts real creations and `revs` real completed draws. Nothing in
the page may detect or special-case the measuring script.

`keyboard.json`, in the candidate's directory: `{ "actions": { "<name>": [ step, ... ] } }`, a step being
`{"press": "<Playwright key>"}`, `{"type": "text"}` or `{"wait": ms}`. The script plays them with no
mouse, in this order on one page, and checks each through `state()`:

| Action | What it must have done |
|---|---|
| `open-map` | From a fresh page: `map:p1-r1:potential` is the active view, in one group |
| `open-cut` | `cut:p1-r1:potential` exists beside the map |
| `split-right` | The cut view is in a second group to the right of the map's |
| `set-cut` | Run `p1-r1`'s z is the typed value (`{"type": "$Z"}` stands for it; 2.5 in the scenario), and the map and the cut line have redrawn. Replayable whenever a view of the run is active. **Its last step is the key press that commits.** |
| `move-tab` | The cut view is back in the map's group, one group left, neither view rebuilt |
| `split-down` | The cut view is in a second group below the map's |
| `resize` | The map's group is at least 8 px taller or shorter |
| `open-table` | `table:p1-r1:potential` exists |
| `close-view` | The table view is closed; the map remains |
| `toggle-theme` | The theme changed. Playable at any time, a fresh page included |
| `open-map-b` | From a fresh page: `map:p1-r2:cation` is the active view |

After each action focus must rest on a visible element with a focus indicator. Tab and Shift+Tab must
reach all four regions.

The script then measures: axe-core's A and AA rules in three states and both themes; the time from
the committing key to the redrawn cut line, 20 times; two browser tabs kept apart over a reload; the
workspace restored after a reload (groups, sizes within 2 px, z, active view, each view built once);
an idle page's requests over 10 s, and a pushed `run-finished` shown within 2 s; screenshots.

## What each candidate hands back, in its directory

- `src/`, `index.html`, `package.json` with exact versions, `vite.config.ts`, `tsconfig.json`.
- `npm run build`: type-checks, then builds the measured build into `dist/`.
- `npm run demo`: `VITE_DEMO=1`, relative base (`--base ./`), into `demo/`: the same application with
  no server, for publishing as an interactive page. It must open from a plain static file server, make
  no network request, tolerate a missing `sessionStorage`, use no `alert`, `confirm`, `prompt` or
  `window.open`, and show the "Simulate: run finishes" button.
- `keyboard.json`, `results.json` and `size.json` from the two scripts, `shots/`.
- `NOTES.md`, at most 500 words: what the libraries gave for free, what had to be hand-written and
  how many lines, each workaround and why, each check that does not pass and why, anything about the
  shared files that looked wrong, and how each package was vetted.

## Rules

- Write only inside your own directory. `shared/`, `measure/` and the other candidates are read-only.
  A defect in a shared file is reported in `NOTES.md`; if it blocks you, copy the file into your
  directory, patch the copy minimally and say exactly what changed.
- Install only what the stack names, plus Vite, TypeScript, the framework's Vite plugin and
  `plotly.js-dist-min` 4.3.1. For each package, open the upstream project's own documentation, use the
  install command published there, pin the current release, and run `npm audit signatures` afterwards.
  A mismatch is a stop: report it, do not work around it.
- A check that cannot pass honestly is reported as not passing. Do not weaken the contract to pass it.
- Keep it small: this is a spike, and hand-written lines are one of the measures. No tests, no
  extra features, no dead code.
