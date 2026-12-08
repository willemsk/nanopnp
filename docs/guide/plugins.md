# Plugins

A plugin adds a view and the commands that open and drive it to the rebuilt workbench, which
`nanopnp gui` opens. A plugin has two sides: a front end, one ES
module that the page imports and that builds inside the element it is given, and a Python side, named
functions that the page reads and writes through. An installed Python package registers both through
the extension door `workbench_plugin` ([Extensions](extensions.md)). The workbench's own views are
plugins of the same interface, and the window lists every plugin it loaded and every one it refused.

[The example plugin](../_generated/examples/plugin.md) is a whole package to copy: a view, *Example
summary*, that shows what its Python side returns, a command that opens it, and a second that opens
the workbench's shared plot over a read of its own, written in TypeScript.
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
| `tools` | `register(tool)`: a tool listed in a suite, whose pane is a `Form` |
| `notify(text, link)` | A notice that goes by itself, with a link that runs a command; the log keeps it too |
| `term(id, text)` | A glossary marker for a view's own words, opening the help's glossary at the term |

A view kind's `mount(element, context)` builds the view inside the element, once, with whatever tools
its author likes, and returns a handle whose `dispose()` the workbench calls when the view is closed for
good. A view is opened with a subject, a record of strings, and its id is its kind and its sorted
subject, each key and value URI-encoded, `example:summary?study=a`: opening a view that is open shows
it. A mount that throws or rejects shows its reason in the view's panel.

### The form

A view does not draw its settings: its handle's `properties()` returns a `Form`, which the workbench draws
in the properties pane while the view is active, and a tool's `pane()` returns one for its suite. A form
is sections of `Field`s, each a number with its unit, a text, a choice or a toggle, with its default and
its changed mark. The workbench draws each field's reset where the field gives `reset`, and calls `set`
with each value the user commits; a `set` that rejects with `{refusal}` shows the refusal at the field.
After a value changes, `workbench.views.changed(id)` has the pane read the form again. A field's `terms`
name the glossary's terms its help uses. The example's one toggle, *List the studies*, is such a field.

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
`workbench.server.on(topic, listener)`, is told. The server keeps no tab's state: a page keeps its own,
and the Python side reads the project.

A read or a write returns plain data, which the page receives as JSON, so a NaN or an infinite number in
it is the function's failure. A read that returns many numbers returns
`nanopnp.gui.workbench.interface.Arrays(head, arrays)`, which the page receives as typed arrays by
`workbench.server.arrays(name)`; the arrays may hold NaN, and the head, JSON, may not. A `NanopnpError`
it raises is a refusal, whose message the page's promise rejects with as `{refusal}`; a view shows it in
its panel by `workbench.views.refused(id, reason)`. Any other exception is logged with its traceback,
and the page gets only its type's name. `read("summary")` calls the plugin's own read, and
`read("other/name")` another plugin's.

## The shared views

The workbench's own plugin `views` draws four kinds of view that any plugin may open: `views:map`, a map
of the pore's (r, z) plane; `views:plot`, a plot of one quantity against another, with a table of its
values; `views:molecule`, a structure as Mol* draws it; and `views:equations`, a model's equations as
KaTeX writes them. A plugin draws none of them itself: it opens one with a subject whose `source` names a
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
| `views:molecule` | A `MoleculeScene`: a MolViewSpec document and the files it names | `scenes.molecule(document, files, background=...)` |
| `views:equations` | An `EquationsScene`: a block of LaTeX per equation | `scenes.equations(written)` |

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
pointer, until the scene is read again with the corner written. A plot that draws along a
cut says so by `follows=(cut, parameter)`: while the cut is dragged across a map, the plot reads its
source again with `parameter` set to where the cut is, one read at a time, and the release writes the
cut. A field's map lets the user choose a `surface` layer's colour map and type its range: it reads its
source again with the parameters `palette`, `low` and `high`, so a read that builds a field's map takes
them and passes them to `scenes.field` as `palette=` and `typed=(low, high)`. A molecule's `files` maps
each name its document reads to an address relative to the page, such as the plugin's own
`plugins/<name>/structure.pdb`.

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
