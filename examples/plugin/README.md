# A workbench plugin

**Audience:** Developers extending the browser workbench with custom views, commands, or suite
tools.  
**Runtime:** A few seconds to build.  
**Requirements:** Node.js 22.12 or later, and Python with `nanopnp[gui]`.

This directory is a complete, ready-to-copy starter package for a workbench plugin written in
TypeScript and Python. It demonstrates the core plugin patterns:

- **A custom view** (*Example summary*) displaying data returned from Python (`nanopnp` version,
  active project, and studies) with a declarative properties-pane toggle (*List studies*).
- **Two commands** registered in the command palette: *Open summary* and *Plot Debye length*
  (opening the workbench's built-in `views:plot` over a Python-generated scene).
- **A served suite tool** (*Debye length*) listed under every study in the project tree, whose
  form, confirmation dialog (*Forget every valence…*), and tree status badge are driven entirely
  from Python.
- **A custom suite and item type:** the *Example* suite (with its own SVG icon,
  `public/example.svg`) and *Notes* stored in the project at `plugins/example/note/<name>.yaml`.
  The `+` button on the *Notes* branch creates a note, and its context menu duplicates, renames, and
  deletes notes—integrated automatically with project undo, export, and the **Problems** panel.
- **Rich property form controls:** the *Note* tool demonstrates slider, range, multi-choice,
  code-box, and colour fields saved directly to the note file and validated by a Pydantic model
  (`NoteFile`).
- **A background job, live stream, and bottom-panel tab:** the note's *Count* action queues a
  background job that increments every 0.2 s up to the *Count to* setting. The queue tracks and
  cancels the job, and live counts stream to the *Counts* tab in the bottom panel.
- **A plugin setting and glossary term:** *Count to* appears in **Settings** under *Example*, and
  *Example note* is added to the Help glossary.
- **Automated compatibility:** the repository's build and test suite compiles this plugin and loads
  its wheel on every change, keeping it aligned with the live workbench API.

To create your own plugin, copy this folder and rename the Python package, module, and plugin ID
(`example`) across its files. See *Workbench plugins* and *Workbench plugin API* in the user guide
for full details.

## Package layout

| File | Purpose |
|---|---|
| `src/index.ts` | Front-end `Plugin` entry point registering the views `example:summary` and `example:counts`, commands `example:open` and `example:plot`, served tools `example:debye` and `example:note`, and bottom tab `example:counts` |
| `src/workbench-api.d.ts` | TypeScript declarations for workbench plugin API v0 (type-checked during `npm run build`) |
| `nanopnp_example_plugin/__init__.py` | Python read/write handlers (`summary`, `debye`, `form`, `states`, `set`), the `NoteFile` Pydantic model and counting job, and the `register()` entry point calling `Registrar.workbench_plugin` |
| `public/example.svg` | Icon for the *Example* suite and *Notes* item type, copied alongside the built module |
| `pyproject.toml` | Python packaging metadata declaring the `nanopnp.extensions` entry point and bundled static assets |
| `package.json`, `package-lock.json` | Pinned TypeScript and Vite development dependencies matching the workbench build |
| `vite.config.ts` | Bundles `src/index.ts` into `nanopnp_example_plugin/static/index.js` and copies `public/` alongside it |

## Building and installing

From inside this folder, install front-end build dependencies, compile the TypeScript bundle, and
build a Python wheel:

1. `npm ci` — installs TypeScript and Vite from the lockfile.
2. `npm run build` — type-checks against `workbench-api.d.ts` and writes
   `nanopnp_example_plugin/static/index.js`.
3. `uv build --wheel` — packages the Python code and compiled bundle into a wheel, ready to install
   into your `nanopnp` environment with `uv pip install` or `pip install`.

Then launch `nanopnp gui`: `example` appears in the loaded plugins list, its commands are available
in the command palette (`Ctrl+K`), and its suite follows the built-in suites in the suite bar
(`Ctrl+Alt+7`).

TypeScript catches interface mismatches or API version errors at build time before installation. At
runtime, if a broken plugin fails to load, the workbench isolates it, displays its error reason in
the plugins list, and keeps all other plugins working. *(A build step is optional—a plain
JavaScript ES module works identically.)*
