# Plugins

A plugin adds views, the commands that open and drive them, and a suite's tools to the rebuilt
workbench, which `nanopnp gui` opens. A plugin has two sides: a front end, one ES
module that the page imports and that builds inside the element it is given, and a Python side, named
functions that the page reads and writes through. An installed Python package registers both through
the extension door `workbench_plugin` ([Extensions](extensions.md)). The workbench's own views are
plugins of the same interface, and the window lists every plugin it loaded and every one it refused.

[The example plugin](../_generated/examples/plugin.md) is a whole package to copy: a view, *Example
summary*, that shows what its Python side returns, a command that opens it, and a second that opens
the workbench's shared plot over a read of its own, and a served tool under each study, written in
TypeScript.
The project's checks build it and load its wheel at every change.

## A plugin's parts

| Part | Where | What it does |
|---|---|---|
| The front end | An ES module, `index.js` by default, in a folder of the package | Its default export is the `Plugin`, whose `activate` registers view kinds and commands |
| The Python side | Functions of the package | Each read or write the page calls by name, as `handler(context, **parameters)` |
| The registration | The package's `nanopnp.extensions` entry point | `registrar.workbench_plugin(name, folder, api=0, reads=..., writes=...)` |

The example's `register`:

```python
def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("example", STATIC, api=0, reads={"summary": summary})
```

The name is lower-case letters, digits and hyphens, starting with a letter, and is the first part of
each of the plugin's view kinds and command ids: `example:summary` is a view kind of `example`, and
`example:open` one of its commands. The registration reads no file: the server serves the folder as
it is: the module, the style sheets named in `styles`, which the page links before it activates the
plugin, and any file a view asks for by `workbench.plugin.asset(path)`. The package's wheel must carry
the folder.

## The front end

The module's default export is a `Plugin`: its `name`, the registered one, its `api`, `0`, and
`activate(workbench)`, which receives a `WorkbenchApi`. The interface is the file
`workbench-api.d.ts`, which the built workbench carries beside its page and the example copies into
its `src/`. It is all a plugin may depend on besides its own libraries:

| Member | Gives |
|---|---|
| `views` | `register(kind)`, `open(kind, subject)`, `active()`, `changed(id)` and `refused(id, reason)` |
| `commands` | `register(command)`, `execute(id, args)` and `list()` |
| `server` | `read(name, parameters)`, `arrays(name, parameters)`, `write(name, values)` and `on(topic, listener)` |
| `state` | The plugin's own values for the browser tab, the theme and the selection |
| `plugin` | Its name, and `asset(path)`, the address of a file of its folder |
| `plugins()` | Every plugin the server listed, with why the page refused it |
| `tools` | `register(tool)`: a tool of a suite, a row under each item of the suite's kind, whose form is a `Form` |
| `notify(text, link)` | A notice that goes by itself, with a link that runs a command; the log keeps it too |
| `term(id, text)` | A glossary marker for a view's own words, opening the help's glossary at the term |
| `math(latex, display)` | An element with `latex` set by the workbench's KaTeX, as HTML and MathML, inline or as a block |

A view kind's `mount(element, context)` builds the view inside the element, once, with whatever tools
its author likes, and returns a handle whose `dispose()` the workbench calls when the view is closed for
good. A view is opened with a subject, a record of strings, and its id is its kind and its sorted
subject, each key and value URI-encoded, `example:summary?study=a`: opening a view that is open shows
it. A mount that throws or rejects shows its reason in the view's panel.

### The form

A view does not draw its settings: its handle's `properties()` returns a `Form`, which the workbench draws
in the properties pane while the view is active, and a tool's `pane()` returns one for its suite. A form
is sections of `Field`s, each a number with its unit, a text, a choice, a toggle or a file, with its default
and its changed mark. The workbench draws each field's reset where the field gives `reset`, and calls `set`
with each value the user commits; a `set` that rejects with `{refusal}` shows the refusal at the field.
After a value changes, `workbench.views.changed(id)` has the pane read the form again. A field's `terms`
name the glossary's terms its help uses. The example's one toggle, *List the studies*, is such a field.

