# WP8.03 — The ground

**Status: delivered, 6 December 2026.**

**Delivered.** The ground of the rebuilt workbench, opened by `nanopnp gui --next` (ADR-004 and its NOTEs; VER-101,
in `tests/tier1/test_gui_plugins.py`; §2.7's, §5.5's and §7.6's NOTEs; RUL-8.03-1, RUL-8.03-2). `web/` is built by
`uv run just web` into `src/nanopnp/gui/workbench/static/`, which the wheel carries and the release checks; the
push gate and CI's `tier1` shard need Node 22.12. The server serves five relative routes behind `Guard`; a
plugin is registered by `Registrar.workbench_plugin` into `core/plugins.py`'s registry, which has no `door=`. The
host loads each plugin under `WorkbenchApi` version 0, refuses one by name and keeps a tab's state in
`sessionStorage`; `about` lists the plugins. `examples/plugin/` and [the guide's page](../../../docs/guide/plugins.md)
show a plugin in TypeScript and a plain one. Live: the interface stays 0 until v1.0; a plugin's kinds and ids
start `<plugin>:`; `window.__nanopnp` is the scripts' contract; the state's `layout` is kept and not saved,
WP8.04's to save. What the build found is the Outcome under the decisions.

Drafted and grounded at `2450e9b` by Fable 5.2 at high
effort, the first plan helper of `/np-carry`, and finished by the second, on the same. Inherits the Phase 8
plan's entry and criterion 2, [the trial's plugin interface as built](../../design/trial/plugin-interface.md)
and the trial's measured versions ([its report](../../design/trial/report.md)).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Nothing a user runs by default. This step lays the ground the rebuilt workbench stands on:
the build that turns its sources into the files a browser loads, carried inside each release's package; the
part that finds plugins and loads them, refusing by name one that fails; the one channel through which the
page reads from the program and writes to it; and a memory for each browser tab. A flag on the workbench
command opens the result: an almost empty window that lists its plugins. Others get a guide page on writing
a plugin and a working example in TypeScript, as you ruled, which our checks build and load at every change.
The workbench names each plugin's panel for a screen reader, and the guide states what a view owes its
keyboard users; none is refused on it. The plugin interface is numbered zero until version one.

**Cost.** One carried session, 6 to 10 agent hours and about 6 times you act. The checks before a push then
need Node, and take ten to fifteen seconds longer.

**What could go wrong.** A release's package built without the front end: the release refuses it. A broken
plugin package stops every command, naming it, until removed. A later change of the interface breaks
outside plugins; each break is listed with what to change. A first plugin written from the example needs
Node and a build tool, so fewer scientists may try one; the guide says that a plain one needs neither.

**Your call.** Will you merge this plan? *Recommendation:* yes: both your answers are in it, and no user's
default changes.

## Execution brief

**Scope.** The Phase 8 plan's WP8.03 entry, whole. It builds no frame, no suite and no shared view (WP8.04,
WP8.05); no user's default changes. **Depends on** nothing unmerged. **Pointers:** ADR-004 and its NOTEs;
CON-07, CON-09; QR-13; §5.5; §2.7's Versioning NOTE; RUL-P8.2-4, RUL-P8.2-5, RUL-P8.3-3, RUL-P8.3-6; REV-272;
the phase's criterion 2 (K9, K10). **Rulings:**
[RUL-8.03-1, RUL-8.03-2](../../../specification/history/wp8.03-the-ground.md). **Amended with this plan:**
VER-101, new, and Appendix A; ADR-004's *Plugins* and packaging NOTE; the NOTEs of §2.7, §5.5 and §7.6.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The build | `web/` holds the sources, one npm package and its lock. Vite 8.4.1 and TypeScript 7.0.2 on Node 22.12 or later build into `src/nanopnp/gui/workbench/static/`, ignored by git and carried into the sdist and the wheel. `uv run just web` is the one command: the push gate, CI's `tier1` shard and `release.yml` run it, and the release refuses a wheel without the host | RUL-P8.3-3; the trial's versions, the latest today; decided by the plan |
| D2. What ships | Lumino's `@lumino/widgets` 2.11.0 and `@lumino/commands` 2.3.4 alone. React and React Aria are pinned by WP8.04, which first ships them. The build refuses a bundled package whose licence is off its list or whose text `web/licences/` lacks | CON-09; §2.6's NOTE; decided by the plan |
| D3. The plugin interface | `WorkbenchApi` version 0, until v1.0. The trial's gaps: `properties()` and `views.changed` are members; `plugin.asset()` gives a file's address; a view command's keys are bound to its view kind's panels and a bare key elsewhere is refused; a refused plugin's registrations are disposed and its object revoked; `views.refused` shows a refused read in the panel; a view's subject is any record of strings. The cold reads are WP8.15's | §2.7's NOTE (RUL-7.07-3), over the phase entry's "version 1"; ADR-004; decided by the plan |
| D4. Discovery | A door, `Registrar.workbench_plugin`, fills `core/plugins.py:WORKBENCH_PLUGINS`; the server registers the project's own plugins there from `static/plugins/`. A Python side that fails is §5.5's refusal of every command; a missing folder or module is listed with its error, and the page refuses that plugin alone | RUL-P8.2-4; §5.5; decided by the plan |
| D5. The server's interface | Five routes behind `Guard`, relative: the listing, a plugin's files, `read`, `write`, and `events` by server-sent events. A plugin's Python side is named functions, `handler(context, **parameters)`; it gets no router. The server holds no tab's state | ADR-004's *Not precluded*, one interface and named actions; K5; decided by the plan |
| D6. A tab's state, the scripts' reach | The tab's state is in `sessionStorage`; `window.__nanopnp` keeps the trial's contract, and the kept scripts follow the name | K5; the trial's D7; decided by the plan |
| D7. How it opens | `nanopnp gui --next`, named in the help as under construction, until WP8.04 makes it the default. Without built files it refuses, naming `uv run just web`. One plugin of the project's own, `about`, lists the plugins loaded and refused. The dock keeps Lumino's defaults; its repairs are the frame's | The phase's entry; RUL-P8.3-2, RUL-P8.3-3; decided by the plan |
| D8. The example | `examples/plugin/` in TypeScript, a package a reader copies whole, with its own `package.json` and lock at D1's TypeScript and Vite. `npm run build` checks it against its copy of the interface file and writes one ES module; `uv run just web` builds it and its wheel, which the kept test loads. The guide says that a plain ES module needs no build | RUL-P8.3-6; RUL-P8.2-5; ruled by the author, RUL-8.03-1, against the recommendation |
| D9. A view's accessibility duty | The host names each view's panel from its title, through Lumino's dock, and describes it from the kind's optional `keys`. The guide states the duty. Nothing is refused on it | RUL-P8.2-9; the trial's eighth gap; ruled by the author, RUL-8.03-2 |
| D10. Lanes | Serial. The server beside the host saves 135 of 540 minutes and fails point 4: the host's only test drives the server. The guide and the example beside the host holds and saves at most 120, under a quarter | RUL-p722-1, the author's "lanes where they pay"; decided by the plan |

