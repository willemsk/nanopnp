# Workbench plugins

Plugins add custom views, commands, and suite tools to the rebuilt browser workbench launched by
`nanopnp gui`. Each plugin consists of:

- a **front-end ES module** (compiled from TypeScript or written in plain JavaScript) that mounts
  into the workbench UI; and
- optional **Python read/write handlers** that query or update the active project on the server.

Installed Python packages register plugins through `registrar.workbench_plugin()` in the standard
`nanopnp.extensions` entry point ([Extensions](extensions.md)). Built-in workbench views use the
exact same plugin interface, and the workbench UI lists every loaded or rejected plugin.

For a complete, tested starter package you can copy and adapt, see the
[example plugin](../_generated/examples/plugin.md)—it registers a custom *Example summary* view, a
command that opens a shared Debye-length plot, and a served suite tool under every study.

## Anatomy of a plugin

| Component | Location | Role |
|---|---|---|
| Front-end bundle | An ES module (`index.js` by default) in a package asset folder | Default-exports a `Plugin` whose `activate(workbench)` registers views, commands, and tools |
| Python handlers | Functions in your Python package | Called by the browser as `handler(context, **params)` for reads and writes |
| Registration | `nanopnp.extensions` entry point | Calls `registrar.workbench_plugin(name, folder, api=0, reads=..., writes=...)` |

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

## Front-end API

