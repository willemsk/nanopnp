# WP8.13 — Today's workbench leaves

**Status: planned, not started.** Drafted and grounded at `f8714cb` on 16 December 2026 by Opus 5.5 at `xhigh`
effort, the author's choice for the plan's start (Fable's quota spent), as a helper of `/np-carry`. Lanes where
they pay, by the author: serial (D8). Inherits the Phase 8 plan's WP8.13 entry, [WP8.04's default and
`--classic`](wp8.04-the-frame.md), [WP8.11's comparisons](wp8.11-the-results-file.md) and [WP8.12's tree of
results](wp8.12-the-tree-of-results.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## Execution brief

**Scope.** The Phase 8 plan's WP8.13 entry: the list of what today's workbench does, each line present or dropped by
the author's ruling ([the list](wp8.13-what-todays-workbench-does.md)); then NiceGUI, uPlot, `webgui`, the canvas and
`--classic` leave with their tests, the comparison item and `Project.runs`' three comparison methods with them, and
VER-78 is restated. **Depends on** nothing unmerged. **Pointers:** VER-78, VER-43, VER-44, VER-109; FR-34; QR-16;
ADR-004's decision and its NOTEs; §2.6's table and NOTEs; §5.1; §5.3.2's NOTE; §5.3.5; RUL-P8.3-1, RUL-P8.3-3,
RUL-8.11-1, RUL-8.22-2, RUL-p827-4; §8.2.33 AI1; §8.2.38 AN5; the Phase 8 plan's criterion 3.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The list | [The list](wp8.13-what-todays-workbench-does.md): 52 lines, 44 present, one WP8.27's, two leaving by ruling, two the author's (D2, D3), three restored here: *About*'s licence line; Settings' *Modified only*, filtering on each setting's `source`; and, for `NotMoved`, a suite with no tool saying its plugin did not load, with *Show the plugins*. The first item walks every present line in both workbenches; a line found absent goes to the author before anything is removed | Criterion 3; RUL-P8.3-1; FR-34 binds line 19; decided by the plan |
| D2. A user's own colour themes | **The author's.** Drafted: kept, built here. *Theme* lists the system's, light, dark and the user's themes; a shipped one offers *Duplicate this theme*; a user's theme shows a colour box (React Aria's `ColorField` and `ColorSwatch`) per token, each saved at once; a chosen user theme sets its colours on the page's root. The frame serves `gui/web/theme.py`'s library; its Quasar parts leave. Offered beside it: built by WP8.23 with the form's colour field; dropped | §8.2.33 AI1; QR-16; the author's, asked at this draft (question 1) |
| D3. The store in Settings | **The author's.** Drafted: kept, built here. *The store* under Settings' *Runs*: its size and what the project keeps; *Remove the unused results…* and *Remove every result…*, each asking first, as undo cannot bring a result back, and recorded by no history step. Offered beside it: dropped, leaving the size cap and Python's `Project.storage.clean` | §8.2.38 AN5; §5.3.2's NOTE; RUL-8.22-2; the author's, asked at this draft (question 2) |
| D4. What leaves | `gui/web/`'s eleven NiceGUI modules, `shell.py`, `commands.py`, `assets.py`, `screens.py`'s registry, `theme.py`'s Quasar parts, `server.py`'s `classic` path; the canvas's, bridge's and charts' scripts and styles, uPlot; `webgui`, its tarball, `render.py`'s field and scene requests, `post/scenes.py`; `--classic`, then refused by the parser; NiceGUI from the `gui` extra, which names `uvicorn[standard]` so the server's stack is unchanged; `render_shell.py`, `redraw.cjs`, `/np-gui render shell`. Mol* and KaTeX move to `web/vendor/`, so the wheel carries them once. The view-models stay in `gui/web/`. The guide's classic sections go; its six pictures are retaken on the rebuilt workbench | RUL-P8.3-1; ADR-004's packaging NOTE: the repository holds the front end's sources; moving the view-models gives a user nothing before the re-plan (RUL-P8.4-13); decided by the plan |
| D5. The project's files | The project file's `layout`, today's per-suite sizes, is dropped as it is read and never written; the schema stays `nanopnp/project/v0.9`. `Project.runs.new_comparison`, `comparison` and `set_comparison` leave. A project's `comparisons/` is still indexed, exported as it is, listed in the problems and moved at the first read of its results, `ComparisonFile` its reader alone; `gui/web/states.py:legacy_comparison` writes one as an earlier release did, for the state `solved` and VER-109's tests | RUL-8.11-1; the project file may change until v1.0 (F4); decided by the plan |
| D6. The self-test | Its server child serves the rebuilt workbench in the state `empty`; the self-test compares the `views` plugin's module and Mol*'s bundle, as served, with the installed built files by their bytes, as the payload `workbench`; NGSolve meshes the square and draws no `webgui` scene. Without a built front end it fails naming `uv run just web` | ADR-004's packaging NOTE; VER-43; RSK-13; decided by the plan |
| D7. Verification | VER-78 restated over the rebuilt workbench: (a) in each state, each item's every tool of its suite shown, its form and views drawn, with no error and no request off the origin, in test files of one or two states each; (b) the server's contract, its tests moved from `test_gui_screens.py`; today's (b) and (i) to (o) go, VER-102 holding the frame and VER-112 Analysis. VER-43's self-test and VER-44's field viewer restated; VER-109 unchanged but for D5's helper. The package ends with the digest of what D1 to D3 build | Criterion 3; RUL-p827-4; §8.4.4; decided by the plan |
| D8. Lanes | Serial | Ruled by the author (RUL-p722-1) |