Ten rows: four foundations, each row built on later.

> **Outcome — what the build found.** D4: `WORKBENCH_PLUGINS` is a `Registry` without `door=`, since a registry
> with a door must be read by the case check and the run's record and no case selects a plugin;
> `workbench_plugins()` loads the extensions first, and the door still records kind `workbench_plugin`. D1:
> TypeScript 7.0.2 needs `"types": ["vite/client"]` for the host's CSS import. D8: the example's `npm ci` installs
> 17 packages, not 19. D6: `window.__nanopnp` keeps `ready`, `execute` and `state()`, and adds `error`; the
> trial's `route`, `cut`, `runs` and `density` are gone with its views. The figures are in
> [the knowledge note](../../../knowledge/07-software-stack/the-workbench-front-end-built-into-the-wheel.md).
>
> **The review** ([report](../../code_reviews/wp8.03.md)) confirmed the hunt's ten findings and fixed all ten, one
> of them a test dropped outside the test scope, and left none open. A read value that is NaN now fails the read
> as a JSON one does; a write body that is not JSON, or has a value the handler cannot take, gets 422; `token` is a
> reserved read parameter; a plugin named `about` stops `gui --next` alone; a view's id escapes its keys and values;
> the release check no longer fails a good wheel on SIGPIPE. **Cost:** this carried session, 8 sub-agents, 2.3 agent
> hours, against the In brief's estimate of about 2 agent hours so far.

