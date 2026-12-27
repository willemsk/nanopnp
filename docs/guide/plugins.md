# Workbench plugins

Plugins add custom views, commands, and suite tools to the browser workbench launched by
`nanopnp gui`. Each plugin consists of:

- a **front-end ES module** (compiled from TypeScript or written in plain JavaScript) that mounts
  into the workbench UI; and
- optional **Python read/write handlers** that query or update the active project on the server.

Installed Python packages register plugins through `registrar.workbench_plugin()` in the standard
`nanopnp.extensions` entry point ([Extensions](extensions.md)). A plugin can add its own suite to the
suite bar, its own kind of item to the project, settings, glossary terms, jobs in the queue, live
data streams, bottom-panel tabs and menu entries. The workbench's own seven suites and its built-in
views use the exact same plugin interface, and the workbench UI lists every loaded or rejected
plugin.

For a complete, tested starter package you can copy and adapt, see the
[example plugin](../_generated/examples/plugin.md)—it registers a custom *Example summary* view, a
command that opens a shared Debye-length plot, a served suite tool under every study, and its own
suite *Example* with a kind of item, *Notes*. A note's tool shows the five newer kinds of field and
a *Count* action that queues a job, whose counts stream to the *Counts* tab of the bottom panel; the
plugin also adds a setting, *Count to*, and a glossary term.

## Anatomy of a plugin

| Component | Location | Role |
|---|---|---|
| Front-end bundle | An ES module (`index.js` by default) in a package asset folder | Default-exports a `Plugin` whose `activate(workbench)` registers views, commands, and tools |
| Python handlers | Functions in your Python package | Called by the browser as `handler(context, **params)` for reads and writes |
| Registration | `nanopnp.extensions` entry point | Calls `registrar.workbench_plugin(name, folder, api=0, reads=..., writes=...)`, optionally with `title`, `suites`, `kinds`, `settings`, `terms` and `holders` |

```python
def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("example", STATIC, api=0, reads={"summary": summary})
```

Plugin names must start with a letter and use only lowercase letters, digits, and hyphens. All view
kinds and command IDs registered by a plugin must be prefixed with its name (for example,
`example:summary` and `example:open`). The workbench serves your static folder directly—including
your module, any stylesheets listed in `styles`, and assets resolved via
`workbench.plugin.asset(path)`. Make sure your wheel includes that static folder.

## Suites and kinds of item

Pass `suites=` and `kinds=` to add a suite to the suite bar and a kind of item to the project. Both
are declared with classes from `nanopnp.core.plugins`; `title=` names your plugin in words, as
Settings and the plugin list show it:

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

- **A suite** is `PluginSuite(id, title, group, icon, kind=None)`. Its `id` is your plugin's name or
  `<plugin>-<noun>`. `group` places it among the suites that build models (`"build"`) or those that
  use them (`"use"`). `icon` names one of the workbench's icons or an `.svg` file in your static
  folder, drawn in the colour of the text, and `kind` names the kind of item the suite edits.
  Installed suites follow the workbench's own in the bar, ordered by package and name. The first
  three take the shortcuts `Ctrl+Alt+7` to `Ctrl+Alt+9`, and every suite is listed under *Go* and in
  the command palette, as the command `app:suite-<id>`.
- **A kind of item** is `PluginKind(kind, title, one, more, icon, suite, add="app:new-item",
  managed=True, model=None, template={})`, with `kind` written `<plugin>:<noun>`. Each item is a
  YAML file of the project, `plugins/<plugin>/<noun>/<name>.yaml`, made from `template` with its
  `name` set. The kind's branch in the project tree is headed by `title`, counts its items with the
  words `one` and `more`, and its + runs `add`, which asks for a name and makes the item (`None`
  draws no +). With `managed=True`, an item's menu offers *Clone…*, *Rename…* and *Delete…*. The
  item opens in the kind's `suite`.
- **Checking items.** `model` checks an item's body and raises where it refuses it, as a Pydantic
  model's `model_validate` does; the body is written as your handler gave it, not as `model`
  returns it. An item that is missing, or whose body `model` refuses, is listed in the *Problems*
  panel.
- **Reading and writing items.** In your handlers, use `context.project.plugin_items`:
  `read(kind, name)` returns an item's body, `write(kind, name, body)` replaces it, and `new`,
  `clone`, `rename` and `delete` manage items as the tree's menu does. Each checks the body with the
  kind's `model` and refuses a kind no installed plugin registers. Undo covers these files as it
  covers your models, and *Export* copies them with the project.
- **Without your plugin.** A project opened where your plugin is not installed keeps your plugin's
  items on disk and still exports them, but the workbench shows none of them until the plugin is
  installed again.

## Settings, glossary terms and held values