Eight rows against a guideline of six: the list, the two features the author rules, the removal, the user's files,
the self-test and the restated proof each decide what a user keeps or what shows that it works.

### Grounding

Facts at `f8714cb`.

**D1.**

- The list's lines were checked against `gui/web/*_tools.py`, `gui/web/frame.py` and `gui/web/settings_page.py` (each
  control's label and `data-control`) and `gui/workbench/suites/*.py`, `web/src/frame/*.tsx` and `web/plugins/*`;
  every user-facing label of today's tools that the rebuilt code lacks is a line of the list or a reworded one.
- `web/src/frame/Help.tsx:About` shows the version, one line on the model and *Show the plugins*;
  `gui/web/frame.py:_Frame.dialogs` adds "Open source under the BSD 3-Clause licence."
- `web/src/frame/Settings.tsx` searches, lists sections, offers `ScopeChoice` and marks a setting whose `source` is not
  `default`; it has no filter. `gui/web/settings_page.py:_choose_modified` is today's (`settings-modified`). FR-34: "every
  tool pane and the settings filtering to the values so set".
- `web/src/frame/ViewArea.tsx:NotMoved` shows where `toolbox.of(suite).length === 0`, naming `CLASSIC`
  (`nanopnp gui --classic`); every suite now registers tools, so it shows only where a plugin failed.
  `.claude/scripts/gui/frame.states.json`'s state `not-moved` opens Meso, which has moved.

**D2.**

- `gui/web/theme.py`: `Theme` (`nanopnp/workbench-theme/v0.6`: `name`, `base`, `colours`), `shipped` (light and dark,
  read from `assets.py:TOKENS`, 53 colour tokens), `user_themes` (`<config>/themes/*.yaml`), `load`, `save` (refuses a
  shipped name, a token the light theme lacks or a value not `#rrggbb`), `duplicate` (`<name>-copy`), `css` (a rule on
  `:root[data-user-theme=…][data-theme]`); `dark`, `appearance` and `script_json` serve NiceGUI. Its only callers are
  `gui/web/frame.py` and `settings_page.py`.
- `gui/web/settings.py`'s `theme` setting takes any name of 1 to 64 characters, its choices system, light and dark;
  `web/src/platform/state.ts:setTheme` sets `data-theme` for light or dark and follows the system for any other name.
