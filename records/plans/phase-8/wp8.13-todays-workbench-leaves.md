# WP8.13 — Today's workbench leaves

**Status: delivered, 16 December 2026.** Drafted at `f8714cb` on 16 December 2026 and finished at `d713a22` by Opus 5.5 at
`xhigh`, its review fixed at `d682144` by Opus 5.5 at high, both the author's choice. Lanes: serial (D8). Inherits the
Phase 8 plan's WP8.13 entry, [WP8.04's `--classic`](wp8.04-the-frame.md), [WP8.11's
comparisons](wp8.11-the-results-file.md) and [WP8.12's tree of results](wp8.12-the-tree-of-results.md).

**Delivered.** Today's workbench is gone: `nanopnp gui` opens the rebuilt one alone and refuses `--classic`;
NiceGUI leaves the `gui` extra, and uPlot, NGSolve's `webgui`, `post/scenes.py` and the comparison item go with it,
while Mol* and KaTeX ship once from `web/vendor/` (D4; ADR-004, §2.6 and §5.1 amended). Each of [the
list](what-todays-workbench-does.md)'s 52 lines is held by a symbol or a test, waits for WP8.27, or leaves by ruling;
About's licence line, *Modified only* and a suite's message that its plugin did not load are restored (VER-102 (w)).
Settings gains a user's own colour themes (RUL-8.13-1; VER-102 (x)) and *The store* with its two clean-ups
(RUL-8.13-2; VER-102 (y)). The project file's `layout` is dropped as it is read (§5.3.5; VER-111 (a)), the self-test
compares the built front end by its bytes (VER-43), VER-78 is restated over every tool row of four states, and VER-44
and VER-109 (b) are amended. The measures are in [the audit](../../design/audit/wp8.13.json); round 4's marks are acted
on ([the record](../../design/reviews/2026-12-16-frame.md)), REV-8.13-1 holding the other number boxes, and two
general rules go to a follow-up chore.

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Today's workbench, which the classic flag opens, is removed, leaving the new one.
The plan lists the 52 things today's workbench does: 44 are in the new one already, one waits for a later step, and
three small gaps are filled here: the licence line in About, a filter showing only the settings you changed, and a
clear message where a suite's plugin failed to load. As you ruled, Settings also gains the two things only today's
workbench had: colour themes of your own, and the store's size with its two clean-up buttons. The guide loses its
classic chapter and gains pictures of the new workbench.

**Cost.** About three to four sessions, 10 to 16 agent hours, and three touches: this plan's merge, the digest of the
new Settings and the package's merge. The installed package shrinks by about 7 MB and no longer installs the
old shell's toolkit.

**What could go wrong.** A feature nobody listed could go with the old screens: the first step confirms each line
again, and one found missing comes to you before anything is removed. An install from source without Node has no
workbench; a release's package carries it built. *Remove every result* deletes stored solves, computed again when
next needed, so it always asks first. A theme you make is not checked for contrast, as you ruled.

**Your call.** Merge this plan to approve it, or name the decision to change. *Recommendation:* merge; both choices
are ruled.

## Execution brief

**Scope.** The Phase 8 plan's WP8.13 entry, as RUL-8.13-1 and RUL-8.13-2 widen it, and [the
list](what-todays-workbench-does.md). **Depends on** nothing unmerged. **Pointers:** VER-78, VER-43, VER-44,
VER-88, VER-102, VER-109, VER-111; FR-34; QR-16; ADR-004 and its NOTEs; §2.6; §5.1; §5.3.2's NOTE; §5.3.5; RUL-P8.3-1,
RUL-P8.3-3, RUL-8.11-1, RUL-8.22-2, RUL-p827-4; §8.2.33 AI1; §8.2.38 AN5; criterion 3. **Amended with the plan:** the
record `specification/history/wp8.13-todays-workbench-leaves.md`; the Phase 8 plan's WP8.13 entry. **To amend with the
build:** each item's clauses.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The list | [The list](what-todays-workbench-does.md): 52 lines, 44 present, one WP8.27's, two leaving by ruling, two kept by the author (D2, D3), three restored: *About*'s licence line, *Modified only* and a suite's message that its plugin did not load. Item 1 confirms each present line by its symbol or test; one found absent goes to the author before any removal | Criterion 3; RUL-P8.3-1; FR-34 binds line 19; decided by the plan |
| D2. A user's own colour themes | *Theme* lists the user's themes beside system, light and dark; *Duplicate this theme* copies a shipped one and chooses the copy; a user's theme is edited colour by colour; a chosen one colours the page and its views through the page's theme, and one that no longer loads follows the system. Served from `gui/web/theme.py` | Ruled by the author (RUL-8.13-1) |
| D3. The store in Settings | *The store* ends Settings' *Runs*: its size and what the project keeps; *Remove the unused results…* and *Remove every result…*, each asking first whatever the confirmations setting, making no history step | RUL-8.22-2; ruled by the author (RUL-8.13-2) |
| D4. What leaves | Every module, asset, route and script only today's shell uses (item 9), `webgui` and `post/scenes.py` with them; `--classic`, then refused by the parser; NiceGUI from the `gui` extra, `uvicorn[standard]` named so the server's stack stays. Mol* and KaTeX move to `web/vendor/`, so the wheel carries them once. The view-models stay in `gui/web/`. The guide's classic sections go, its pictures retaken on the rebuilt workbench | RUL-P8.3-1; ADR-004's packaging NOTE; moving the view-models gives a user nothing before the re-plan (RUL-P8.4-13); decided by the plan |
| D5. The project's files | The project file's `layout`, today's per-suite sizes, is dropped as `read_project` and the history read it, and never written; the schema stays `nanopnp/project/v0.9`. A project's `comparisons/` is still indexed, exported as it is, listed in the problems and moved at the first read of its results; `states.py:legacy_comparison` writes one as an earlier release did, for the state `solved` and VER-109's tests | RUL-8.11-1; the project file may change until v1.0 (F4); decided by the plan |
| D6. The self-test | Its server child serves the rebuilt workbench, state `empty`; the self-test compares what it serves with the installed built files by their bytes, as the payload `workbench`; NGSolve meshes the square and draws no `webgui` scene. Unbuilt, it fails naming `uv run just web`; each CI leg running it builds first | ADR-004's packaging NOTE; VER-43; RSK-13; decided by the plan |
| D7. Verification | VER-78 restated: every tool row of each state drawn with no error and no request off the origin, in files of one or two states; the server's contract, its tests moved. Today's (b) goes; (i) to (o), except (l), are VER-102's and VER-112's. VER-43 and VER-44 restated; VER-102 gains (w) to (y). The package ends with the digest of D1 to D3 | Criterion 3; RUL-p827-4; §8.4.4; decided by the plan |
| D8. Lanes | Serial | Ruled by the author (RUL-p722-1) |


