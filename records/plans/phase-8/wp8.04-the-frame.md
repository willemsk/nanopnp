# WP8.04 — The frame

**Status: delivered, 7 December 2026; reviewed and merged.**

**Delivered.** The rebuilt workbench's frame, which `nanopnp gui` opens, today's workbench at `--classic` (ADR-004 and
its NOTE on the background server; IF-09, FR-31, FR-34; QR-16; §5.3.5; VER-78, VER-101, VER-102 in
`tests/tier1/test_gui_frame.py`; RUL-8.04-1 to RUL-8.04-5; WB-64 to WB-73). Layout A as the round ruled: title bar,
suites' bar, project tree, properties with the one form, a view area of splits and tabs per suite saved in the project
file `v0.9`, a bottom panel, settings, palette, dialogs, help with the glossary's one list, notices; below 960 px it
stacks. `--detach`, `--stop` and the SSH route (`tests/tier1/test_gui_detach.py`). K1 to K4 and K11 are met ([the
record](../../design/audit/wp8.04.json); [the walk](../../design/audit/wp8.04-criteria.md)). REV-235 to REV-237 and
REV-8.04-1 to -5 are fixed, REV-273 and REV-275 in part. Live: `Form`, `tools`, `notify`, `term`; `frame`, `app` and
`workspace` reserved; a frame change runs `render_workbench.py --kit`. Drafted and grounded at `7af8ad2` on 6 December
2026 by Fable 5.2 at high effort; finished by Opus 5.5 at high effort. Inherits the Phase 8 plan's entry and criteria 3
to 5, [WP8.03's ground](wp8.03-the-ground.md), [the trial's report](../../design/trial/report.md) and its screens, and
[the design document](../../../docs/design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** The workbench command opens the new workbench from this step: its frame, with no suite in it
yet. The step opens with your design round. You see three whole frames, live, with their settings window,
command palette, lists and dialogs, on a private page you can try, and you rule the layout's five reopened
points and the older notes on the frame. The round starts from the trial's screens, not from today's
workbench. Then the frame is built as you ruled: title bar, suites' bar, project tree, properties, a view area
of splits and tabs, a bottom panel with the queue, the log and the problems, settings, palette and one form for
every value, and a server you can leave running in the background, which another computer reaches through your own SSH. Today's complete workbench stays one
flag away. The install pages give the release's package
first and the install from the source beneath it.

**Cost.** One carried session, 8 to 14 agent hours and about 11 times you act: this plan, the round's page and
four sets of questions, the built frame's pictures, and the merges.

**What could go wrong.** The default workbench has no suite until the next steps move them; the flag opens
the complete one, and the guide's first page says so. A project saved by the new workbench is refused by
version 0.8. No release has published since 3 December; until one does, the package's command fails and the
source route works. A ruling at the tree's round could rework the frame.

**Your call.** None open: you ruled the background server's design at the round's fourth call, a local server reached from another computer through your own SSH, built in this package. *Recommendation:* merge this plan.

## Execution brief

**Scope.** The Phase 8 plan's WP8.04 entry, whole. It builds no shared view and moves no suite (WP8.05 to
WP8.10). **Depends on** nothing unmerged; the install pages' release route needs a passing release run
(REV-p752-1), a chore's. **Pointers:** ADR-004 and its NOTEs; IF-09, FR-31, FR-34; QR-13,
QR-16; CON-07, CON-09; §5.3.5; the design document's WB-01 to WB-13, WB-28, WB-32 to WB-37; RUL-P8.3-1 to
RUL-P8.3-3; REV-235 to REV-237, REV-273, REV-275; criteria 3 to 5 (K1 to K6, K11). **Rulings:**
[RUL-8.04-1 to RUL-8.04-4](../../../specification/history/wp8.04-the-frame.md). **Amended with the draft:**
§8.4.4's `/np-gui` rule; WB-38 and WB-64. **Amended with the plan:** VER-102, new, and Appendix A; VER-78's and
VER-101's command; §5.3.5's NOTEs; §7.6's NOTE on the front end's build; ADR-004's *Plugins*; the phase's open
decision 5.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The look's reference | Not today's workbench. The trial's screens are the starting point and bind nothing; a poorly designed part of today's is not copied | Ruled by the author, RUL-8.04-1 |
| D2. The design round | After items 1 to 4: the frame live in three whole layouts and a board of each secondary screen (*The boards*), a digest marked prefer, borrow or reject, a page to try, then at most two calls of questions on REV-273's points 2 to 6, REV-235, REV-237 and REV-236's glossary. Each ruling is a WB row | RUL-P8.3-2; AJ8; ruled by the author, RUL-8.04-2 |
| D3. The host | React 19.3.1 and React Aria Components 1.23.0, pinned in `web/`, draw the frame; a view stays a plugin's. Biome 2.6.10 formats and lints `web/` and `examples/plugin/` inside `uv run just web`, as `biome ci` | ADR-004; CON-09; WP8.03's two deferrals; decided by the plan |
| D4. The frame's server side | The host reads and writes through the five routes as `frame`, a plugin of the project's own with a Python side alone. One holder keeps the open project, and a write swaps it. A task on the server's loop pumps the queue and publishes `frame:` topics; the page polls nothing | ADR-004; K5; decided by the plan |
| D5. The workspace | The project file moves to `nanopnp/project/v0.9`, a v0.6 file read as its upgrade. Its `workspace` holds the frame's sizes and folds and the dock's tree of view ids; with no project the tab's `sessionStorage` holds it. Today's `layout` stays for `--classic` | WB-13; §8.2.7 G6; K6; decided by the plan |
| D6. Settings, theme and keys | One declared list, `gui/web/settings.py:SETTINGS`, for both shells. Theme, density, spacing and motion are the user's; a tab keeps its selection and each plugin's values. `keys` takes the rebuilt commands' ids, and `""` unbinds one | §5.3.5's NOTE; VER-78 (j) to (l); REV-236; decided by the plan |
| D7. The interface, still version 0 | `Form` and `Field` replace `ViewProperty`: the one form, drawn by the host, with a field's unit, default, changed mark, reset and refusal. `tools.register` and a `notify` with a command join it; `frame`, `app` and `workspace` are reserved names. Each break is listed | RUL-P8.3-6; RUL-7.07-3; REV-275's points 1 and 5; decided by the plan |
| D8. The default | `nanopnp gui` serves the rebuilt workbench and `--classic` today's; `--next` goes. Without built files it refuses, naming `uv run just web` and `--classic` | RUL-P8.3-1; RUL-P8.3-3; decided by the plan |
| D9. The install pages | One `uv tool install` command naming the wheel of the frame's own release, the tag `next_tag.sh` gives, then beneath it the install from the source with Node, which works while no release publishes. The merge does not wait on REV-p752-1 | RUL-P8.3-3; ruled by the author, RUL-8.04-3 |
| D10. Verification | VER-102, new, a kept browser test of the frame on the default command. `kit.cjs` measures K1 to K3 and K11 over a states file, `np-reviewer` walks K4, and the results stand in `docs/design/audit/` | Criteria 3 to 5; §8.2.13 N1; decided by the plan |
| D11. The review items | Closed as built: REV-235, REV-237 and REV-273's points 2 to 6 by the round's rulings; REV-236; REV-275's point 3 and its point 5's queue and toast. REV-275's point 1 gets the form; its *More values* stays WP8.10's | RUL-P8.3-4; decided by the plan |
| D12. Lanes | Serial, about 640 minutes. The best split, after the round, saves 95 minutes, 15%, under a quarter; one before the round saves 55. D13, built in this package (RUL-8.04-4), adds 180 to 300 minutes, serial, after the default; D14 adds 60 to 90 within item 8 | RUL-p722-1; RUL-p722-2; decided by the plan |
| D13. The background server | `nanopnp gui --detach` starts the server in a session of its own, a detached process on Windows, its output to a log beside its file, and returns once it reads the ready line. The file, `gui-server.json` in the configuration folder (`core/paths.py:config_root`), readable by the user alone, holds the address, the token and the process id, and goes at the stop. `nanopnp gui` opens a live server's address and drops a stale file; `nanopnp gui --stop` ends it as an interrupt does. What *Quit* does in a detached server's page is item 10's to settle, within RUL-8.04-4's words. Another computer reaches it through the user's own channel: `docs/guide/workbench.md` gives `ssh -L <port>:localhost:<port>` to a server started there with `nanopnp gui --detach --port <port>`, then VS Code's port forwarding and WSL's `localhost`; the guard's `localhost:<port>` admits it, and no login, relay or wider listening is built. Tier 1 starts, finds and stops one on each of CI's systems, requests it with the `Host` a forwarded port presents, and finds no child process left | RUL-8.04-4, its architecture ruled at the round's fourth call; ADR-004's NOTE on the background server; decided by the plan |
| D14. The glossary | The meanings are written once, in `gui/web/glossary.py:GLOSSARY`, each term with an id. `docs/scripts/generate.py` renders the design document's *Glossary* table from it into the built page, and the source keeps a pointer in its place. The host's `Term` marker shows a term and opens the help page at its entry; the frame's own words are marked, and `WorkbenchApi` gains `term(id)` for a suite's words when it moves. `test_gui_frame.py` refuses a marker naming no listed term | WB-72; WB-25; REV-8.04-1's point 7; REV-236; decided by the plan |