### Grounding

Facts at `2450e9b`.

**D1.**

- `pyproject.toml:[tool.hatch.build.targets.wheel]` has `packages` and `force-include`, and no `artifacts`.
  Measured on a copy: with the static folder ignored, `uv build` puts none of it in the sdist or the wheel;
  with `[tool.hatch.build] artifacts = ["src/nanopnp/gui/workbench/static/**"]` both hold it. `uv build`
  builds the wheel from the sdist, so the option is the build's, not the wheel target's.
- `.gitignore` ignores `dist/`, `build/` and `lib/` at any depth, and not `node_modules/`: no source folder
  takes those three names, and item 1 adds `node_modules/` and the static folder.
- `.claude/hooks/gate.sh:state_hash` hashes `git add -A` on a copied index, and `run` refuses a pass whose
  hash moved. A file the build writes that git does not ignore fails the gate that built it.
- `gate.sh` runs `mypy`, then pytest; `changed_paths` and the `gmsh_paths` test show how the hook mode
  conditions a check on the changed paths. `.github/scripts/prose-only.sh` already sends `web/*` and
  `examples/*` to the full gate.
- `.github/workflows/ci.yml:tests` installs Chromium on the `tier1` shard alone and sets
  `NANOPNP_REQUIRE_BROWSER=1` there; `platforms` runs no browser. `release.yml:release` runs `uv build
  --out-dir dist` with no sync, on the tag's tree, and a dispatch may name a tag older than `web/`.
- This container has Node 22.23.5 and npm 10.9.9 at `/opt/node22/bin`. Vite 8.4.1 asks Node `^20.19.0 ||
  >=22.12.0`. `npm ci` of D2's packages with the two tools: 7 s cold, 1 s warm, 107 MB. `actions/setup-node`
  is at `v7.2.0`.

**D2.**

- The thirteen bundled packages, the two named and eleven `@lumino/*` they pull in, each state
  `BSD-3-Clause`, and none ships a licence file: the text is the project's to keep, from Lumino's repository.
- `src/nanopnp/THIRD-PARTY-LICENSES.md` has a row for each redistributed script;
  `tests/tier1/test_gui_selftest.py` reads the file, so it is not prose.

**D3.**

- §2.7's Versioning NOTE: before v1.0 each version nanopnp declares of its own is 0 or 0.x and moves as
  little as it can. `pipeline/registrar.py:Registrar.API_VERSION` is 0.
- The trial's `shared/web/workbench-api.ts` and `host/src/platform/loader.ts`, `state.ts` and `workbench.ts`
  are at `2da6e04d3a11ed859cb99599c88e728d2b772d5f:spikes/wp8.01/`, fetched by `git fetch origin <that sha>
  --depth=1`. They are a reference to read, not code to copy (RUL-P8.2-11). Its loader imported every module
  at once, activated in the server's order within 10 s each, and left a refused plugin's registrations.
- Lumino's `addKeyBinding` takes a CSS `selector`; the trial bound on `body`, which is its third gap.

**D4.**

- `core/registry.py:Registry` takes `door=`, and its reads call `core.extensions.load()`. `core/` and
  `pipeline/` sit below `gui` in `docs/project/modularity-layering.yaml`, which has `pipeline → core` and
  `gui → core`: the new module adds no edge.
- `pipeline/registrar.py:Registrar._record` keeps a `Registration`; `handed_digest()` of no object is the
  empty hash, and it refuses an object without code. `nanopnp env` prints each registration's kind
  (`cli/workbench.py`). `core/extensions.py:Registration`'s docstring and `docs/guide/extensions.md` list the
  kinds.