### Grounding

Facts at `f8714cb`, read again at `d713a22`, which changes no code.

**D1.**

- The list's lines were checked against `gui/web/*_tools.py`, `gui/web/frame.py` and `gui/web/settings_page.py` (each
  control's label and `data-control`) and `gui/workbench/suites/*.py`, `web/src/frame/*.tsx` and `web/plugins/*`;
  every label of today's tools that the rebuilt code lacks is reworded there or is a line of the list.
- `web/src/frame/Help.tsx:About` shows the version, one line on the model and *Show the plugins*;
  `gui/web/frame.py:_Frame.dialogs` adds "Open source under the BSD 3-Clause licence."
- `web/src/frame/Settings.tsx` searches, lists sections, offers `ScopeChoice` and marks a setting whose `source` is not
  `default`; it has no filter. FR-34: "every tool pane and the settings filtering to the values so set".
- `web/src/frame/ViewArea.tsx:NotMoved` shows where `toolbox.of(suite).length === 0`, naming `CLASSIC`; every suite
  registers tools, so it shows only where a plugin failed. `frame.states.json`'s state `not-moved` opens Meso, moved.

**D2.**

- `gui/web/theme.py`: `Theme` (`nanopnp/workbench-theme/v0.6`: `name`, `base`, `colours`), `shipped` (light and dark,
  read from `assets.py:TOKENS`, 53 colour tokens), `user_themes` (`<config>/themes/*.yaml`), `load`, `save` (refuses a
  shipped name, a token the light theme lacks or a value not `#rrggbb`), `duplicate` (`<name>-copy`), `css` (a rule on
  `:root[data-user-theme=…][data-theme]`); `dark`, `appearance` and `script_json` serve NiceGUI. Only `gui/web/frame.py`
  and `settings_page.py` call it; `settings_page.py:COLOUR_NAMES` titles the tokens.