### Grounding

Facts at `7af8ad2`.

**D1, D2.**

- The trial's frame is at `2da6e04d3a11ed859cb99599c88e728d2b772d5f:spikes/wp8.01/host/src/` (`git fetch origin
  <that sha> --depth=1`): `frame/App.tsx` draws a title bar, then the suites' bar, `ProjectTree`, `Properties`
  and the dock as four columns, and a one-line bottom, about 480 lines with `Palette.tsx` and its commands; `platform/dock-a11y.ts`, 270 lines, holds the
  dock's five repairs. A reference to read, not code to copy (RUL-P8.2-11). Its pictures are
  `docs/design/trial/renders/` and `map-renders/`.
- `.claude/scripts/gui/shoot.cjs` shoots a manifest of `{id, url, viewport, scheme, ready, click}` and measures
  contrast, non-text contrast and targets; `ready` is a selector, and it sets no device scale.
  `render_shell.py` renders today's shell alone, through `python -m nanopnp.gui.web.server`.
- `kit.cjs` builds its states by the trial's commands (`fields:open-map`) and reads `window.__nanopnp`; `kit.sh`
  serves the trial's folder. `digest.py` builds a page of at most 20 picks; a published page serves only listed
  extensions and no `%` in a path (REV-8.01-1).
- No suite and no shared view exists on the rebuilt side: a board's view area and tool list need stand-ins.

**D3.**

- `web/package.json` pins `@lumino/widgets` 2.11.0, `@lumino/commands` 2.3.4, TypeScript 7.0.2 and Vite 8.4.1;
  `tsconfig.json` sets no `jsx` and includes `src` and `plugins`. npm's newest today are the trial's: `react` and
  `react-dom` 19.3.1, `react-aria-components` 1.23.0, `@types/react` 19.3.3, `@types/react-dom` 19.3.0.
- Measured on a scratch package: the three add 16 bundled packages, eight Apache-2.0, seven MIT and `tslib`
  under 0BSD, all on `web/licences/index.json`'s list; each ships its licence file but `client-only`, whose text
  is React's repository's. `build.mjs:licences` refuses a package with no text under `texts`. `npm install` took 6 s.
  (Corrected at item 1: in `web/` they add 18, nine MIT, as `@types/react`, a peer of `@react-types/shared`,
  and its `csstype` are installed and `npm ls --omit=dev` lists them.)
- React Aria Components 1.23.0 exports `Tree`, `Table`, `Dialog`, `Modal`, `Menu`, `Tabs`, `Toolbar`,
  `NumberField`, `Select`, `Switch`, `SearchField`, `Autocomplete`, `FieldError`, `Form` and `UNSTABLE_Toast`.
- Measured: `@biomejs/biome` 2.6.10 installs two packages, checks the 16 source files in 13 ms and, at a line
  width of 120, reports five errors, each a format or an import order it fixes.
- `justfile:web` runs `npm ci` and `npm run build` in `web/`, then in `examples/plugin/`; `gate.sh` and CI's
  `tier1` shard run it.

**D4.**

- `gui/workbench/app.py:install(app, project, events)` binds `bench.project` once: every `Context` carries that
  project. `register_own` registers a folder of `static/plugins/` with no reads or writes, skips a name
  registered under `PACKAGE`, and refuses an installed plugin of an own name. `listing` gives a plugin without
  its module an `error`, which the page shows as refused.
- `gui/web/server.py:build_app` builds no `Shell` where `rebuilt`; `Workbench` (`states.py`) is frozen and holds
  `project`, `refusal` and `queue`. Nothing pumps the queue there: today `pages.py:install` does, on NiceGUI's
  timer, setting `queue.limit` from `solves_at_once`.
- Free of NiceGUI: `gui/web/settings.py`, `theme.py`, `commands.py`, `queue.py`, `numbers.py`, `glossary.py`,
  `states.py`. `frame.py:listed_changes` is in a NiceGUI module; it calls `Project.changes` alone.
- `api/project`: `Project.items`, `problems`, `changes`, `reset`, `import_case`, `export`, `window`;
  `core/paths.py:recent_projects`, `remember_project`. `frame.py:switch` builds a new `Workbench` with the same
  queue, remembers the project and calls `cap_store`.
- `Queue.log` is a list of strings with no time and no entry (REV-275's point 3).
- `events.py:Events.publish` puts on `asyncio` queues, so it runs on the server's loop.
- `tests/tier1/test_layering.py` measures subpackages: `gui/workbench` importing `gui/web` adds no row, and
  `gui/web/server.py` alone imports both ways.

**D5.**

- `io/project.py:ProjectFile` forbids extra keys; `read_project` refuses any schema but `PROJECT_SCHEMA`,
  `nanopnp/project/v0.6`, which no test or example names. `layout` maps a suite to `SuiteLayout`, four numbers.
  `api/project/window.py:ProjectWindow` writes the file at each save.
- `@lumino/widgets` 2.11.0: `DockPanel.saveLayout()` returns `{main: AreaConfig}`, a tree of tab areas
  (`widgets`, `currentIndex`) and split areas (`orientation`, `children`, `sizes`), which `restoreLayout` takes.
- `web/src/platform/state.ts` keeps `layout` under `nanopnp/workbench/v0` and nothing writes it;
  `workspace.ts` neither saves nor restores, and has no split, move or resize.

**D6.**

- `settings.py:SETTINGS` declares 15 settings; `theme`, `density`, `spacing`, `reduced_motion` and `keys` are
  the user's. `docs/design/tokens.css` keys on `data-theme`, `data-density`, `data-spacing` and `data-motion` of
  the root. `state.ts` keeps a theme of its own for the tab.
- `keys` is `dict[str, str]`; `commands.py:bindings` reads only the ids of its own `COMMANDS`, so the rebuilt
  ids, which hold a colon, pass today's shell unread. `BROWSER_KEPT` lists the chords a page never receives.
- `web/src/platform/commands.ts:register` refuses an id that does not start with its owner's name, and a bare
  key outside a view.

**D7.**

- `workbench-api.d.ts`: `ViewProperty` is a number with `set`; `ViewHandle.properties()` returns a list of
  them; `state.theme()` and `on("theme")` exist. `examples/plugin/src/workbench-api.d.ts` is a copy, which
  VER-101 (h) compares by bytes.
- `gui/web/tools.py:Field` and `FIELDS`, the labels and kinds of the case's values, are in a NiceGUI module;
  Study's *More values* (`study_tools.py:more_values`) types any other path as text.

**D8.**

- `cli/workbench.py:_gui` passes `rebuilt=args.next`; `server.py:main` has `--next` too. `tests/tier1/
  test_gui_screens.py:_start` starts `MODULE` or `CLI` with no flag; `test_gui_plugins.py` and
  `test_gui_workbench.py` pass `--next`. `app.py:require_built` names `uv run just web`.
- `cli/reference.py` writes the command reference from the parser.

**D9.**

- The repository is public. Its newest release with a wheel is `v0.8.0-alpha.8`, of 3 December; `releases/latest`
  is `v0.7.0`.
  `v0.8.0` and `v0.9.0-alpha.1`, WP8.03's merge, are tagged and unreleased: the last twelve runs of
  `release.yml`, 3 to 6 December, failed in the full matrix, on macOS by REV-p752-1's timeout.
- A release's wheel is `nanopnp-<version>-py3-none-any.whl`, `0.9.0a2` for `v0.9.0-alpha.2`. No address names
  the newest pre-release. uv installs a direct reference, `name[extras] @ <address>`.
- The install is written in `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md`;
  `docs/guide/index.md` is the guide's first page. (Corrected at `4a619ca`: the draft named `docs/index.md`.)
- `.github/scripts/next_tag.sh <commit>` prints the tag a commit earns: the next alpha where the changes since
  the last tag add `changelog.d/wp<n>.md`, none for a plan's merge.

**D10.**

- VER-78 names `nanopnp gui --state`; `test_gui_screens.py` has `_launch`, `_start`, `_stop` and `BROWSER_ARGS`.
  The next free identifier is VER-102.
- The states `empty`, `charged-tube`, `uncharged` and `refused` boot the rebuilt server as today's
  (`server.py:_boot`); `empty` has no project.

### Implementation details

**The tree.**

```text
web/src/main.tsx  (replaces main.ts)   web/biome.json
web/src/frame/App.tsx  TitleBar.tsx  ActivityBar.tsx  Rail.tsx  Properties.tsx  BottomPanel.tsx
web/src/frame/Form.tsx  Palette.tsx  Settings.tsx  Dialogs.tsx  Help.tsx  store.ts  commands.ts  frame.css
web/src/platform/dock.ts  keys.ts      (workspace.ts, state.ts, commands.ts, workbench.ts change)
src/nanopnp/gui/workbench/frame.py  opened.py
tests/tier1/test_gui_frame.py
.claude/scripts/gui/render_workbench.py  frame.states.json  boards/
docs/design/audit/wp8.04.json  wp8.04-criteria.md
```

**The server** (item 2). `opened.py:Opened` holds the `Workbench`; `install(app, opened, events)` builds each
`Context` from it. `frame.py:register(opened, events)` registers `WorkbenchPlugin("frame", package=PACKAGE,
module="")`, and `listing` leaves out an own plugin whose `module` is empty. Each read returns a Pydantic model's
JSON:

| Read | Answer |
|---|---|
| `project` | `{name, root, items: {<kind>: [{name, changed, refused}]}, current, recent}`; `name` null with none |
| `problems`, `changes` | `Project.problems()` with the boot's refusal; `listed_changes`, each value and default shown by `numbers.shown` with its unit |
| `queue`, `log` | The entries with status, progress and suite, and the status line; the lines since `after`, each with its time and entry |
| `settings`, `workspace`, `glossary`, `folders` | The declared list with each value and its source; the saved workspace; the terms; a folder's folders, for the dialogs |

Writes: `setting {id, value, scope}`, `workspace`, `open-project`, `new-project`, `import-case`, `export`,
`reset {item, path}`, `open-item`, `drop {entry}`, `quit`. Topics: `frame:project`, `frame:queue`, `frame:log`,
`frame:problems`, `frame:changes`, `frame:settings`. The pump, a task of `build_app`'s lifespan, ticks the queue
every 0.25 s and publishes when `Queue.moved` moves. `Queue.say` also keeps `(time, entry, text)`.

**The project file** (item 2). `Workspace`: `frame: {rail_px, bottom_px, properties_px, rail_folded,
bottom_folded, bottom_tab}` and `dock`, null or a tree of `{tabs: [view id], current}` and `{split: "horizontal"
| "vertical", children, sizes}`. `read_project` reads `v0.6` as `v0.9` with no `workspace`.

> **Outcome — one dock per suite (WB-13; REV-8.04-1's point 1).** `Workspace` is `{frame, suite, dock}`: `suite` the
> one shown, `dock` a tree per suite id, a suite with no view absent. A suite switch keeps the shown suite's tree and
> lays out the next one's, its views unparented and never mounted again; a suite shown the first time lays out its
> default views (WB-71); *Reset the layout* resets the shown suite's alone.

**The interface** (items 2 and 3).

```ts
export interface Field { id: string; label: string; kind: "number" | "text" | "choice" | "toggle";
  value: number | string | boolean; unit?: string; choices?: { value: string; label: string }[];
  default?: number | string | boolean; changed?: "value" | "override"; refusal?: string | null;
  help?: string; step?: number; digits?: number;
  set(value: number | string | boolean): void | Promise<void>; reset?(): void | Promise<void> }
