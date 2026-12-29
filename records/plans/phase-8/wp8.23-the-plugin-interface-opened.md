# WP8.23 — The plugin interface opened

**Status: delivered, 17 December 2026.** Drafted at `c098ce7` and finished on 17 December 2026 by Opus 5.5 at
`xhigh`, the author's choice. Lanes: serial (D13). Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md)'s lines 6-1 to 6-3, [WP8.03](wp8.03-the-ground.md), [WP8.22](wp8.22-undo-and-redo.md) and
[WP8.13](wp8.13-todays-workbench-leaves.md).

**Delivered.** The plugin interface, still version 0, is open: `Registrar.workbench_plugin` declares suites, kinds
of item, settings, glossary terms and holders, and the page draws the suite bar, *Go* and the tree's branches from
the listing alone (D1, D6, D12; VER-113 (f), (j)). A plugin's items are project files, undone, exported and kept when
no plugin names them (RUL-8.23-1; VER-113 (a) to (e)). `Context.queue` and `Context.send` give it cancellable jobs and
a stream (VER-113 (g), (h)); a file is sent as a multipart part of any size (RUL-8.23-2; VER-113 (i)). The bottom
panel's tabs, title-bar and row menus, a bus, `views.retitle` and five fields, the code box plain (RUL-8.23-3), are
open; `Command.group` leaves. The example and VER-101 (i) to (m) show each (criterion 19); the ledger's 6-1 to 6-3
are fixed. [The measures](../../design/audit/wp8.23.json) meet K1 to K4, K11 and P1, and round 1's ten cards are kept
([the record](../../design/reviews/2026-12-17-plugins.md)). [The review](../../code_reviews/wp8.23-2.md) fixed five
of the hunt's six findings (a bad setting refused by name, a failing holder or model contained, broken item YAML
refused, held values moved on rename, Analysis's tab ids) and refuted one (§5.3.5 writes the body once the model
accepts it); no item is open. The browser files were not run after its fixes. Measured (estimate 12 to 18 agent hours, 3 more touches):
claude/relaxed-lamport-c4smgk, 1 session, 12 sub-agents, 4.8 agent hours, 9 touches; claude-opus-5-5 0.84 M out, 198 M
cached, claude-sonnet-5-5 0.00 M out, 0 M cached.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.23 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Plugins written by others can now do what the workbench's own parts do. A plugin can add a suite to
the bar on the left with its own icon; its own kind of item, kept as files in your project like your models and
covered by undo, export and the problems list; a tab in the bottom panel; entries in the menus and in an item's menu;
jobs in the queue that you can cancel; live data for its views; its own settings, glossary terms and unsaved values, which undo reaches; and five new
kinds of field: a slider, a range, a multiple choice, a plain box for code and a colour. A file you send from your
computer travels as raw bytes, with a progress bar, a Cancel button and, as you chose, no size limit. The workbench's
own six suites are declared the same way, so nothing you see moves. The example plugin and the guide show each.

**Cost.** About 2 sessions, 12 to 18 agent hours and 3 more touches: this plan's merge, the digest of the new parts,
and the package's merge. One small library joins the install, to read uploads.

**What could go wrong.** An older plugin breaks where it used a removed part; the changelog gives
each fix. With no limit, a large file sent by mistake can fill the disk of the workbench's
computer. A project opened without its plugin keeps that plugin's items on disk but shows none of them.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:* merge;
the three open choices are ruled.

## Execution brief