- **Settings.** `settings=[PluginSetting(name, title, description, kind, default)]` adds settings to
  Settings, under a section titled with your plugin's `title`. A setting's id is `<plugin>.<name>`.
  `kind` is `"boolean"`, `"number"`, `"text"` or `"choice"`, with `choices` for a choice and optional
  `minimum` and `maximum` for a number. A default outside its bounds or not among its choices
  refuses your package as it registers, naming it. `scope="project"` lets a project's value override the
  user's (the default scope is `"user"`), and `applies` tells the user when a change takes effect:
  `"at once"` (the default), `"next run"` or `"next start"`. Your Python side reads a value with
  `context.setting(name)`, and your front end with `workbench.settings.get("<plugin>.<name>")`;
  `workbench.settings.on(listener)` hears every change.
- **Glossary terms.** `terms=[PluginTerm("Example note", "An item the example plugin adds …")]`
  adds terms to Help's glossary after the workbench's own. A term's id is `<plugin>:<slug>`, the
  slug being its name in lower case with hyphens, so `workbench.term("example:example-note",
  "notes")` links to it.
- **Held values.** A tool that holds values in memory before the user saves them, as Meso's outline
  editor does, can let undo reach them. Declare `holders=[PluginHolder(name, title, kind, held,
  hold)]`: `held(root)` returns each value held for the project folder `root` by its key (an item's
  name, or `<item>:<more>`), and `hold(root, values)` sets each value named, removing one given as
  `None`. Undo and redo then set these values back and forward with the project's files; a step that
  changes them alone is named by `title`. The workbench also calls `hold` to remove what `held`
  returns for an item that is deleted, and for a whole folder where another project is made in it.

## Jobs and streams

A write can queue long-running work rather than doing it while the browser waits.
`context.queue(label, work, item="", tool="")` adds a job to the open project's queue and returns
its entry's number; `item` and `tool` name what the queue's line opens. The job waits for a free
slot under the *Solves at once* setting, then runs `work(job)` in a thread of its own:

- Check `job.cancelled` often, and return once it is true.
- Report progress with `job.say(line)`, which the queue and the log show, and `job.steps(done, of)`,
  which the queue's entry shows as a share.
- Call `job.changed(topic)` when the job changes what open views read, and `job.send(channel, data)`
  to stream data to them.

The job is done when `work` returns, blocked when it raises a `NanopnpError` (whose message the
queue shows), failed when it raises anything else (the error is logged), and dropped once the user
stops it. A job is never retried, and it is not recorded in the undo history. The example plugin's
*Count* action queues this job:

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

`context.send(channel, data)`, from any handler, and `job.send`, from a job's thread, put a message
on your plugin's channel, written `<plugin>:<name>`. Every open page hears it through
`workbench.server.stream(channel, listener)`, which returns the function that stops listening. The
data must be JSON of at most 1 MB. A page that falls 1,000 messages behind misses stream messages,
though never a change notification, so use a stream for live display and keep anything that must
last in the project's files.

## Files from the user's computer

A file field's *From this computer…* sends the file the user picks as it is, of any size, with a
line saying how much has been sent and a *Cancel* button, which stops the upload and writes nothing.
The file is written to the disk of the workbench's computer as it arrives, so keep in mind that a
very large file can fill that disk. A served tool's write receives it as `file`, a
`nanopnp.gui.workbench.interface.Upload`, beside `field`:

- `file.name` and `file.size` give the file's name on the user's computer and its size in bytes.
- `file.open()` returns the file to read from its start, and `file.save(path)` copies it to `path`.
- The file is closed and deleted once your write returns, so save what you need during the write.

An empty molecule view can take a file too: give `scenes.molecule` the argument
`drop={"write": ..., "context": {...}, "accepts": [".pdb", ...]}`, and a file dropped on the
sentence the view shows is sent to that write with `context`, as an `Upload` named `file`, with the
share sent shown in the view.

From your own front end, `workbench.server.upload(name, values, files, {progress, signal})` sends
up to 16 files with one of your writes, each as a part named by its key of `files`, and your write
receives each as an `Upload` under that name. `progress` hears the share sent, from 0 to 1;
aborting `signal` cancels the upload, which writes nothing and rejects with an `AbortError`.

## Front-end API

