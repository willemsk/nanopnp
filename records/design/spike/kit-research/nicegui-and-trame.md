# NiceGUI and trame: desk research for the front-end kit decision

Research date: 4 December 2026. Read-only; nothing installed or run. Every claim cites a URL I opened (numbers in
square brackets point into the Sources section at the end). **unconfirmed** marks a claim I could not verify.
Counts taken from the GitHub search API or the npm and PyPI registries are as returned on 4 December 2026.

Method note: the GitHub search API gave commit counts per author. It caps at the first 800 hits, so for Quasar the
counts are a sample (2,248 commits in total, 800 read). For the two NiceGUI and trame repositories the totals were
under 800 and are complete.

---

# 1. NiceGUI

## Gate verdicts

1. **Licence: pass.**
   - NiceGUI is MIT [N1, N2]. The Python wheel's `pyproject.toml` says `license = "MIT"` and `requires-python >=3.11,<4` [N2].
   - Its `DEPENDENCIES.md` lists 30 bundled JavaScript packages [N3]. All are MIT, ISC, BSD-2-Clause or Apache-2.0.
   - The one exception is `dompurify`, dual-licensed "MPL-2.0 or Apache-2.0", so the Apache-2.0 option is usable [N3].
   - Versions: vue 3.5.44, quasar 2.35.3, plotly.js 4.2.0, three 0.187.0, ag-grid-community 36.2.0, echarts 6.1.0, mermaid 11.17.2, codemirror 6.0.2, xterm 6.0.0 [N3].
   - Paid or restrictive parts. AG Grid is the community edition only (MIT); Enterprise is not listed [N3]. Highcharts was removed from the core "due to Highcharts' restrictive license" and lives in a separate package, `nicegui-highcharts` [N4]. A required feature is not behind either.
   - Not verified: transitive licences inside the optional extras (altair, matplotlib, plotly Python).
2. **End users build nothing: pass, with one condition.**
   - Everything in NiceGUI ships prebuilt in the wheel.
   - A third-party component that wraps an npm library needs a Node build at the plugin author's side. NiceGUI's `node_module_integration` example runs `npm install` and `npm run build` (Rollup) and ships the `dist/` output [N5].
   - Nothing is needed on the user's machine. Separate pip packages already ship front-end files this way: `nicegui-highcharts`, `nicegui-tabulator`, `ex4nicegui` [N4, N6]. I did not open their wheels, so "ships prebuilt in the wheel" is inferred from their being installable from PyPI.
3. **Own layout and look: pass, with caveats.**
   - The page is always wrapped in Quasar's `q-layout > q-page-container > q-page > div.nicegui-content`. I saw that in the generated HTML in issue #5147 [N7].
   - Quasar CSS and Tailwind 4 are always loaded. In 3.0 all Tailwind and Quasar CSS moved into CSS layers, so custom overrides had to move as well [N8].
   - NiceGUI had to "segregate Quasar's important rules" [N8], which matches your `!important` finding. Full restyling is possible, as the current 18,000-line workbench shows, but the Quasar layer cannot be removed.
4. **WCAG 2.2 AA with full keyboard: not a flat pass; the gap looks closable.**
   - NiceGUI states no accessibility position that I could find (**unconfirmed**; I found no WCAG statement in its README, docs index or CONTRIBUTING [N9, N10]).
   - It inherits Quasar's accessibility work (see Accessibility below).

## Upstream

- **Owner and funding.**
  - The repository is `zauberzeug/nicegui`, owned by Zauberzeug GmbH, a company (pyproject author) [N1, N2]. The README says it is "inspired by JustPy" and uses Vue and Quasar [N11].
  - Funding is GitHub Sponsors plus named sponsors: Lechler GmbH, DigiQuip AS, Zaga Solutions, Wayne Houlden, JACOB SHI, TestMu AI (formerly LambdaTest), DiscoLike Inc. [N11]. The README says "Maintenance of this project is made possible by all the contributors and sponsors."
  - I found no foundation or governance document (**unconfirmed**; CONTRIBUTING mentions only a Code of Conduct and "discuss your approach with maintainers" [N10]).