- The form's field kinds are `number`, `text`, `choice`, `toggle` and `file` (`web/src/workbench-api.d.ts`,
  `gui/workbench/forms.py:FormField`); React Aria Components 1.23.0, already pinned, has `ColorField` (a hex value,
  `onChange` with a `Color`) and `ColorSwatch` (verified with Context7).
- `gui/workbench/frame.py:FrameSide.reads` and `writes` are the frame's served names, which a new read or write joins;
  `UNRECORDED` lists the writes no history records, `(frame, export)` and `(frame, quit)`.

**D3.**

- `api/project/storage.py:ProjectStorage.usage(holding)` returns the store's size and the part the project keeps;
  `clean(everything=…, holding=…)` returns the entries removed. `gui/workbench/opened.py:Opened.bench.held` is the walk's
  digests, which today's `_store_block` passes as `holding`.
- `cli/workbench.py:_store_prune` removes only what an older release wrote (§8.2.33 AI14); the unused clean-up has no
  command of its own. `store_cap_gb` applies it after each walk and at the project's opening (§5.3.2's NOTE).

**D4.**

- NiceGUI is imported by `gui/web/`'s `analysis_tools`, `chart_view`, `continuum_tools`, `frame`, `meso_tools`,
  `pages`, `palette`, `physics_tools`, `settings_page`, `study_tools` and `tools`, and by no module of
  `gui/workbench/`. Only these import `shell.py`, `commands.py` and `assets.py`, beside `server.py`'s `classic` path.
- `gui/workbench/suites/*`, and the kept `gui/web/` modules `builds`, `study`, `physics` and `fields`, import from
  `gui/web/screens.py` only `SUITES`, `Tool` and `CORRECTED`, as do `test_gui_physics_side.py` and
  `test_physics_model.py`; `SCREENS`, `FRAME_CONTROLS`, `GROUPS`, `Screen`, `VIEWS`, `TOOL_SUITES`, `field_control`,
  `place`, `screen`, `tool_controls`, `tool_for`, `tool_view` and `STAGE_RUNNING` serve today's shell and its tests.
- `gui/render.py`: `RenderRequest`, `render`, `FieldsRequest`, `render_fields`, `host_document`, `host_page` and the
  `RENDERER_*` constants serve today's Analysis; `ChargeRequest`, `render_charge_elements`, `RenderProcess` and
  `RenderFailed` serve `gui/web/meso.py:start_render` and the rebuilt Meso. `post/scenes.py` is imported by `render.py`
  and `tests/tier1/test_scenes.py` alone, and named by no clause.
- `server.py:build_app(classic=…)`, `_serve_dev`, `serve`, `main` and `cli/workbench.py:_gui` carry `classic`;
  `gui/workbench/app.py:require_built`'s message names `--classic`; `cli/workbench.py:_gui` requires `nicegui`
  beside `fastapi` and `uvicorn`.
- `uv.lock`: `nicegui` brings `uvicorn[standard]` (`watchfiles`, which `_serve_dev`'s `reload_excludes` needs; uvicorn
  without it polls `*.py` alone), `python-multipart`, `jinja2`, `aiohttp` and others; no module of `src/` or `tests/`
  imports any of them.
- `io/manifest.py:DISTRIBUTIONS` lists `nicegui`; a manifest then records it as `None` unless the line goes.
- Mol* and KaTeX lie in `gui/web/assets/` (5.2 MB and 608 kB), copied into the built files by
  `web/plugins/views/plugin.json`'s `copy` and `web/build.mjs`; the wheel takes all of `src/nanopnp`, so it carries
  them twice. `pyproject.toml` force-includes `docs/design/tokens.css` as `nanopnp/gui/web/assets/tokens.css` for
  `assets.py:TOKENS`. `test_gui_screens.py:test_con09_the_vendored_libraries_are_unmodified` checks each against its
  `NOTICE.md`.
