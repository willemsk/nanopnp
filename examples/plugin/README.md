# A workbench plugin

**Audience:** Developers extending the rebuilt browser workbench with custom views, commands, or
suite tools.  
**Runtime:** A few seconds to build.  
**Requirements:** Node.js 22.12 or later, and Python with `nanopnp[gui]`.

This directory is a complete, ready-to-copy starter package for a rebuilt workbench plugin written
in TypeScript and Python. It demonstrates four core plugin patterns:

- **A custom view** (*Example summary*) displaying data returned from Python (`nanopnp` version,
  active project, and studies) with a declarative properties-pane toggle (*List the studies*).
- **Two commands** registered in the command palette: *Open the example summary* and *Plot the
  Debye length* (which opens the workbench's built-in `views:plot` over a Python-generated scene).
- **A served suite tool** (*Debye length*) listed under every study in the project tree, whose
  form, confirmation dialog (*Forget every valence…*), and tree status badge are driven entirely
  from Python.
- **Automated compatibility:** the repository's build and test suite compiles this plugin and loads
  its wheel on every change, keeping it aligned with the live workbench API.

To create your own plugin, copy this folder and rename the Python package, module, and plugin ID
(`example`) across its files. See *Workbench plugins* in the user guide for full API details.

## Package layout

| File | Purpose |
|---|---|
| `src/index.ts` | Front-end `Plugin` entry point registering `example:summary`, commands `example:open` and `example:plot`, and the served tool `example:debye` |
| `src/workbench-api.d.ts` | TypeScript declarations for workbench plugin API v0 (checked during `npm run build`) |
| `nanopnp_example_plugin/__init__.py` | Python read/write handlers (`summary`, `debye`, `form`, `states`, `set`) and `register()` entry point via `Registrar.workbench_plugin` |
| `pyproject.toml` | Python packaging metadata with the `nanopnp.extensions` entry point and bundled static assets |
| `package.json`, `package-lock.json` | Pinned TypeScript and Vite dev dependencies matching the workbench build |
| `vite.config.ts` | Bundles `src/index.ts` into a single ES module at `nanopnp_example_plugin/static/index.js` |

## Building and installing

From inside this folder, install front-end build dependencies, compile the TypeScript bundle, and
build a Python wheel:

1. `npm ci` — installs TypeScript and Vite from the lockfile.
2. `npm run build` — type-checks against `workbench-api.d.ts` and writes
   `nanopnp_example_plugin/static/index.js`.
3. `uv build --wheel` — packages the Python code and compiled bundle into a wheel, which you can
   install into your `nanopnp` environment with `uv pip install` or `pip install`.

Then launch `nanopnp gui`: `example` will appear in the loaded plugins list and its commands will
be available in the command palette (`Ctrl+K`).

TypeScript catches interface mismatches or API version errors at build time before installation. At
runtime, if a broken plugin fails to load, the workbench isolates it, displays the refusal reason
in the plugins list, and keeps all other plugins working. *(Note: a build step is optional—a plain
JavaScript ES module works identically.)*