A field's value is null where it is unset, and an unset number is drawn empty. A field may give a `hint`,
one sentence under its box, such as what an empty value stands for; `held`, why it cannot be changed
now, which draws it disabled with the reason under it; and `aside`, a sentence set aside beside it with
the outlined diamond, as a value the model does not apply. A choice's option may be `held` with its
reason too. A `file` field is drawn as the file's name with two buttons: *Browse…* opens the workbench's
listing of the folders of the computer it runs on, in the field's `folder`, its files those whose names end in
one of `accepts`, and `set` gets the path chosen; *From this computer…* opens the browser's own picker, and
`send` gets `{name, data}`, the file's bytes in base64. A file over 64 MB is not sent: the field says to put it
on the workbench's computer and browse to it. A refusal's `tone` is `blocks`, drawn as an error, where it stops a build, and `preview`,
drawn in the warning colour with ●, where it only warns. A section holds, in order, its `notes`, each
with its tone, its title, its sentences, a list, its actions and a `detail`, sentences folded under
*Details* one click away, as a library's full message beside the note's own words; its fields; its `tables`, each one box
of rows under its columns' heads, each row with its label, its sentences, its own fields and its actions;
and its `actions`. In a table whose rows hold two fields or more, each row is a small form: its label
beside its first field, its other fields after their columns' heads. A row that gives `pressed` is a
toggle: its label is a button, pressed where the row stands for what is picked, that runs its first
action. An action that names an `icon`, `remove` (a cross) or `delete` (a bin), is drawn as the icon
alone, its label in a tooltip. An action that names a `field`, a case path of the form's item, is drawn
as a link: a served tool's shows that field, focused, as `app:show-field` does, and writes nothing. A
field's label stands beside its control where the pane is wide enough,
and a reset is an icon beside the box. Words a user reads name no requirement identifier. A label, a hint, a note's sentence and a row's
sentence write their mathematics between `$` signs, which the workbench sets with KaTeX, loaded at the
first formula a page shows. A note that appears or changes once the form is drawn is said by the properties
pane's one polite status, its tone, its title and its first line, for a screen reader: work a plugin runs off
the queue says its progress and its end each in a note, as Meso's *Measure* does.

### A suite's tools

A tool is listed in its suite by `workbench.tools.register(tool)`: its id, `<plugin>:<noun>`, its suite and
its title. While its suite is shown, the project tree lists a row per tool under each item of the suite's
kind, a molecular model's under Molecular, a continuum model's under Meso and Continuum, a physics model's
under Physics and a study's under Study; an item's own row stands for the suite's first tool. The
properties pane shows the selected tool's form, titled by the item and the tool. A tool's `views(item)`
names the views it opens for the item, each a kind and a subject: selecting its row opens each that is
not open and brings the first forward; where the workspace has one area, each later view that names `beside`,
`right` or `down`, and is newly opened, stands in an area of its own split from the first view's: a second
view to the right stands over the full height, and a third below stands under the first, as a map beside a
molecule with a table under it. Where the view area is under 640 CSS px wide, as in a narrow window, each opens
as a tab of the one area instead. A suite shown the first time opens its first tool's views for the
open item of its kind. A tool's `paths` are the case paths its form holds: a link in the problems or the
changed values, or the command `app:show-field` with `{item, path}`, selects the row of the tool whose
paths hold the path and focuses its field. The command `app:show-tool` with `{item, tool}` shows the tool's
suite and selects its row under the item, and `entry`, where given, goes to the tool's next `shown`. A plugin's
own view that acts on the project asks first with `app:ask`, `{question, label}`: the workbench puts the question
in its dialog, its confirming button named `label`, and the command resolves `true` once it is confirmed and
`false` where it is cancelled, or `true` at once where the user turned the questions off.