- `.claude/scripts/gui/kit.cjs` takes `VIEWPORT` from `redraw.cjs`; `colab.sh` packs `redraw.cjs`, which starts
  `--classic` and fetches `pages.py`'s `/api/meso/…` routes. `render_shell.py` imports `server` and `theme` and serves
  `--classic`; `.claude/skills/np-gui/render.md` documents both.
- The guide's `docs/guide/workbench.md` holds *Classic workbench suites* and *Known limitations of the classic
  workbench*, with six pictures of today's shell (`img/workbench-*.png`); `README.md`, `docs/getting-started.md`,
  `docs/guide/index.md`, `docs/guide/python.md` and `CONTRIBUTING.md` name `--classic` or the classic workbench.

**D5.**

- `io/project.py:ProjectFile` is `extra="forbid"`; its `layout: dict[Suite, SuiteLayout]` is read and written by
  `api/project/window.py:ProjectWindow.layout` and `save_layout`, whose only caller is `gui/web/frame.py`. A file
  holding `layout` is refused unless `read_project` drops the key before `model_validate`.
- `io/project.py`: `ItemKind` and `ITEM_KINDS` hold `comparison`, `FOLDERS["comparison"]` is `comparisons`, the
  project file's `library.comparisons` indexes them; `api/project/problems.py:_comparison_problems`,
  `transfer.py:_export_plan` and `results.py:ProjectResults._move_comparisons` read them.
- `api/project/runs.py:ProjectRuns.new_comparison`, `comparison`, `set_comparison` and `_write_comparison` are called
  by `gui/web/analysis_tools.py`, `gui/web/analysis.py:AnalysisModel.comparison`, `gui/web/states.py:_solve` (the
  state's `tube-bias`), `tests/tier1/test_project_results.py` (four calls) and `render_shell.py`.

**D6.**

- `gui/web/selftest.py:_exercise_renderer` starts `-m nanopnp.gui.web.server --no-browser --classic --state empty`,
  reads `/api/health` for the cookie, then `render.py:RENDERER_URL`, and compares it with `assets/webgui/webgui.js`;
  `_exercise_mesh` draws the square through `ngsolve.webgui.Draw(...).GetData()`. `PAYLOADS` names `ngsolve.webgui`;
  `test_gui_selftest.py` tests each payload and `THIRD-PARTY-LICENSES.md`'s row for it.
- `gui/workbench/app.py:install` serves `/plugins/{name}/{path}` from `static/plugins/`; `web/build.mjs` writes each
  plugin's `index.js` there and copies Mol* to `static/plugins/views/molstar/molstar.js`.

**D7.**

- `tests/tier1/test_gui_screens.py` holds 19 VER-78 tests, all `--classic`: (a) and (b) over `screens.SCREENS` and
  `states.STATES`, the frame's (i) to (n), Analysis's (o) in `solved`, and four server tests that need no browser
  (the contract, the JSON ready line, the reloading server, the solves cancelled), with `_start`, `_launched` and `_stop`.
- `--classic` also starts `test_cli.py:test_ver78_nanopnp_gui_opens_or_creates_a_project` and three places of
  `test_gui_detach.py`; `test_gui_settings.py` (VER-78 (l)) imports `gui/web/commands.py:setting_commands`.
- The rebuilt tests serve a state through `tests/tier1/gui_physics.py:served`, show a tool with `select_tool(page,
  item, tool)` and wait on `form(tool)` and `test_gui_frame.py:VIEWS_DRAWN`; `conftest.py` marks every test taking
  `browser` as `ci`. `gate.sh run` builds the front end and sets `NANOPNP_REQUIRE_BROWSER=1`.
- `states.boot("empty")` opens no project; the others import a tube's case into a project, which holds the models and
  the study the case makes, named by the case (`molecular/charged-tube`, `study/charged-tube` in VER-102 (b)).
  RUL-p827-4 is open on a chore that splits `test_gui_screens.py`.
- VER-44 names the field viewer, its renderer's tarball and pin and the self-test's renderer, tested by
  `test_scenes.py`; VER-43 names "a server child serve the shipped renderer, compared by its bytes".