- `cli/workbench.py:_gui` calls `extensions.load()` before the server starts, so a failed entry point stops
  the command and no page.

**D5, D7.**

- `gui/web/server.py:build_app` builds the app and calls `pages.install`, NiceGUI's; `Guard`, `_Server`,
  `serve`, `dev_app` and `_DEV_ENVIRONMENT` import nothing of NiceGUI. `gui/web/states.py:Workbench` and
  `boot`, `queue.py` and `settings.py` import none either. `Guard` sets the token's cookie on the first
  request, and a module import and an `EventSource` of the same origin carry it.
- `_gui` requires `fastapi`, `uvicorn` and `nicegui`; all three stay in the `gui` extra until WP8.13.
- FastAPI 0.165.0 has `fastapi.sse.EventSourceResponse` and `ServerSentEvent`, and sends a comment every 15 s
  on an idle stream: the page sends nothing.
- `gui/web/shell.py:Shell` keeps one study, run and look for every tab; the rebuilt server reads none of it.
- `cli/reference.py` writes the command reference from the parser, so `--next` appears there with its help.

**D6.**

- `.claude/scripts/gui/kit.cjs`, `frames.cjs` name `window.__trial` on 13 lines, and read `ready`, `execute` and
  `state()`'s `revs`, `probes`, `plugins`, `commands`, `activeView`, `groups` and `mounts`.

**D8.**

- Measured on a scratch package, after the ruling: `npm ci` of TypeScript 7.0.2 and Vite 8.4.1 alone is 19
  packages and 67 MB, 7 s cold and 1 s from npm's cache. `tsc --noEmit` and then Vite's `build.lib`, format
  `es`, turn a `src/index.ts` typed `Plugin` from a `.d.ts` beside it into one `index.js` of 0.45 kB with a
  default export alone, in 0.4 s; `api: 1` and a misspelt member each fail `tsc`.
- Measured: with the package's own `.gitignore` naming its static folder, `uv build --wheel` leaves
  `static/index.js` out of the wheel, and with `[tool.hatch.build] artifacts` naming it the wheel holds it,
  in 0.4 s.
- `tests/conftest.py:write_extension_distribution` writes a module and its `.dist-info` with one
  `nanopnp.extensions` entry point, which a fresh process finds on `PYTHONPATH`
  (`knowledge/07-software-stack/an-installed-extension-found-by-entry-point.md`). An unpacked wheel has the
  same shape.
- `tests/tier1/test_gui_screens.py` has `_launch`, `_start`, `_launched`, `_stop` and `BROWSER_ARGS`; it
  talks to the server with `http.client`, and no HTTP test client is installed.
- `tests/tier2/test_examples_readmes.py` reads every `examples/*/README.md` and fails on a `console` fence
  no test runs; `docs/scripts/generate.py` copies each to the site. The example's README has no `console`
  fence and gets a line in `mkdocs.yml`'s nav, which lists the guide's pages by hand.

**D9.**

- `@lumino/widgets` 2.11.0's `DockLayout` gives each widget it adds the role `tabpanel` and `aria-labelledby`
  its tab's id (`Private.addAria`), and the tab's text is the widget's `title.label`. It sets no description.

### Implementation details

**The tree.**

```text
web/package.json  package-lock.json  tsconfig.json  build.mjs  index.html
web/licences/index.json  lumino.txt
web/src/main.ts  host.css  workbench-api.d.ts  wire.d.ts
web/src/platform/server.ts  loader.ts  commands.ts  state.ts  workspace.ts  workbench.ts
web/plugins/about/index.ts
src/nanopnp/core/plugins.py
src/nanopnp/gui/workbench/__init__.py  interface.py  app.py  events.py
src/nanopnp/gui/workbench/static/     (built: index.html, assets/, tokens.css, workbench-api.d.ts,
                                       licences/, plugins/about/index.js and plugin.json)
examples/plugin/package.json  package-lock.json  tsconfig.json  vite.config.ts  pyproject.toml
examples/plugin/.gitignore  README.md  src/index.ts  src/workbench-api.d.ts
examples/plugin/nanopnp_example_plugin/__init__.py  static/     (built: index.js)
```

