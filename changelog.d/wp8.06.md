WP8.06: Physics, the first suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34, FR-35;
QR-13, QR-16; VER-102 (j), (k); VER-104; WB-75 to WB-77; RUL-8.06-1 to RUL-8.06-3; REV-255, REV-262,
REV-8.05-3). The [plan](../docs/plans/phase-8/wp8.06-physics.md) records the work, [the record of the
measures](../docs/design/audit/wp8.06.json) each mark, and [the audit](../docs/design/audit/wp8.06-criteria.md)
Physics against WCAG 2.2.

- **Added**: Physics in `nanopnp gui`. Under each physics model the project tree lists its five tools, Equations,
  Electrolyte, Conditions, Variable names and Exposed values; selecting one shows its form alone and brings its
  views forward: the equations set as mathematics, the electrolyte's plot with a table of its values, the boundaries
  on the pore's (r, z) map, and two tables. Conditions opens on the whole region, a boundary picked on the map by a
  click or by `[`, `]` and Enter, the pick said; a study its model refuses draws its continuum model's region. An
  exposed value keeps its short name, its field's label shown first (RUL-8.06-2), and Exposed values' view is a
  table of name, the model's value, unit and range (RUL-8.06-3). *Shown in*, the picked boundary and *Show mesh* are
  kept by the server while it runs, shared by every tab. `nanopnp gui --classic` keeps today's Physics.
- **Added**: a link in the problems or the changed values names the field by its label and selects the tool that
  holds it, the field focused: the command `app:show-field {item, path}`.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md), *A suite's tools*): a tool may
  be `served: {read, write}`, its form the plain data its plugin's read returns
  (`nanopnp.gui.workbench.forms.ServedForm`), called with `item` and `tool`; the write takes `{root, item, tool}`
  and one of `{field, value}`, `{field, reset: true}` or `{action}`, a refusal shown at the field or, for an action,
  in a notice. A tool's `paths` are the case paths its form holds and its `topics` the writes that make it read
  again. A field gains `hint`, `held` with its reason, `aside`, a refusal's `tone` (`blocks` or `preview`, the
  warning colour with ●) and a `held` reason per choice; a section gains `notes` (`Note`, with `terms`, a `list`
  and `actions`), `tables` (`Table` of `Row`s, a row `pressed` where it is a toggle) and `actions`; an `Action`
  may name an `icon`, `remove` or `delete`, drawn as the icon alone with its label in a tooltip. A sentence
  writes its mathematics between `$` signs; `WorkbenchApi.math(latex, display)` sets LaTeX with the host's KaTeX,
  as HTML and MathML.
- **Added** (the plugin interface; [Plugins](../docs/guide/plugins.md), *The shared views*): `views:table`, a table
  alone (`scenes.table`, `TableScene`); a map's `lines` and `regions` layers may name a `pick`, written by a click
  within 6 px or by the keys where the marks give `writes.pick`; `Marks.context`, values the map sends back with
  each write; `EquationsScene` gains `lists` and `tables` of sentences. A map with no layer writes its first note in its body and disables its tools.
- **Changed** (a break of the plugin interface, version 0): `Tool.pane()` becomes `pane?(item)`, which may return
  a promise, and `Tool.views`, a list of view kinds, becomes `views?(item)`, a list of `ViewRef`s, each a kind and a
  subject. `Field.value` may be `null`, an unset value drawn empty, and `Field.set` is optional, a served tool's
  field written through its write, a text box's on Enter or on leaving the box, no longer at each key. `Form.sections` are `Section`s. The properties pane shows the selected tool's
  form alone, where it stacked every tool of the item's kind. `ProblemView` and `ChangeView` gain `label` and
  `target`, the item whose form holds the path.
- **Changed**: the frame's icons, the suites' bar's and the tree's, are Lucide's (`lucide-static` 1.89.0, ISC):
  Atom, Layers, Triangle, Sigma, FlaskConical and ChartLine. KaTeX is the host's, copied to `static/katex/` with its
  licence in `static/licences/`; `views:equations` sets its mathematics through `workbench.math`.
- **Changed** (development): `render_workbench.py --kit` measures Physics over `physics.states.json`, whose steps
  may write through the server and whose states may name their viewport.
- **Fixed**: a switch focused low in the properties no longer scrolls the page; the pane keeps its focused field
  in view as a note is added above it or the bottom panel opens; a field in a form's table keeps its cell's width;
  Undo, Dismiss, Stop exposing, Reset and the bottom panel's fold leave the focus on a control; a control is
  described by its hint, held reason, aside, help and refusal; the electrolyte plot's operating line names itself
  inside the plot; a map's hint and its keys name only the keys it takes; a switch's default reads on or off; a plot of
  two panels keys each series once in each panel's own key, beside the panel.
- **Changed** (the author's verdicts on the digest, [the record](../docs/design/reviews/2026-12-09-physics.md)): a
  form's label stands beside its control where the pane is 220 px wide or more, the words under them across its
  width; a reset is an icon beside its box, named in a tooltip; a table whose rows hold two fields or more lays
  each row out as a small form, its label beside its first field, its other fields after their heads; a row's
  sentences and its held reason, said once, take the table's width; a table's title the same as its section's is
  left out. The tree sets a tool's row in under its item's name, with a guide line. No message the workbench shows
  names a requirement identifier, and the equations name no clause and no verifying case; a value the schema
  refuses is said as what it asks, as `Value > 0.`
