WP8.23: the plugin interface opened (ADR-004's *Plugins*; §5.5; VER-113; RUL-8.23-1 to RUL-8.23-3). The
[plan](../docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md) records the work.

- **Added**: to the plugin interface, still version 0: a plugin's own suites, kinds of item, settings, glossary
  terms and held values, declared by `Registrar.workbench_plugin`; the suite bar, its chords, *Go*, the project
  tree's branches and each kind's words are drawn from the listing alone. `WorkbenchApi.settings` reads the
  settings and hears them change.
- **Added**: `Context.queue`, which queues a plugin's work as a job in the open project's queue, run in its own
  thread, cancellable, its steps and lines shown; `Context.send` and the page's `server.stream(channel,
  listener)`, a plugin's own stream of messages on `<plugin>:<name>`.
- **Changed**: in `nanopnp gui`, a file sent with *From this computer…* has no size limit: the page sends it as it
  is, with the share sent and *Cancel*, and the server writes it to disk as it arrives. `python-multipart` joins the
  `gui` extra. `nanopnp.gui.workbench.suites.molecular.FILE_MOST_BYTES` is removed with the limit, and
  `nanopnp.gui.web.changes.KINDS` and `nanopnp.gui.workbench.frame.NEW_KINDS` with the listing's kinds.
- **Changed (break)**: a served tool's write takes a file of the user's computer as a part of a multipart write,
  handed to it as `interface.Upload` (`name`, `size`, `open()`, `save(path)`), closed once the write returns, in
  place of `{name, data}` with the bytes in base64. *Migration*: read the file with `file.open()` or keep it with
  `file.save(path)` during the write. On the page, `Field.send(file, sending)` takes the `File` itself, and
  `WorkbenchApi.server.upload(name, values, files, sending)` sends files with a plugin's own write.
- **Added**: `WorkbenchApi.bottom.register`, a plugin's tab in the bottom panel showing one of its views;
  `Command.menu`, which lists a command in a title-bar menu, and `Command.items`, which lists it in the row menu of
  the items of the kinds it names, opened by a right-click and Shift+F10 too; `WorkbenchApi.bus`, a plugin's values
  on its own topics within the page; and `views.retitle`, which names an open view anew.
- **Changed (break)**: `Command.group` is removed: nothing read it. *Migration*: drop it from each command. The
  project file's `workspace.frame.bottom_tab` names Analysis's tables `analysis:probes`, `analysis:quantities` and
  `analysis:cut-values`; a project saved on one of them opens the queue once.
- **Added**: five kinds of form field, in `Field.kind` and `forms.FormField.kind`: `slider` and `range` (`[low,
  high]`) between `min` and `max`, `multi` (a list of its choices' values), `code` (a fixed-width box of `lines`
  rows) and `colour` (`#rrggbb`); a field's value may be a list of numbers or of texts.
- **Added**: the example plugin (`examples/plugin/`) shows each opening: its suite *Example* with its own icon, a
  kind of item *Notes* kept as project files, a tool of the five new fields, a counting job with its stream and its
  tab *Counts*, a setting *Count to* and a glossary term.
- **Fixed**: in `nanopnp gui`, the queue and the log show a plugin's job under the label its plugin wrote, where a
  label ending in `to <word>` read as a build's stage; and a model's file is replaced whole, so that a page or a
  tool reading it while it is written never finds it empty.
- **Fixed**: in `nanopnp gui`, an item's row menu opened by Shift+F10 puts the focus on its first entry, so that
  the arrows and Enter choose from it at once; and a field the focus is on stays clear of the properties' footer
  when the footer grows under it, as it does once Meso's *Edit* has put the focus on the edit's name.
- **Fixed**: in `nanopnp gui`, the bottom panel's changed values, narrower than their columns as at 320 px, scroll
  sideways in their own box, so that the page no longer scrolls sideways.
- **Fixed**: in `nanopnp gui`, a slider's thumb sits on its track's line rather than above it, and a field whose
  default is an empty text says *Default empty* in place of a bare *Default*.