A tool's form is its `pane(item)`, or, where it is `served`, what a read of its plugin's Python side
returns: `served: {read: "form", write: "set"}` names the two. The workbench calls the read with `item`
and `tool`, and builds the form from the plain data it returns, which
`nanopnp.gui.workbench.forms.ServedForm` and its parts model; a field's `resets` offers its reset. It calls
the write with `root`, the folder of the project the page laid out, `item` and `tool`, and one of
`{field, value}`, `{field, file}`, `{field, reset: true}` and `{action}`. A write that refuses shows its
refusal at the field, or for an action in a notice. A write that returns `{"select": "<kind>/<name>"}` has
the workbench select that item in the project tree, as an item the action made; one that returns
`{"select": "<kind>/<name>", "tool": "<plugin>:<noun>"}` shows that tool's suite and selects the tool's row under
the item, as an action that opens another part of the project. The workbench reads the form again after its own write and on each
of the tool's `topics`, which the write names by `context.changed(topic)`. A write acts on the project it
names alone: one whose `root` is not the folder of the project open is refused, as a tab that shows
another project sends. An action of a section may be `primary`, which the workbench draws as the form's main
action, in the accent, or `held` with the reason it cannot run now, which it draws disabled with the reason
under it. An action that names `confirm`, a question, is asked first in the workbench's dialog, and written
only where the user confirms it, as a discard of an edit. Where several tools of a suite share their views,
`served: {..., shown: "shown"}` names a write the workbench sends `{root, item, tool}` each time the pane
shows the tool for an item, as its row selected, so that the shared views can follow the tool shown. Where a
line of the queue showed the tool, as a run's line shows Study's *Runs*, the next `shown` carries `entry` too,
the number of the queue's entry, so that the tool can show that run. A held reason is said once a form: a later field or action held for the same reason keeps it for a
screen reader alone. A table that `folds` has its title as a button that folds its rows away and shows them
again; it opens unfolded, or folded where it is `folded` too. A link to a field in a folded table unfolds it.

A served tool that builds a part of its item may also name a read `states`: `served: {read: "form", write:
"set", states: "states"}`. The workbench calls it with `item` and gets each tool's `ToolState` by tool id,
`nanopnp.gui.workbench.forms.ToolState`: a `state`, `none`, `empty`, `building`, `built` or `blocked`, and its
`word`. The tool's row in the project tree shows the state's glyph, the word in its name and its tooltip,
and a bar along its foot while it builds; the workbench reads the states again on the tools' `topics`.
The example's tool *Debye length* is served, names the valence on its row, and asks before its action
*Forget every valence…* forgets each study's:

```python
def set_value(context, root, item, tool, field=None, value=None, reset=False, action=None):
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project; reload it.")
    ...
    context.changed(TOPIC)
```

A command's keys are chords in Lumino's notation, such as `Accel K`. A command that names its `view`
binds them in that kind's panels alone; one that names none and binds a chord without Accel, Alt, Cmd,
Ctrl or Meta is refused, so that a plugin cannot take a key the whole window types.

### Building it

The example is written in TypeScript and built with Vite at the versions the workbench builds with.
In its folder, `npm ci` installs the two tools from the lock, and `npm run build` checks the source
against its copy of the interface and writes one ES module into the Python package. A misspelt member
or another interface version fails the build before anything is installed.

A plugin needs no build. A plain ES module whose default export is the plugin, written in any editor,
loads the same way:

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

## The Python side

A read is called with the query's parameters, each a string, and a write with the values of the body, as
JSON gives them. A read takes no parameter named `token`, which the server keeps for the workbench's
launch token. A read or a write called with values its function cannot take is refused. Each receives
first a `Context`: `context.project` is the project the workbench has open, or None. A write names what
it changed by `context.changed(topic)`; once it returns, every page listening on the topic,
`workbench.server.on(topic, listener)`, is told. A read whose answer names the topics it listens on,
as a view's scene does, misses a write made while it was in flight: `workbench.server.heard()` counts the
writes the page has heard, and where the count moved over the read, the page reads again. The server keeps
no tab's state: a page keeps its own, and the Python side reads the project.

A read or a write returns plain data, which the page receives as JSON, so a NaN or an infinite number in
it is the function's failure. A read that returns many numbers returns
`nanopnp.gui.workbench.interface.Arrays(head, arrays)`, which the page receives as typed arrays by
`workbench.server.arrays(name)`; the arrays may hold NaN, and the head, JSON, may not. A read that returns
`nanopnp.gui.workbench.interface.Text(text, media_type)` sends the text as it is, as a structure's file
that a molecule's document names. A `NanopnpError`
it raises is a refusal, whose message the page's promise rejects with as `{refusal}`; a view shows it in
its panel by `workbench.views.refused(id, reason)`. Any other exception is logged with its traceback,
and the page gets only its type's name. `read("summary")` calls the plugin's own read, and
`read("other/name")` another plugin's.

