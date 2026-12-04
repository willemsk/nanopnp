# thin/: our own thin platform

Build: `npm ci && npm run build`; `npm run plugins` (wheels into `wheels/`); `npm run demo` (wheels
installed in `.venv`).

## From wheel to page

1. The wheel holds `static/index.js` (an ES module whose default export is a `Plugin`), and maybe
   `index.css`. Its entry point gives `manifest: {"module", "styles", "api": 1}`.
2. `shared/server.py` lists the plugin at `/api/plugins` and serves `static/` at `/plugins/<name>/`.
3. `loader.ts` refuses a manifest `api` other than 1, then `import()`s `new URL(module, base)`. It
   checks `api` and `name`, links the stylesheets, and calls `activate()` (10 s limit)
   with a `WorkbenchApi` of that plugin's own. Each step can fail alone. A refusal is shown in the
   bottom panel's *Plugins* list.
4. `dist/` stays unchanged: the hash is the same.

`failcheck/run.sh` adds three bad plugins: one throws on evaluation, one says `api: 2`, one has no
file. The host ran the good three and opened a map, with no page error (`shots/plugin-failure.png`).
Limits: if the manifest does not state `api`, the module's top-level code runs before the check. If
`activate` throws partway, what it registered stays.

## Dependencies: bundled, not shared

Each plugin bundles everything, so `fields` carries a second React 19.3.1. The copies share no
tree: the plugin's `createRoot` renders into the element Lumino owns. Both handled events on one page
(the plugin's `<select>` redrew its map) with no warning. The cost is about 219 kB minified (68 kB
gzip) for each plugin that uses React. The fields code is 5 kB, 224 kB with React, and Plotly makes
up the rest of its 4.87 MB. I chose this for five years: a React 19 plugin survives the host's move to
React 20.

Sharing would need an import map ahead of the first module, and ESM builds of React that the host
makes itself, because React 19 ships CommonJS only. It would also need externals in every plugin and
would tie every plugin to the host's React major. I measured the sizes but did not build it.

## Platform, given and written (lines without blanks and comments)

Written: frame 516 (main 66, App 142, tree 80, properties 57, host commands 51, CSS 108, HTML 12);
loader 44; `WorkbenchApi` object 37; commands 61 plus palette and key list 73; per-tab state 85;
workspace (dock host, view life, layout save and restore) 226; dock repairs 73 plus dock CSS 23.
Given: Lumino's dock, layout serialisation, key bindings; React Aria's tree, number
field, palette and dialogs. Host bundle: 694 kB, mostly react-aria, react-dom, Lumino.

## Dock gaps

1. `aria-controls`: the renderer's `createTabARIA` adds it. Each view is a `tabpanel` labelled by
   its tab id (`createTabKey`). Renderer only.
2. Close icon: `renderCloseIcon` sets `aria-hidden`. Delete on a focused tab closes it (own code).
3. Split handles: `createHandle` makes a named, focusable `separator`. The arrows move it through the
   public `DockLayout.moveHandle`. A `DockPanel` subclass writes the orientation and value after each
   layout. Renderer and own code; no patch.



## Surprises

- Vite 8 library mode with `minify: true` keeps the whitespace. It also needs
  `rolldownOptions.output.minify` (6.76 to 4.87 MB).
- Tabs do not shrink without `min-width: 0` on `.lm-TabBar-content`.
- vtk.js throws when it renders an image that has no scalars yet. Its marching cubes logs
  `console.time`.
- npm 10.9.9 `audit signatures` stops on `caniuse-lite` with "no corresponding public key". npm 12.2.3
  verifies all 77 packages, so the fault is in the client.
- Relative keyboard paths cannot be repeated, so the cut field got a command, `app:edit-cut` (Alt+Z).

## For a plugin author

Node, a bundler and `uv`. Read `workbench-api.ts` (types) and the token names in `tokens.css`.
Bundle into one ES module; draw only at a non-zero size; copy the template.

## Checks not passing

None. Untested: a screen reader, and 3D rotation by keyboard.

## Vetting

Pinned to the current releases: react and react-dom 19.3.1 (MIT), react-aria-components 1.23.0
(Apache-2.0), the @lumino packages (BSD-3), vite 8.4.1, typescript 7.0.2, plotly.js-dist-min 4.3.1
(MIT), @kitware/vtk.js 38.2.2 (BSD-3). I read the install commands of React Aria and vtk.js in their
docs. Lumino publishes none, so I used `npm install`. Signatures verified: host 51, fields 24,
table 17, volume 77. Plotly's bundle contains `window.open`, which the demo never calls.
