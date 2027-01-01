# Workbench plugins

Plugins extend the browser workbench (`nanopnp gui`) with custom views, commands, suite tools,
project item types, settings, background jobs, and live streams. The workbench's seven built-in
suites and shared views use this exact same interface, and the UI lists every loaded or rejected
plugin.

Each plugin consists of:

- a **front-end ES module** (compiled from TypeScript or written in plain JavaScript) that mounts
  into the workbench UI; and
- optional **Python read/write handlers** that query or update the active project on the server.

Installed Python packages register plugins through `registrar.workbench_plugin()` inside the
standard `nanopnp.extensions` entry point ([Extensions](extensions.md)).

For the complete front-end API, declarative forms, suite trees, Python handler contracts, and
built-in shared views, see the [Workbench plugin API](plugins-api.md). For a complete, tested
starter package you can copy and adapt, see the [example plugin](../_generated/examples/plugin.md).

## Parts of a plugin

| Component | Location | Role |
|---|---|---|
| Front-end bundle | An ES module (`index.js` by default) in a package asset folder | Default-exports a `Plugin` whose `activate(workbench)` registers views, commands, and tools |
| Python handlers | Functions in your Python package | Called by the browser as `handler(context, **params)` for reads and writes |
| Registration | `nanopnp.extensions` entry point | Calls `registrar.workbench_plugin(name, folder, api=0, reads=..., writes=...)`, optionally with `title`, `suites`, `kinds`, `settings`, `terms`, and `holders` |

```python
def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("example", STATIC, api=0, reads={"summary": summary})
```

Plugin names must start with a letter and use only lowercase letters, digits, and hyphens. Prefix
all view kinds and command IDs with your plugin name (for example, `example:summary` and
`example:open`). The workbench serves your static folder directly—including your ES module, any
stylesheets listed in `styles`, and static assets resolved via `workbench.plugin.asset(path)`. Make
sure your wheel bundles that static folder.

### Building (or skipping a build)

The [example plugin](../_generated/examples/plugin.md) uses TypeScript and Vite
(`npm ci && npm run build`) so interface mismatches fail at compile time. However, a build step is
completely optional—a plain JavaScript ES module works out of the box:

```js
export default {
  name: "hello",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: "hello:greeting",
      title: () => "Hello",
      mount(element) {
        element.textContent = "Hello from a plain module.";
        return { dispose: () => element.replaceChildren() };
      },
    });
    workbench.commands.register({
      id: "hello:open",
      label: "Say hello",
      run: () => workbench.views.open("hello:greeting"),
    });
  },
};
```

## Suites and project item types

Pass `suites=` and `kinds=` to `registrar.workbench_plugin()` to add a suite to the suite bar and
custom item types to the project. Declare both using classes from `nanopnp.core.plugins`, and set
`title=` to give your plugin a human-readable display name in Settings and the plugin list:

```python
from nanopnp.core.plugins import PluginKind, PluginSuite


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "example",
        STATIC,
        api=0,
        title="Example",
        suites=[PluginSuite("example", "Example", "use", "example.svg", "example:note")],
        kinds=[
            PluginKind(
                "example:note",
                "Notes",
                "note",
                "notes",
                "example.svg",
                "example",
                model=NoteFile.model_validate,
                template=TEMPLATE,
            )
        ],
    )
```

- **Suites (`PluginSuite(id, title, group, icon, kind=None)`):**
    - `id` must be your plugin's name or `<plugin>-<noun>`.
    - `group` places the suite either among the model-building suites (`"build"`) or the
      execution/analysis suites (`"use"`).
    - `icon` names a built-in workbench icon or an `.svg` file in your static folder (tinted to match
      the active text colour), and `kind` identifies the item type the suite edits.
    - Installed plugin suites appear after the built-in suites in the suite bar, ordered by package
      and name. The first three receive shortcuts `Ctrl+Alt+7` to `Ctrl+Alt+9`, and every suite is
      registered under **Go** and in the command palette as `app:suite-<id>`.
- **Project item types (`PluginKind(kind, title, one, more, icon, suite, add="app:new-item", managed=True, model=None, template={})`):**
    - Name `kind` as `<plugin>:<noun>`. Each item is stored in the project as
      `plugins/<plugin>/<noun>/<name>.yaml`, initialised from `template` with its `name` set.
    - In the project tree, the branch is headed by `title`, uses `one` / `more` for singular/plural
      counts, and attaches a `+` button running `add` (pass `add=None` to omit `+`). Setting
      `managed=True` adds *Duplicate…*, *Rename…*, and *Delete…* to each item's context menu. Clicking an
      item opens it in its `suite`.
- **Validating items:** Pass a validator callable in `model` (such as a Pydantic model's
  `model_validate`) that raises an error on invalid payloads. The workbench writes the body you pass
  to `write()` (with its `name` set) rather than the validator's return value, and lists missing or
  invalid items in the **Problems** panel.
- **Reading and writing items:** In Python handlers, use `context.project.plugin_items`:
  `read(kind, name)` returns the item body, `write(kind, name, body)` replaces it, and `new`,
  `clone`, `rename`, and `delete` mirror the tree menu. `new`, `clone`, `rename`, and `write` check
  the body with `model`; `read` and `delete` do not. All of these reject a kind that no installed
  plugin registers. Project undo and project export cover plugin items automatically.
- **Projects opened without your plugin:** Existing plugin item files remain intact on disk and are
  still included when exporting the project, but the workbench hides them until the plugin is
  reinstalled.

## Settings, glossary terms, and staged state