**Scope.** The entry's openings: the ledger's 6-1 to 6-3, criterion 19, what WP8.25 (a console's tab and stream)
and WP8.14 (an upload's size) take from them, and WP8.22's held values. **Depends on** nothing unmerged. **Pointers:** ADR-004's NOTE on the
front end rebuilt, its *Plugins*, and on the desktop wrapper (RUL-P8.4-15); §5.5's `workbench_plugin`; §5.3.5's
NOTEs on the project and its settings; FR-32; QR-13, QR-16; CON-07, CON-09; VER-101, VER-102, VER-111; WB-22,
WB-37, WB-72, WB-108; RUL-P8.2-5, RUL-P8.3-6, RUL-P8.4-1; criteria 4 and 19; the marks K1 to K4 and K9 to K11.
**Amended with the plan:** VER-113, new, and Appendix A; [the ruling
record](../../../specification/history/wp8.23-the-plugin-interface-opened.md) (RUL-8.23-1 to RUL-8.23-3).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Suites, kinds, icons | `Registrar.workbench_plugin` takes `title`, `suites` and `kinds`, which the listing carries; the page draws the suite bar, its chords, *Go*, the tree's branches, their + and folded counts and each kind's words from it alone, the own plugins declaring theirs so. A suite is `<plugin>` or `<plugin>-<noun>`; the own six keep their order and Ctrl+Alt+1 to 6, the installed follow, the first three taking 7 to 9. An icon is a host icon's name or an `.svg` of the plugin's folder, in the text's colour | The entry (RUL-P8.4-1); WB-22; decided by the plan |
| D2. A plugin's item kind | Project files, `plugins/<plugin>/<noun>/<name>.yaml`, indexed in `library.plugins`, made, cloned, renamed and deleted through the frame, checked by the kind's optional model, undone, a missing or refused one a problem; exported and moved, registered or not; a kind no registered plugin names kept, not shown | Ruled by the author (RUL-8.23-1) |
| D3. Queue jobs | `Context.queue` queues a job in the open project under *Solves at once*; `work(job)` runs in its own thread, says lines, steps and topics and reads `job.cancelled`; done on return, blocked on a `NanopnpError`, failed otherwise, dropped once cancelled; never retried; not undone, as a build is not | `Queue` unchanged; RUL-P8.4-3; decided by the plan |
| D4. A stream | `context.send(channel, data)`, from any thread, puts a `stream` event on the one events route: `channel` `<plugin>:<name>`, `data` JSON of at most 1 MB; a page with 1,000 events unsent drops stream events, never `changed`; the page's `server.stream(channel, listener)` | ADR-004's five routes; decided by the plan |
| D5. Uploads | A write's body may be multipart, a `values` part and file parts, each handed over as `interface.Upload` and deleted after; `python-multipart` (Apache-2.0) joins the `gui` extra; the file field sends by XHR, with progress and *Cancel*; base64 goes. No size limit | RUL-P8.4-15; no limit ruled by the author (RUL-8.23-2), the rest decided by the plan |
| D6. Settings, glossary | `settings=` declares settings `<plugin>.<name>` (kind, default, scope, when applied), listed under a section of the plugin's `title`, read by `context.setting` and `workbench.settings`; `terms=` adds terms `<plugin>:<slug>` after the own, for `workbench.term` | §5.3.5's settings NOTE; WB-37, WB-72; decided by the plan |
| D7. Bottom tabs | `workbench.bottom.register({id, title, suite?, view})` draws a view kind in a tab after the frame's four; `bottom_tab` takes any id, an unregistered one opening the queue | WP8.25's console; decided by the plan |
| D8. Menus, bus, titles | `Command.menu` joins a title-bar menu after a separator; `Command.items` (kinds) an item's row menu, run with `{item}`, which a right-click and Shift+F10 open too. `workbench.bus` carries a plugin's `<plugin>:<name>` topics within the page; `views.retitle` renames a tab and its panel | Ledger 6-3; decided by the plan |
| D9. Form fields | `slider`, `range` (`[low, high]`), `multi` (checkboxes; a list), `code` (a plain multi-line box, fixed-width, Tab moving on) and `colour` (`#rrggbb`, as Settings draws one), each with default, changed mark, reset and refusal | The entry; WB-28, WB-79; the code box ruled by the author (RUL-8.23-3), the rest decided by the plan |
| D10. Example, guide, breaks | `examples/plugin/` adds a suite with its own icon, a kind *note*, a tool showing the five fields, a counting job with its stream and tab, a setting and a term; the guide teaches each; `changelog.d/wp8.23.md` lists each break with its migration; interface version 0 | RUL-P8.3-6, RUL-8.03-1; decided by the plan |
| D11. Verification | VER-101 (i) to (m), criterion 19, on `charged-tube`; VER-113, new, Tier 1 with no browser: a plugin's kind, holder, job, stream, upload, settings and terms; K1 to K4 and K11 on the gallery's suite, kind, tab and fields; the digest | Criteria 4 and 19; decided by the plan |
| D12. Held values | `holders=` declares `PluginHolder`s, handed to `Opened.hold` as `<plugin>:<name>`, so a plugin tool's unsaved values are undone | WP8.22's deferral; decided by the plan |
| D13. Lanes | Serial, by the author | Ruled by the author (RUL-p722-1) |

### Grounding

Facts at `6a546f3`.

**D1.**
- The lists: `web/src/frame/commands.ts:SUITES` (six, each `group` Build or Use) and `SUITE_KINDS`;
  `ActivityBar.tsx:BRANCHES`; `Rail.tsx:KINDS`, `MODEL_WORDS` and `ADDS`; `BottomPanel.tsx:KIND_NAMES`;
  `icons.tsx:SUITE_ICONS`; and in Python `gui/web/changes.py:KINDS`, by which `frame.py:FrameSide.project` keys
  `items`, and `frame.py:NEW_KINDS`. `TitleBar.tsx:MENUS`'s *Go*, `main.tsx:asSaved`, `Properties.tsx` and `ViewArea.tsx`
  read `SUITES`, and `store.ts` sets the default `suite: "molecular"`. *New study*'s three model kinds (`Dialogs.tsx`) are the
  library's study's and stay.
- `io/project.py:SUITES`, `Suite` and `ITEM_SUITES` name the library's own kinds' suites for `api/project/problems.py`
  alone, and stay; `Workspace.suite` is a `str`.
- `commands.ts:registerHostCommands` makes `app:suite-<id>` with `Accel Alt <n>` from `SUITES` before `main.tsx:start`
  reads `server.listing()` and runs `loader.ts:load`: the suites' commands are made once the listing is read.
- `app.py:register_own` registers each own plugin from its `plugin.json` and `suites/__init__.py:SIDES`, and
  `listing()` builds `PluginEntry`, mirrored by `wire.d.ts:ListedPlugin`: both gain `title`, `suites` and `kinds`,
  `core/plugins.py:WorkbenchPlugin` holding them as frozen dataclasses.
- `icons.tsx:iconNode` inlines an SVG source by name. A plugin's `.svg` is read from `plugins/<name>/<path>`
  (`app.py:plugin_file`, the page's origin, VER-78) and inlined so.
- `platform/trees.ts:isNode` takes an id holding both "/" and ":" for a node, so `<plugin>:<noun>/<name>` would read
  as one: it becomes "the first '/' before the first ':'". A node is `<plugin>/<branch>:<id>`, and an item's name
  holds no ':' (`io/project.py:ITEM_NAME`).

**D2.**
- `io/project.py:ITEM_KINDS`, `FOLDERS`, `Library` (`extra="forbid"`, five lists) and `LIBRARY_FIELDS`;
  `split_reference` refuses a kind outside `ITEM_KINDS`.
- `api/project/folder.py:ProjectFolder.index` appends each `FOLDERS[kind]/*.yaml` the index lacks over `ITEM_KINDS`;
  `problems.py:problems` lists an indexed name with no file; `transfer.py:_export_plan` walks the kinds;
  `gui/workbench/history.py:History.tracked`, `item_of` and `_is_item` read `ITEM_KINDS` and `FOLDERS`.
- `frame.py:_model_item` refuses all but `MODEL_KINDS`; `new_model`, `clone_model`, `rename_model` and
  `delete_model` act through `ProjectModels`, `_idle` refusing an item with a queue entry not ended.
- `core/plugins.py:WORKBENCH_PLUGINS` is read after `workbench_plugins()`, which loads the installed extensions;
  `api` imports `core` already, so no edge is added. `core` reaches `io` only under `TYPE_CHECKING` (MOD-15), and
  `docs/project/modularity-layering.yaml`'s `upward` and `deferred_upward`, both empty, only shrink: an own plugin's
  kind is checked where `io` is imported, in `app.py:register_own`. `io/project.py` takes `library.plugins` as names
  alone.
- `transfer.py:_export_plan` gathers the indexed items of `ITEM_KINDS` alone, and `_write_export` copies those and
  the project file whole: a kind it does not walk is indexed in the copy with no file.
- `PROJECT_SCHEMA` stays `nanopnp/project/v0.9`: a key with its default, as WP8.13 left the schema for `layout`.

**D3.**
- `gui/web/queue.py:Entry` holds `start`, `poll`, `cancel`, `item`, `tool`, `suite` and `again`; `Queue._pump`
  starts an entry under `LOCK`, at the pump's tick or a write's `pump()`, `tick` polls each running one, `drop` calls `cancel`, and a
  `failed` entry of cause `refused` reads *Blocked*. A job is an `Entry` whose `start` starts a daemon thread,
  whose `poll` moves it once the thread has ended and whose `cancel` sets its event: `Queue` is unchanged.
- `Opened.tick` shares `solves_at_once` over every project's queue; `Opened.queues_for(root)` gives one.
- `frame.py:FrameSide.queue` fills `EntryView.steps` from `_steps(entry)` and `progress` from `entry.run`; a job's
  steps and last line join them.
- `interface.py:Context`, a frozen dataclass of `project`, `topics`, `look` and `steps`, is built in `app.py`'s
  `read` and `write`: it gains the host's means as one private field, and a bare `Context()` refuses `queue` in words.

**D12.**
- `history.py:Holder(title, kind: ItemKind, held, hold)` is registered by `Opened.hold(name, holder)`, which the own
  sides call over the `opened` `register_own` hands them; an installed plugin gets no `Opened`, so none can hold.
  `History._named` calls a held step `<holder.kind>/<key's model>`.

**D4.**
- `events.py:Events.publish` calls `put_nowait` on each page's `asyncio.Queue`, safe on the loop's thread alone;
  `server.py:build_app`'s `lifespan` runs on that loop and hands it over, a worker's send going through
  `call_soon_threadsafe`.
- `app.py:changes` yields `ServerSentEvent(event="changed")`; `platform/server.ts:listen` adds a listener per event
  name, `stream` beside `changed`.

**D5.**
- `Form.tsx:FileControl` reads a file by `FileReader.readAsDataURL`, refuses one over its `FILE_MOST_BYTES`, 64 MB,
  and sends `{field, file: {name, data}}` through `served.ts`; `suites/molecular.py:MolecularSide._take` alone takes
  it, decoding, checking `FILE_MOST_BYTES` and copying it in by `ProjectInputs.add`.
- `app.py:install`'s `write` reads `await request.body()` as one JSON object. Starlette's `request.form()` parses
  `multipart/form-data`, spooling a file part over 1 MB into an unnamed `tempfile.TemporaryFile`, freed when closed, and needs `python-multipart`, which the `gui` extra
  lacks (`uv.lock` holds 0.0.34 through `marimo` alone); a size is checked from `Content-Length` before parsing.
- `fetch` reports no upload progress; `XMLHttpRequest.upload.onprogress` does.

**D6.**
- `gui/web/settings.py:register` refuses a taken id, an unknown section or term; `SECTIONS` holds five;
  `frame.py:SettingView.section_title` names a section, so `Settings.tsx` needs none of its own.
- `server.py:build_app` builds `Opened`, whose `settings.load()` drops a value naming no setting, before `install`
  registers the plugins, and `settings.save` writes the values held: `install` reloads once the plugins' settings
  are declared, and a value `<plugin>.<name>` of no installed plugin is kept as read and written back.
- `glossary.py:GLOSSARY`, a tuple, is the `frame` read `glossary`'s answer, which `Term.tsx` searches;
  `markdown_table` writes `docs/design/workbench.md`'s table.

**D7.**
- `BottomPanel.tsx:TABS` holds four; `SUITE_TABS` Analysis's three, each a `ServedTable` drawing `views:table`
  through `workspace.embed(host, "bottom", kind, subject, refused)`; `tabsOf(suite)` lists them; a saved tab the
  suite does not list opens the queue. `io/project.py:BottomTab` is a `Literal` of the seven.

**D8.**
- `TitleBar.tsx:MENUS` fixes each menu's ids; `Rail.tsx:ModelMenu` is a `MenuTrigger` on a … button; nothing in
  `web/` handles `contextmenu`.
- Nothing reads `Command.group`, whose comment in `workbench-api.d.ts` promises `view` commands in the properties
  pane; a view's actions there are its `ViewHandle.properties()`.
- `platform/workspace.ts:ViewWidget` sets `title.label` and `caption` from `kind.title(context)` once, when built.
  No bus exists: views share through `server.on` topics.

**D9.**
- `workbench-api.d.ts:Field.kind` and `gui/workbench/forms.py:FormField.kind` hold five kinds, `Value` a scalar in
  both; `Form.tsx` switches on `kind`. `Settings.tsx` draws a colour by `ColorSwatch` and `ColorField` (React Aria
  Components 1.23.0), whose `Slider` takes an array `value` with a `SliderThumb` per `index`, and `CheckboxGroup` a
  list of values.

**D10, D11.**
- `examples/plugin/vite.config.ts` builds with `publicDir: false` and `emptyOutDir: true` into
  `nanopnp_example_plugin/static/`, so its icon goes in a `public/` folder named by `publicDir`.
- `tests/tier1/test_gui_plugins.py:loaded` starts `--state empty`, which opens no project, and loads the example's
  wheel; the new clauses take a second module fixture on `charged-tube`. `.claude/scripts/gui/gallery/gallery.py`,
  the fixture plugin `render_workbench.py --kit` installs for each states file, takes the measured suite, kind, tab
  and fields.

### Implementation details

**Item 1.** `core/plugins.py`: frozen dataclasses `PluginSuite(id, title, group: Literal["build", "use"], icon,
kind=None)`, `PluginKind(kind, title, one, more, icon, suite, add="app:new-item", managed=True, model=None,
template={})`, `PluginSetting(name, title, description, kind: Literal["boolean", "number", "text", "choice"], default,
scope="user", applies="at once", choices=None, minimum=None, maximum=None)` and `PluginTerm(name, meaning)`;
`PluginHolder(name, title, kind, held, hold)`, as `Holder`; `WorkbenchPlugin` gains `title` (its name where
absent), `suites`, `kinds`, `settings`, `terms` and `holders`, and refuses an installed plugin's suite other than
`<name>` or `<name>-<noun>` and a kind other than `<name>:<noun>`, importing nothing of `io`; `plugin_kinds()` returns
the registered kinds by id. `Registrar.workbench_plugin` passes the six on; `Holder.kind` is a `str`. `io/project.py`: `PLUGINS_FOLDER = "plugins"`; `Library.plugins: dict[str, list[str]]` by kind;
`item_folder(kind)`, `FOLDERS[kind]` or `plugins/<plugin>/<noun>`; `ProjectFile.names` and `split_reference` take a
kind `<plugin>:<noun>`. `api/project/plugins.py`, new, is `Project.plugin_items`: `new(kind, name)` writes the
template with `name`, `clone`, `rename` (its `name:`, `open`, `current` and the workspace's views, as
`ProjectModels.rename`), `delete`, `read` and `write`, each checked by the kind's `model` and refusing a kind no plugin
registers. `ProjectFolder.index` and `path`, `problems.problems` (the kind's `suite`), `_export_plan` (each kind
`library.plugins` names, registered or not, its files copied as they are) and `History.tracked`, `item_of` and
`_is_item` (`plugins/*/*/*.yaml`, registered or not) reach the plugin kinds.

**Item 2.** `suites/__init__.py:OWN` declares the own suites in the bar's order, each icon its id: `molecular`
(Build, kind `molecular`), `meso` (Build, `continuum`), `continuum`, `physics` (Build), `study`, `analysis` (Use,
none); and the kinds `molecular` (`add` None), `continuum` and `physics` (`app:new-model`), `study`
(`app:new-study`, not `managed`), with today's titles and words. `Listing` gains `suites` and `kinds` in the bar's
order, the installed after the own by package and name, each naming its plugin; `PluginEntry` and `ListedPlugin`
gain `title`. `frame.py`: `project` lists the library's four kinds and each registered plugin kind; the four model
writes take a plugin kind's item through `Project.plugin_items`; `glossary` adds each plugin's terms, the design document's table keeping the own.
`gui/web/settings.py:plugin_settings()` registers each `PluginSetting` as `<plugin>.<name>` in
`SECTIONS["plugin:<name>"]`, titled by the plugin's `title`; `install` calls it, then `opened.reload_settings()`;
`load` keeps a value `<a>.<b>` of no registered plugin, unchecked, which `save` writes back. `changes.KINDS` and
`NEW_KINDS` go. `register_own` refuses an own plugin's kind outside `ITEM_KINDS`; `app.py:hold_plugins(opened)`,
called by `install`, hands each `PluginHolder` to `opened.hold` as `<plugin>:<name>`.

**Item 4.** `platform/suites.ts`, new, holds the listing's suites and kinds (`all`, `get`, `kindOf`, `kinds`,
`homeOf`) and makes `app:suite-<id>` once `server.listing()` answers; a refused plugin's suites leave the bar. An
`.svg` icon is fetched once and kept for `iconNode`. `isNode` tests the first "/" before the first ":". The lists of
D1's grounding read it; `app:new-item {kind}` opens the name dialog, worded by the kind's `one`, which writes
`new-model`; `ModelMenu` serves every `managed` kind. `WorkbenchApi.settings` (`get(id)`, `on(listener)`) reads the
store's settings (`workbench.ts`); `wire.d.ts`, `workbench-api.d.ts` and the example's copy follow.

**Item 5.** `gui/workbench/jobs.py`, new: `Job` (`cancelled`, `say`, `steps(done, of)`, `changed`, `send`) and
`queue_job(...)`, an `Entry` whose `start` runs `work(job)` in a daemon thread, `poll` sets done, `failed`
`refused` (its message said), `failed` `fault` (logged) or, once cancelled, `failed` `dropped`, and `cancel` sets
the event; `Entry.job`, read by `_steps` and the queue read's `progress`. `Context` gains `host` (out of `repr` and
comparison), and `queue`, `send` and `setting` refusing without one; `app.py` hands each call `Host(opened, events)`.
`Events` gains `bind(loop)`, from `lifespan`, and `send(channel, data)`, checking the channel and 1,048,576 bytes of
JSON, the channel's plugin the caller's, and queuing only for a page whose `qsize()` is under 1,000; `changes`
yields `event="stream"` with `{channel, data}`; `server.ts` and `WorkbenchApi.server` gain `stream(channel,
listener)`, returning what stops it.

**Item 6.** `python-multipart>=0.0.34` joins the `gui` extra, then `uv lock`. `write` reads a multipart body by
`request.form(max_files=16, max_fields=1)`: `values` is the JSON object, each file part an `interface.Upload(name,
size)` with `save(path)`, `open()` and `closed`, closed after the call; for (i) the fixture's write keeps it and a
read answers `closed`. `server.ts:upload` posts a `FormData` by
`XMLHttpRequest`, reporting `upload.onprogress` and aborting on an `AbortSignal`, as
`WorkbenchApi.server.upload(name, values, files, {progress, signal})`. `FileControl` says *Sending
<name>, n %* beside *Cancel*; `Field.send` takes a `File`. `MolecularSide._take` saves the `Upload` into a temporary
folder for `ProjectInputs.add`; `FILE_MOST_BYTES` and `FAR_FILE` go.

**Item 8.** `platform/bottom.ts` and `platform/bus.ts`, new, are registries as `tools.ts` is, kept by `workbench.ts`:
`bottom.register({id: "<plugin>:<noun>", title, suite?, view: {kind, subject?}})`, `bus.publish(topic, value)` for
the plugin's own topics and `bus.on(topic, listener)`. `BottomPanel.tsx` adds the registered tabs of the shown suite
or of none, each through `workspace.embed`; `web/plugins/analysis/index.ts`
registers `analysis:probes`, `analysis:quantities` and `analysis:cut-values`; `io/project.py:FrameSizes.bottom_tab`
is a `str` of at most 64 characters. `Command.menu` is `file`, `edit`, `view`, `go` or `help`, and `Command.items` a
list of kinds. `TitleBar.tsx` appends each menu's plugin commands after a separator; the row menu lists its kind's
commands and opens on `contextmenu` and Shift+F10. `views.retitle(viewId, title)` reaches `workspace.ts`, which sets `title.label` and `caption`. `group`
leaves `Command` and the host's commands.

**Item 9.** `Field` and `FormField` gain the five kinds, `min`, `max` and `lines` (6 where absent), and `Value` lists
of numbers and texts. `slider` is React Aria's `Slider`, its value written beside it, sent on `onChangeEnd`; `range`
two `SliderThumb`s, *Low* and *High*; `multi` a `CheckboxGroup`, sent at each change; `code` a `TextArea` of `lines`
rows, sent on blur; `colour` as `Settings.tsx`'s (`Form.tsx`, `served.ts`, `frame.css`, `forms.py`).

**Item 10.** `examples/plugin/`: `public/example.svg` with `publicDir: "public"`; `register` passes `title="Example"`,
the suite `example` (Use, kind `example:note`), the kind `example:note` (*Notes*, a `NoteFile` model), the setting
`example.count-to` (number, 10, 1 to 1,000) and the term *Example note*; the tool `example:note`, its form the five
fields kept in the note's file and *Count*, which queues a job sending `example:count` each 0.2 s up to the setting;
the view and tab `example:counts`. VER-101 gains, on `charged-tube` with the example installed: (i) its suite after the
own six, named by its tooltip, its icon the plugin's; (j) its branch's + making a note whose file is
`plugins/example/note/<name>.yaml`; (k) its tab, listed while its suite is shown, showing the counts its job sends;
(l) *Count* queuing a job the queue lists, which *Cancel* ends dropped; (m) each new field's value read back from the
note's file.

**Item 12.** The gallery (`.claude/scripts/gui/gallery/gallery.py`, `index.js`) registers a suite, a kind, a tab
and a tool of the five fields; `frame.states.json` gains
`plugin-suite`, `plugin-tab` and `plugin-menu`; a `RUN` measures them.

### Work items

- [x] 1. The library's plugin kinds (D2; item 1's files), §5.3.5's project NOTE and §5.5 amended; done when
  `tests/tier1/test_plugin_items.py` (VER-113 (a) to (e)), `tests/tier1/test_gui_history.py` and
  `tests/tier1/test_project.py` pass. **Executor:** main
