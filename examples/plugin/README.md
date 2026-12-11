# A workbench plugin

**For:** a programmer who adds a view to the workbench (P1).
**Runtime:** a few seconds to build. **Needs:** Node 22.12 or later, and Python with nanopnp's `gui` extra.
**Exercises:** ADR-004's *Plugins*; VER-101.

A plugin of the rebuilt workbench, written in TypeScript and built as the workbench's own plugins are.
It adds one view, *Example summary*, which shows what the plugin's Python side returns: nanopnp's version,
the open project and its studies, and one value, *List the studies*, which the workbench's form draws in the
properties pane while the view is active. Its command *Open the example summary* opens the view, and its
command *Plot the Debye length* opens the workbench's shared plot, `views:plot`, over the plugin's read
`debye`, whose scene the Python side builds with `nanopnp.gui.workbench.scenes`. Its served tool,
*Debye length*, stands as a row under each study in the project tree: the Python side builds its form, a
note, the valence and *Forget every valence…*, which the workbench asks first, and takes each value and
the action through its write, and the plot for the study opens beside it.
The project's checks build this folder and load its wheel at every change, so it works with the
workbench it ships beside.

Copy the whole folder to start a plugin of your own, then rename the package, the Python module and the
plugin's name, `example`, in each file. The guide's page on plugins explains each part.

## The parts

| File | What it holds |
|---|---|
| `src/index.ts` | The front end: a `Plugin`, whose `activate` registers the view kind `example:summary`, its `Form` of one toggle, the command `example:open`, the command `example:plot`, which opens `views:plot`, and the served tool `example:debye` |
| `src/workbench-api.d.ts` | A copy of the interface the workbench hands a plugin, version 0. The build checks the source against it |
| `nanopnp_example_plugin/__init__.py` | The Python side: the reads `summary`, `debye`, `form` and `states`, the plot's scene, the tool's form and the word on its row, the write `set`, and `register`, which hands the plugin to the workbench through `Registrar.workbench_plugin` |
| `pyproject.toml` | The Python package, with its `nanopnp.extensions` entry point and the built front end in its wheel |
| `package.json`, `package-lock.json` | TypeScript and Vite, the two tools the build uses, at the versions the workbench builds with |
| `vite.config.ts` | One ES module, `index.js`, written into `nanopnp_example_plugin/static/` |

## Build and install

In this folder, `npm ci` installs the two tools from the lock, and `npm run build` checks the source with
TypeScript and writes `nanopnp_example_plugin/static/index.js`. Then `uv build --wheel` makes the wheel,
which `pip install` or `uv pip install` puts into the environment that runs nanopnp. Start the workbench
with `nanopnp gui`: its list of plugins names `example`, and the command opens its view.

A mistake against the interface, such as a misspelt member or a wrong interface version, fails
`npm run build` before anything is installed. A plugin that fails as the workbench loads it is refused by
name, with its reason, and the workbench and the other plugins carry on.

A plugin need not be built at all: a plain ES module whose default export is the plugin, written in any
editor, loads the same way.