export interface Form { sections: { title?: string; fields: Field[] }[] }
export interface Tool { id: string; suite: Suite; title: string; pane(): Form; views?: string[] }
```

`ViewHandle.properties()` returns a `Form`; a `set` that rejects with `{refusal}` shows it at the field.
`WorkbenchApi` gains `tools: { register(tool: Tool): void }` and `notify(text, link?: { label, command, args })`.
The host's commands are owned by `app` and `workspace`. The page sets `data-ready` on its body with
`window.__nanopnp.ready`.

**The boards** (item 5). Three whole layouts, live: A the trial's carried forward, with tree, properties and
views side by side (REV-273's point 3); B the properties at the right, the views between; C one side bar,
which shows the tree or the properties. One board each: the settings, the palette, the changed list, the bottom panel,
the dialogs, the help page, the start with no project, a suite not yet moved. `boards/` is a plugin of plain JavaScript, installed as a fixture distribution: a
tool list and two stand-in views, each a picture of `docs/design/trial/map-renders/` with a `Form`.
`render_workbench.py` starts the default server in each state, writes `shoot.cjs`'s manifest and runs it;
`/np-gui render workbench` names it.

**The glossary** (item 8; D14). `GLOSSARY` becomes a tuple of `Term(id, name, meaning)`, the id the name's slug;
the `glossary` read returns them. `generate.py` replaces the line `<!-- glossary: nanopnp.gui.web.glossary -->` in
its copy of `docs/design/workbench.md` with the table, and the source's table goes. `web/src/frame/Term.tsx`
draws `<Term id>` as the term with a dotted underline and opens *Help › Glossary* at it; the help page's glossary
lists every term. The marked words are the frame's: the settings' descriptions, the dialogs', the start page's,
the problems' and the help's. `test_gui_frame.py` collects the ids of the page's `[data-term]` in each state and
asserts each in `GLOSSARY`.

> **Outcome — the glossary as built.** `Term(name, meaning, sources)`, its `id` the name's slug, a property; the
> sources, the design table's parenthesised rulings, are rendered in the design document alone. The design document
> is copied to `_generated/design/workbench.md` with the table at its pointer, and the source is excluded from the
> site. A setting names its description's terms (`Setting.terms`, refused at `register` where unlisted), and a
> `Field` its help's (`Field.terms`); `WorkbenchApi.term(id, text?)` gives a plugin's view its marker. *Help ›
> Glossary* is `app:glossary`. VER-102 gains (h).

**The background server** (item 10; D13). `gui/web/background.py` keeps the record and starts and stops the server;
`cli/workbench.py` and `server.py:serve(detached=)` use it.

> **Outcome — the background server as built.** `nanopnp gui --detach` starts the command line's own entry, `gui
> --no-browser` with the project, `--state`, `--port` and `--classic` as given, in a session of its own (a detached
> process on Windows), with `NANOPNP_GUI_DETACHED` set and its output in `gui-server.log`; the server writes
> `gui-server.json` (`url`, `port`, `token`, `pid`, `log`) as it binds, both files mode 600, and the command returns
> once the log's ready line names the record's address. A server is found by its health answering the record's token;
> a record that does not answer is dropped once its process has ended ([the review](../../code_reviews/wp8.04.md),
> finding 4). `nanopnp gui` prints a found server's ready line and opens it; with a
> project, `--state`, `--port`, `--dev` or `--classic` it refuses, naming `--stop`. `--stop` posts `/api/stop`, a
> route of every server behind the guard, which ends serving as an interrupt does, and waits up to 30 s for the
> process to end, then ends it. The server removes its record after its lifespan has stopped its runs, before a
> SIGTERM's re-raise. *Quit* in a detached server's page stops it as `--stop` does (ADR-004's NOTE amended), and its
> dialog says that closing the tab leaves the server and its runs going. `test_gui_detach.py` serves today's
> workbench, as the nightly legs on macOS and Windows build no front end; the lifetime is the same for either.

> **Outcome — the measures (item 12; D10).** `frame.states.json` holds the frame's 24 states, their five servers,
> the dock's state and K3's 19 actions by keys alone; `render_workbench.py` takes its boards from it, and with `--kit`
> starts the servers and runs `kit.cjs --phase frame`. K1, K2, K3 and K11 hold ([the record](../../design/audit/wp8.04.json)),
> after six faults fixed: the palette is an `Autocomplete` whose Enter runs the first match, the palette and the
> settings open with their own search, the Open project and Export dialogs focus a control, the changed values'
> name starts with its text, the palette scrolls whole, and a glossary marker is a 24 px target.
> `np-reviewer`'s walk of K4 ([the walk](../../design/audit/wp8.04-criteria.md)) found ten faults and fixed six; after
> it, Tab follows a split dock's layout, a tab and a tree row act on the release, and a reset asks first
> (REV-8.04-2, REV-8.04-3, REV-8.04-5). It missed on 1.4.10 alone, the frame at 320 px (REV-8.04-4); the author ruled
> that the frame stacks below 960 px (RUL-8.04-5, WB-73), and with the stacked frame K4 is met, 40 pass and 15 not
> applicable. Measured again after the fixes and the stacked frame: K1 0 of 48 runs, K2 0 of 96, K3 and K11 met.

> **Outcome — the review items checked against the build (item 14; D11).** Three parts of what D11 closes were not
> built: the log's filter by entry and the folded status line's running stage (REV-275's point 3), and a notice on
> screen (its point 5's toast; D7's `notify`, which the page kept and showed nowhere). Item 14 builds them: the log
> filters by entry and numbers each entry's lines, the queue numbers its entries, the folded line carries the running
> entry's stage and rung, and `web/src/frame/Notices.tsx` shows each notice with its link and keeps it in the log.
> `frame.states.json` gains the state `notice`, 25 states. K1 and K2 over `queue`, `log` and `notice`: 0 of 6 and 0 of
> 12 runs failing, after the notices' live region moved off their list (axe's `listitem`); the final render, 100 shots
> in both themes at 1440 and 2560 wide, no page error and no finding.

> **Outcome — the review.** `np-reviewer` fixed the hunt's ten findings and two of its own in `2d73e4b8` (Quit
> through the guard's exit, the log's overlapping reads, the recorded chords, the record kept while the server lives,
> a workspace save refused for another project) and left three doubts, REV-8.04-6 to REV-8.04-8; its report is
> `docs/code_reviews/wp8.04.md`. **Measured cost** (`/np-carry`, the package so far): 1 session, 31 sub-agents, 10.3
> agent hours, 14 touches; claude-fable-5-2 0.13 M out, 22 M cached, claude-haiku-5-5 0.05 M out, 10 M cached,
> claude-opus-5-5 1.26 M out, 253 M cached, claude-sonnet-5-5 0.04 M out, 3 M cached; the estimate was 8 to 14 agent
> hours and about 11 touches.

**The install pages** (item 13). `README.md`'s *Installation*, `docs/getting-started.md`'s *Install* and
`docs/guide/workbench.md`'s *Install* open with the release's route:

```console
uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/<tag>/nanopnp-<version>-py3-none-any.whl"
```

`<tag>` is what `.github/scripts/next_tag.sh HEAD` prints once `changelog.d/wp8.04.md` is committed,
`v0.9.0-alpha.2` where no package merges first, and `<version>` its PEP 440 form, `0.9.0a2`; the ship runs it
again after its last rebase and corrects the three pages. One sentence follows: where that release's page lists
no wheel, install from the source. The source route stays as each page has it: a clone adds `uv run just web`
after `uv sync --all-extras`, naming Node 22.12, and an install by `git+https` says that its workbench opens with
`--classic` alone. `docs/guide/index.md` says that the default holds the frame alone
and that `nanopnp gui --classic` opens today's six suites.

### Work items

- [x] 1. The kit: the pins, their licence texts, `jsx`, Biome and its fixes (D3);
  done when `uv run just web` and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 2. The seam: the interface, the project file, `opened.py`, `frame.py`, the pump (D4 to D7); done when `tests/tier1/test_gui_workbench.py` and
  `tests/tier1/test_project.py` pass. **Executor:** main
- [x] 3. The host's frame, first cut: `web/src/frame/`, the workspace, the form, the keys, `about` and the
  example on `Form` (D3, D5 to D7); done when `tests/tier1/test_gui_frame.py`'s K5
  and K6 and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The boards, rendered, reviewed and published with their page to try (D2); done when the digest is published. **Executor:** main
- [x] 6. Compaction checkpoint; the round: the verdicts collected, the questions asked (D2); done when each pick
  has its verdict and each question its answer. **Executor:** main
- [x] 7. The rulings recorded: the WB rows, the design document, the record, REV-273 (D2, D11); done when `uv run just docs` passes. **Executor:** main
- [x] 8. The frame as ruled, the layouts not chosen removed, each board's screen built, the glossary's one list and its
  markers (D2, D6, D11, D14); done when `tests/tier1/test_gui_frame.py` passes. **Executor:** main
- [x] 9. The default: `cli/workbench.py`, `server.py`, `--classic` in today's tests and scripts, `--next` dropped
  from `test_gui_frame.py`, `test_gui_plugins.py` and `test_gui_workbench.py` (D8); done
  when `tests/tier1/test_gui_screens.py`, `test_gui_workbench.py` and `test_gui_plugins.py` pass.
  **Executor:** main
- [x] 10. The background server (D13): `nanopnp gui --detach`, the server `nanopnp gui` finds, `--stop`, *Quit* in
  its page, and the forwarded port's `Host`; done when `tests/tier1/test_gui_detach.py` passes. **Executor:** main
- [x] 11. Compaction checkpoint. **Executor:** main
- [x] 12. The measures: `kit.cjs` over `frame.states.json`, each fault fixed, K4's walk (D10); done when
  `docs/design/audit/wp8.04.json` holds K1 to K3 and K11. **Executor:** main, the walk `np-reviewer`
- [x] 13. The pages (*The install pages*): `README.md`, `docs/getting-started.md`, `docs/guide/workbench.md` with the
  background server's use from another computer (D13), `docs/guide/index.md`, `docs/guide/plugins.md` and
  `examples/plugin/` (D7, D9, D13); done when `uv run just docs` passes. **Executor:** main
- [x] 14. The records: the changelog with each break, a knowledge note, the review items, the final render's
  digest; done when the land's push gate passes. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance | Command |
|---|---|---|---|---|---|
| `tests/tier1/test_gui_frame.py` | 1 | VER-102, new | As VER-102 states, (a) to (g), each a separate assertion: the four states load the frame; K5 and K6 in `charged-tube`, the boxes within 0 px; the refusal listed; the theme and a rebound chord held; the server's contract; each glossary marker names a listed term (D14). Each state served by `test_gui_screens.py:_start("--state", <state>, entry=CLI, config=<tmp>)`, the browser by `_launch`, the skip by `test_gui_workbench.py:require_front_end` | Exact; K6's 0 px from the trial's report | `uv run pytest tests/tier1/test_gui_frame.py` |
| `tests/tier1/test_project.py` | 1 | None: FR-32's file | A `v0.6` project file reads, and is written as `v0.9` with its `workspace`: a project imported into `tmp_path`, its file's `schema` set back to `v0.6`, read by `io/project.py:read_project` and written by `write_project` | Exact | `uv run pytest tests/tier1/test_project.py` |
| `tests/tier1/test_gui_detach.py`, new | 1 | None: ADR-004's NOTE on the background server, a core mechanism | `nanopnp gui --detach --no-browser` with `NANOPNP_CONFIG` in `tmp_path` returns, its server answers at the address its file names and at `localhost:<port>`, the `Host` an `ssh -L` forward presents; a second `nanopnp gui --no-browser` opens that address and starts no server; `nanopnp gui --stop` ends it, removes the file and leaves no child process; a file whose process is gone is dropped | Exact | `uv run pytest tests/tier1/test_gui_detach.py` |

### Out of scope

- The shared views: WP8.05. A suite's tools and the case's fields (`tools.py:FIELDS`): its move, from WP8.06.
  *More values*: WP8.10.
- REV-273's point 1, every run in Data, and a bottom panel's tab of a plugin's own (WB-59): WP8.12.
- A setting a plugin declares: the first plugin that needs one. Today's shell and its `layout`: WP8.13.
- The release runs that fail (REV-p752-1): a chore, on the author's word.
- A login, a relay or a listening interface beyond the loopback of the workbench's own, or several people on one
  server: not built (RUL-8.04-4). Another computer reaches the server through the user's own SSH (D13).

### Open questions

None: the author ruled D2 and D9.
