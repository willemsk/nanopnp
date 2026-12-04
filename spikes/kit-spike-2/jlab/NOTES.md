# jlab: the project's shell on JupyterLab's application framework

`@jupyterlab/application` 4.6.7 (`JupyterFrontEnd` with an own shell), Lumino 2.11.0, React 18.3.1 with React
Aria Components 1.23.0 for the frame, Rspack 2.3.6. Plugins are prebuilt JupyterLab extensions built by
`@jupyter/builder` 1.3.1 (`jupyter-builder` 1.3.1 in `.build-venv`). Every check of the last `spike2.sh` run passes.

## Wheel to page

1. `npm run build` in a plugin: `tsc` to `lib/`, then `jupyter-builder build --core-package-file ../../package.json .`
   writes `kitspike_<name>/static/` (`remoteEntry.<hash>.js`, chunks, `package.json` with `jupyterlab._build`).
2. The wheel's entry point reads that `package.json` and returns `manifest = {package, api, load, extension}`.
3. The host's `bootstrap.ts` is JupyterLab's `staging/bootstrap.js`: for each `/api/plugins` entry it refuses
   `api != 1`, loads `base + load` by `<script>`, runs `__webpack_init_sharing__("default")` and
   `_JUPYTERLAB[package].init(__webpack_share_scopes__.default)`, then imports the app.
4. `main.ts` does what JupyterLab's generated `index.js` does: `container.get("./extension")`, `registerPlugins`,
   `app.start()`. The wrapper plugin `requires: [IWorkbench]` and passes the service to the portable `activate`.

In place of Jupyter Server: the page config (`federated_extensions`, `fullLabextensionsUrl`) is the server's
listing and `base`; the share scope is the host built as a Module Federation container (`CORE_FEDERATION`,
`ModuleFederationPluginV1`) offering its `jupyterlab.singletonPackages`; the token lives in a shared singleton
package, `@kitspike/workbench`, because Lumino matches services by token identity. No settings, themes,
translations or `ServiceManager`: `JupyterFrontEnd` builds a polling `ServiceManager` unless handed one, so the
host hands it `{}`.

## Lines (size2)

Host 855 (TS 479, TSX 243, CSS 124, HTML 9); not counted: the token package (3 lines JS), `rspack.config.js`,
`scripts/` (18). Per plugin: wrapper `extension.ts` 13, Python 14; fields 99 TSX, table 60, volume 142.
JupyterLab gave the plugin registry and token resolution, the command registry and key bindings, the federation
loader's recipe and the extension builder; Lumino gave the dock. I wrote the frame, tree, palette, properties,
the workbench service and the workspace commands.

## Dock gaps

- `aria-controls`: `TabBar.Renderer.createTabARIA` override (renderer).
- Close icon: `renderCloseIcon` returns an `aria-hidden` div (renderer); Delete on a tab and Alt+Shift+W close (own code, 6 lines).
- Split handles: `DockPanel.Renderer.createHandle` gives `role="separator"`, `tabindex`, min/max (renderer);
  own code (about 25 lines) sets `aria-orientation`, name and `aria-valuenow` after each layout and moves a
  handle by arrow keys through the public `DockLayout.moveHandle`. Resize-by-key uses the same call, so tab bars survive.

No patch.

## What broke or surprised

- `@jupyterlab/application` cannot be bundled without JupyterLab's asset rules (SVG as raw strings).
- `app.start()` attaches the shell itself; attaching it too throws.
- `@jupyterlab/ui-components` depends on React ^18: the frame is React 18, `fields` bundles React 19. Two
  Reacts on one page worked.
- The builder turns every host dependency into `import: false`: a plugin using React that does not set
  `"react": false` asks the host's share scope, which offers no React, and fails at run time.
- Lumino key names: `Alt Shift =`, not `Equal`.
- `ready` set before React had drawn the tree made the response measure lose every sample in one run in two.

## What the host drags in

`dist/`: 19 files, 1.25 MB, 354 kB gzip. Packages in it: `@jupyterlab/application, apputils, coreutils,
docregistry, rendermime, rendermime-interfaces, services, statedb, translation, ui-components, settingregistry,
observables, codeeditor, statusbar, nbformat`; `@lumino/widgets, application, commands, coreutils, messaging,
signaling, virtualdom, algorithm, collections, disposable, domutils, dragdrop, keyboard, polling, properties`;
and through them yjs, Microsoft FAST web components, rjsf, ajv, sanitize-html with postcss, lodash. Little of it runs.

## A plugin author installs and knows

Node ≥ 20.19, npm, `@jupyter/builder` (devDependency; about 160 packages with Rspack and webpack), TypeScript,
optionally Python `jupyter-builder`, `@kitspike/workbench`, the host's `package.json` as core package file, uv
or hatchling. Knows: `jupyterlab.extension/outputDir/sharedPackages` (token `bundled: false, singleton`), the
wrapper's `JupyterFrontEndPlugin` shape, and that the manifest is `_build`.

## Checks not passing

None in the last run.

## Vetting

Exact pins; `npm view` repository and licence for each (BSD-3, MIT, Apache-2.0). `npm audit signatures`: host
126 verified signatures, 44 attestations. Each plugin: **`EMISSINGSIGNATUREKEY` on `caniuse-lite` 1.0.30001830**
(through `@jupyter/builder` → css-loader → webpack → browserslist): attestations with no public key, not a
mismatch, reported. `npm audit`: host `sanitize-html` ≤ 2.17.7 (moderate, pinned by `@jupyterlab/apputils`, in
the bundle); plugins `glob`, `minimatch` (moderate, build only).

## Demo

`npm run plugins && npm run demo`. Opens from `python3 -m http.server`, loads the three remote entries at run time
from `plugins.json`, no request outside its folder, starts with `sessionStorage` throwing.