`build.mjs` runs the licence guard over `npm ls --omit=dev --all --parseable`, builds the host with Vite's
`build()`, builds each folder of `web/plugins/` as one ES module (`build.lib`, format `es`, `index.js`) with
a `plugin.json` `{"api": 0, "module": "index.js", "styles": []}`, and copies `docs/design/tokens.css`, the
interface file and the licence texts. `npm run build` is `tsc --noEmit -p .` and then `node build.mjs`.

**`just web`** (item 1): fail naming Node 22.12 where `node` is absent; in `web/`, run `npm ci --no-audit
--no-fund` unless `node_modules/.lock` equals `package-lock.json` by `cmp`, then copy the lock there; `npm
run build`; from item 6, the same two steps in `examples/plugin/`, then `uv build --wheel examples/plugin
--out-dir examples/plugin/dist`.

**The gate and CI** (item 1). `gate.sh`: `check "front end" uv run just web` before pytest, in `run` always
and in the hook where `changed_paths` matches `^(web/|examples/plugin/)`. `ci.yml:tests`, `tier1` shard:
`actions/setup-node@v7.2.0` with `node-version: 22`, `cache: npm` and `cache-dependency-path` the two locks,
the example's from item 6, then `uv run just web` before pytest. `release.yml:release`, where
`web/package.json` exists: the same action, `npm --prefix web ci`, `npm --prefix web run build`, and after `uv
build` an error unless `unzip -l dist/*.whl` lists `nanopnp/gui/workbench/static/index.html`.

**The door** (item 2).

```python
def workbench_plugin(self, name: str, folder: Path, *, api: int, module: str = "index.js",
                     styles: Iterable[str] = (), reads: Mapping[str, Handler] | None = None,
                     writes: Mapping[str, Handler] | None = None) -> None
```

`name` is `[a-z][a-z0-9-]*`. It registers a frozen `WorkbenchPlugin(name, package, version, folder, api,
module, styles, reads, writes)` and records kind `workbench_plugin` with `handed_digest` of the handlers in
name order. `Handler` is `Callable[..., object]`. It reads no disk.

**The wire** (items 2 and 3), every address relative to the page.

| Route | Answer |
|---|---|
| `GET api/plugins` | `{"interface": 0, "plugins": [{name, package, version, base, api, module, styles, error}]}`; `base` is `plugins/<name>/`; the project's own first by name, then the installed by package and name; `error` is null, or why the folder or module is missing |
| `GET plugins/<name>/<path>` | The file, if it resolves inside the plugin's folder; else 404 |
| `GET api/read/<plugin>/<name>?…` | `{"value": …}` from `handler(context, **query)`; an `interface.Arrays(head, arrays)` goes as `application/vnd.nanopnp.arrays`: a little-endian uint32 length, the JSON head with `arrays: [{name, dtype, shape, offset}]`, zero padding to 8 bytes, the little-endian arrays |
| `POST api/write/<plugin>/<name>` | `{"value": …}` from `handler(context, **body)`; then one `changed` event of the topics the handler named by `context.changed(topic)` |
| `GET api/events` | Server-sent events: `changed`, data `{"topics": […]}` |

A `NanopnpError` is 422 `{"refusal": message}`; an unknown plugin or name 404 with the same body; any other
exception 500 `{"error": <type name>}`, logged. `interface.Context` is frozen: `project`, the open
`Workbench`'s `Project` or None, and `changed`.

**The interface** (item 2), `web/src/workbench-api.d.ts`, declarations alone:

