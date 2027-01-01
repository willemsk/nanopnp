# Workbench plugin API

This page documents the front-end JavaScript/TypeScript interface, declarative property forms,
suite tools and trees, Python handler contracts, and built-in shared views available to workbench
plugins. For plugin packaging, registration, suites, background jobs, and file uploads, see
[Workbench plugins](plugins.md).

## Front-end `workbench` API

Your ES module's default export must provide `name`, `api` (currently `0`), and
`activate(workbench)`. Full TypeScript declarations live in `workbench-api.d.ts` (shipped with the
built workbench and copied into `examples/plugin/src/`).

| `workbench` member | Purpose |
|---|---|
| `views` | `register(kind)`, `open(kind, subject)`, `active()`, `changed(id)`, `refused(id, reason)`, and `retitle(id, title)` |
| `commands` | `register(command)`, `execute(id, args)`, and `list()` |
| `server` | `read(name, params)`, `arrays(name, params, held)`, `write(name, values)`, `upload(name, values, files, sending)`, `on(topic, listener)`, and `stream(channel, listener)` |
| `state` | Tab-scoped storage (`get(key)` / `set(key, value)` per open project, `shared.get(key)` / `shared.set(key, value)` across all projects), active theme, and current selection |
| `plugin` | Plugin name and `asset(path)` URL helper |
| `plugins()` | List of all plugins reported by the server, including any error reasons |
| `tools` | `register(tool)` to add a tool row under matching items in the project tree |
| `trees` | `register(tree)` to replace the project tree with a custom suite tree |
| `bottom` | `register(tab)` to add a tab to the bottom panel |
| `bus` | `publish(topic, value)` and `on(topic, listener)` for in-page messaging between plugins |
| `settings` | `get(id)` and `on(listener)` to read settings and subscribe to changes |
| `notify(text, link)` | Transient toast notification (also logged) with an optional command link |
| `term(id, text)` | Inline glossary link that opens Help at the specified term |
| `math(latex, display)` | Render LaTeX via the workbench's bundled KaTeX (inline or display block) |
| `picture()` | Capture a PNG of the workbench window at screen pixel density, including visible WebGL views |

### State, view lifecycle, and WebGL

- **Per-project vs shared tab state:** Use `state.get` and `state.set` for project-specific UI
  state (such as hidden plot series) so switching project folders starts clean even if items share
  names. Use `state.shared` for preferences that apply across all projects (such as layout
  choices). Both persist for the lifetime of the browser tab.
- **Mounting views:** A view kind's `mount(element, context)` builds its UI inside `element` and
  returns a handle with `dispose()` for cleanup when closed. Views are uniquely identified by their
  kind plus sorted, URI-encoded `subject` parameters (e.g. `example:summary?study=a`), so reopening
  an open view brings it to the front. Errors thrown during mounting are caught and displayed inside
  the panel.
- **WebGL snapshots (`drawings()`):** Because browsers clear WebGL canvases without a preserved
  drawing buffer after presenting a frame, custom WebGL views should return `drawings()` on their
  handle. It redraws each canvas and returns `{ canvas, image }` (with `image` as a PNG data URL)
  so `workbench.picture()` captures them cleanly. Built-in map, 3D revolution, and molecule views
  handle this automatically.
- **WebGL context pooling (`rest()` and `wake()`):** Browsers typically cap active WebGL contexts
  at ~16 per page, so the workbench keeps at most eight WebGL views awake at once. Implement
  `rest()` (release the WebGL context while keeping camera state and the latest scene) and `wake()`
  (recreate the context when shown, moved, or resized; must be a no-op if already awake). When more
  than eight views are awake, the workbench rests the least recently viewed hidden view—never a
  visible one.

### Commands, menus, bottom tabs, and the in-page bus

- **Menus and item context menus:** Register a command with `menu` (`"file"`, `"edit"`, `"view"`,
  `"go"`, or `"help"`) to append it after a separator in that top-bar menu. Register it with
  `items` (a list of item kinds such as `["example:note"]` or `["molecular"]`) to add it to those
  items' context menus in the project tree (triggered by menu button, right-click, or `Shift+F10`),
  receiving `{item}` (`<kind>/<name>`).