- **Settings (`settings=[PluginSetting(name, title, description, kind, default)]`):**
  Adds entries to **Settings** under a section named after your plugin's `title`, with ID
  `<plugin>.<name>`. Supported `kind` values are `"boolean"`, `"number"` (with optional `minimum`
  and `maximum`), `"text"`, and `"choice"` (with `choices`). An out-of-bounds or invalid default
  causes registration to fail immediately. Set `scope="project"` to allow per-project overrides of
  the default `"user"` scope, and set `applies` to `"at once"` (default), `"next run"`, or
  `"next start"`. Read values in Python with `context.setting(name)` and in the browser with
  `workbench.settings.get("<plugin>.<name>")` (or subscribe via `workbench.settings.on(listener)`).
- **Glossary terms (`terms=[PluginTerm(name, meaning)]`):**
  Appends entries to the Help glossary under ID `<plugin>:<slug>` (where `<slug>` is the lowercase
  hyphenated name), linkable from views via `workbench.term("example:example-note", "notes")`.
- **Staged in-memory state (`holders=[PluginHolder(name, title, kind, held, hold)]`):**
  Allows undo and redo to track uncommitted in-memory state (such as Meso's outline editor).
  `held(root)` returns the current staged values for project directory `root` keyed by item name
  (or `<item>:<subkey>`), and `hold(root, values)` restores them (deleting any key mapped to
  `None`). Steps that modify only staged state are labelled with `title` in the undo history. The
  workbench also calls `hold` to clear staged state when an item is deleted or a new project is
  created in that directory.

## Background jobs and live streams

Write handlers can queue long-running work instead of blocking the browser request. Call
`context.queue(label, work, item="", tool="")` to append a job to the project's queue and return
its entry index (`item` and `tool` specify what clicking the queue row opens). Once a worker slot
is free under the *Parallel solves* setting, the workbench runs `work(job)` in a dedicated thread:

- Poll `job.cancelled` regularly and return promptly when it becomes `True`.
- Report progress with `job.say(line)` (shown in the queue and log) and `job.steps(done, of)`
  (shown as a progress fraction in the queue).
- Notify open views with `job.changed(topic)` when project data changes, or push live updates with
  `job.send(channel, data)`.

A job finishes normally when `work` returns, becomes *blocked* if it raises a `NanopnpError`
(showing the diagnostic message in the queue), *fails* on any other exception (logged server-side),
and is *stopped* if cancelled by the user. Queued jobs are never retried automatically and do not
enter the undo history.

```python
def work(job):
    for count in range(1, most + 1):
        if job.cancelled:
            return
        job.steps(count, most)
        job.send("example:count", {"note": name, "count": count, "of": most})
        time.sleep(0.2)


context.queue(f"Count {name} to {most}", work, item=item, tool="example:note")
```

Both `context.send(channel, data)` (from any handler) and `job.send(channel, data)` (from a job
thread) publish JSON payloads (up to 1 MB) on a plugin-scoped channel `<plugin>:<name>`. Browser
views subscribe via `workbench.server.stream(channel, listener)`, which returns an unsubscribe
function. While a browser tab has 1,000 or more events waiting, new stream messages are not sent to
it (topic change notifications still are), so use streams for live display only and persist durable
state in project files.

## Uploading files from the user's computer

File fields provide a *From this computer…* uploader that streams a user-selected file of any size
with a live progress indicator and a *Cancel* button (cancelling discards the partial upload).
Because uploaded files are written to the workbench server's disk as they arrive, keep disk space
in mind for very large inputs.

In a served tool's write handler, the uploaded file arrives alongside `field` as `file`—an instance
of `nanopnp.gui.workbench.interface.Upload`:

- `file.name` and `file.size` give the original filename and byte length.
- `file.open()` opens a binary stream from the start, and `file.save(path)` copies the file to
  `path`.
- The temporary upload is closed and deleted as soon as your write handler returns, so save
  anything you need before returning.

Empty molecule views also support drag-and-drop uploads: pass
`drop={"write": ..., "context": {...}, "accepts": [".pdb", ...]}` to `scenes.molecule()` to stream
dropped files to that write handler as `file`.

From custom front-end code, call `workbench.server.upload(name, values, files, {progress, signal})`
to send up to 16 files in one write request. Each key in `files` arrives as an `Upload` parameter
of the same name; `progress` receives completion fractions in `[0, 1]`, and aborting `signal`
cancels the upload and rejects with `AbortError`.

## Error handling and isolation

- **Python registration failures** (import errors, exceptions, or duplicate names) abort `nanopnp`
  with exit code `3`, just like any extension ([Extensions](extensions.md)). A name that the
  workbench uses fails when `nanopnp gui` starts: its own plugins (`about`, `analysis`,
  `assistant`, `console`, `continuum`, `library`, `meso`, `molecular`, `physics`, `study`, `views`)
  and `frame`, `app`, and `workspace`.
- **Front-end failures** (missing files, mismatched API version, evaluation errors, or an
  `activate()` call that throws or exceeds 10 seconds) are isolated: the workbench unloads the
  offending plugin, displays its error reason in the plugin list and browser console, and continues
  running normally.

## Interface versioning

The workbench plugin interface is currently at version `0` and remains `0` until `nanopnp` `v1.0`.
Breaking pre-1.0 changes are documented in the release notes, so pin the compatible `nanopnp`
version in your package's `dependencies`.

## Next steps

- Read the [Workbench plugin API](plugins-api.md) for the front-end `workbench` object, declarative
  property forms, suite trees, Python handlers, and built-in shared views.
- Copy and adapt the [example plugin](../_generated/examples/plugin.md) as a starter package.