```ts
export interface Plugin { name: string; api: 0; activate(workbench: WorkbenchApi): void | Promise<void> }
export interface ViewContext { id: string; kind: string; subject: Record<string, string> }
export interface ViewKind { kind: string; keys?: string; title(context: ViewContext): string;
  mount(element: HTMLElement, context: ViewContext): ViewHandle | Promise<ViewHandle> }
export interface ViewHandle { resize?(): void; probe?(): Record<string, unknown>;
  properties?(): ViewProperty[]; dispose(): void }
export interface Command { id: string; label: string; keys?: string[]; view?: string;
  group?: "view" | "workspace" | "app"; enabled?(): boolean; run(args?: Record<string, unknown>): unknown }
export interface WorkbenchApi {
  readonly version: 0;
  plugin: { name: string; asset(path: string): string };
  plugins(): { name: string; package: string; version: string; error: string | null }[];
  server: { read<T>(name: string, parameters?: Parameters): Promise<T>;
    arrays(name: string, parameters?: Parameters): Promise<Arrays>;
    write<T>(name: string, values?: Record<string, unknown>): Promise<T>;
    on(topic: string, listener: () => void): () => void };
  views: { register(kind: ViewKind): void; open(kind: string, subject?: Record<string, string>): void;
    active(): ViewContext | null; changed(viewId: string): void;
    refused(viewId: string, reason: string | null): void };
  commands: { register(command: Command): void; execute(id: string, args?: Record<string, unknown>): Promise<unknown>;
    list(): { id: string; label: string; keys: string[] }[] };
  state: { get(key: string): unknown; set(key: string, value: unknown): void; theme(): "light" | "dark";
    selection(): string | null; select(id: string | null): void;
    on(event: "theme" | "selection" | "state", listener: () => void): () => void };
  drawn(viewId: string): void;
}
```

`ViewProperty` is the trial's. A kind is `<plugin>:<noun>` and a command `<plugin>:<verb>`. A view's id is its
kind, `?`, and its subject as sorted `key=value` pairs joined by `&`. Its panel, the dock's widget node,
carries `data-view-kind` and, where the kind states `keys`, `aria-describedby` a hidden element that holds
them. `read("studies")` is the plugin's own read and `read("other/name")` another's; a 422 or 404 rejects with
`{refusal}`. A command with `view` binds its keys by the selector `[data-view-kind="<kind>"]`; one without,
whose chord has no Ctrl, Alt or Meta, throws at `register`. A `mount` that throws or rejects shows its reason
in the panel as an alert.

**The host** (item 5). The loader keeps the trial's order and its 10 s; each `register` returns through a
per-plugin list, and a refusal disposes the list and makes every member of that plugin's object throw. The
state's key is `nanopnp/workbench/v0`: `{theme, selection, plugins: {<name>: {<key>: value}}, layout}`.
`window.__nanopnp.state()` returns `theme`, `selection`, `activeView`, `groups`, `mounts`, `revs`, `probes`,
`properties`, `commands`, and `plugins`, each `{name, version, error}`.

**The example and the fixtures** (items 5 and 6). `examples/plugin/` is the package `nanopnp-example-plugin`.
Its `package.json` has TypeScript and Vite at D1's versions as its only dependencies, both `devDependencies`,
and `"build": "tsc --noEmit -p . && vite build"`. `vite.config.ts` sets `build.lib`, entry `src/index.ts`,
format `es`, file `index.js`, and `outDir` `nanopnp_example_plugin/static`. Its `.gitignore` names
`node_modules/`, `dist/` and that folder. Its `pyproject.toml`, on hatchling, has one `nanopnp.extensions`
entry point and `[tool.hatch.build] artifacts` naming the folder. `nanopnp_example_plugin/__init__.py` has
`register` and the read `summary`, which returns `{"nanopnp": <version>, "project": <name or None>, "studies":
project.items("study")}`. `src/workbench-api.d.ts` is a copy, and the README has no `console` fence. Its view,
`example:summary`, shows the read's value and a button *Read again*, and states `keys`; its command is
`example:open`. The kept test unpacks `examples/plugin/dist/*.whl` with `zipfile` into a temporary folder on
the server's `PYTHONPATH`. A fixture plugin is `write_extension_distribution`'s module, whose `source` calls
the door, with a folder of hand-written JavaScript beside it.

### Work items