- The `theme` setting takes any name of 1 to 64 characters, its choices system, light and dark;
  `FrameSide.listed_settings` sends each setting's `choices` from `settings.SETTINGS`; `FrameSide.setting` writes the
  user's file and names `frame:settings`, on which `web/src/frame/store.ts:start` reads `settings` again.
  `web/src/main.tsx:applySettings` calls `platform/state.ts:setTheme`, which sets `data-theme` for light or dark and
  follows the system for any other name. `setTheme` keeps `theme` and `chosenTheme` and emits `theme` when light or
  dark changes, on which the plot, map, revolved, molecule and study-graph views redraw; the
  `prefers-color-scheme` listener calls `setTheme(chosenTheme)`. `theme.load` returns None for a name neither shipped
  nor a valid file in `<config>/themes/`.
- The form's field kinds are `number`, `text`, `choice`, `toggle` and `file`; React Aria Components 1.23.0, pinned,
  has `ColorField` (a hex value, `onChange` with a `Color`) and `ColorSwatch` (verified with Context7).
- `gui/workbench/frame.py:FrameSide.reads` and `writes` name the frame's reads and writes; `UNRECORDED` lists the
  writes no history records, `(frame, export)` and `(frame, quit)`. A write that changes no file the history tracks
  makes no step.

**D3.**

- `api/project/storage.py:ProjectStorage.usage(holding)` returns the store's size and the part the project keeps;
  `clean(everything=…, holding=…)` returns the entries removed. `gui/workbench/opened.py:Opened.bench.held` holds the
  walk's digests, which today's `settings_page.py:_store_block` passes as `holding`; `size_text` formats its sizes.
  `usage` calls `kept`, which resolves and key-walks every model. `validation/errors.py:BUILTIN_RAISES` lists
  `gui/web/settings_page.py:size_text: AssertionError`; VER-88's test refuses an unlisted raise and a stale row.
- `cli/workbench.py:_store_prune` removes only what an older release wrote (§8.2.33 AI14); the unused clean-up has no
  command of its own.

**D4.**

- NiceGUI is imported by `gui/web/`'s `analysis_tools`, `chart_view`, `continuum_tools`, `frame`, `meso_tools`,
  `pages`, `palette`, `physics_tools`, `settings_page`, `study_tools` and `tools`, and by no module of
  `gui/workbench/`. Only these import `shell.py`, `commands.py` and `assets.py`, beside `server.py`'s `classic` path.
- `gui/workbench/suites/*`, and the kept `gui/web/` modules `builds`, `study`, `physics` and `fields`, import from
  `gui/web/screens.py` only `SUITES`, `Tool` and `CORRECTED`, as do `test_gui_physics_side.py` and
  `test_physics_model.py`; `SUITES`' Analysis tools, `explorer` and `compare`, are today's alone (the rebuilt Analysis
  serves its own). `SCREENS`, `FRAME_CONTROLS`, `GROUPS`, `Screen`, `VIEWS`, `TOOL_SUITES`, `field_control`, `place`,
  `screen`, `tool_controls`, `tool_for`, `tool_view` and `STAGE_RUNNING` serve today's shell and its tests.
- `gui/render.py`: `RenderRequest`, `render`, `FieldsRequest`, `render_fields`, `host_document`, `host_page` and the
  `RENDERER_*` constants serve today's Analysis; `ChargeRequest`, `render_charge_elements`, `RenderProcess` and
  `RenderFailed` serve `gui/web/meso.py:start_render` and the rebuilt Meso. `post/scenes.py` is imported by `render.py`
  and `tests/tier1/test_scenes.py` alone, and named by no clause.
- `server.py:build_app(classic=…)`, `_serve_dev`, `serve`, `main` and `cli/workbench.py:_gui` carry `classic`;
  `gui/workbench/app.py:require_built`'s message names `--classic`; `_gui` requires `nicegui` beside `fastapi` and
  `uvicorn`.