- **Visibility and shortcuts:** Set `hidden: true` to keep a command out of the command palette.
  Set `outsideText: true` so keyboard shortcuts yield to focused text/number inputs that have
  uncommitted edits (matching *Undo*/*Redo*; on macOS, `Option` + arrow keys always stay with text
  inputs). Shortcuts use chord notation (e.g. `Accel K`). Global commands require a modifier key
  (`Accel`, `Alt`, `Cmd`, `Ctrl`, or `Meta`); plain keys are allowed only when scoped to a `view`.
- **Bottom-panel tabs:** Call `workbench.bottom.register({id, title, suite, view: {kind}})` to add
  a tab after the built-in tabs (the Python console always stays last). Omit `suite` to show the
  tab in every suite. Open a tab programmatically via `app:show-bottom` with `{tab: id}`.
- **In-page event bus:** `workbench.bus.publish(topic, value)` broadcasts to all listeners
  subscribed via `workbench.bus.on(topic, listener)` on a plugin-scoped topic `<plugin>:<name>`.
  The bus does not replay past events to late subscribers.

## Declarative property forms

Views and suite tools do not hand-code settings sidebars. Instead, a view handle's `properties()` or
a tool's `pane()` returns a declarative `Form` rendered natively in the properties panel. Inline
mathematics wrapped in `$...$` inside labels, hints, notes, and table rows renders automatically
with KaTeX.

Each form consists of sections (which can fold when `folds: true`, starting collapsed if
`folded: true`; links to fields inside a folded section unfold it automatically) containing four
element types:

- **Notes:** Display messages with tones `info`, `ok`, `warning`, or `error`, optional lists,
  actions, and collapsible *Details* blocks. Mark a tool's check-summary note with `verdict: true`
  to pin it in the panel footer beside the primary action; set `quiet: true` on rapidly updating
  notes (such as progress lines) so screen readers do not announce every update.
- **Fields:** Support defaults, modified indicators, reset icons, `help` popovers (behind an `ⓘ`
  icon), a glossary `term` whose meaning joins the popover, inline `hint` text below the control,
  `aside` badges, and `held` disabled states with an explanatory reason. Below 400 px wide, labels stack above inputs automatically. Choice fields
  with `search: true` render as searchable pickers for long lists such as protein residues; file
  fields include both server-side *Browse…* and browser-side *From this computer…* uploads
  ([Uploading files](plugins.md#uploading-files-from-the-users-computer)).
- **Tables:** Optionally foldable tables with labelled rows, inline fields, toggle rows
  (`pressed`), icon/link actions, and collapsible row `group` headers. A row with `folds: true` is a
  single line that opens in place to show its fields. Its line can hold a switch (`shown`, a
  `toggle` field) and a colour square (`swatch`, a list of `#rrggbb` stripes). A row that one of the
  form's actions adds opens by itself.
- **Actions:** Buttons supporting `primary` emphasis, `held` disabled reasons, `confirm` prompts,
  and leading icons (`symbol: "python"` or `"notebook"`). Set `beside: true` on one secondary
  action to pin it beside the primary button in the footer. Served-form actions can also invoke a
  workbench `command` with `args` directly instead of sending a write.

### Field types

| Kind | Value | Control |
|---|---|---|
| `number` | Typed string (e.g. `1e-6`, `100 mM`) or `null` when cleared | Numeric input with optional unit; if `reads` specifies a unit, bare numbers arrive with that unit appended |
| `text` | String | Single-line text box (wraps to multiple lines when `lists=True`; appends `reads` unit to each comma-separated number if set) |
| `choice` | Selected option value | Dropdown selector, or searchable filter box when `search: true` |
| `toggle` | Boolean | Switch control |
| `file` | Path or `Upload` | Server browser (*Browse…*) plus browser upload (*From this computer…*) |
| `slider` | Number in `[min, max]` | Track with single thumb and live readout; committed on release |
| `range` | `[low, high]` in `[min, max]` | Track with *Low* and *High* thumbs; committed on release |
| `multi` | List of selected `choices` | Checkbox group (two columns when `columns: 2` and space permits); committed per toggle |
| `code` | Multi-line string | Monospace text area (`lines` rows, default 6; `Tab` moves focus); committed on blur |
| `colour` | Hex colour `#rrggbb` | Colour swatch beside a hex input |

When a user edits a field, the workbench calls its `set` handler. Rejecting with `{refusal}`
displays an inline diagnostic on the field (`tone: "blocks"` for errors, `tone: "preview"` for
warnings). Call `workbench.views.changed(id)` to refresh a client-side form.

## Suite tools and served forms

Register a tool with `workbench.tools.register(tool)` to place it under matching items in the
project tree (molecular models under Molecular, continuum models under Meso and Continuum, physics
models under Physics, studies under Study, and custom items under their plugin's suite).

- **Views (`views(item)`):** Lists the views opened when the tool is selected, each with optional
  `beside`: `"right"` or `"down"` splits the view area (with `share`, default `0.5`, falling back
  to tabs below 640 px or where the area is already split), and `"tab"` groups the view with the
  one listed before it.
- **Navigation and dialogs:** Map case-file paths in `paths` so links in **Problems** and
  **Changed values** focus the right field. Built-in navigation commands include `app:show-tool`
  (`{item, tool, entry?, focus?}` — pass `focus: "action"` to focus the primary button),
  `app:show-field` (`{item, path, tool?}`), `app:settings` (`{search?}`), `app:show-item`
  (`{item}`), `app:reopen-views` (`{item}`), `app:ask` (`{question, label}`), and `app:dialog` / `app:dialog-close`
  (`{kind, subject?, title, icon?}`).
- **Python-served forms:** Declare
  `served: {read: "form", write: "set", states?: "states", shown?: "shown"}` so Python handlers
  return `nanopnp.gui.workbench.forms.ServedForm` and `ToolState` (`none`, `empty`, `building`,
  `built`, `stale`, `blocked`) directly. Set `held=True` on a tool's state if it has no editable
  values so selecting the item opens its first available tool instead. Give a `blocked` tool its
  reason in `tip`, which its tooltip shows. A `none` state with an empty `word` draws no mark, and
  one with a `word` draws a dash whose tooltip is that word.
    - `states` is called with no `item` to return all items' states (`{"study/iv": {"<plugin>:<noun>": state}}`),
      or with `item` to return that item's states alone.
    - Every write receives `root` (the open project directory) so stale browser tabs are rejected. A
      write may return `{"select": "<kind>/<name>", "tool": "<plugin>:<noun>"}` to navigate after
      saving. When a queue row opens a tool, the `shown` write also receives `entry` (queue index).
- **Undo and external file watching:** Every served write is automatically diffed against the
  project's model, study, sweep, results, plugin-item, and project files and recorded as a single
  undo step (`Ctrl+Z`). Undo leaves in place files under `inputs/` (except the project's own
  parameter sets), stored results and runs, the window's layout and open items, and values your
  plugin holds in memory without a `PluginHolder`
  ([Staged state](plugins.md#settings-glossary-terms-and-staged-state)). Call
  `context.named("Probe p1 placed")` to customise the undo label. Project writes are serialised one
  at a time. External edits from scripts or the console trigger topic updates within ~1 second
  (plugin item edits emit `frame:project`, `frame:changes`, and `frame:problems`, so subscribe to
  `frame:project` if your views read plugin items) and are never recorded in undo.
- **Parsing and displaying units:** Use `nanopnp.io.variables.typed_number(value)` (or
  `typed_number(value, path)` for unit-checked case paths) in write handlers, and call
  `ServedForm(...).shown_in(context.look)` on returned forms to format values in the user's chosen
  unit system:

```python
from nanopnp.core.errors import InvalidValueError
from nanopnp.io.variables import typed_number


def set_value(context, root, item, tool, field=None, value=None, reset=False, action=None):
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project. Reload it.")
    number = typed_number(value) if isinstance(value, str) else value
    ...
    context.changed(TOPIC)
```

## Suite trees

A suite can replace the standard project tree with a custom tree (as **Analysis** does for results)
via `workbench.trees.register({suite, read: "tree", write: "act", topics})`:

- **`read` handler:** Returns `{"branches": [...], "empty": note}`. Each branch specifies `id`,
  `title`, `nodes`, and an optional `add` action (rendered as `+`). Each node specifies `id`
  (`<plugin>/<branch>:<id>`), `label`, and optionally `icon` (`run`, `sweep`, `comparison`,
  `revolution`, `definition`, `probe`, `cut`, `quantity`, `map`, `line`, `point`, `global`, or
  `data`), `tool`, `mark` (`warning` or `blocked` with `word` and optional `count`), `stale`
  (out-of-date tooltip text shown with `↻`), `actions`, and nested `nodes`. `empty` is a form note
  (or `None`) shown while no branch holds a node: in the view area while the suite has no view
  open, when the tree shows its title alone. An optional `closed` note takes the view area's place
  while the tree holds nodes and no view is open. The tree is read again on each of `topics`.
- **Selection and writes:** Selecting a node opens its `tool` form (read with `item` set to the
  node's ID) and that tool's views, without opening a project item. The node's views that the tool
  no longer names close, as do the views of a node that a later read no longer lists. If a write
  changes which views a selected node's tool names, run `app:reopen-views` (`{item}`). Menu and `+`
  actions invoke the `write` handler with `{root, node, action}` (where `node` is
  `<plugin>/<branch>` for `+`, or `null` for empty-note actions). The write may return
  `{"select": "<node id>"}` or `{"select": "<kind>/<name>", "tool": ..., "suite": ...}`.
- **Custom layouts:** Supply `layOut()` to arrange views whenever the suite opens empty or after
  *Reset layout* (it replaces the views the suite's tools open for no item, and may use
  `workspace:split-right`, `workspace:split-down`, `app:toggle-rail`, and `app:toggle-properties`
  with `{folded, px}`). Supply `layouts: [{id, label, layOut}]` to register additional *Lay out as
  `<label>`* commands (`<plugin>:lay-out-<id>`) in the View menu and command palette; each asks
  first, closes the suite's views, and calls its `layOut()`. In a window narrower than 768 px, views
  stand one under another: a layout runs as in a wide window, and its areas are then stacked. Each
  `layOut` receives a function `shown()`. If a layout waits for a read, call `shown()` afterwards and
  return when it gives `false`, because the user has moved to another suite.

## Python handlers

Read handlers receive URL query parameters as strings (`token` is reserved for launch
authentication); write handlers receive parsed JSON bodies. Every handler receives `context` as its
first argument:

- `context.project`: the active `Project` (or `None`).
- `context.changed(topic)`: notifies browser tabs subscribed via `workbench.server.on(topic, ...)`.
- `context.tab`: a per-tab identifier preserved for the tab's lifetime (duplicated or crashed tabs
  receive fresh IDs), allowing per-tab view state on the server.

Use `workbench.server.heard()` on the client to detect concurrent writes during an in-flight read,
and address another plugin's read handler as `"other-plugin/handler"`.

Handlers may return:

- plain JSON-serialisable values (no `NaN` or `Infinity`);
- `nanopnp.gui.workbench.interface.Arrays(head, arrays)` for binary typed arrays fetched via
  `workbench.server.arrays(name, params, held)` (`NaN` allowed; passing the previous response as
  `held` transfers only changed arrays and reuses unchanged buffers); or
- `nanopnp.gui.workbench.interface.Text(text, media_type)` for raw text payloads such as PDB files.

Raising a `NanopnpError` rejects the browser promise with `{refusal}` so views can render clean
diagnostics; unexpected exceptions are logged server-side and return only their type name.

## Built-in shared views

Rather than writing custom plotting or WebGL renderers, plugins can open any of six shared views
provided by the built-in `views` plugin by pointing `source` at a Python read handler that returns
a scene built with `nanopnp.gui.workbench.scenes` (typed in `scenes.d.ts`):

```js
workbench.views.open("views:plot", { source: "example/debye", valence: "1", title: "Debye length" });
```

| View kind | Scene helper | Capabilities |
|---|---|---|
| `views:map` | `scenes.field(...)` or `scenes.from_plane(...)` | Interactive 2D `(r, z)` field, mesh, or geometry map with probes, cutlines, draggable handles, selectable layers, editable outline vertices, *Zoom to* places, ruler, hover readouts (`values=`), and rescalable colour bars (`colours=`) |
| `views:plot` | `scenes.plot(chart, ...)` | 1D charts (`Chart`, `Panel`, `Axis`, `Series`, `Band`, `Rule`), muted series (`muted=True`), box zoom, pan, legend toggling (`Chart(key="above")` for a top row), companion data table, and live cutline tracking (`follows=`) |
| `views:molecule` | `scenes.molecule(...)` | Interactive 3D Mol* viewer with residue picking, colour bars, legends, toolbar `switches=`, axial view presets (`axis=`), persistent camera (`framing=`), empty-state message (`empty=`), and drag-and-drop upload (`drop=`) |
| `views:revolved` | `scenes.revolved(...)` | 3D axisymmetric field revolved 270° (`sweep_deg=`), with cut faces coloured by the field and split into a part per mesh material (`mesh=`), per-part opacity and, for materials the field does not cover, colour (`looks=`), drag/arrow rotation, `+`/`−` zoom, and `0` to reset |
| `views:equations` | `scenes.equations(...)` | KaTeX equation cards with definitions, notes, `unverified=` markers, interactive term/switch chips (`terms=`, `switches=`, `EquationTerm`), unsolved cards (`unsolved=`), custom `order=`, and addable term offers (`offers=`, `TermOffer`) |
| `views:table` | `scenes.table(...)` | Filterable, sortable data table with inline KaTeX, collapsible `groups=`, header `tips=`, numeric sort `values=`, inline editing (`edits=`, `edit=`), clipboard paste (`paste=`), and expandable child rows (`levels=`, `opens=`, `fold=`) |

Every shared view automatically provides copy and export buttons (CSV/LaTeX for plots and tables,
LaTeX for equations, PNG for maps/plots/molecules, SVG for plots) and camera linking for pinned
maps and molecules. Renderers are lazy-loaded on first use, and numeric formatting respects user
preferences via `context.look.text(value, unit)`. That text keeps a number's trailing zeros, as a
computed result should; add `exact=True` for a value that the user typed, a limit, or a round step.

### Interactive scene options

A scene names each read (`source`, `values=`, `marks=`) and each write (`pick=`, `edit=`,
`paste=`, `fold=`, `switch=`, a chooser's `write=`, a `drop=`'s `write`, and a map's `writes`) as
`<plugin>/<name>`. The shared view sends them, so a bare name looks in the `views` plugin and
fails. A write receives the scene's `context` with the values described below.

Where a scene has nothing to draw, pass a `nanopnp.gui.workbench.forms.Action` to `leads_to=` on
`scenes.from_plane`, `scenes.plot`, `scenes.molecule`, or `scenes.table` (or `next=` on a
`FormTable`). It draws a button under the empty-state message that leads to the control that fills
the view. Plots, molecules, and tables show the button only while empty; maps show it whenever
passed, so omit it once the stage is built:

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

- **Picking (`pick=`):** A table row (`keys=`) or a molecule residue sends `key`. A plot takes
  per-series point keys in `picks=` (`None` for non-pickable points); clicking a point (or selecting
  with arrow keys + `Enter`) sends `key`, and returning `{"said": "..."}` updates the plot's
  accessible readout.
- **Table editing, pasting, and expandable rows:**
    - Pass `keys=`, `edits=` (field names per cell, or `None` for read-only), and `edit=` to enable
      inline editing. `Enter`, or leaving a changed cell, sends `key`, `field`, and `value` (the text
      typed); `Escape` reverts, and a refused write marks the cell and shows your message.
    - Pass `paste=` to handle `Ctrl+V` outside a cell: the write receives the clipboard's `text`
      (`nanopnp.geometry.profile.vertices_from_text` parses pasted `(r, z)` rows).
    - Pass `levels=` (`0` parent, `1` child), `opens=` (`True`/`False`/`None`), and `fold=` to show
      or hide child rows. `fold` sends `key` and `open` (whether to show the rows); your plugin keeps
      the answer, and its next read returns only the rows under open rows. A row that opens needs a
      key, and sorting keeps each row under its parent.
    - Pass `fit=True` to distribute column widths evenly within the view (users can still drag column
      headers to resize), and `pace_ms=500` on rapidly updating tables/plots to throttle refreshes.
- **Map marks, handles, places, and lines:**
    - `scenes.marks(...)` supports `selected=[...]` (selected vertex indices), custom toolbar
      `tools=[{"id", "label", "icon", "held"}]` (icons: `vertex-insert`, `vertex-delete`,
      `select-all`, `smooth`, `snap-contour`, `align-r`, `align-z`, `paste`, `undo`, `redo`),
      Shift-click/drag selection, and `relative=True` handles that report steps relative to their
      drawn position.
    - Each entry of the marks' `writes` receives its own values: `tool` the tool's `id` (a tool with
      `"clipboard": True` sends the clipboard's `text` to `paste` instead), `select` a selection
      (`index`, `span`, `extend`, `box_nm`, or `all`), `shift` `dr_nm` and `dz_nm` for the selected
      vertices, and `pick` `id` (`None` for none). `scenes.d.ts` types the values of every entry
      (`MarkWrites`).
    - A map `pick` write returning `{"item": "<item id>", "field": "<field path>"}` focuses that
      field in the properties panel.
    - Pass `places=[{"id", "label", "window_nm": [r_low, r_high, z_low, z_high]}]` to populate the
      toolbar's *Zoom to* menu. Give a plane line `title` to add it to the map legend, or `label`
      (e.g. `z = 1.5 nm`) to annotate a horizontal line directly.
- **Switches, chips, and view choosers:**
    - `scenes.molecule(..., switches=[{"id", "label", "on", "icon"}])` adds toolbar toggles (`icon`
      can be `"subunit"`, `"clip"`, or omitted for a text label); a press sends `id` and `on` (the new
      state) to `switch=`.
    - A chip of `scenes.equations` sends its `write` (`field` and `value`, or `field` and
      `reset: true`) to `switch=`.
    - Build a toolbar dropdown with `scenes.chooser(id, label, value, [(value, label), ...],
      write="<plugin>/<write>", context={...}, key="<name>")`, or toggle buttons with
      `checked=[...]`; a choice sends `context` with `<name>` set to the value chosen. Pass a list of
      choosers as `choosers=` to `scenes.from_plane`. `scenes.plot` has no such argument, so set
      `scene["choosers"]` on the dictionary it returns.

### Colour bars, hover readouts, and plots in Python

Pass incoming view parameters through `scenes.colours_of(view)` to honour user-configured colour
maps, scales, and ranges (`<bar>.palette`, `<bar>.scale`, `<bar>.low`, `<bar>.high`, `<bar>.width`,
`<bar>.unit`), and pair with a `values=` read handler returning `scenes.hovered(value, text)` for
exact pointer readouts:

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

Here is the example plugin's Debye-length plot handler:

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
hints declared in `keys`. Custom views should ensure that every pointer action has a keyboard
equivalent, every interactive control has an accessible name and role, and canvas-based views pair
with keyboard controls or adjacent form inputs.