## The shared views

The workbench's own plugin `views` draws five kinds of view that any plugin may open: `views:map`, a map
of the pore's (r, z) plane; `views:plot`, a plot of one quantity against another, with a table of its
values; `views:molecule`, a structure as Mol* draws it; `views:equations`, a model's equations as
KaTeX writes them; and `views:table`, a table alone. A plugin draws none of them itself: it opens one with a subject whose `source` names a
read, `<plugin>/<name>`, and the read returns the view's scene. The subject's other keys are that read's
parameters, but `title`, which titles the view, and `item`, which ties it to a row of the project tree:

```js
workbench.views.open("views:plot", { source: "example/debye", valence: "1", title: "Debye length" });
```

The read builds its scene with `nanopnp.gui.workbench.scenes`, whose types the built workbench carries
beside its page as `scenes.d.ts`:

| View | The read returns | Built by |
|---|---|---|
| `views:map` | `Arrays`: a `MapHead` and its arrays, points in nm and values in the display unit | `scenes.field(fields, quantity, look=...)`, or `scenes.from_plane(plane, look=...)` for a drawing of the plane |
| `views:plot` | A `PlotScene`: a `scenes.Chart` with its table of values | `scenes.plot(chart, look=..., follows=...)` |
| `views:molecule` | A `MoleculeScene`: a MolViewSpec document and the files it names, the residues picked and a colour bar | `scenes.molecule(document, files, background=..., picked=..., bar=..., pick=..., context=...)` |
| `views:equations` | An `EquationsScene`: a block of LaTeX per equation, each with its definitions and notes, then titled lists and tables of sentences | `scenes.equations(written, lists=..., tables=...)` |
| `views:table` | A `TableScene`: a title, the columns' heads, rows of sentences and notes, each row's key, group and tooltip, and a filter | `scenes.table(title, columns, rows, notes=..., keys=..., picked=..., filter=..., pick=..., context=..., groups=..., tips=...)` |

Every number a shared view shows as text is the server's: the page places points and ticks its axes, and
writes nothing else. A scene's texts follow the user's figures and number style through `context.look`,
whose `text(value, unit)` writes a number as the workbench shows it; `scenes.plot` writes its table so.
A scene's `topics` name the writes that make the view read it again, and its renderer is loaded at the
first view of its kind, so a page that opens none loads none.

A map's head may name a second read, `marks`, called with the map's own parameters, which lists its
probes, its cuts and an outline's vertices with the writes that move each; a write rounds a position to
0.01 nm and names a topic of the marks, and the map draws what it reads back. An outline's vertices come
in their order along it, joined last to first unless `closed=False`; `outline=` names the scene's layer
that draws them, which the map hides while a corner is dragged, drawing the two edges at it from the
pointer, until the scene is read again with the corner written. `chosen=` names the vertex the server
holds chosen; marks whose writes name `choose`, `insert` and `remove` let the user choose a vertex by a
click or `[` and `]`, insert one at the middle of the chosen edge by Insert or a double click on an edge, and
remove the chosen one by Delete, each written as `{index}`, an insert as `{edge}`. A plot that draws along a
cut says so by `follows=(cut, parameter)`: while the cut is dragged across a map, the plot reads its
source again with `parameter` set to where the cut is, one read at a time, and the release writes the
cut. The marks' `handles` are grips, each a segment at `axis` = `at_nm` over `span_nm` of the other axis
(`HandleMark`): dragged along its axis, stepped by the arrows, 0.01 nm a press and 0.1 nm with Shift, once
`[` or `]` chose it, or moved to a click, each move writing `handle` with `{id, at_nm}`; the server makes the
value, and a grip chosen out of view is brought into it. A plot's series drawn with `steps` is flat from each
x to the next, as a histogram's bars, its last x closing the last interval. A field's map lets the user
choose a `surface` layer's colour map and type its range: it reads its
source again with the parameters `palette`, `low` and `high`, so a read that builds a field's map takes
them and passes them to `scenes.field` as `palette=` and `typed=(low, high)`. A molecule's `files` maps
each name its document reads to an address relative to the page, such as the plugin's own
`plugins/<name>/structure.pdb`; the view reads the files again only where the document or its files' names
change, so a scene that changes its background or its picks alone is drawn at once. Its `background` is
`#rrggbb` or `theme`, the page's plot canvas, which follows the theme. Its `picked` residues, each
`<chain>:<number><insertion code>` as `A:57`, are drawn selected, and a residue clicked writes `pick` with
the scene's `context` and `{key}`; its `bar`, a title, the two ends' texts and the colours from low to high,
stands under the canvas, and its `keys`, each a text in its colour, beside the bar. Its `switches`, each an
id, a label and whether it is `on`, are toggle buttons of the molecule's strip: a press writes `switch` with
the `context` and `{id, on}`. A table's `keys` give each row a key, null for a row that picks nothing: a keyed
row picked by a click or by Enter writes `pick` with the `context` and `{key}`, and the rows whose keys are
`picked` are marked, the first scrolled into view. A table with `filter` has a box whose words keep the
rows that hold each, and says how many of its rows it shows. A table's `groups` give each row a group, null
for none: a small header stands over each run of a group's rows, a row's head that starts with its group and
a dot shows the rest, its copy the whole, and the filter keeps a header while one of its rows stands. Its
`tips` give each row's head a tooltip.