- `uv.lock`: `nicegui` brings `uvicorn[standard]` (`watchfiles`, which `_serve_dev`'s `reload_excludes` needs),
  `python-multipart`, `jinja2`, `aiohttp` and others, none imported by `src/` or `tests/`.
  `io/manifest.py:DISTRIBUTIONS` lists `nicegui`.
- Mol* and KaTeX lie in `gui/web/assets/` (5.2 MB and 608 kB), copied into the built files by
  `web/plugins/views/plugin.json`'s `copy` and `web/build.mjs`; the wheel takes all of `src/nanopnp`, so carries them
  twice. `pyproject.toml` force-includes `docs/design/tokens.css` as `nanopnp/gui/web/assets/tokens.css` for
  `assets.py:TOKENS`. `test_gui_screens.py:test_con09_the_vendored_libraries_are_unmodified` checks each against its
  `NOTICE.md`.
- `web/biome.json` includes `**` under `web/`, which `just web` checks by `biome ci`; `.gitattributes` marks `-text`
  `src/nanopnp/gui/web/assets/{molstar,katex,uplot}/**`, `gui/assets/webgui/**` and `third_party/**`.
- `.claude/scripts/gui/kit.cjs` takes `VIEWPORT` from `redraw.cjs`, and `frames.cjs`, which `kit.cjs` requires,
  `percentile`, `summary`, `gpuOf` and `VIEWPORT`; `colab.sh` packs both; `redraw.cjs` starts `--classic` and
  fetches `pages.py`'s routes. `shoot.cjs --self-check` draws a `webgui` scene through `render.py:host_document`,
  read by its `window.__nanopnp_viewer` flag. `render_shell.py` serves `--classic`; `np-gui/render.md` documents both.
- `docs/guide/workbench.md` holds *Classic workbench suites*, with six pictures of today's shell, and *Known
  limitations of the classic workbench*; `README.md`, `docs/getting-started.md`, `docs/guide/index.md`,
  `docs/guide/python.md` and `CONTRIBUTING.md` name `--classic` or the classic workbench.

**D5.**

- `io/project.py:ProjectFile` is `extra="forbid"`; its `layout` is read and written by
  `api/project/window.py:ProjectWindow.layout` and `save_layout`, called by `gui/web/frame.py` alone; `write_project`
  writes `layout: {}`. A file holding `layout` is refused unless the key is dropped before `model_validate`, which
  `read_project` and `gui/workbench/history.py:History._set` call, the latter on `_keys`' raw YAML; `WINDOW_KEYS` lists
  `layout`.
- `io/project.py`: `ITEM_KINDS` holds `comparison`, `FOLDERS["comparison"]` is `comparisons`, `library.comparisons`
  indexes them; `api/project/problems.py:_comparison_problems`, `transfer.py:_export_plan` and
  `results.py:ProjectResults._move_comparisons` read them. `Project.reload` reads the project file again.
- `ProjectRuns.new_comparison`, `comparison`, `set_comparison` and `_write_comparison` are called by
  `gui/web/analysis_tools.py`, `gui/web/analysis.py:AnalysisModel.comparison`, `gui/web/states.py:_solve` (the state's
  `tube-bias`), `test_project_results.py` (six calls) and `render_shell.py`; `_run_name` stores a run's folder
  relative to the project.

**D6.**

- `gui/web/selftest.py:_exercise_renderer` starts `-m nanopnp.gui.web.server --no-browser --classic --state empty`,
  reads `/api/health` for the cookie, then `render.py:RENDERER_URL`, compared with `assets/webgui/webgui.js`;
  `_exercise_mesh` draws through `ngsolve.webgui.Draw(...).GetData()`. `PAYLOADS` names `ngsolve.webgui`;
  `test_gui_selftest.py` tests each payload and `THIRD-PARTY-LICENSES.md`'s row for it.
- `gui/workbench/app.py:install` serves `/plugins/{name}/{path}` from `static/plugins/`; `build.mjs` writes each
  plugin's `index.js` there and copies Mol* to `static/plugins/views/molstar/molstar.js`; `app.built` says whether
  `static/index.html` exists.
- `nanopnp gui --selftest` runs after `uv run just web` in `ci.yml`'s `tests` job, and unbuilt in
  `.github/actions/tier12/action.yml` (`platforms`, `full-matrix`) and the `nightly` job, both after Tier 1, whose
  `test_ver43_the_whole_selftest_passes` runs it whole.

**D7.**

- `tests/tier1/test_gui_screens.py` holds 19 VER-78 tests, all `--classic`: (a) and (b) over `screens.SCREENS`, the
  frame's (i) to (n), Analysis's (o), and four server tests with no browser (the contract, the JSON ready line, the
  reloading server, the solves cancelled), with `_start`, `_launched`, `_stop`, `_status` and `_outside_address`.
  `gui_views.py`, `test_gui_frame.py`, `test_gui_plugins.py` and `test_gui_workbench.py` import from it `CLI`, `_start`,
  `_stop` and some of `_launch`, `_status` and `STOP_WITHIN_S`; `gui_physics.served` reaches them through `gui_views`.
- `--classic` also starts `test_cli.py:test_ver78_nanopnp_gui_opens_or_creates_a_project` and three places of
  `test_gui_detach.py`; `test_gui_settings.py` (VER-78 (l)) asserts a palette command per setting from
  `commands.py:setting_commands`, which VER-102 (r)'s palette search replaces.
- Rebuilt tests serve a state by `tests/tier1/gui_physics.py:served`; the tree's rows are `.np-Row[data-item]` and
  `[data-tool-row='<item>#<tool>']` (`Rail.tsx`), a tool's form `[data-region='properties'] [data-tool='<tool>']`, a
  suite shown by `app:suite-<suite>`; `test_gui_frame.py:VIEWS_DRAWN` waits for every view. `conftest.py` marks a test
  taking `browser` `ci`; `gate.sh run` builds the front end and sets `NANOPNP_REQUIRE_BROWSER=1`.
- `states.boot("empty")` opens no project; the others import a tube's case into a project named by it. RUL-p827-4 is
  open on a chore that splits `test_gui_screens.py`.
- VER-44 names the field viewer, its renderer's tarball and pin and the self-test's renderer, tested by
  `test_scenes.py`; VER-43 names "a server child serve the shipped renderer, compared by its bytes".

### Implementation details

**Item 1.** Add a column *Held by* to each table of the list: for a present line, the rebuilt symbol
(`path:symbol`) or the test (`file::test`) that holds it. A line neither code nor test confirms is checked on a shot
of `render_workbench.py --kit` (`frame.states.json` or the suite's states file), named there. A line found absent:
hand back `ASK` (keep or drop), the removal waiting.

**Item 2.** `Help.tsx:About` adds "Open source under the BSD 3-Clause licence." after the model's line.
`Settings.tsx`: a `ToggleButton` *Modified only* beside the search; on, `found` keeps the settings whose `source` is
not `default`, the keys' block only where `keys` is not. `NotMoved` becomes `NoTools`: "<Suite> has no tool: its
plugin did not load." and a button running `workspace:show-plugins`; `CLASSIC` and the state `not-moved` go.

**Item 3.** `theme.py` keeps `Theme`, `shipped`, `user_themes`, `load`, `save`, `duplicate` and `css`, takes `TOKENS`
(now `gui/web/tokens.css` in a wheel, `pyproject.toml`'s force-include retargeted, else `docs/design/tokens.css`) and
`COLOUR_NAMES` as `COLOUR_TITLES`; `dark`, `appearance`, `script_json`, `_VIEWER` and `_MOTION` go. `FrameSide`:
`listed_settings` gives `theme` the choices `{**declared, name: f"{name} (yours)"}` for each of `user_themes()`; read
`theme` answers None for `system` or where `load(name)` is None, else `{name, base, editable, css, colours}`, the
colours `[{token, title, value}]` over `{**shipped()[base].colours, **chosen.colours}`, `css` the user's alone; write
`theme-duplicate {name}` saves `duplicate(load(name))` and sets the user's `theme` to the copy; write `theme-colour
{name, token, value}` refuses a shipped name or one `load` lacks, and saves through `save`; each names `frame:settings`.
The page reads `theme` beside `settings`; `applySettings` calls `state.setTheme(name, user)`, `user` the read's `{base,
css}` or None: `state` keeps the name, sets `data-theme` to the base, `data-user-theme` and `<style
id="np-user-theme">`'s text, else removes those two as today, and emits `theme` when the base or `css` changed; the
media listener re-applies only a theme following the system. Under *Theme*, a *Colours* button (`aria-expanded`) folds a
list: for `system` "The system's choice of light or dark; pick one to see its colours."; a shipped theme's colours
read-only with *Duplicate this theme*; a user's, one `ColorField` labelled by its title beside its `ColorSwatch`,
writing each valid value.

**Item 4.** `size_text` moves to `gui/web/numbers.py`, its VER-88 row renamed. Read `store`: None with no project, else
`usage(opened.bench.held)` as `{entries, total, kept}` in bytes and as `size_text`. Write `store-clean {everything,
root}`: `project.storage.clean(everything=…, holding=held)`; a `StoreError` or `OSError` raised as `InvalidValueError`
with its words; the queue says "removed N stored results, <size>"; names `frame:log` and `frame:store`; joins
`UNRECORDED`. Settings reads `store` as it opens and on `frame:store` alone. Settings' *Runs* ends with *The store*:
"The store holds <total> in <entries> results; the project's runs and this window keep <kept> of it." (no project: "Open
a project to see its store."), then the two buttons, each running `app:ask` titled "Remove stored results?" with "Every
result no run, sweep or this window uses goes." or "Every stored result goes, and a run rebuilds what it next needs.",
and "This frees about <size>.", then the write.

**Item 6.** `selftest.py:_exercise_workbench(static)`: where `not app.built(static)`, `PayloadError("workbench",
…)` with `require_built`'s words; else the child `-m nanopnp.gui.web.server --no-browser --state empty`, `/api/health`,
then `/plugins/views/index.js` and `/plugins/views/molstar/molstar.js`, each equal by bytes to its file under
`static/plugins/views/`, else `ComputedValueError` naming it. `PAYLOADS`: `ngsolve.webgui` becomes `workbench`;
`exercise_payloads(only, *, static=STATIC)`. `tests/tier1/gui_server.py`, new, takes `test_gui_screens.py`'s
`BROWSER_ARGS`, `_launch`, `CLI`, `MODULE`, `STOP_WITHIN_S`, `_start`, `_launched`, `_stop`, `_status` and
`_outside_address`, its four importers repointed; `test_gui_server.py`, new, its server tests, without `--classic`.
These and `test_gui_selftest.py`'s built cases skip where `not app.built()` unless `NANOPNP_REQUIRE_BROWSER=1`. The
`tier12` action and the `nightly` job set up Node 22 and run `uv run just web` before their tests.

**Item 7.** VER-78 restated: "Every state of the workbench loads every tool, and its server keeps its contract …:
in a headless Chromium with software WebGL, on `nanopnp gui --state` in `empty`, `charged-tube`, `uncharged` and
`refused`: (a) the page sets `data-ready`; in each suite shown by its command, each tool row of each item, chosen,
draws its form and each view it opens, and Analysis shows; (b) no console error and no page error; (c) no request
leaves the origin. The server: (d) the ready line first, and one JSON object with `--json`; (e) no connection on a
non-loopback address; (f) 403 to a foreign `Host`, to no token and to a wrong one, an `HttpOnly`, `SameSite=Strict`
cookie for the right one; (g) a stop within 10 s on a closed input and on SIGTERM, its solves cancelled, `--dev` too;
(h) `nanopnp gui <folder>` creating a project in an empty folder; (i) every declared setting validates its default,
is listed in its section, found by each search word, read back from its scope's file and dropped alone when invalid."
Files: `test_gui_states_charged.py`, `test_gui_states_uncharged.py`, `test_gui_states_empty_refused.py`, a test per
suite and state, its assertion the list of rows that failed.

**Item 9.** Deleted: `gui/web/`'s eleven NiceGUI modules, `shell.py`, `commands.py`, `assets.py`; `gui/web/assets/`'s
`bridge.js`, `chart.js`, `frame.css`, `frame.js`, `palette.js`, `plane.js`, `workbench.css` and `uplot/`;
`gui/assets/webgui/`, `third_party/webgui-0.2.39.tgz`, `post/scenes.py`; `test_gui_screens.py` (its server tests moved
by item 6), `test_scenes.py`. Trimmed: `screens.py` to `SUITES`, `Suite`, `Tool` and `CORRECTED`, Analysis holding no
tool; `render.py` to the charge's request and process; `server.py`, `cli/workbench.py`, `app.py`'s message, `theme.py`'s
users; `runs.py`'s three methods and `_write_comparison`; `AnalysisModel.comparisons` and `comparison`; `window.py`'s
`layout` and `save_layout`, `SuiteLayout`; `io/manifest.py:DISTRIBUTIONS`' `nicegui`; `test_gui_settings.py`'s palette
assertion; `test_library_behaviour.py`'s `webgui` half, renamed `test_ngsolve_newton_api`. `read_project` and
`History._keys` pop `layout`, `WINDOW_KEYS` losing it; `test_project.py`'s v0.6 file gains one.
`states.legacy_comparison(project, name, first, second, **values)` writes a `ComparisonFile` to
`comparisons/<name>.yaml`, runs relative to the root, appends `name` to `library.comparisons` (`read_project`,
`write_project`) and calls `project.reload()`; `_solve` and `test_project_results.py` call it.
`docs/project/modularity-layering.yaml` follows `test_layering.py`. Amended: ADR-004's decision, its v0.6 front-end NOTE
gone (a rule *Renderers* lacks moved there), §2.6's NiceGUI row and NOTEs, §5.1's `gui/` row, §5.3.5's `layout` and
comparison sentences, QR-16's keyboard NOTE, VER-44's field viewer, VER-109 (b)'s "as today's workbench writes them",
RUL-P8.3-1's holds.

**Item 10.** `web/vendor/molstar/`, `web/vendor/katex/` with their `NOTICE.md`; `plugin.json`, `build.mjs`, the CON-09
test, `THIRD-PARTY-LICENSES.md` and `.gitattributes`' lines follow, its `uplot`, `webgui` and `third_party` lines
going; `web/biome.json` excludes `vendor/`. The `gui` extra: `fastapi`, `matplotlib`, `uvicorn[standard]>=0.55.0`;
`uv lock`.

**Item 11.** `percentile`, `summary`, `gpuOf` and `VIEWPORT` move into `frames.cjs`, `kit.cjs` taking `VIEWPORT`
from it. `shoot.cjs --self-check` writes, in Node, a page drawing a WebGL2 triangle that sets
`__nanopnp_viewer` from a read pixel.

### Work items

- [x] 1. The list's *Held by* (D1); done when the code and review say so. **Executor:** main
- [x] 2. `Help.tsx`, `Settings.tsx`, `ViewArea.tsx`, `frame.states.json`; VER-102 (w) added (D1); done when, `ci`,
  `tests/tier1/test_gui_frame.py` passes. **Executor:** main
- [x] 3. `theme.py`, `pyproject.toml`, `gui/workbench/frame.py`, `store.ts`, `main.tsx`, `Settings.tsx`; VER-102 (x)
  (D2; RUL-8.13-1); done when `tests/tier1/test_gui_frame_side.py` and, `ci`, `test_gui_frame.py` pass.
  **Executor:** main
- [x] 4. `numbers.py`, `errors.py`, `frame.py`, `Settings.tsx`; VER-102 (y) (D3; RUL-8.13-2); done when
  `test_gui_frame_side.py` and, `ci`, `test_gui_frame.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `selftest.py`, `THIRD-PARTY-LICENSES.md`'s payload row, CI's legs, `gui_server.py` and its importers,
  `test_gui_server.py`, `test_gui_selftest.py`, `test_cli.py`, `test_gui_detach.py`; VER-43 amended (D6, D7); done
  when the four `test_` files and, `ci`, `test_gui_frame.py` pass. **Executor:** main
- [x] 7. The three `test_gui_states_*.py`; VER-78 restated, Appendix A's FR-31, FR-33 to FR-35 rows, RUL-p827-4's
  holds (D7); done when, `ci`, they pass. **Executor:** main
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. The removal and its clauses, as *Implementation details* lists them (D4, D5); done when the land's push
  gate and, `ci`, `test_gui_analysis.py` pass. **Executor:** main
- [x] 10. Mol*, KaTeX, `biome.json`, `.gitattributes`, the `gui` extra, `uv.lock`, the licences (D4); done when
  `test_gui_server.py` and, `ci`, `test_gui_plugins.py` pass. **Executor:** `general-purpose` on Sonnet at high effort
- [x] 11. `render_shell.py`, `redraw.cjs` removed; `frames.cjs`, `shoot.cjs`, `kit.cjs`, `colab.sh`, `colab_t4.py`,
  `np-gui/render.md`, `CONTRIBUTING.md` (D4); done when the code and review say so. **Executor:** `general-purpose` on
  Sonnet at high effort
- [x] 12. Compaction checkpoint. **Executor:** main
- [x] 13. The measures (D2 to D4): `frame.states.json`'s Settings states, a `RUN` of `render_workbench.py --kit`, K1 to
  K4 and K11, a miss fixed or put to the author (RUL-P7.1-8); the guide's six pictures from the suites' renders; done
  when `docs/design/audit/wp8.13.json` holds them and the code and review say so. **Executor:** main
- [x] 14. Records (D4): the guide, `README.md`, `docs/getting-started.md`, `changelog.d/wp8.13.md`, the knowledge's
  GUI and backend notes with a log line, `docs/design/workbench.md`, the list, `current.md`; done when `uv run just
  docs` passes and the code and review say so. **Executor:** main
- [x] 15. The digest (`/np-gui publish frame`; D7); done when its marks are collected. **Executor:** main. Round 4's
  marks are in [the record](../../design/reviews/2026-12-16-frame.md): Settings' descriptions shortened, *Colours* in
  the controls' column, About's tagline and the store's wording changed, a form's number box widened; REV-8.13-1 holds
  the other boxes.

> **Outcome — the package's review (16 December 2026; RUL-8.13-2, VER-102 (y)).** The `code-review` hunt at high on
> head `11dbb633` found one lead, `web/src/frame/Settings.tsx:290`: a refused store clean-up's message was lost.
> `np-reviewer` reviewed base `6844f1cd`, head `11dbb633` ([the report](../../code_reviews/wp8.13-2.md)), confirmed the
> lead and found three nits: VER-102 (y)'s quoted store line (`specification/07-verification/02-tier-1.md:82`), the
> NiceGUI-only `SIM117` ignore (`pyproject.toml:190`) and `shoot.cjs:561` looking for NiceGUI's "Connection lost.". All
> four are fixed in `9c9e64f1`; none is left open and none has a `REV` row. Cost against the In brief's estimate of
> three to four sessions and 10 to 16 agent hours: 1 session, 21 sub-agents, 5.3 agent hours, 8 touches; Opus 5.5 0.93 M
> output tokens, Sonnet 5.5 0.03 M, Haiku 5.5 0.03 M (`usage.py --summary`, branch `claude/adoring-mayer-aipwai`).

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_gui_states_*.py` | 1, `ci` | VER-78 (a) to (c); criterion 3 | `gui_physics.served(…, state)`; each tool row clicked, its form and `VIEWS_DRAWN` awaited; `pageerror`, `console` and `request` listeners | Exact |
| `test_gui_server.py`, `test_cli.py` | 1 | VER-78 (d) to (h); CON-09 | The moved `_start` and `_status`; Mol* and KaTeX against their `NOTICE.md` digests | Exact; 10 s |
| `test_gui_settings.py` | 1 | VER-78 (i) | `settings.SETTINGS` under a temporary `NANOPNP_CONFIG` | Exact |
| `test_gui_selftest.py` | 1 | VER-43; RSK-13 | `exercise_payloads(static=…)` on the built files, on a copy whose `index.js` differs, and on a folder with no `index.html` | Exact bytes |
| `test_gui_frame_side.py` | 1 | VER-102 (x), (y) | `FrameSide` over `Opened(boot("charged-tube", …))`; the theme file under `NANOPNP_CONFIG`, deleted: `theme` None, `theme-colour` refused; `ProjectStorage.usage` before and after, the history's steps | Exact |
| `test_gui_frame.py` | 1, `ci` | VER-102 (w) to (y) | The `charged` server: density set compact, *Modified only* listing it alone; *Duplicate this theme*, `accent` typed `#123456`, the root's `--accent` after a reload; *The store*'s line, its new size after a clean-up; each button asking with the confirmations off, and confirmed, writing once | Exact |
| The five other files naming VER-44 | 1 | VER-44 | Their own fixtures; `test_scenes.py` leaves with the field viewer | Unchanged |
| `test_gui_history.py` | 1 | VER-111 (a) | A file given `layout: {}`, a model renamed and undone | No refusal |
| `test_project.py` | 1 | FR-32 | `test_fr32_a_v06_project_file_…`'s file given a `layout`, read and written again: no refusal, no `layout` | Exact |
| `test_project_results.py`, `test_gui_analysis.py` | 1; 1, `ci` | VER-109 (b), VER-112 | `legacy_comparison` in place of `new_comparison` | Unchanged |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`.

### Out of scope

- The charge map's redraw on the rebuilt workbench, `redraw.cjs`'s successor: WP8.15. A term's unverified mark on
  *Equations*: WP8.27. Multipart uploads and `python-multipart`: WP8.23.
- Moving the view-models out of `gui/web/`: the re-plan after Phase 8 (RUL-P8.4-13).

### Open questions

None.