Your ES module's default export must provide `name`, `api` (currently `0`), and
`activate(workbench)`. TypeScript definitions live in `workbench-api.d.ts` (shipped alongside the
built workbench and copied into the example plugin's `src/`):

| `workbench` member | Purpose |
|---|---|
| `views` | `register(kind)`, `open(kind, subject)`, `active()`, `changed(id)`, `refused(id, reason)`, and `retitle(id, title)` to name an open view anew |
| `commands` | `register(command)`, `execute(id, args)`, and `list()` |
| `server` | `read(name, params)`, `arrays(name, params, held)`, `write(name, values)`, `upload(name, values, files, sending)`, `on(topic, listener)`, and `stream(channel, listener)` |
| `state` | What the browser tab keeps for your plugin (`get(key)` and `set(key, value)` for the open project, `shared.get(key)` and `shared.set(key, value)` for every project), the active theme, and the current selection |
| `plugin` | Plugin name and `asset(path)` URL helper |
| `plugins()` | List of all plugins reported by the server, including any refusal reasons |
| `tools` | `register(tool)` to add a tool row under a suite's project-tree items |
| `trees` | `register(tree)` to draw a suite's own tree in place of the project's items |
| `bottom` | `register(tab)` to add a tab to the bottom panel |
| `bus` | `publish(topic, value)` and `on(topic, listener)` for values shared between plugins within the page |
| `settings` | `get(id)` and `on(listener)` to read the settings and hear them change |
| `notify(text, link)` | Transient toast notification (also logged) with an optional command link |
| `term(id, text)` | Inline glossary link that opens Help at the specified term |
| `math(latex, display)` | Render LaTeX via the workbench's bundled KaTeX (inline or display block) |
| `picture()` | A PNG of the window as shown, at the screen's pixel density, with each visible view's WebGL drawing in place |

Use `state.get` and `state.set` for what belongs to a project, such as the series a user hid: a tab
that opens another project folder finds none of it, even where both projects name an item alike.
Keep a preference that should hold in every project, such as how a view is laid out, in
`state.shared`. Both last as long as the browser tab.

A view kind's `mount(element, context)` builds its UI inside `element` and returns a handle with
`dispose()` for cleanup when closed. Views are uniquely identified by their kind plus sorted,
URI-encoded `subject` parameters (e.g. `example:summary?study=a`), so reopening an already-open
view simply brings it to the front. Errors thrown during mounting are caught and displayed inside
the panel.

A view that draws on a WebGL canvas without a kept drawing buffer should also return `drawings()`
from its handle. The browser clears such a canvas once it has shown a frame, so a copy of the page
would find it blank. `drawings()` draws each such canvas once and reads it in the same call, as
`{ canvas, image }` with the image as a PNG data URL, and `picture()` puts each image at its
canvas's place. The shared map and 3D revolution views already do this, and the molecule view's
canvas keeps its buffer, so it needs nothing.

A browser lets one page hold about 16 WebGL contexts and then takes the oldest away. The workbench
therefore keeps at most eight WebGL views awake. To take part, return `rest()` and `wake()` from
your view's handle. When more than eight are awake, the workbench calls `rest()` on the hidden view
that was shown longest ago, never on a visible one. Release the context there, keep the camera and
the newest scene, and draw nothing until `wake()`, which is called whenever the view is shown,
moved or resized. `wake()` must therefore do nothing when the view is already awake. The shared map,
3D revolution and molecule views do this already.

### Declarative property forms

Views and suite tools do not hand-code their own settings sidebars. Instead, a view handle's
`properties()` or a tool's `pane()` returns a declarative `Form` rendered natively in the
properties pane.

Forms consist of sections containing:

- **Notes** (with the tones `info`, `ok`, `warning` and `error`, titles, optional lists/actions, and
  collapsible *Details* blocks; status updates are announced politely to screen readers). Mark the
  note that reports a tool's checks with `verdict: true`: the properties pane then shows it in its
  footer, which stays in view beside the form's first `primary` action, using `ok` for checks that
  passed. Set `quiet: true` on a note that changes many times while a job runs, such as a progress
  line, so that a screen reader does not announce each change;
- **Fields** (numeric with unit, text, choice, toggle, file, slider, range, multiple choice, code,
  or colour—a choice with `search` set is drawn as a box that lists the choices matching what the
  user types, for long lists such as a protein's residues—supporting defaults, changed indicators,
  reset icons, `help` and `hint` text, `aside` badges, and `held` disabled states with reasons. Put
  what explains the field in its `help`, which the workbench shows in a box behind an (i) symbol by
  the field's name, and a value the user needs in sight, such as what an empty box stands for, in
  its `hint`, which stands under the box. Below 400 px wide, a form stands every name above its box;
  file fields provide both server-side *Browse…* and a browser
  upload, *From this computer…*, of any size, described in
  [Files from the user's computer](#files-from-the-users-computer));
- **Tables** (optionally foldable, with labelled rows, inline fields, toggle rows via `pressed`,
  icon/link actions, and rows gathered by `group` under a header that folds them; a link to a
  field in a folded group unfolds it); and
- **Actions** (supporting `primary` emphasis, `held` disabled reasons, `confirm` dialogs, and a
  `symbol`, `python` or `notebook`, drawn before the label). Set `beside: true` on one action that must
  stay in view with the `primary` one: the footer shows it beside that button, drawn plain. In a
  served form, an action can name a workbench `command` and its `args` to run that command instead of
  sending a write, such as Study's *Show result*, which runs `analysis:show-run` with
  `{"run": "<folder>"}`.

A section can also fold. Set `folds: true` and its title becomes a button that hides everything in
the section except its notes and shows it again; add `folded: true` to open it folded. Physics folds
each section its chosen model does not read, its one note saying why and where to choose another
model, and draws the section's fields held when the user unfolds it. A link to a field inside a
folded section unfolds it.

The five newer kinds of field take these values:

| Kind | Value | What the user sees |
|---|---|---|
| `slider` | A number between `min` and `max` | A track and a thumb, the value written beside it; sent when the thumb is let go |
| `range` | Two numbers, `[low, high]`, between `min` and `max` | A track with two thumbs, *Low* and *High*; sent when a thumb is let go |
| `multi` | A list of the values of its `choices` | A group of checkboxes, in two columns where `columns` is 2 and the pane is wide enough; sent at each tick |
| `code` | A text of several lines | A plain fixed-width box of `lines` rows (6 by default), in which `Tab` moves on to the next field; sent when the user leaves it |
| `colour` | A colour written `#rrggbb` | A swatch beside a box for the hex digits, as Settings draws a colour |

When a user commits a change, the workbench calls the field's `set` handler. A number field passes
the text as typed, such as `1e-6` or `100 mM`, and `null` when the user empties the box, so your
handler reads the number itself; a field with no unit can parse it as a plain number. Where a field
gives `reads`, a unit such as `mol/m^3`, the workbench writes that unit after a number typed alone,
so `150` reaches your handler as `150 mol/m^3`; in a `text` field, it does so for each number of a
list separated by commas. Rejecting with
`{refusal}` displays the diagnostic directly on the field (`tone: "blocks"` for errors,
`tone: "preview"` for warnings). Call `workbench.views.changed(id)` to refresh the form. Inline
mathematics wrapped in `$...$` inside labels, hints, notes, and table rows is rendered
automatically with KaTeX.

### Suite tools and served forms

Registering a tool via `workbench.tools.register(tool)` places it under matching items in the
project tree (molecular models under Molecular, continuum models under Meso and Continuum, physics
models under Physics, studies under Study, and a plugin's items under its own suite).

- `views(item)` declares which views open when the tool is selected, with optional `beside`
  (`right` or `down`) split placement on wide viewports (falling back to tabs below 640 px) and
  the `share` of the split area such a view takes (half unless given), or `tab`, which opens the
  view as a tab of the area of the view listed before it.
- `paths` maps case-file paths to the tool so links from the Problems or Changed-values panes jump
  straight to the relevant tool and focus its field. Plugins can also navigate directly via
  `app:show-tool` (`{item, tool, entry?, focus?}`, where `focus: "action"` puts the keyboard's
  focus on the form's main action), `app:show-field` (`{item, path, tool?}`, which focuses a field)
  or `app:show-item` (`{item}`, which shows the item in its
  suite), or prompt for user confirmation via `app:ask` (`{question, label}`, resolving `true` on
  confirmation or when confirmations are disabled). `app:dialog` (`{kind, subject?, title, icon?}`)
  shows a view of a registered kind in a dialog, with one of the host's icons before the title where
  `icon` names one; the view closes it with `app:dialog-close`. When a node of your tree is selected, its tool's
  views open and the node's views the tool no longer names close; if a write changes which views a
  selected node's tool names, run `app:reopen-views` (`{item}`) to show its views again.
- Instead of building forms in TypeScript, a tool can declare
  `served: {read: "form", write: "set", states?: "states", shown?: "shown"}` so its Python side
  returns plain `nanopnp.gui.workbench.forms.ServedForm` and `ToolState` (`none`, `empty`,
  `building`, `built`, `stale`, `blocked`) structures directly. Set `held=True` on the state of a
  tool whose form lets no value of the item be set, and selecting the item opens its first tool
  that is not held. Every write receives `root` (the open
  project directory) so handlers can reject stale browser tabs cleanly. The workbench itself refuses
  a write from a tab that still shows an earlier project of the same folder. A write may return
  `{"select": "<kind>/<name>"}` (optionally with `"tool": "<plugin>:<noun>"`) to jump to another
  item or suite tool. When a queue row opens a tool (such as Study's *Runs*), the next `shown`
  write also carries `entry` (the queue entry index).
- Every write your plugin serves is recorded in the open project's undo history, so the user can
  take it back with `Ctrl+Z` without your handler naming an inverse. The workbench compares the
  project's model, study, sweep and results files, and its project file apart from the window's
  layout and open items, before and after the write, and keeps whatever changed as one step; a
  write that changes nothing records nothing. The step is named by the file it changed, such as
  "Change of the results"; call `context.named("Probe p1 placed")` in your write to give it the name
  the *Edit* menu and the undo's notice show instead. Files under `inputs/`, stored results and runs are not
  tracked, so an undo leaves them in place, and neither are values your plugin holds in memory. A
  project's writes run one at a time, so a slow write holds back the next one.
- The workbench also follows the project's files while it has the project open: when another
  program, such as a script, a notebook, or the Python console, changes a file, the workbench names
  that file's topics within about a second, as if a write had changed it. A change to one of your
  plugin's item files names the frame's topics `frame:project`, `frame:changes`, and
  `frame:problems`, not your plugin's own, so listen to `frame:project` as well where your views
  read your items. A change from outside is never an undoable step.
- The `states` read is called once per plugin with no `item`, and must then return every item's
  states keyed by item (`{"study/iv": {"<plugin>:<noun>": state}}`); called with `item`, it returns
  that item's states alone.
- A number field's write receives the typed text in `value`, or `None` for an emptied box.
  `nanopnp.io.variables.typed_number(value)` reads it as a plain number, and
  `typed_number(value, path)` converts a number typed with its unit into a case path's unit, refusing
  a unit of another dimension. To show a field in M or e in the units the user chose, call
  `ServedForm(...).shown_in(context.look)` on the form you return: it converts the value and sets
  `reads`, in a `text` field too where you give the field `lists=True` for its list of numbers. The
  box of such a field wraps a long list onto more lines:

```python
from nanopnp.io.variables import typed_number


def set_value(context, root, item, tool, field=None, value=None, reset=False, action=None):
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project. Reload it.")
    number = typed_number(value) if isinstance(value, str) else value
    ...
    context.changed(TOPIC)
```

A command registered with `menu` (`"file"`, `"edit"`, `"view"`, `"go"` or `"help"`) is listed in
that title-bar menu, after the menu's own commands and a separator. A command registered with
`items`, a list of kinds of item such as `["example:note"]` or `["molecular"]`, is listed in the
menu of each item of those kinds in the project tree, which opens by its button, a right-click on
the row, or `Shift+F10`; run there, it receives `{item}`, the row's `<kind>/<name>`.

A tab of the bottom panel shows one of your views:
`workbench.bottom.register({id: "example:counts", title: "Counts", suite: "example", view: {kind:
"example:counts"}})` lists the tab after the panel's own four while its `suite` is shown, or in
every suite where it names none, and mounts the view while the tab is shown; the workbench's Python
console stays last. Run the hidden command `app:show-bottom` (`{tab}`, the tab's id) to open the
panel on your tab, as the console's *Show console* does; it refuses a tab the shown suite
does not list. Within the page,
`workbench.bus.publish(topic, value)` tells every listener of `topic`, one of your plugin's own
topics written `<plugin>:<name>`, a value; any plugin can listen with `workbench.bus.on(topic,
listener)`. The bus keeps no value, so a listener added later hears only what is published after it.

A command registered with `hidden: true` stays out of the command palette, for a command that a
button or a key alone runs. A command registered with `outsideText: true` leaves its keys to a text
or number box while it holds typing that is not yet saved, as the workbench's *Undo* and *Redo*
leave `Ctrl+Z` and `Ctrl+Shift+Z` to the box's own text; elsewhere, the command runs as usual. On
macOS, a text or number box always keeps `Option` with an arrow key, which moves its caret.
Command keyboard shortcuts use Lumino chord notation (e.g. `Accel K`). Global commands must include
a modifier key (`Accel`, `Alt`, `Cmd`, `Ctrl`, or `Meta`); plain keys are permitted only when
scoped to a specific `view`.

### Suite trees

A suite can replace the project tree with a tree of its own while it is shown, as Analysis does with
its tree of results. Register it with
`workbench.trees.register({suite, read: "tree", write: "act", topics})`:

- The `read` handler returns `{"branches": [...], "empty": note}`. Each branch has an `id`, a
  `title`, its `nodes` and an optional `add` action, which the workbench draws as a + on the branch's
  head. `empty` is a form note shown when no branch holds a node, or `None`. While the suite
  has no view open, the view area shows the note and the tree its title; otherwise the tree shows it.
- Each node has an `id` written `<plugin>/<branch>:<id>`, a `label`, and optionally an `icon` (one
  of `run`, `sweep`, `comparison`, `revolution`, `definition`, `probe`, `cut`, `quantity`, `map`,
  `line`, `point`, `global` and `data`), the `tool` whose form and views it shows, a `mark`
  (`warning` or `blocked`) with its `word` and an optional `count` shown beside it, `stale`, a
  sentence on what makes its result out of date (drawn as ↻ with the sentence in its tooltip), the
  `actions` of its menu, and its own `nodes`.
- Selecting a node shows its tool's form, read with `item` set to the node's id, and opens the
  tool's views for it; no project item is opened. A node that a later read no longer lists closes
  its views.
- The `write` handler receives `{root, node, action}` for a row's menu entry or a head's +, where
  `node` is the head's `<plugin>/<branch>` for a +. It may return `{"select": "<node id>"}` to select
  a node, such as the one it just made, or `{"select": "<kind>/<name>", "tool": ..., "suite": ...}`
  to show another suite with a project item and its tool selected. The empty note's actions are
  sent with `node` set to `null`. The workbench reads the tree again on each of `topics`.
- An optional `layOut()` function lays out the suite's views whenever its arrangement is empty: the
  first time the suite is shown, and after *Reset layout*. It replaces the views the suite's
  tools open for no item, and may open views, move them into areas of their own with
  `workspace:split-right` and `workspace:split-down`, and fold or size the side panes by running
  `app:toggle-rail` or `app:toggle-properties` with `{folded, px}` (`folded` true or false, `px` a
  width in CSS pixels, kept within the pane's limits).
- An optional `layouts` list offers other layouts, each `{id, label, layOut}`. The workbench registers
  a command `<plugin>:lay-out-<id>` named *Lay out as `<label>`* for each, listed in the command
  palette and at the end of the View menu while the suite is shown. Running it asks first, as
  *Reset layout* does, closes the suite's views and calls `layOut()`, which may do what the tree's
  own `layOut()` may. Analysis offers *Lay out as tiles* this way.

A plot can also send the point a user clicks, or picks with the arrow keys and Enter: pass
`scenes.plot(chart, picks={series_id: [key, ...]}, pick="<plugin>/<write>", context={"root": ...})`,
one key per point of each named series (`None` for a point that picks nothing). The write receives
`context` with the point's `key`. If it answers a mapping holding `said`, a sentence such as
`{"said": "Shown run: tube, −50 mV."}`, the plot's readout shows it, so that a user who picked by
the keys hears what the pick did. A plot whose points pick tells the user that Enter picks.

A table's cells can also be edited in place. Give each row a key, pass `edits=` with the field each
cell edits (`None` for a cell drawn as text) and name the write with `edit="<plugin>/<write>"`:
`scenes.table(title, columns, rows, keys=[...], edits=[[None, "r_nm", "z_nm"], ...],
edit="<plugin>/<write>", context={"root": ...})`. When the user presses Enter in a cell's box, or
leaves it with its text changed, the write receives `context` with the row's `key`, the cell's
`field` and the text typed as `value`; read the number from that text yourself. Escape gives the
cell back the text the table read. If your write refuses the text, the box is marked and the table
says your message until it reads its scene again. To take rows pasted from a spreadsheet, name a
second write with `paste="<plugin>/<write>"`: when the user presses `Ctrl+V` on the table, outside a
cell's box, the write receives `context` with the clipboard's `text`. Parse the text yourself; for
rows of r and z in nm, `nanopnp.geometry.profile.vertices_from_text` reads commas, tabs, or spaces
and refuses a line that is not two or three numbers, naming the line.

A table's row can also hold rows of its own that the user shows and hides. Pass `levels=[...]` with
0 for each ordinary row and 1 for each row that belongs to the row above it,
`opens=[...]` with `True` for a row whose own rows are shown, `False` for one whose rows are hidden,
and `None` for a row without any, and name the write with `fold="<plugin>/<write>"`. When the user
presses the row's button, or the left or right arrow key on the row, the write receives `context`
with the row's `key` and `open`, whether to show the rows. Your plugin remembers the answer, and its
next read returns the rows of open rows only, so that a hidden row costs nothing. A row that opens
needs a key. Sorting keeps each row under its parent.

If your scene lists topics that change many times a second, pass `pace_ms=500` to `scenes.table(...)`
or `scenes.plot(...)`: the view then waits at least that many milliseconds between two reads, and
always makes the last one.

Users can drag the right edge of any column's head to set its width. If your table compares things
side by side, pass `fit=True` so that its columns share the view's width and all stay in sight: a text
longer than its column ends in an ellipsis, and pointing at it shows it whole.

A map's marks, the probes, cuts, handles, and outline vertices that `scenes.marks(...)` returns, can
also hold a selection of vertices and tools of your own. Pass `selected=[...]` with the indices of
the vertices your plugin holds selected, which the map draws edged wider and half filled, and
`tools=[{"id": ..., "label": ..., "icon": ..., "held": None}, ...]`, which the map's toolbar draws as
icons after its own, each named by its label when the user points at it. `icon` is one of the map's
own: `vertex-insert`, `vertex-delete`, `select-all`, `smooth`, `snap-contour`, `align-r`, `align-z`,
`paste`, `undo`, or `redo`. `held`, where it is a sentence, holds the tool and says why it cannot
act. A press sends the write named `tool` in the marks' `writes` with the tool's `id`, or, for a
tool with `"clipboard": True`, reads the clipboard's text and sends it to the write `paste`; the writes `select`, `shift`, and `paste` take a selection
made by Shift and a click or a drag, every selected vertex moved together by the arrow keys, and
pasted text. A map's scene can also list places with `scenes.from_plane(..., places=[{"id": ...,
"label": ..., "window_nm": [r_low, r_high, z_low, z_high]}])`; the toolbar lists them under *Zoom to*,
and choosing one fits the map to its window without sending a write.

A handle marked `relative=True` counts its value from where it is drawn rather than from its last
step: the map sends each arrow key's step from the drawn place, as Continuum's *Membrane centre*
grip does, which always stands at z = 0 in the region's own frame. When the user picks a part of a
map, the map sends the marks' `pick` write. If your write answers
`{"item": "<item id>", "field": "<field path>"}`, the properties pane opens that item's field and
focuses it, as a click on a boundary or a solid of Physics' *Conditions* does.

A molecule's `switches=[{"id": ..., "label": ..., "on": True, "icon": "clip"}, ...]` stand at the end
of its toolbar as toggle buttons, each press sent to the write `switch=` names. `icon` is `subunit`,
a ring with one wedge apart, or `clip`, a pair of scissors, named by the label when the user points
at it; a switch with no `icon` is drawn as its label.

A map's head and a plot's scene can also carry `choosers`, choices the view draws as lists under its
tools, such as which run a plot shows; for a map, pass them as
`scenes.from_plane(..., choosers=[...])`, as Continuum's *Edges* switch is passed. Build each with
`scenes.chooser(id, label, value, [(value, label), ...], write="<plugin>/<write>", context={...},
key="<name>")` and put the list in the head's or the scene's `choosers`. When the user makes a
choice, the view sends the write `context` with `key` set to the value chosen, and reads its scene
again on the topics the write names. Pass `checked=[...]` to draw the choices as switches instead,
each pressed to turn it on or off; a chooser with one switch that has the chooser's own label, such
as *Edges*, shows the switch without a separate label.

### Building (or skipping a build)

The example plugin uses TypeScript + Vite (`npm ci && npm run build`) so interface mismatches fail
at compile time. However, a build step is completely optional—a plain ES module works out of the
box:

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

## Python handlers

Read handlers receive URL query parameters (as strings; `token` is reserved for launch
authentication), and write handlers receive parsed JSON bodies. Every handler receives `context`
as its first argument, exposing `context.project` (the open project or `None`) and
`context.changed(topic)` to notify subscribed browser tabs (`workbench.server.on(topic, ...)`). Each
call also carries `context.tab`, an id that the browser tab which sent it keeps for its lifetime (an
empty string where none was sent), so a plugin can hold what each tab shows apart, as Physics holds
each tab's pick, shown study and *Show mesh*. A duplicated tab has an id of its own, and a tab
whose page crashed gets a new one. Use `workbench.server.heard()` to detect concurrent writes
during an in-flight read.

Handlers return:
- plain JSON-serialisable data (no `NaN` or `Infinity`);
- `nanopnp.gui.workbench.interface.Arrays(head, arrays)` for binary typed arrays transferred via
  `workbench.server.arrays()` (arrays may contain `NaN`). To read the same arrays again, pass the last
  answer as `held`: the server then sends only the arrays that changed, and the new answer shares the
  `values` of the others; or
- `nanopnp.gui.workbench.interface.Text(text, media_type)` for raw text payloads such as PDB files.

Raising a `NanopnpError` rejects the browser promise with `{refusal}` so views can display clean
diagnostics; unexpected exceptions are logged server-side and return only their type name. Cross-plugin
reads use `"other-plugin/handler"`.

## Built-in shared views

Rather than writing custom plotting or WebGL renderers, plugins can open any of six shared views
provided by the built-in `views` plugin by pointing `source` at a Python read handler that builds a
scene via `nanopnp.gui.workbench.scenes` (typed in `scenes.d.ts`):

```js
workbench.views.open("views:plot", { source: "example/debye", valence: "1", title: "Debye length" });
```

| View kind | Scene helper | What it displays |
|---|---|---|
| `views:map` | `scenes.field(...)` or `scenes.from_plane(...)` | Interactive 2D `(r, z)` field, mesh, or geometry map with optional probes, cutlines, draggable handles, selectable layers, editable outline vertices with a selection and tools of your own, places listed under *Zoom to*, a ruler, the value under the pointer (`values=`), and colour bars the user can rescale (`colours=`) |
| `views:plot` | `scenes.plot(chart, ...)` | 1D charts (`Chart`, `Panel`, `Axis`, `Series`, `Band`, `Rule`), a series with `muted=True` drawn faded as a curve of what is not applied, with box zoom, pan, legend toggling, a legend beside each panel or in one row above it (`Chart(key="above")`), a companion data table, and optional live cutline tracking (`follows=`) |
| `views:molecule` | `scenes.molecule(...)` | Interactive 3D Mol* molecular viewer with residue picking, colour bars, legends, toolbar switches (`switches=`), view presets along the pore's axis (`axis=`), a camera kept while `framing=` is unchanged, a sentence shown when there is nothing to draw (`empty=`), and a place there that takes a file dropped on it (`drop=`) |
| `views:revolved` | `scenes.revolved(...)` | A field turned about the pore's axis in 3D: the field on two cut faces, coloured part by part by the mesh's materials (`mesh=`), and the fluid's boundary swept between, a quarter cut away. Each part takes an opacity, and a material the field does not cover takes a colour (`looks=`). Drag or the arrow keys turn it, + and − zoom, and 0 fits it again |
| `views:equations` | `scenes.equations(...)` | KaTeX-rendered equations with definitions, lists, and notes; `unverified=` names, by block, the terms no analytic case verifies, and the view marks each such block *Unverified*; `terms=` and `switches=` give each block a row of chips (`EquationTerm`), `unsolved=` a card to an equation that is not solved, `order=` the cards' order, and `offers=` a column of terms to add (`TermOffer`), which is left out where you pass neither `offers=` nor `switch=`; a chip pressed sends its `write` to the write named by `switch=`, with `context=`, or shows the field it `leads` to |
| `views:table` | `scenes.table(...)` | Filterable, selectable data table with inline KaTeX, foldable row groups (`groups=`), header tooltips (`tips=`), columns sorted by the numbers in `values=` (otherwise by their text), and number cells the user can edit (`edits=` and `edit=`), pasted rows (`paste=`), and rows shown and hidden under a row (`levels=`, `opens=`, and `fold=`) |

Show your users the way on where a scene has nothing to draw yet. Pass `leads_to=` to
`scenes.from_plane`, `scenes.plot`, `scenes.molecule`, or `scenes.table`, or set `next=` on a
form's `FormTable`: the view draws it as one button under the sentence that says what is missing.
It is a `nanopnp.gui.workbench.forms.Action` whose `command` leads to the control that fills the
view:

```python
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import Action

scenes.table(
    "Runs",
    ("Run", "State"),
    [],
    notes=["No run yet."],
    leads_to=Action(
        id="to-runs",
        label="Go to Runs",
        command="app:show-tool",
        args={"item": "study/pore", "tool": "study:runs", "focus": "action"},
    ),
)
```

A plot, a molecule and a table draw the button only while they are empty. A map draws it wherever
you pass it, so leave it out once the stage it leads to is built.

Every view adds copy and save buttons on its own: plots and tables copy as CSV and LaTeX, equations as
LaTeX, and maps, plots and molecules save as PNG (plots also as SVG). Maps and molecules can be
linked so that pinned views of the same kind share their camera.

A line of `scenes.from_plane(...)` whose `title` you give is named in the map's key. For a line across
the map at one height, put the height in `label`, such as `z = 1.5 nm`: the map writes it on the line.

A map's colour bars take a colour map, a linear, log or symmetric-log scale, and a range that the user
sets in the properties pane. The map sends them to your read as parameters named after the bar
(`<bar>.palette`, `<bar>.scale`, `<bar>.low`, `<bar>.high`, `<bar>.width` and `<bar>.unit`, the unit
the range was typed in), so pass your read's parameters through `scenes.colours_of`. A range typed in
another unit than the bar's is left out. To show the value under the pointer, name a second read with
`values=`; it receives the map's parameters plus `r_nm` and `z_nm` as text, and answers with
`scenes.hovered(value, text)`, using `None` for no value:

```python
import math

from nanopnp.gui.workbench import scenes


def potential(context, **view):
    return scenes.field(
        solved_fields(context),
        "potential",
        look=context.look,
        colours=scenes.colours_of(view),
        values="example/potential-at",
    )


def potential_at(context, r_nm, z_nm, **view):
    value = potential_in_mv(context, float(r_nm), float(z_nm))
    if not math.isfinite(value):
        return scenes.hovered(None, "outside the field")
    return scenes.hovered(value, context.look.text(value, "mV"))
```

Renderers are lazy-loaded on first use, and numeric formatting automatically respects user
preferences via `context.look.text(value, unit)`. Here is the example plugin's Debye-length plot
handler:

```python
from nanopnp.core.scaling import debye_length_nm
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.scenes import Axis, Chart, Panel, Series


def debye(context, valence="1"):
    z = int(valence)
    lengths = tuple(debye_length_nm(c, valence=z) for c in CONCENTRATIONS_M)
    chart = Chart(
        (Panel(Axis("concentration (M)", "log"), Axis("Debye length (nm)", "log")),),
        (Series("debye", f"{z}:{z} electrolyte", CONCENTRATIONS_M, lengths, "#2a78d6"),),
        label=f"The Debye length of a {z}:{z} electrolyte against its concentration",
    )
    return scenes.plot(chart, look=context.look)
```

## Accessibility expectations

The workbench labels every view panel for screen readers from its `title` and announces keyboard
hints declared in `keys`. Custom views should ensure that every pointer action has an equivalent
keyboard path, every interactive control has an accessible name and role, and canvas-based views
pair with keyboard controls or adjacent form inputs.

## Error handling and isolation

- **Python registration failures** (import errors, exceptions, or duplicate names) stop `nanopnp`
  with exit code `3`, just like any extension ([Extensions](extensions.md)). Collisions with
  reserved workbench names (`about`, `frame`, `app`, `workspace`) fail when `nanopnp gui` starts.
- **Front-end failures** (missing files, mismatched API version, evaluation errors, or an
  `activate()` that throws or exceeds 10 seconds) are isolated: the offending plugin is cleanly
  unloaded and listed with its refusal reason in the workbench's plugin status list and browser
  console, while the rest of the workbench continues running normally.

## Interface versioning

The plugin interface is currently at version `0` and stays at `0` prior to `v1.0`. Breaking changes
before `v1.0` are documented in the release notes; pin the corresponding `nanopnp` version in your
package's `dependencies`.