A map's `lines` or `regions` layer that names a `pick` can be picked, where its marks give the write
`pick`: a click within 6 px of the line, or `[` and `]` to choose a line and Enter, writes `pick` with
`{id}`, the layer's `pick`, and the map says what is picked. Each write of a map also carries the marks'
`context`, values its read put there, such as the project's folder and the model the map shows, so that
the write knows which it acts on. A map whose scene has no layer writes its first note in its body and
disables its tools. A sentence of an equations scene's lists and tables, and a cell of a table scene,
write their mathematics between `$` signs, a cell with no `$` drawn as plain text; a table with no row
shows its first note in its place.

A plot's chart is built of `Chart`, `Panel`, `Axis`, `Series`, `Band` and `Rule`, which a plugin
imports from `nanopnp.gui.workbench.scenes`: those six names are the plugin interface's import surface
for a plot, version 0, and a plugin imports them from nowhere else. The example's second command,
*Plot the Debye length*, opens `views:plot` over its read `debye`:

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

## A view's accessibility duty

The workbench names each view's panel for a screen reader from the title its kind returns, and
describes the panel by the keys its kind states, in words, as `keys`. The rest is the view's own, and
each view owes it to its keyboard users:

- each action that a pointer can take has a keyboard path;
- each control has a name and a role, as a native `button` or a labelled `input` has them;
- a view that answers keys states them in its kind's `keys`, which the workbench reads out with the
  panel.

A view drawn on a canvas owes the same: controls beside the canvas, or keys it states. The workbench's
own plugins are audited against this duty as they are built. An outside plugin is loaded whatever it does:
nothing is refused on it.

## The refusal

A plugin's two sides fail differently. Its Python side is an extension, and an entry point that fails
to import, raises or registers a taken name is refused as every extension is: every command exits `3`,
naming the package, until it is removed or updated ([Extensions](extensions.md)). A plugin that takes
the name of one of the workbench's own, such as `about`, or a name the frame keeps, `frame`, `app` or
`workspace`, is found only as the workbench starts:
`nanopnp gui` then exits `3`, naming the package, and other commands run.

Its front end is refused by name, and the workbench and the other plugins carry on. The page refuses a
plugin

- whose folder or module is missing;
- that is written for another interface version than the workbench serves, in its registration or in
  its module;
- whose module fails to evaluate, exports no `Plugin` by default, or calls itself by another name;
- whose `activate` throws or rejects, as it does where one of its registrations is refused, or takes
  over 10 s.

What a refused plugin registered is removed, its style sheets are unlinked, and each member of the
object it was handed throws from then on. The window's list of plugins names it with its reason, for
example `it is written for interface 1; this workbench serves 0`, and the browser's console prints the
same line with its package and version.

## The interface's version

The plugin interface is version 0, and stays 0 through every change before nanopnp's v1.0, as the
extension interface does: a change that breaks a plugin is listed in the release notes with what to
change, and the `nanopnp` the package states in its own `dependencies` tells which interface it was
written for.
