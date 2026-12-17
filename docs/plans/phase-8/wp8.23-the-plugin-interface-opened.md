# WP8.23 — The plugin interface opened

**Status: planned, not started.** Drafted on 17 December 2026 by Opus 5.5 at `xhigh`, the author's choice, Fable
5.2's quota being spent; lanes serial, by the author. Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md)'s lines 6-1 to 6-3, [WP8.03](wp8.03-the-ground.md), [WP8.22](wp8.22-undo-and-redo.md) and
[WP8.13](wp8.13-todays-workbench-leaves.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.23 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry's openings: the ledger's 6-1 to 6-3, criterion 19, and what WP8.25 (a console's tab and stream)
and WP8.14 (an upload's size) take from them. **Depends on** nothing unmerged. **Pointers:** ADR-004's NOTE on the
front end rebuilt, its *Plugins*, and on the desktop wrapper (RUL-P8.4-15); §5.5's `workbench_plugin`; §5.3.5's
NOTEs on the project and its settings; FR-32; QR-13, QR-16; CON-07, CON-09; VER-101, VER-102, VER-111; WB-22,
WB-37, WB-72, WB-108; RUL-P8.2-5, RUL-P8.3-6, RUL-P8.4-1; criteria 4 and 19; the marks K1 to K4 and K9 to K11.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Suites, kinds, icons | `Registrar.workbench_plugin` takes `title`, `suites` and `kinds`, which the listing carries; the page draws the suite bar, its chords, *Go*, the tree's branches, their + and folded counts and each kind's words from it alone, the own plugins declaring theirs so. A suite is `<plugin>` or `<plugin>-<noun>`; the own six keep their order and Ctrl+Alt+1 to 6, the installed follow, the first three taking 7 to 9. An icon is a host icon's name or an `.svg` of the plugin's folder, in the text's colour | The entry (RUL-P8.4-1); WB-22; decided by the plan |
| D2. A plugin's item kind | **The author's, question 1.** Drafted: project files, `plugins/<plugin>/<noun>/<name>.yaml`, indexed in `library.plugins`, made, cloned, renamed and deleted through the frame, checked by the kind's optional model, exported, undone, a missing one a problem; a kind no installed plugin registers kept, not shown | A gap in the entry and the project's format; open |
| D3. Queue jobs | `Context.queue(label, work, item=, tool=)` queues a job in the open project under *Solves at once*; `work(job)` runs in its own thread, says lines, steps and topics and reads `job.cancelled`; done on return, blocked on a `NanopnpError`, failed otherwise, dropped once cancelled; never retried; not undone, as a build is not | `Queue` unchanged; RUL-P8.4-3; decided by the plan |
| D4. A stream | `context.send(channel, data)`, from any thread, puts a `stream` event on the one events route: `channel` `<plugin>:<name>`, `data` JSON of at most 1 MB; a page with 1,000 events unsent drops stream events, never `changed`; the page's `server.stream(channel, listener)` | ADR-004's five routes; decided by the plan |
| D5. Uploads | A write's body may be multipart, a `values` part and file parts, each handed over as `interface.Upload` and deleted after; `python-multipart` (Apache-2.0) joins the `gui` extra; `server.upload` sends by XHR with progress; the file field uses it, and base64 goes. A file's most: **the author's, question 2**, drafted 2 GB | RUL-P8.4-15; decided by the plan; the cap open |
| D6. Settings, glossary | `settings=` declares settings `<plugin>.<name>` (kind, default, scope, when applied), listed under a section of the plugin's `title`, read by `context.setting` and `workbench.settings`; `terms=` adds terms `<plugin>:<slug>` after the own, for `workbench.term`; the design document's table stays the project's | §5.3.5's settings NOTE; WB-37, WB-72; decided by the plan |
| D7. Bottom tabs | `workbench.bottom.register({id, title, suite?, view})` draws a view kind in a tab after the frame's four, as Analysis's tables, which become its registrations; `bottom_tab` takes any id, an unregistered one opening the queue | WP8.25's console; decided by the plan |
| D8. Menus, bus, titles | `Command.menu` joins a title-bar menu after a separator; `Command.items` (kinds) an item's row menu, run with `{item}`, which a right-click and Shift+F10 open too. `workbench.bus` carries a plugin's `<plugin>:<name>` topics within the page; `views.retitle` renames a tab and its panel. `Command.group`, read by nothing, goes | Ledger 6-3; decided by the plan |
| D9. Form fields | `slider`, `range` (`[low, high]`), `multi` (checkboxes; a list), `code` (multi-line, fixed-width) and `colour` (`#rrggbb`, as Settings draws one), each with default, changed mark, reset and refusal. The code field's look: **the author's, question 3**, drafted a plain box | The entry; WB-28, WB-79; open |
| D10. Example, guide, breaks | `examples/plugin/` adds a suite with its own icon, a kind *note*, a tool showing the five fields, a counting job with its stream and tab, a setting and a term; the guide teaches each; `changelog.d/wp8.23.md` lists each break with its migration; interface version 0 | RUL-P8.3-6, RUL-8.03-1; decided by the plan |
| D11. Verification | VER-101 (i) to (m), criterion 19, on `charged-tube`; VER-113, new, Tier 1 with no browser: kind, job, stream, upload; K1 to K4 and K11 on the gallery's suite, kind, tab and fields; the digest | Criteria 4 and 19; decided by the plan |
| D12. Lanes | Serial | By the author (RUL-p722-1) |

### Grounding

Facts at `6a546f3`.

**D1.**
- The lists: `web/src/frame/commands.ts:SUITES` (six, each `group` Build or Use) and `SUITE_KINDS`;
  `ActivityBar.tsx:BRANCHES`; `Rail.tsx:KINDS`, `MODEL_WORDS` and `ADDS`; `BottomPanel.tsx:KIND_NAMES`;
  `icons.tsx:SUITE_ICONS`; and in Python `gui/web/changes.py:KINDS`, by which `frame.py:FrameSide.project` keys
  `items`, and `frame.py:NEW_KINDS`. `TitleBar.tsx:MENUS`'s *Go*, `main.tsx:asSaved`, `Properties.tsx`, `ViewArea.tsx`
  and `store.ts`'s default `suite: "molecular"` read `SUITES`. *New study*'s three model kinds (`Dialogs.tsx`) are the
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
  `api` imports `core` already (`docs/project/modularity-layering.yaml`), so no edge is added. `io/project.py` takes
  `library.plugins` as names alone.
- `PROJECT_SCHEMA` stays `nanopnp/project/v0.9`: a key with its default, as WP8.13 left the schema for `layout`.

**D3.**
- `gui/web/queue.py:Entry` holds `start`, `poll`, `cancel`, `item`, `tool`, `suite` and `again`; `Queue._pump`
  starts an entry under `LOCK` on the server's loop, `tick` polls each running one, `drop` calls `cancel`, and a
  `failed` entry of cause `refused` reads *Blocked*. A job is an `Entry` whose `start` starts a daemon thread,
  whose `poll` moves it once the thread has ended and whose `cancel` sets its event: `Queue` is unchanged.
- `Opened.tick` shares `solves_at_once` over every project's queue; `Opened.queues_for(root)` gives one.
- `frame.py:FrameSide.queue` fills `EntryView.steps` from `_steps(entry)` and `progress` from `entry.run`; a job's
  steps and last line join them.
- `interface.py:Context`, a frozen dataclass of `project`, `topics`, `look` and `steps`, is built in `app.py`'s
  `read` and `write`: it gains the host's means as one private field, and a bare `Context()` refuses `queue` in words.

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
  `multipart/form-data`, spooling a file part over 1 MB to disk, and needs `python-multipart`, which the `gui` extra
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

### Open questions

Put to the author at the draft (`wp8.23-handoff.md`): question 1, D2's item kind; question 2, D5's most an upload
may hold; question 3, D9's code field.