Your ES module's default export must provide `name`, `api` (currently `0`), and
`activate(workbench)`. TypeScript definitions live in `workbench-api.d.ts` (shipped alongside the
built workbench and copied into the example plugin's `src/`):

| `workbench` member | Purpose |
|---|---|
| `views` | `register(kind)`, `open(kind, subject)`, `active()`, `changed(id)`, and `refused(id, reason)` |
| `commands` | `register(command)`, `execute(id, args)`, and `list()` |
| `server` | `read(name, params)`, `arrays(name, params)`, `write(name, values)`, and `on(topic, listener)` |
| `state` | Per-tab state, active theme, and current selection |
| `plugin` | Plugin name and `asset(path)` URL helper |
| `plugins()` | List of all plugins reported by the server, including any refusal reasons |
| `tools` | `register(tool)` to add a tool row under a suite's project-tree items |
| `notify(text, link)` | Transient toast notification (also logged) with an optional command link |
| `term(id, text)` | Inline glossary link that opens Help at the specified term |
| `math(latex, display)` | Render LaTeX via the workbench's bundled KaTeX (inline or display block) |

A view kind's `mount(element, context)` builds its UI inside `element` and returns a handle with
`dispose()` for cleanup when closed. Views are uniquely identified by their kind plus sorted,
URI-encoded `subject` parameters (e.g. `example:summary?study=a`), so reopening an already-open
view simply brings it to the front. Errors thrown during mounting are caught and displayed inside
the panel.

### Declarative property forms

Views and suite tools do not hand-code their own settings sidebars. Instead, a view handle's
`properties()` or a tool's `pane()` returns a declarative `Form` rendered natively in the
properties pane.

Forms consist of sections containing:

- **Notes** (with the tones `info`, `ok`, `warning` and `error`, titles, optional lists/actions, and
  collapsible *Details* blocks; status updates are announced politely to screen readers). Mark the
  note that reports a tool's checks with `verdict: true`: the properties pane then shows it in its
  footer, which stays in view beside the form's first `primary` action, using `ok` for checks that
  passed;
- **Fields** (numeric with unit, text, choice, toggle, or file—supporting defaults, changed
  indicators, reset icons, `hint` text, `aside` badges, and `held` disabled states with reasons;
  file fields provide both server-side *Browse…* and browser upload *From this computer…* up to
  64 MB);
- **Tables** (optionally foldable, with labelled rows, inline fields, toggle rows via `pressed`,
  icon/link actions, and rows gathered by `group` under a header that folds them; a link to a
  field in a folded group unfolds it); and
- **Actions** (supporting `primary` emphasis, `held` disabled reasons, and `confirm` dialogs). In a
  served form, an action can name a workbench `command` and its `args` to run that command instead of
  sending a write, such as Study's *Show result*, which runs `analysis:show-run` with
  `{"run": "<folder>"}`.

When a user commits a change, the workbench calls the field's `set` handler. A number field passes
the text as typed, such as `1e-6` or `100 mM`, and `null` when the user empties the box, so your
handler reads the number itself; a field with no unit can parse it as a plain number. Rejecting with
`{refusal}` displays the diagnostic directly on the field (`tone: "blocks"` for errors,
`tone: "preview"` for warnings). Call `workbench.views.changed(id)` to refresh the form. Inline
mathematics wrapped in `$...$` inside labels, hints, notes, and table rows is rendered
automatically with KaTeX.

### Suite tools and served forms

Registering a tool via `workbench.tools.register(tool)` places it under matching items in the
project tree (molecular models under Molecular, continuum models under Meso and Continuum, physics
models under Physics, and studies under Study).

- `views(item)` declares which views open when the tool is selected, with optional `beside`
  (`right` or `down`) split placement on wide viewports (falling back to tabs below 640 px).
- `paths` maps case-file paths to the tool so links from the Problems or Changed-values panes jump
  straight to the relevant tool and focus its field. Plugins can also navigate directly via
  `app:show-tool` (`{item, tool, entry?}`) or `app:show-item` (`{item}`, which shows the item in its
  suite), or prompt for user confirmation via `app:ask` (`{question, label}`, resolving `true` on
  confirmation or when confirmations are disabled). When a node of your tree is selected, its tool's
  views open and the node's views the tool no longer names close; if a write changes which views a
  selected node's tool names, run `app:reopen-views` (`{item}`) to show its views again.
- Instead of building forms in TypeScript, a tool can declare
  `served: {read: "form", write: "set", states?: "states", shown?: "shown"}` so its Python side
  returns plain `nanopnp.gui.workbench.forms.ServedForm` and `ToolState` (`none`, `empty`,
  `building`, `built`, `blocked`) structures directly. Every write receives `root` (the open
  project directory) so handlers can reject stale browser tabs cleanly, and may return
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
- The `states` read is called once per plugin with no `item`, and must then return every item's
  states keyed by item (`{"study/iv": {"<plugin>:<noun>": state}}`); called with `item`, it returns
  that item's states alone.
- A number field's write receives the typed text in `value`, or `None` for an emptied box.
  `nanopnp.io.variables.typed_number(value)` reads it as a plain number, and
  `typed_number(value, path)` converts a number typed with its unit into a case path's unit, refusing
  a unit of another dimension:

```python
from nanopnp.io.variables import typed_number


def set_value(context, root, item, tool, field=None, value=None, reset=False, action=None):
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project; reload it.")
    number = typed_number(value) if isinstance(value, str) else value
    ...
    context.changed(TOPIC)
```

A command registered with `hidden: true` stays out of the command palette, for a command that a
button or a key alone runs. A command registered with `outsideText: true` leaves its keys to a text
or number box once the user has typed there, as the workbench's *Undo* and *Redo* leave `Ctrl+Z` and
`Ctrl+Shift+Z` to the box's own text; elsewhere, the command runs as usual. Command keyboard shortcuts use Lumino chord notation (e.g. `Accel K`). Global commands must include
a modifier key (`Accel`, `Alt`, `Cmd`, `Ctrl`, or `Meta`); plain keys are permitted only when
scoped to a specific `view`.

### Suite trees

A suite can replace the project tree with a tree of its own while it is shown, as Analysis does with
its tree of results. Register it with
`workbench.trees.register({suite, read: "tree", write: "act", topics})`:

- The `read` handler returns `{"branches": [...], "empty": note}`. Each branch has an `id`, a
  `title`, its `nodes` and an optional `add` action, which the workbench draws as a + on the branch's
  head. `empty` is a form note shown when no branch holds a node, or `None`.
- Each node has an `id` written `<plugin>/<branch>:<id>`, a `label`, and optionally an `icon` (one
  of `run`, `sweep`, `comparison`, `revolution`, `definition`, `probe`, `cut`, `quantity`, `map`,
  `line`, `point`, `global` and `data`), the `tool` whose form and views it shows, a `mark`
  (`warning` or `blocked`) with its `word` and an optional `count` shown beside it, the `actions`
  of its menu, and its own `nodes`.
- Selecting a node shows its tool's form, read with `item` set to the node's id, and opens the
  tool's views for it; no project item is opened. A node that a later read no longer lists closes
  its views.
- The `write` handler receives `{root, node, action}` for a row's menu entry or a head's +, where
  `node` is the head's `<plugin>/<branch>` for a +. It may return `{"select": "<node id>"}` to select
  a node, such as the one it just made, or `{"select": "<kind>/<name>", "tool": ..., "suite": ...}`
  to show another suite with a project item and its tool selected. The empty note's actions are
  sent with `node` set to `null`. The workbench reads the tree again on each of `topics`.
- An optional `layOut()` function lays out the suite's views whenever its arrangement is empty: the
  first time the suite is shown, and after *Reset the layout*. It replaces the views the suite's
  tools open for no item, and may open views, move them into areas of their own with
  `workspace:split-right` and `workspace:split-down`, and fold or size the side panes by running
  `app:toggle-rail` or `app:toggle-properties` with `{folded, px}` (`folded` true or false, `px` a
  width in CSS pixels, kept within the pane's limits).
- An optional `layouts` list offers other layouts, each `{id, label, layOut}`. The workbench registers
  a command `<plugin>:lay-out-<id>` named *Lay out as `<label>`* for each, listed in the command
  palette and at the end of the View menu while the suite is shown. Running it asks first, as *Reset
  the layout* does, closes the suite's views and calls `layOut()`, which may do what the tree's own
  `layOut()` may. Analysis offers *Lay out as tiles* this way.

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
says your message until it reads its scene again.

A map's head and a plot's scene can also carry `choosers`, choices the view draws as lists under its
tools, such as which run a plot shows. Build each with
`scenes.chooser(id, label, value, [(value, label), ...], write="<plugin>/<write>", context={...},
key="<name>")` and put the list in the head's or the scene's `choosers`. When the user makes a
choice, the view sends the write `context` with `key` set to the value chosen, and reads its scene
again on the topics the write names.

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
`context.changed(topic)` to notify subscribed browser tabs (`workbench.server.on(topic, ...)`). The
server stays stateless with respect to individual tabs; use `workbench.server.heard()` to detect
concurrent writes during an in-flight read.

Handlers return:
- plain JSON-serialisable data (no `NaN` or `Infinity`);
- `nanopnp.gui.workbench.interface.Arrays(head, arrays)` for binary typed arrays transferred via
  `workbench.server.arrays()` (arrays may contain `NaN`); or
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
| `views:map` | `scenes.field(...)` or `scenes.from_plane(...)` | Interactive 2D `(r, z)` field, mesh, or geometry map with optional probes, cutlines, draggable handles, selectable layers, editable outline vertices, a ruler, the value under the pointer (`values=`), and colour bars the user can rescale (`colours=`) |
| `views:plot` | `scenes.plot(chart, ...)` | 1D charts (`Chart`, `Panel`, `Axis`, `Series`, `Band`, `Rule`) with box zoom, pan, legend toggling, a companion data table, and optional live cutline tracking (`follows=`) |
| `views:molecule` | `scenes.molecule(...)` | Interactive 3D Mol* molecular viewer with residue picking, colour bars, legends, toolbar switches, view presets along the pore's axis (`axis=`), a camera kept while `framing=` is unchanged, and a sentence shown when there is nothing to draw (`empty=`) |
| `views:revolved` | `scenes.revolved(...)` | A field turned about the pore's axis in 3D: the field on two cut faces, coloured part by part by the mesh's materials (`mesh=`), and the fluid's boundary swept between, a quarter cut away. Each part takes an opacity, and a material the field does not cover takes a colour (`looks=`). Drag or the arrow keys turn it, + and − zoom, and 0 fits it again |
| `views:equations` | `scenes.equations(...)` | KaTeX-rendered equations with definitions, lists, and notes |
| `views:table` | `scenes.table(...)` | Filterable, selectable data table with inline KaTeX, foldable row groups (`groups=`), header tooltips (`tips=`), columns sorted by the numbers in `values=` (otherwise by their text), and number cells the user can edit (`edits=` and `edit=`) |

Every view adds copy and save buttons on its own: plots and tables copy as CSV and LaTeX, equations as
LaTeX, and maps, plots and molecules save as PNG (plots also as SVG). Maps and molecules can be
linked so that pinned views of the same kind share their camera.

A map's colour bars take a colour map, a linear, log or symmetric-log scale, and a range that the user
sets in the properties pane. The map sends them to your read as parameters named after the bar
(`<bar>.palette`, `<bar>.scale`, `<bar>.low`, `<bar>.high` and `<bar>.width`), so pass your read's
parameters through `scenes.colours_of`. To show the value under the pointer, name a second read with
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