- [x] 1. The build: `web/package.json`, its lock, `tsconfig.json`, `build.mjs`, `index.html`, a stub
  `web/src/main.ts`, `web/licences/`, `.gitignore`, `pyproject.toml`'s `artifacts`, `justfile`'s `web`,
  `gate.sh`, `ci.yml`, `release.yml`, the rows of `src/nanopnp/THIRD-PARTY-LICENSES.md`, and Node in
  `CONTRIBUTING.md` (D1, D2); done when `uv run just web` passes, `uv build --wheel --out-dir <tmp>` holds
  `static/index.html`, and the code and review say so. **Executor:** main
- [x] 2. The seam: `web/src/workbench-api.d.ts`, `web/src/wire.d.ts`, `src/nanopnp/core/plugins.py`,
  `Registrar.workbench_plugin`, the kind in `Registration`'s docstring and `docs/guide/extensions.md` (D3,
  D4); done when `tests/tier1/test_extensions.py` and `tests/tier1/test_layering.py` pass and `uv run just
  web` passes. **Executor:** main
- [x] 3. The server: `src/nanopnp/gui/workbench/`, `rebuilt` through `gui/web/server.py`'s `build_app`,
  `serve`, `dev_app` and `main`, `--next` and the refusal without built files in `cli/workbench.py` (D5,
  D7); done when `tests/tier1/test_gui_workbench.py` passes. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The host and `about`: `web/src/`, `web/index.html`, `web/plugins/about/` (D3, D6, D7, D9); done when
  `tests/tier1/test_gui_plugins.py`, its refusals on fixture plugins, passes. **Executor:** main
- [x] 6. The example: `examples/plugin/` as *The tree* lists it, its build and wheel in `just web`, its lock
  in `ci.yml`'s cache, its line in `mkdocs.yml` (D8); done when `tests/tier1/test_gui_plugins.py` passes
  whole. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. The guide and the scripts: `docs/guide/plugins.md` with its nav line, D9's duty and D8's sentence,
  and `window.__nanopnp` in `.claude/scripts/gui/` (D6, D8, D9); done when `uv run just docs` passes and the
  code and review say so. **Executor:** main
- [x] 9. The records: `changelog.d/wp8.03.md`, a knowledge note on the build with its log note, and what
  the build found; done when the land's push gate passes. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance | Command |
|---|---|---|---|---|---|
| `tests/tier1/test_gui_plugins.py` | 1 | VER-101, new (K9, K10) | VER-101's (a) to (h), one assertion each. In Chromium, on `--next --state empty`, with four distributions on the server's path: the example's wheel, unpacked, and three fixtures, one that throws in `activate` after it registers a command, one registered with `api=1`, one whose module is missing. (b) reads the elements the panel's `aria-labelledby` and `aria-describedby` name; (c) hashes each file of `static/` with the four and with none | Exact | `uv run pytest tests/tier1/test_gui_plugins.py` |
| `tests/tier1/test_gui_workbench.py` | 1 | None: the entry point's smoke test | Through the command line, `gui --next --state empty`: the ready line; `/` with the token is the host's page and without it 403; the listing names `about`; a fixture plugin's read returns its value, its write returns and one `changed` event names its topic | Exact | `uv run pytest tests/tier1/test_gui_workbench.py` |

Both skip where `static/index.html` is absent, and fail there under `NANOPNP_REQUIRE_BROWSER=1`, naming `uv
run just web`. D2's licence guard and D1's wheel check are the build's and the release's refusals, verified
at review (N3).

### Out of scope

- The frame, the dock's accessibility repairs and its saved layout, React and React Aria, the settings and
  the first reads over the view-models: WP8.04. The shared views and how the project's controls are offered
  to a plugin: WP8.05 and WP8.04's plans.
- The server's cold reads: WP8.15. A page frozen for a private trial, the trial's ninth note: the plan of the
  first design round that wants one.
- A formatter or linter for TypeScript: WP8.04's plan.
- VER-78 on the rebuilt workbench: WP8.04 to WP8.13.

### Open questions

None: D8 and D9 are ruled (RUL-8.03-1, RUL-8.03-2).