- [x] 2. The listing, the frame and settings (D1, D2, D6; item 2's files); done when
  `tests/tier1/test_gui_plugin_side.py`'s VER-113 (f) and (j), `test_gui_frame_side.py`, `test_gui_settings.py` and
  `test_gui_workbench.py` pass. **Executor:** main
  > **Outcome — the frame's four writes and `hold_plugins` came in item 1, for VER-113 (d); `Context.host` and
  > `setting` came here, for (j), item 5 adding `queue` and `send`.**
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. The page's registry (D1, D2, D6), ADR-004's *Plugins* amended; done when the land's push gate and, `ci`,
  `tests/tier1/test_gui_frame.py` and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
  > **Outcome — a refused plugin's suites stay in the bar, as VER-102 (w) asks a suite whose plugin did not load to
  > say so; the item's "leave the bar" is dropped. The own kinds' + names `app:new-model`, a plugin's `app:new-item`,
  > both opening the name dialog; the bar's count leaves out an own kind's leading id (`model`, `models`).**
- [x] 5. Jobs and streams (D3, D4), ADR-004's *Plugins* amended; done when `test_gui_plugin_side.py`'s VER-113 (g)
  and (h) pass. **Executor:** main
- [x] 6. Uploads (D5), ADR-004's two NOTEs amended; done when VER-113 (i) and, `ci`, `tests/tier1/test_gui_molecular.py`
  pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. Tabs, menus, the bus, titles (D7, D8), ADR-004's *Plugins* amended; done when the land's push gate and,
  `ci`, `test_gui_frame.py` and `tests/tier1/test_gui_analysis.py` pass. **Executor:** main
  > **Outcome — a saved `bottom_tab` of Analysis's old ids opens the queue once, listed in the changelog; a row
  > menu shows for a kind that is managed or that a command lists, its plugin commands after a separator.**
- [x] 9. The five fields (D9), ADR-004's *Plugins* amended; done when the land's push gate and, `ci`,
  `test_gui_frame.py` pass. **Executor:** main
  > **Outcome — `FormField` writes `min` and `max` by alias and refuses a value of another shape than its kind's; a
  > colour's box takes hex digits alone, so a text such as `#12` is what its refusal says.**
- [x] 10. The example and VER-101 (i) to (m), amended (D10, D11); done when, `ci`, `test_gui_plugins.py` passes.
  **Executor:** main
  > **Outcome — (l)'s *Cancel* is the queue's *Stop*, which a running entry offers. The example's label, *Count
  > first to 500*, read as a build's stage: the queue and the log now show a job's label as written (`EntryView.job`,
  > `LineView.job`). A reset read once in five runs found its model's file empty: `ProjectFolder.write_item` now
  > replaces the file whole.**
- [x] 11. Compaction checkpoint. **Executor:** main
- [x] 12. The measures (D11): a `RUN`, K4's walk, a miss fixed or put to the author (RUL-P7.1-8); done when
  `docs/design/audit/wp8.23.json` holds them and the land's push gate passes. **Executor:** main
  > **Outcome — K1 to K4, K11 and P1 met ([the measures](../../design/audit/wp8.23.json), [the
  > walk](../../design/audit/wp8.23-criteria.md)): the `RUN`'s one miss, Meso's edit name under the footer, and the
  > walk's three faults, the slider's 16 px thumbs, the changed values at 320 px and *Cancel*'s lost focus, fixed.**
- [x] 13. Records: the ledger's 6-1 to 6-3, `changelog.d/wp8.23.md`, `docs/guide/plugins.md`,
  `docs/guide/extensions.md`, `docs/guide/workbench.md`'s 64 MB, `current.md`; WP8.08's dated audit stays; done when
  the code and review say so. **Executor:** main
  > **Outcome — `current.md` waits for the finish (`finish.md`): `main`'s WP8.30 amendment rewrote it, and the
  > branch is rebased onto `main` before item 14, so the page is written once, on `main`'s text. The changelog also
  > lists the two older faults the walk fixed.**
- [x] 14. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main
  > **Outcome — all ten cards kept, with no note or pin ([the verdicts](../../design/reviews/2026-12-17-plugins.md)):
  > the code box keeps its width beside its label, and the row menu may open over the suite bar. The shots' two
  > faults, the sliders' raised thumbs and a bare *Default* under an empty text, were fixed before publishing.**

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_plugin_items.py` | 1 | VER-113 (a) to (e) | A `WorkbenchPlugin` with a test kind registered by a fixture; `Project.create(tmp_path)`; (c) and (e) again with it removed; (d) through `FrameSide`, `History.recording` and `hold_plugins` on `test_gui_history.py`'s `Bench` | Exact: bytes, `==` of held values |
| `tests/tier1/test_gui_plugin_side.py` | 1 | VER-113 (f) to (j) | `_start("--state", "charged-tube")` with a fixture distribution by `extension_distribution` on `PYTHONPATH`; `_get` and `_post` of `test_gui_workbench.py`; (h)'s queue an `Events` alone; (i)'s `closed` read after the write | Exact |
| `tests/tier1/test_gui_plugins.py` | 1, `ci` | VER-101 (i) to (m); criterion 19 | A second module fixture on `charged-tube`, the example's wheel installed; (j) and (m) read the note's file | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; the marks by kept scripts.

### Out of scope

A console and its input (WP8.25); the drop zone and the trajectory's picker (WP8.14); the built-in views on the bus
(WP8.16); a stable interface version (the author, when asked; RUL-P8.3-6).

### Open questions

None: the three choices are ruled (RUL-8.23-1 to RUL-8.23-3).
