# A workbench plugin

**Audience:** Developers extending the rebuilt browser workbench with custom views, commands, or
suite tools.  
**Runtime:** A few seconds to build.  
**Requirements:** Node.js 22.12 or later, and Python with `nanopnp[gui]`.

This directory is a complete, ready-to-copy starter package for a rebuilt workbench plugin written
in TypeScript and Python. It demonstrates these plugin patterns:

- **A custom view** (*Example summary*) displaying data returned from Python (`nanopnp` version,
  active project, and studies) with a declarative properties-pane toggle (*List the studies*).
- **Two commands** registered in the command palette: *Open the example summary* and *Plot the
  Debye length* (which opens the workbench's built-in `views:plot` over a Python-generated scene).
- **A served suite tool** (*Debye length*) listed under every study in the project tree, whose
  form, confirmation dialog (*Forget every valence…*), and tree status badge are driven entirely
  from Python.
- **A suite and a kind of item:** the *Example* suite, drawn with the plugin's own icon
  (`public/example.svg`), and *Notes*, kept as files in your project at
  `plugins/example/note/<name>.yaml`. The + on the *Notes* branch makes a note, and its menu
  clones, renames and deletes it; undo, export and the *Problems* list cover notes as they cover
  your models.
- **The five newer kinds of field:** the *Note* tool under each note sets a slider, a range, a
  multiple choice, a code box and a colour, each saved straight into the note's file and checked
  by a Pydantic model, `NoteFile`.
- **A job, a stream and a bottom tab:** the note's *Count* action queues a job that counts once
  every 0.2 s, up to the plugin's setting *Count to*. The queue lists the job and stops it, and
  each count is streamed to the *Counts* tab of the bottom panel.
- **A setting and a glossary term:** *Count to* appears in Settings under *Example*, and the term
  *Example note* joins the glossary.
- **Automated compatibility:** the repository's build and test suite compiles this plugin and loads
  its wheel on every change, keeping it aligned with the live workbench API.

To create your own plugin, copy this folder and rename the Python package, module, and plugin ID
(`example`) across its files. See *Workbench plugins* in the user guide for full API details.

## Package layout

| File | Purpose |
|---|---|
| `src/index.ts` | Front-end `Plugin` entry point registering the views `example:summary` and `example:counts`, commands `example:open` and `example:plot`, the served tools `example:debye` and `example:note`, and the bottom tab `example:counts` |
| `src/workbench-api.d.ts` | TypeScript declarations for workbench plugin API v0 (checked during `npm run build`) |
| `nanopnp_example_plugin/__init__.py` | Python read/write handlers (`summary`, `debye`, `form`, `states`, `set`), the note's model `NoteFile` and its counting job, and the `register()` entry point declaring the suite, kind, setting and term via `Registrar.workbench_plugin` |
| `public/example.svg` | The suite's and the kind's icon, copied beside the built module |
| `pyproject.toml` | Python packaging metadata with the `nanopnp.extensions` entry point and bundled static assets |
| `package.json`, `package-lock.json` | Pinned TypeScript and Vite dev dependencies matching the workbench build |
| `vite.config.ts` | Bundles `src/index.ts` into a single ES module at `nanopnp_example_plugin/static/index.js`, and copies `public/` beside it |

## Building and installing

From inside this folder, install front-end build dependencies, compile the TypeScript bundle, and
build a Python wheel:

1. `npm ci` — installs TypeScript and Vite from the lockfile.
2. `npm run build` — type-checks against `workbench-api.d.ts` and writes
   `nanopnp_example_plugin/static/index.js`.
3. `uv build --wheel` — packages the Python code and compiled bundle into a wheel, which you can
   install into your `nanopnp` environment with `uv pip install` or `pip install`.

Then launch `nanopnp gui`: `example` will appear in the loaded plugins list, its commands will be
available in the command palette (`Ctrl+K`), and its suite will follow the workbench's own six in
the suite bar (`Ctrl+Alt+7`).

TypeScript catches interface mismatches or API version errors at build time before installation. At
runtime, if a broken plugin fails to load, the workbench isolates it, displays the refusal reason
in the plugins list, and keeps all other plugins working. *(Note: a build step is optional—a plain
JavaScript ES module works identically.)*