- **Maintainers and bus factor.** Of 698 commits since 2025-12-04 (all read), `falkoschindler` made 345 and `evnchn` 202. The next is `Jepson2k` with 13, then SaadZahem 12, Luckyou-d 11 and rodja 10 [N12]. Two people made about 78 % of the commits. Whether `evnchn` is a Zauberzeug employee is **unconfirmed**. Several recent issues credit AI analysis in their text (Claude models named in the repository's colophon link) [N13].
- **Size and activity.**
  - 16.4k stars, 983 forks, 7,059 commits [N1].
  - Open issues. The API reports `open_issues_count` 35, and the GitHub page shows 35 open PRs, so open issues are about 0. Search for open issues also returned 0. This is odd; I could not reconcile it and mark it **unconfirmed**. The cadence of closed issues in the results (most closed within days to weeks, many labelled `review`) is consistent with an aggressively groomed tracker [N13].
- **Releases in 36 months.**
  - PyPI lists 107 releases since 2023-12-04 [N14]. GitHub lists 37 in 2024, 41 in 2025 and 22 in 2026 (to 24 November) [N15].
  - Major versions:

    | Version | Date | Gap |
    |---|---|---|
    | 1.4.x series | Oct 2023 – Aug 2024 | |
    | 2.0.0 | 2024-08-31 | |
    | 3.0.0 (rc1 2025-09-05) | 2025-10-03 | 13 months |
    | 4.0.0 | 2026-11-04 | 13 months |

  - 3.19.0 was 2026-11-02, two days before 4.0.0. 4.1.0 followed on 2026-11-24. Minor releases arrive every 2–4 weeks.
- **What broke at each major.**
  - **2.0** [N16]:
    - It adopted semantic versioning.
    - `ui.card` layout changed (Quasar's border and shadow rules disabled).
    - `ui.table` row API changed.
    - `ui.leaflet` drawn items now persist.
    - **`libraries`, `extra_libraries` and `exposed_libraries` on `ui.element` subclasses were deprecated in favour of `dependencies`**. This is the plugin contract.
    - Validation elements reserve bottom space.
    - FastAPI docs were disabled by default.
    - `client.ip` was available earlier.
    - Bundled libraries: Quasar 2.13.0 → 2.16.9, Tailwind 3.2.0 → 3.4.10, plotly.js 2.27.0 → 2.35.0.
  - **3.0** [N8]:
    - The auto-index page was removed and replaced by "script mode" or a `root` page.
    - Props, classes and style became observable (`.update()` no longer needed; custom `update` overrides could recurse infinitely).
    - Mutating the original `columns`/`rows` stopped working (`ui.table`, `ui.aggrid`, `ui.echart`, `ui.highchart`, `ui.json_editor`, `ui.tree`).
    - Tailwind 4 arrived, and the `ui.element.tailwind` API was dropped.
    - Python 3.8 was dropped.
    - `UploadEventArguments` changed.
    - Binding to non-existing attributes started to fail.
    - A **new `esm` parameter for custom elements** was added.
    - Bundled libraries: Vue 3.4.28 → 3.5.22, Quasar 2.16.9 → 2.18.5, plotly.js 2.35.0 → 3.1.1, three 0.168.0 → 0.180.1, ag-grid 32 → 34, echarts 5 → 6, mermaid 11.0.2 → 11.12.0.
  - **4.0** [N17]:
    - It removed the APIs deprecated in 3.x.
    - Minimum Python 3.11, FastAPI 0.143.1, Chrome/Edge 121, Safari 17.2.
    - `httpx` replaced by `httpx2`.
    - **Old snake_case and camelCase prop names are silently ignored.** Nothing warns.
    - Cleared text inputs hold `''` instead of `None`.
    - `run.cpu_bound` defaults to "spawn".
    - **DOM element IDs changed from `c12` to `ng-12`**, breaking custom components that did `id.slice(1)`.
    - `Object3D` subclasses must declare `component=`.
    - `WEB_CONCURRENCY` above 1 raises an error.
    - Bundled libraries: **Quasar 2.18.5 → 2.35.2**, AG Grid 34.2 → 36.2, **plotly.js 3.1.1 → 4.2.0** (mapbox traces removed, `rgb()` fraction colours rejected, MathJax v2 dropped), three r180 → r187, xterm 5.5 → 6.0.
    - The 4.0 notes say most of it "won't show up as an error".
  - Quasar sat at 2.18.5 for 3.0 to 3.19 (Oct 2025 to Nov 2026) while upstream Quasar released 2.19 (2026-03-24) to 2.36 (2026-11-26) [N17, N18, N19]. Quasar and plotly.js therefore move in steps at a NiceGUI major, not continuously.
- **Stated breaking-change policy.**
  - The 2.0 and 3.0 notes say "We always try to keep breaking changes to a minimum, guide you through the migration process using deprecation warnings, and provide migration instructions" [N16, N8].
  - 4.0 formalises one cycle: update to the last 3.x, fix all deprecation warnings, then upgrade [N17].
  - There is no LTS. `SECURITY.md`: "Only the latest release of NiceGUI receives security support" [N20].
  - Security fixes shipped in 3.16, 3.17, 3.18, 3.19 and 4.1 (security notes in each release) [N15]. Staying on an old version is not supported.
- **How tightly bundled libraries are pinned.** Fully: Vue, Quasar, Tailwind, plotly.js, three, AG Grid and others are fixed per NiceGUI release and served from the wheel [N3]. In On Air mode they load from Zauberzeug's CDN [N21]. The application cannot choose its own Vue, Quasar or plotly.js version; they move at a NiceGUI major.
- **Documentation for building on it.** Good for application authors: a large docs site, 1,424 snippets in Context7 (`/zauberzeug/nicegui`, reputation High) [N22], an `llms.txt`, and a DeepWiki and Algolia MCP index (search results). The custom-component docs are thin. The `ui.element` page does not describe `.vue` or `.js` subclassing at all [N23]; you must read examples and `element.py` [N5, N24].
- **Announced future.** Nothing found (**unconfirmed**; no roadmap or successor mentioned in the releases read).
- **AI-maintainability.** Mainstream Python, FastAPI, Vue Options API. Components are Vue Options-API objects with a template string [N25]. The project's own tooling for AI exists (Context7, llms.txt).

## Run-time plugins

- **Mechanism.**
  - Subclass `ui.element` with class keywords `component='x.js'` (or a `.vue` file), `dependencies=[...]` and `esm={'name': 'dist'}`, e.g. `class NumberChecker(ui.element, component='number_checker.js', esm={'is-odd': 'dist'})` [N5].
  - Paths resolve relative to the subclass's source file (`Path(inspect.getfile(cls)).parent`), so a class inside an installed package works from wherever pip put it. Each path is registered with `register_vue_component`, `register_esm` or `register_library` (`element.py`) [N24].
  - The `esm` module is "added to the page's import map, making it available in the Vue component" [N26]. The wheel needs only the built `dist/`.
- **Discovery by the host.** NiceGUI has no plugin registry or entry-point discovery. The host application must import the plugin package, which runs the class definition and registers the files (inferred from `element.py`). The workbench would need its own discovery (entry points). What I could not find: how components are served per page, and whether late registration after the first page is built works (`element.py` shown did not include the serving code) (**unconfirmed**).
- **Framework-neutral?**
  - Yes in practice. The Vue component's `mounted()` receives `this.$el`, and code there can mount any library. NiceGUI's own `ui.scene` is an example: `mounted()` builds a THREE.js scene on a `<canvas>` [N25].
  - The component must still be a Vue Options-API object with `props`, `methods` and `$emit` for events. The Python side calls it via `run_method` and receives events via `.on()`.
  - There is also **`ui.anywidget`** (since 3.5.0): it wraps an `anywidget.AnyWidget` and calls its `_esm` `render({ model, el })` with `model.get`/`model.set`/`model.on("change:x")` [N27]. That is a framework-neutral contract that already exists. The state travels through `sync=True` traitlets, and a `throttle` parameter limits updates to Python. It needs the `anywidget` extra [N2].
- **Contract stability.** The custom-element contract changed in each major: 2.0 (`dependencies` replaces `libraries`), 3.0 (`esm`, observable props, import-map key issue #4163 [N28]), 4.0 (`ng-` DOM ids, `component=` required on `Object3D`, props naming) [N16, N8, N17]. Expect a small migration at each major, and a Vue 4 does not exist yet (Vue 3.5 is bundled).

## Docking

- **Nothing in the kit.** I found no dock, splittable or draggable-tab layout in NiceGUI. A GitHub repository search for "nicegui" with dockview, golden-layout, docking or lumino returned no such project; a search of NiceGUI issues for "dock", "dockview", "golden layout" or "splitter" found only unrelated issues about tabs [N29, N13].
- **Parts available.** Quasar has `QSplitter` (documented as a full WAI-ARIA window splitter with arrow-key resizing) and `QTabs` [N30], and NiceGUI exposes `ui.splitter` and `ui.tabs`. Tabs cannot be dragged between groups.
- **Hidden-tab pitfalls.** Elements created in an unvisited `ui.tab_panel` are not mounted; AG Grid, xterm and scene objects were all affected (#3033, #5839, #6379), fixed in 3.11 and 3.18 with `ui.keep_alive` [N13]. A docking host would have to keep panels mounted.
- **How others do it.** Nobody that I found. The route is a custom element wrapping `dockview-core` (MIT, framework-free, 8.11.1 on 2026-12-03; majors 5 to 8 during 2026) or `golden-layout` 2.6.0 (MIT) [N31]. Unproven in NiceGUI.

## Accessibility

- **NiceGUI's position.** None stated that I found (**unconfirmed**). Evidence of behaviour:
  - A blind user's issue #3050 ("hidden connection warning" read by screen readers) was fixed the same day (2024-05-10) [N13].
  - 2026 pull requests are on record. **`ui.skip_link` for WCAG 2.4.1** was proposed by `evnchn` on 2026-02-16, went through 16 commits and review, and merged on 2026-06-08 into 3.13 [N32]. Others: `lang` attribute on `<html>` (#5811), "Accessibility enhancement on styles" (#5795), aria-labels on markdown buttons (#6052) [N13].
  - Search counts: issues with "accessibility" 5, "aria" 5, "screen reader" 2, "wcag" 0, "a11y" 0; pull requests with "accessibility" 13, "aria" 9, "screen reader" 21 [N13]. Receptive, but a11y work is driven by one outside contributor.
- **Quasar (the component library) [N30, N33, N34].**
  - Quasar 2.25+ (2.25.0 was 2026-08-17 [N19]) added a first-party "Accessibility" page. It describes WAI-ARIA semantics, keyboard patterns and focus handling per component, cites WCAG 2.2 and the ARIA Authoring Practices, and says what stays the app's job.
  - It states: "Quasar ships no contrast enforcement, in light or dark mode", component transitions and ripple ignore `prefers-reduced-motion`, and QCarousel autoplay never pauses.
  - Positive items:
    - `QTree` has `role="tree"`/`"treeitem"` with roving tabindex, arrows, Home/End, Enter selects, Space expands.
    - `QSelect` implements the combobox keyboard contract.
    - `QSplitter` is a full window splitter.
    - `QTabs` use roving tabindex.
    - Dialog and menu focus is managed.
  - "The focus ring is keyboard-only: ... components park focus on an invisible helper so no ring flashes" [N30]. This is by design and explains your hidden-input finding, which is an upstream choice, not a bug.
  - The Quasar a11y tracking issue #18056 (opened 2025-06-24 by a member; closed 2026-08-12 by the maintainer) had every listed item ticked [N33]. Remaining open Quasar issues matching "accessibility": 2 (both Material Design 3 requests). 54 open issues and 2 open PRs in all [N35].
  - No known WCAG conformance claim: Quasar says it is a contract between framework and app.
- **NiceGUI's Quasar is old for most of its life.** 3.x ships 2.18.5, which predates the 2.25 a11y work; 4.x ships 2.35.x and includes it [N17, N19].

## What it brings for the later list

- **Remote server with login and several users.**
  - Built in: per-user `app.storage.user`, `app.storage.browser` and `app.storage.tab` (needs `storage_secret`), Redis shared storage (`NICEGUI_REDIS_URL`), an `authentication` example, and each browser client gets its own page function [N26, N5-dir].
  - One uvicorn worker only. The README says "Uses one uvicorn worker" [N11]. In 4.0, `WEB_CONCURRENCY` above 1 raises an error [N17]. Maintainers say multi-worker needs sticky sessions plus shared state and is not a supported mode [N36].
  - NiceGUI mounts inside an existing FastAPI app (`ui.run_with`, per docs search; **unconfirmed** by direct page read).
  - On Air relay: Zauberzeug-run (see CDN note above).
- **Jupyter.** No documented way to display NiceGUI views inside a notebook (**unconfirmed**). PyPI/README only say it "runs in Python's interactive mode" [N37]. A GitHub search of issues for "jupyter" returned 3 unrelated hits [N13]. The reverse direction works: `ui.anywidget` embeds Jupyter-style widgets in NiceGUI.
- **Desktop.** Native mode through `pywebview` (`native=True`) [N26].
  - Needs Chromium 121+ or Safari 17.2+ engine and, on Windows, the .NET Framework and WebView2.
  - Runs as a separate process and must call `freeze_support()` in packaged apps. Packaging is by PyInstaller or Nuitka [N26].
  - Instances in one directory share storage unless `NICEGUI_STORAGE_PATH` differs.
- **Commands callable from scripts.** NiceGUI is Python, so commands are plain Python functions. It has its own `User`/`Screen` pytest fixtures [N17]. No named-command registry exists in the kit.
- **File exchange.** Uploads (`FileUpload` with `read`, `save`, `iterate`) and download routes [N8]. Download-route and upload security fixes shipped in 3.17 and 3.18 [N15].

## Graphics

- **`ui.scene`** is three.js r187 in the browser [N3, N17]. It offers primitives, lines, polyline, text, textures, glTF/STL loaders, `point_cloud` with `set_points`, draggable objects, animated camera moves, custom `Object3D` objects written as JavaScript modules (3.16+) and a "modular object system" [N38].
  - Default 20 fps target. The docs say actual fps is lower. They give "no explicit warning about large data or specific size limits" [N38].
  - Each object travels as a message over Socket.IO from Python, so it fits annotations and overlays, not meshes with millions of cells.
- **Bigger scenes.**
  - Put vtk.js, a raw three.js, or deck.gl in a custom element and move the data as a binary file through `app.add_static_files`/a FastAPI route rather than through the socket. This is inferred, not shown in any example I opened (**unconfirmed**).
  - Another route is `ui.echart` with `echarts-gl` (2.1.0), bundled [N3].
- **Plotly.** `ui.plotly` wraps plotly.js 4.2.0, accepts plotly.py 5.13 to <8 [N2, N17]. The bundled plotly.js major changed at every NiceGUI major (2.35 → 3.1.1 → 4.2.0).
- **Mol\*.** Not bundled; would be a custom element (**unconfirmed** whether anyone did it).

## The server-driven ceiling

- **Hard limit.** "NiceGUI's Websocket connection has a limit of 1,000,000 bytes per message." Events larger than that are lost: Leaflet maps with thousands of markers hit it [N39].
  - Issue #3410 is a million-character textarea that silently desynchronised. It was fixed by a popup that warns when a message is expected to be too long (PR #4571) [N40].
  - Issue #4493 is a user whose remote browser lost the connection at about 110,000–115,000 points in a Plotly image. The maintainers said the same freeze happens in plain HTML/JS. Their advice: render the data on the server as an image and drive it with sliders and `interactive_image`; the user closed it, saying a PyQt/matplotlib program handles about 10M points and "I can't expect to replace that functionality with a web app" [N41].
- **Latency.** FAQ: blocking work must be awaited or run with `run.io_bound`/`run.cpu_bound`, else UI updates stall [N39]. Issue #5185 reports character loss in input validation with high network latency [N13]. In a 2025 discussion the maintainer said gunicorn only "covers up" a blocked event loop [N36].
- **Many open views.** 4.0 cut memory per connected client by about 14 % plus 13 % on a measured page [N17]. Large element counts are discouraged: "keep the number of elements as minimal as possible", use server-side pagination [N39]. Issue #6317 (slow `ui.select` with many options, 3.x) [N13]. No maintainer figure for clients per process [N36].
- **Slow links.** Nothing documented beyond the above. The reconnect popup and a reconnect timeout exist; a non-maintainer reported reload loops on short timeouts during connection bursts [N36].

## Who builds on it

- **Named.**
  - Zauberzeug's own RoSys robot system, ROS2 image display and ODrive GUI [N42].
  - Broh5, an HDF5 browser viewer [N42].
  - Beaver Habits (1,869 stars), a habit tracker [N43].
  - Monoquant, a trading strategy editor [N42].
  - Row-Bot (1,701 stars), an AI assistant [N43].
  - Ecosystem packages: `ex4nicegui` (211 stars), `nicegui-tabulator` (82), `nicegui-highcharts` [N6, N43].
- **A large scientific workbench on NiceGUI: none found** (**unconfirmed**; my search for "scientific/simulation/microscopy/CAD" returned none on NiceGUI, and the wiki's "scientific and engineering" list is robotics and instrument tools [N42]). Your own 18,000-line workbench would be a counter-example in scale.
- **Lasting.** First release 0.1.0 on 2021-05-14, 319 PyPI releases [N14]. Repository created 2021-05-07 [N29].

## Unknowns a build must settle

1. Whether a pip-installed plugin's `ui.element` subclass can be registered after the first page was served, and how its files are served and cached (the serving code was not shown on the page I read).
2. A dock or tab host that keeps hidden panels mounted, with vtk.js, Mol* and Plotly inside, under Quasar's CSS and 4.0's plotly.js 4.x. No example exists.
3. How Quasar's older releases behave on keyboard, contrast and focus (3.x ships 2.18.5, 4.x ships 2.35.x), and whether contributions are quick enough in practice for a carried patch.
4. The effect of the 1 MB message cap and the single worker on a shared, hosted deployment with several users and 3D data.
5. A path for Jupyter (nothing documented).

---

# 2. trame

## Gate verdicts

1. **Licence: pass.**
   - trame core is Apache-2.0 [T1, T2]. trame-client is MIT [T3]. trame-vtk is BSD-3-Clause [T4]. trame-vtklocal is Apache-2.0 [T5]. trame-vuetify, trame-quasar and trame-plotly are MIT [T6, T7, T8]. trame-dockview is MIT [T9]. trame-tauri and trame-gwc are Apache [T10, T11].
   - vtk.js is BSD-3-Clause and `@kitware/vtk-wasm` is Apache-2.0 (npm) [T12]. Vuetify and Quasar are MIT (npm) [T12].
   - Paid or non-open parts needed for a required feature: none found. Vuetify's own commercial offerings are **unconfirmed** (I did not read Vuetify's sponsorship pages).
2. **End users build nothing: pass.** The widget packages ship prebuilt files in the wheel. The trame-dockview module is `serve = {...}`, `scripts = ["…/trame_dockview.umd.js"]`, `styles = [".css"]`, `vue_use = ["trame_dockview"]`, prebuilt UMD under the package directory [T13]. The `vue-components/` source is built by the package author (npm) and not by the user [T10 README text on trame-tauri/vtklocal builds].
3. **Own layout and look: pass with care.**
   - Vue 3 `TrameApp` with `DivLayout` and `html.*` widgets gives a bare page with no Vuetify chrome, and the v4 Vue guide is written that way [T14].
   - Vuetify layouts are optional, and a React client type exists [T15].
   - trame's server state is pushed to every connected client and has its own client conventions (`trame__*` reserved names) [T2].
4. **WCAG 2.2 AA with full keyboard: no verdict from trame itself.** trame makes no accessibility statement that I found (**unconfirmed**: a search of Kitware/trame issues for "accessibility", "a11y" and "aria" returned 0). Accessibility depends on whatever component library is loaded (Vuetify, Quasar, MUI) or on your own DOM. The gap can be closed in your own components, since `DivLayout` leaves the markup to you.

## Upstream

- **Owner and funding.**
  - Kitware, Inc., a company that "offers training, support, and custom development" [T1, T16]. The README has a Sponsor button with no details [T1]. I found no grant or foundation funding for trame (**unconfirmed**; the Kitware pages I read name none).
  - Kitware states that React support beyond the first release "depends on community need or dedicated funding", and that "trame's core development is not shifting away from Vue.js" [T17]. That is an explicit statement that scope is paid-for.
- **Maintainers and bus factor.**
  - `Kitware/trame`, 151 commits since 2025-12-04: `UlysseDurand` 71, `jourdain` 49, `finetjul` 11 [T18].
  - trame-client (85 commits): `jourdain` 38. trame-vtk (78): `jourdain` 25, `UlysseDurand` 16. trame-vtklocal (208): `jspanchu` 84, `jourdain` 75 [T18].
  - About two to three people, one of them (`jourdain`, Sebastien Jourdain) in all the core pieces. Many commits are `semantic-release` bots (release automation).
- **Size.** trame: 716 stars, 90 forks, 685 commits, 22 open issues, 7 open PRs [T1, T19]. trame-client 13 stars, trame-vtk and others single digits to low tens [T3, T4]. vtk.js: about 1.6k stars, 410 commits in 12 months, 126 npm releases in 12 months [T20, T12].
- **Releases in 36 months.** trame core (PyPI/GitHub): 3.4.0 (2023-12-11) … 3.12.0 (2025-08-18), 3.13.0 (2026-05-10), 3.13.2 (2026-05-15), **4.0.0 (2026-09-09)** [T21, T22]. Earlier major: **3.0.0 on 2023-07-20**, which made Vue 3 the default [T23].
  - Gaps: no core release between 3.12.0 (2025-08-18) and 3.13.0 (2026-05-10), about nine months.
  - Satellite packages release more often. In the last 12 months: trame-client 19, trame-vtk 21, trame-vtklocal 29, trame-rca 32, trame-vuetify 8, trame-plotly 1 (PyPI JSON).
- **What broke at each major.**
  - **3.0** [T23, T24]: default client changed from Vue 2 to Vue 3 (set `client_type` explicitly to avoid surprises); slimmer core, so Vuetify and VTK must be installed separately; widget APIs differ between Vue 2 and 3 (Vuetify widgets split into `vuetify2`/`vuetify3`). Vue 2 "remains supported" and is expected to work "forever" (the page also contradicts itself on the date of the default switch).
  - **4.0** [T25, T17]: adds React as a second client type (`client_type="react"`, with `react.Bind`, `react.Callback`, MUI, trame-rca, trame-vtklocal). Kitware says it describes no breaking changes. The release notes' only feature line is "Bump dependencies to enable react" and chores (setuptools to hatchling) [T21]. Kitware states it does not plan feature parity between the two client types and recommends Vue for new projects [T17].
- **Stated policy on deprecation and LTS.** None found (the version guides cover migrations only [T24]). PyWebVue was deprecated in favour of the trame suite at v2 [T24]. Vue 2 support is "forever" per the v2→v3 guide [T23]. Satellite widgets carry a `trame-maintenance-program` GitHub topic, but I found no definition of what it promises (**unconfirmed**).
- **How tightly bundled libraries are pinned.** Per widget package and rarely updated; the README text asks users to "reach out" to Kitware to upgrade:

  | Package | Bundled library (per README) | Upstream now |
  |---|---|---|
  | trame-client | vue 3.5.13 (Vue 3), vue 2.7.16 (Vue 2) | Vue 3.5.44 (NiceGUI's pin) |
  | trame-vuetify | Vuetify 3.12.10 (Vue 3), 2.7.1 (Vue 2) [T6] | **Vuetify 4.3.6** (npm); 4.0 was 2025-12-30 [T12] |
  | trame-quasar | quasar 2.12.4 [T7] | Quasar 2.36.0 |
  | trame-plotly | plotly.js-dist-min 3.0.0 [T8] | plotly.js 4.3.1 |
  | trame-dockview | dockview 7 (v2.0.0, 2026-08-23) [T9] | dockview-core 8.11.1 |
  | trame-vtk | vue-vtk-js 3.3.4 [T4] | vtk.js 38.2.2 |

  A widget can be installed at the version you need only if its maintainers rebuild it (the user cannot swap the bundled library).
- **Documentation for building on it.** A VitePress guide, a tutorial and API docs on Read the Docs [T26]. Context7 has `/kitware/trame` (1,430 snippets, reputation High), `/kitware/trame-vtklocal` (397) and `/kitware/trame-plotly` (339) [T27]. Several guide pages I tried returned 404 or truncated content (for example the guide "performance", "custom widget" and "apps" URLs). The docs of how to write your own widget module were not found as a page; I derived the contract from a shipped module [T13].
- **Announced future.** React client type (v4) [T25]. In-browser VTK.wasm "still at its infancy ... plans to make it the default for local rendering" [T5]. A Kitware post (2024-10-16) calls the VTK.wasm widget "a more robust solution to local rendering with VTK and trame than the current one which relies on vtk.js" [T28]. No end-of-life notice for vtk.js. Version 1.x of trame-vtklocal drops support for VTK before 10 [T5].
- **AI-maintainability.** Python-first and Vue 3; the layout language is trame's own binding syntax (`v_model=("count", 2)`, `{{ }}`), which is less mainstream than plain Vue and documented mostly in trame's own guide [T14].

## Run-time plugins

- **Mechanism: module dictionaries.** A trame widget package defines a module with four fields. Verified for trame-dockview [T13]:

  ```
  serve = {"__trame_dockview_<ver>": <path to the package's serve dir>}
  scripts = ["…/trame_dockview.umd.js"]; styles = ["…/trame_dockview.css"]
  vue_use = ["trame_dockview"]
  ```

  The server hosts the directory, the client loads the UMD script and calls `Vue.use` on the global it defines. The Python side then exposes widget classes (`from trame.widgets import dockview`) that emit the Vue tags [T9]. No Node is needed at run time, since the UMD is shipped in the wheel. Some packages build with npm at release time (`vue-components/`), as trame-vtklocal and trame-tauri do [T5, T10].
- **Generic helpers on the client side.** `trame.widgets.client` has `JSEval` ("executes JavaScript code"), `Script` (injects a global script tag), `Style`, `Handler`, `register_external_script`, `ClientTriggers` and `ServerTemplate` [T29]. A plugin can therefore load plain JS and run it against an element without writing a Vue component.
- **Framework-neutral?** Possible: a UMD bundle can mount whatever it wants into a `<div>` it receives. But the registration hook (`vue_use`) is Vue-specific. The React client type is a separate path (MUI, `react.Bind`) [T25]. A module contract that serves both client types is **unconfirmed**; I did not find React module docs. Python-side discovery is by import: the app imports the widget module and calls `server.enable_module` (inferred, **unconfirmed** for the exact API).
- **Contract stability.** The `serve/scripts/styles/vue_use` shape is the same at v3 and v4 in the files I opened (trame-dockview 2.0.1, 2026-09-17 [T13]). The v2→v3 guide says "each trame module includes both its client and server sides" [T24]. The Vue 2 / Vue 3 split means widgets must name their client types. Stability beyond that is **unconfirmed**.

## Docking

- **Exists: `trame-dockview`** (Kitware, MIT) [T9, T30].
  - It wraps `dockview` (Vue 3). The README names dockview-vue 7.0.4. The CHANGELOG: v1.0.0 2025-06-24 (PyPI), 1.4.0 2026-07-15 "Add layout persistence and panel lifecycle events" and "Harden panel replay and layout restore", **2.0.0 2026-08-23 "Upgrade to v7"** and breaking removal of the Replit theme, 2.0.1 2026-09-17 [T30, T31].
  - Python API: `DockView` widget, `add_panel(panel_id, title, template_name)`, panel content from `DivLayout` templates (one VTK view per panel in the example). Themes: Abyss, Dark, Dracula, Light, VisualStudio [T9].
  - Weak points: 1 star, 1 watcher, 3 forks, 43 commits; the README says it is meant to be a trame dependency and "only the bundled dockview version is exposed; more capabilities would need a request" [T9]. Its docs do not state whether tabs move between groups; dockview itself does support that (**unconfirmed** in this wheel).
- **Also:** `trame-grid-layout` (Vue 2 only) [T32]. Nothing for NiceGUI-style `splitter` beyond Vuetify/MUI components.
- **Independent of trame.** `dockview-core` (MIT) and `golden-layout` 2.6.0 (MIT) can be used in any front end [T12 npm]. dockview moved from v5 to v8 during 2026 (2026-02-16, 2026-05-02, 2026-06-22, 2026-08-10) [T12 npm], so any wrapper must track majors.

## Accessibility

- **trame's own position.** None found (0 issues matching "accessibility", "a11y" or "aria" in Kitware/trame and in trame-vuetify) [T18, GitHub search]. **unconfirmed** beyond that.
- **Vuetify (the default UI library).**
  - Its docs say components "provide keyboard interactions for all mouse-based actions and utilize HTML5 semantic elements where applicable". The page documents activator-slot ARIA attributes and `v-menu` keyboard navigation, and claims no WCAG level [T33].
  - Open issues in Vuetify matching a11y terms: "a11y" 9, "accessibility" 14, "aria" 19, "wcag" 3, "keyboard" 16, out of 209 open issues and 100 open PRs (GitHub search). Examples: `v-select` opens on mouse-down, violating WCAG 2.5.2, open since 2025-04-01 (#21192); `v-snackbar` not detected consistently by screen readers, open since 2024-03-29 (#19513); `aria-disabled` request (#22071) [T34].
  - Receptiveness: a sample was not measured. The project has an a11y feature label in docs (`features: label: 'a11y'`), and most commits are by one contributor (505 of the first 800 commits, `J-Sek`) [T33, T18].
- **Quasar through trame-quasar.** It bundles Quasar 2.12.4 (README) [T7], which predates the a11y work in 2.25 [T30 section 1]. trame-quasar is a niche package: 6 stars, 16 commits [T7].
- **MUI in React mode.** Documented in Kitware's v4 post as an option; I did not check MUI's accessibility status [T25].

## What it brings for the later list

- **Remote server, login, many users.**
  - The documented model is a launcher: wslink's Python launcher "starts a new process per user session", behind Apache or nginx; Kitware ships Docker images and a cookiecutter, and a CapRover route [T35, T36]. In the Docker setup each process runs as the same `trame-user`, and "per-user data separation has to be handled in your app code" (forum answer; search summary) [T35].
  - Kitware's answer to "multiple users": "bundling it with the trame docker image will make it multi-client automatically" [T37].
  - There is a nomad variant (`trame-launcher-nomad`) and HPC options (Open OnDemand template, Analytics Gateway) [T38, T39].
  - No built-in login. The one auth-related widget is `trame-gwc` (Girder Web Components: "authenticate to girder and manage files, jobs and accesses"), 3 stars [T11].
  - Server state is shared by every client connected to one process (the API pushes deltas "to all connected clients"; `state.client_only` keeps a variable in the browser). Per-client state inside one process is **unconfirmed** [T2, search summaries].
  - The nginx guide says the default WebSocket proxy settings cause periodic disconnects and gives keepalive and 360 s timeouts [T40].
- **Jupyter.** First-class.
  - `await app.display_cell(height="600px")`, or just returning the app in JupyterLab. Colab works from trame-client 3.13.1 [T41].
  - `trame-jupyter-extension` reuses the Jupyter WebSocket and serves HTML from the Jupyter server; JupyterLab 4 needs the latest release, JupyterLab 3 needs <2 [T42].
  - Other pieces: `jupyter-trame-proxy`, `jupyterlab-trame-manager` (Jülich Supercomputing Centre), and PyVista's trame backend [T43].
  - One report said the older JupyterLab 3 extension broke `ipywidgets` because both create a comm on the same kernel connection (forum thread; fix status **unconfirmed**). Notebook 7, VS Code and JupyterLite are not covered in the pages I read [T42, T41].
- **Desktop.**
  - PyInstaller plus either PyWebView (`python -m trame.app.demo --app`) or Tauri (`trame-tauri`: file dialogs, multi-window, app bundler) [T44, T10].
  - trame-tauri is immature: 15 stars, usage docs "to come", no releases shown on the page [T10].
  - Desktop builds still need a Python bundle.
- **Commands callable from scripts.** trame has `ctrl` functions and a `controller` decorator on the server; scripts call plain Python. There is no named-command registry (**unconfirmed**, not found).
- **File exchange.** `trame-vtk`/VTK readers read the standard scientific formats natively on the server (VTK, ParaView); this is a property of VTK, not of the kit, and I did not verify a trame upload widget.

## Graphics

- **Three ways to draw 3D.** From `trame-vtk` [T4]:
  - **`VtkRemoteView`**: the server renders and sends images (needs a GPU or EGL/OSMesa on the server; the docs warn that Mesa EGL can silently run slowly) [T45]. `interactive_quality`/`interactive_ratio` trade image quality against latency.
  - **`VtkLocalView`**: "only geometry goes to the browser, where vtk.js renders it"; "The server does not need a GPU".
  - **`VtkRemoteLocalView`** switches between the two.
  - **`trame-vtklocal`** (VTK.wasm in the browser) [T5]. It needs VTK 9.4–9.6 for 0.16.x, VTK 10 for 1.x; wasm32/wasm64 builds; meshes above 4 GiB need wasm64; a threaded build needs `SharedArrayBuffer` headers. It is described as "still at its infancy"; known unsupported items include `vtkBalloonWidget` and `vtkChartXY` scatter plots. Marshaling covered 18 manual and 366 auto-generated classes of more than 3,000 (Oct 2024) [T28]. Latest on PyPI: 1.8.1, 29 releases in 12 months.
- **Size evidence.**
  - Kitware's docs: in local rendering "the data must be transferred to the client", and "this transfer may be too slow, and the data may be too large for the browser to manage" (search excerpt of trame docs) [T46]. I did not find a number for cells.
  - A forum case: about 5,800 actors stopped displaying in `VtkLocalView`; using one `vtkGlyph3DMapper` plus `VtkRemoteView` allowed a 100×100×100 grid of cones (1M glyphs) [T47].
  - A trame-vtklocal issue reports the busy indicator resetting with large models [T46].
- **Strengths without trame.** `@kitware/vtk.js` (BSD-3-Clause) works in any front end; 38.2.2 on 2026-12-04, 126 npm releases in 12 months, a new major every 1–4 months (35: 2026-02-27, 36: 2026-05-21, 37: 2026-09-13, 38: 2026-10-26) [T12, T20]. `@kitware/vtk-wasm` (Apache-2.0, 3.0.6 on 2026-10-13) is "available for a pure JavaScript client" [T5, T12]. These are separate from trame's server. Kitware's own comparison: vtk.js "was never to fully match VTK capabilities" [T28].
- **Plotly.** `trame-plotly` bundles plotly.js-dist-min 3.0.0 and is quiet (1 PyPI release in 12 months) [T8].
- **Mol\*.** No trame package found in Kitware's 36-package widget catalog [T15].

## The server-driven ceiling

- **Design.** wslink WebSocket carrying state deltas, with binary attachments, and server-side VTK. The architecture lets the server do the heavy work and send images (remote) or geometry (local).
- **What the docs and users say.**
  - Local rendering moves the data to the browser, which can be too slow or too large (above) [T46].
  - Remote rendering sends only images, with settings to reduce quality during interaction [T4].
  - A user reported the Python server halting at larger grid sizes, unresolved in the thread [T47].
  - A forum user's multi-user EGL/OSMesa deployment crashed frequently; Kitware asked about the proxy and GPU access, with no resolution shown [T48].
- **Many open views.** One process per user session in the launcher model, so cost scales with users, not with views. Not measured in any source I read.
- **Slow links.** Remote rendering image streaming has its own latency; I found no trame-specific numbers (**unconfirmed**; a search found only general papers).
- **Message size.** `TRAME_WS_MAX_MSG_SIZE` and `TRAME_WS_HEART_BEAT` environment variables exist [T26]. Their defaults are **unconfirmed**.

## Who builds on it

- **Kitware's own products and partners.**
  - `trame-slicer` (3D Slicer on the web) and "Faster and better 3D Slicer rendering customization" [T1 site list, T49].
  - ParaView web exposure (5.13) [T49].
  - Peacock for MOOSE, and VERACore [T49]. These are blog titles on Kitware's trame page, not read in full.
  - Jülich Supercomputing Centre's JupyterLab Trame Manager [T49, T43].
  - **Pan3D**, named as the current user of trame-vtklocal [T5].
  - PyVista's Jupyter backend [T43].
  - Analytics Gateway by InfiniteTactics [T39].
- **Scale and persistence.** First release listed 2.2.4 (2022-12-12) on GitHub, 3.0.0 in 2023-07, 4.0.0 in 2026-09 [T21]. Contributors outside Kitware are visible but few (`Jo-Byr`, `munozco`, `Justineantoine` in commit samples; affiliation **unconfirmed**) [T18]. Satellite packages show large gaps (trame-quasar bundles Quasar 2.12.4; trame-plotly releases rarely).

## Unknowns a build must settle

1. How a third-party module registers a framework-neutral component under both client types, and how it discovers itself from an installed wheel without the app naming it.
2. Whether a docking workspace holding Plotly, a molecule viewer and 3D panels works on `trame-dockview` (1 star; wrapper pinned to a dockview major that upstream has since passed), or has to wrap `dockview-core` directly.
3. How trame behaves for a million-cell mesh with cut planes and animation in each of `VtkLocalView`, VTK.wasm and remote rendering on a shared server (no number in any source), and how much of that needs trame as opposed to vtk.js or vtk-wasm used alone.
4. Per-client state and login inside one process (the documented model is process-per-session behind a launcher).
5. Whether the accessible parts hold under Vuetify 3.12 (one major behind) or a bare `DivLayout`.

---

# Sources

All opened on 2026-12-04 unless noted. N = NiceGUI, T = trame and related.

**NiceGUI**
- N1 https://github.com/zauberzeug/nicegui (repository page)
- N2 https://raw.githubusercontent.com/zauberzeug/nicegui/main/pyproject.toml
- N3 https://raw.githubusercontent.com/zauberzeug/nicegui/main/DEPENDENCIES.md (and package.json at /main/package.json)
- N4 https://github.com/zauberzeug/nicegui-highcharts
- N5 https://github.com/zauberzeug/nicegui/tree/main/examples/node_module_integration (README, `number_checker.py`, `number_checker.js` raw files); examples directory https://github.com/zauberzeug/nicegui/tree/main/examples
- N6 GitHub search results for repositories mentioning nicegui (ex4nicegui, nicegui-tabulator, nicegui-component-based, rosys) via the GitHub API
- N7 https://github.com/zauberzeug/nicegui/issues/5147 (issue body with generated HTML)
- N8 https://github.com/zauberzeug/nicegui/releases/tag/v3.0.0
- N9 https://github.com/zauberzeug/nicegui/blob/main/README.md
- N10 https://raw.githubusercontent.com/zauberzeug/nicegui/main/CONTRIBUTING.md
- N11 same README (sponsors, architecture, "one uvicorn worker")
- N12 GitHub commit search, `repo:zauberzeug/nicegui`, committer-date after 2025-12-04 (698 commits)
- N13 GitHub issues and PRs: https://github.com/zauberzeug/nicegui/issues/3050, /3410, /4493, /5185, /6165, /6215, /6310, /6341, /6361, /6379, /6317, /5839, /3033; PRs /5790, /5795, /5811, /6052; search counts via GitHub search API
- N14 https://pypi.org/pypi/nicegui/json
- N15 https://github.com/zauberzeug/nicegui/releases (and the GitHub releases API for the full list)
- N16 https://github.com/zauberzeug/nicegui/releases/tag/v2.0.0
- N17 https://github.com/zauberzeug/nicegui/releases/tag/v4.0.0 and /v4.1.0
- N18 https://registry.npmjs.org/quasar (publish dates)
- N19 same registry, 2.19.0 on 2026-03-24, 2.25.0 on 2026-08-17, 2.35.3 on 2026-11-09, 2.36.0 on 2026-11-26
- N20 https://github.com/zauberzeug/nicegui/blob/main/SECURITY.md
- N21 https://nicegui.io/documentation/section_configuration_deployment (On Air, native, storage, Docker, proxy)
- N22 https://context7.com via the Context7 resolver (`/zauberzeug/nicegui`)
- N23 https://nicegui.io/documentation/element
- N24 https://raw.githubusercontent.com/zauberzeug/nicegui/main/nicegui/element.py
- N25 https://raw.githubusercontent.com/zauberzeug/nicegui/main/nicegui/elements/scene/scene.js
- N26 section_configuration_deployment page (esm, native mode, storage); https://nicegui.io/documentation/section_configuration_deployment#native_mode
- N27 https://nicegui.io/documentation/anywidget
- N28 https://github.com/zauberzeug/nicegui/issues/4163
- N29 GitHub repository search via the API (`nicegui dockview OR golden-layout OR docking OR lumino`)
- N30 https://github.com/quasarframework/quasar/blob/dev/docs/src/pages/options/accessibility.md (read through the GitHub contents API, commit 7ebeed07)
- N31 npm registry pages for `dockview-core` and `golden-layout`
- N32 https://github.com/zauberzeug/nicegui/pull/5790
- N33 https://github.com/quasarframework/quasar/issues/18056
- N34 Quasar docs fragments via code search (QTooltip, QCarousel, QScrollArea, QMarkupTable accessibility sections)
- N35 https://github.com/quasarframework/quasar (open issues 54, PRs 2)
- N36 https://github.com/zauberzeug/nicegui/discussions/1539
- N37 https://pypi.org/project/nicegui/ (feature list)
- N38 https://nicegui.io/documentation/scene
- N39 https://github.com/zauberzeug/nicegui/wiki/FAQs
- N40 https://github.com/zauberzeug/nicegui/issues/3410
- N41 https://github.com/zauberzeug/nicegui/issues/4493
- N42 https://github.com/zauberzeug/nicegui/wiki (community projects)
- N43 GitHub repository search by stars for "nicegui" (beaverhabits, row-bot, ex4nicegui)

**trame and Kitware**
- T1 https://github.com/Kitware/trame
- T2 https://trame.readthedocs.io/en/latest/ and the core.state search excerpt https://trame.readthedocs.io/en/latest/core.state.html
- T3 https://github.com/Kitware/trame-client
- T4 https://github.com/Kitware/trame-vtk
- T5 https://github.com/Kitware/trame-vtklocal
- T6 https://github.com/Kitware/trame-vuetify
- T7 https://github.com/Kitware/trame-quasar
- T8 https://github.com/Kitware/trame-plotly
- T9 https://github.com/Kitware/trame-dockview
- T10 https://github.com/Kitware/trame-tauri
- T11 https://github.com/Kitware/trame-gwc
- T12 npm registry: https://registry.npmjs.org/@kitware/vtk.js, /@kitware/vtk-wasm, /vuetify, /quasar, /dockview-core, /golden-layout
- T13 https://github.com/Kitware/trame-dockview/blob/main/src/trame_dockview/module/__init__.py (via the GitHub contents API)
- T14 https://raw.githubusercontent.com/Kitware/trame/master/docs/vitepress/guide/vue/getting_started.md (commit 37c8535)
- T15 https://kitware.github.io/trame/guide/intro/widgets.html
- T16 https://www.kitware.com/trame/about/
- T17 https://www.kitware.com/trame-v4-your-react-investment-now-driven-by-python/ (10 Sept 2026)
- T18 GitHub commit search for Kitware/trame, trame-client, trame-vtk, trame-vtklocal, vtk-js, vuetifyjs/vuetify, quasarframework/quasar
- T19 GitHub search API counts for Kitware/trame (22 open issues, 7 open PRs)
- T20 https://github.com/Kitware/vtk-js
- T21 https://github.com/Kitware/trame/releases (release list; v4.0.0 body at /releases/tag/v4.0.0)
- T22 https://pypi.org/pypi/trame/json and the registry JSON for trame-client, trame-vtk, trame-vtklocal, trame-vuetify, trame-plotly, trame-rca
- T23 https://kitware.github.io/trame/guide/versions/trame_v2-3.html
- T24 https://kitware.github.io/trame/guide/versions
- T25 https://kitware.github.io/trame/guide/versions/trame_v3-4.html
- T26 https://trame.readthedocs.io/en/latest/ (links, environment variables)
- T27 Context7 resolver (`/kitware/trame`, `/kitware/trame-vtklocal`, `/kitware/trame-plotly`)
- T28 https://kitware.com/vtk-wasm-and-its-trame-integration (16 October 2024)
- T29 https://trame.readthedocs.io/en/latest/trame.widgets.client.html
- T30 https://pypi.org/project/trame-dockview/
- T31 https://raw.githubusercontent.com/Kitware/trame-dockview/main/CHANGELOG.md
- T32 widget catalog T15 (trame-grid-layout, Vue 2)
- T33 https://github.com/vuetifyjs/vuetify/blob/master/packages/docs/src/pages/en/features/accessibility.md (via the GitHub contents API)
- T34 Vuetify issues #21192, #19513, #22071 via GitHub search results
- T35 web search results on multi-user deployment (discourse.vtk.org threads 8505, 12345, and the debian-hosted docker `run.sh`), and the launcher notes therein
- T36 https://kitware.github.io/trame/guide/deployment/cloud.html
- T37 https://discourse.vtk.org/t/how-to-enable-multiple-users-access-in-a-web-built-using-the-trame-framework/12345
- T38 https://github.com/Kitware/trame-launcher-nomad (named in search results only; not opened)
- T39 https://raw.githubusercontent.com/Kitware/trame/master/docs/vitepress/guide/deployment/hpc.md (commit 37c8535)
- T40 deployment/nginx.md in the same commit
- T41 https://kitware.github.io/trame/guide/jupyter/intro.html
- T42 https://kitware.github.io/trame/guide/jupyter/extension.html
- T43 search results listing `jupyter-trame-proxy`, `jupyterlab-trame-manager`, `docs.pyvista.org/user-guide/jupyter/trame` (not opened)
- T44 deployment/desktop.md and docker.md in the same commit
- T45 docker.md ("EGL Caution")
- T46 search results excerpting trame docs and https://gh.r-mj.com/Kitware/trame-vtklocal/issues/45 (not opened)
- T47 https://discourse.vtk.org/t/trame-performance-with-many-actors-or-a-large-structured-grid/12773
- T48 https://discourse.vtk.org/t/multi-user-for-trame/12791
- T49 https://kitware.github.io/trame/ (blog titles listed)
