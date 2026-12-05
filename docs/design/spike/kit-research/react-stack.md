# Candidate: own application from libraries (React + TypeScript, React Aria Components, a docking library, own plugin loader)

Research date: 4 December 2026. Desk research only; nothing installed or run. Every claim has a URL I opened (via fetch or search result) in the Sources section; "**unconfirmed**" marks what I could not verify. Many GitHub "Releases" panels rendered empty in my fetch tool, so release dates come from npm / PyPI metadata (registry.npmjs.org, api.deps.dev), which I name. Commit-author counts (bus factor) could not be read for any project (GitHub contributor graphs did not render); where I give a maintainer count it is from npm's maintainer list, which is a weaker signal.

## Gate verdicts

**The stack as a whole is not one candidate but four choices. Verdicts per part:**

| Part | Gate 1 licence | Gate 2 prebuilt | Gate 3 look | Gate 4 WCAG 2.2 AA + keyboard |
|---|---|---|---|---|
| React (19.3) | MIT: **unconfirmed** (I did not open the licence file; widely known, not verified here) | yes | yes | n/a (library) |
| React Aria Components 1.23 | Apache-2.0 (adobe/react-spectrum repo page) passes | yes | unstyled by design, passes | strong claims, no WCAG conformance claim (see Accessibility) |
| **Dockview 8.11.1** | core MIT; `dockview-enterprise` is proprietary/commercial. **Passes only if no enterprise feature is required.** Keyboard docking and spatial keyboard navigation are enterprise-only | yes | yes (CSS themes) | **fails as shipped for WCAG 2.2 AA keyboard operation of layout rearrangement** unless the project adds its own keyboard commands; broader keyboard operation (`keyboardNavigation`) is documented as enterprise |
| **FlexLayout** (`flexlayout-react` 0.11.2) | MIT (LICENSE file) though npm metadata says ISC: both permissive; passes | yes | yes | **closest as shipped**: ARIA tabs, splitter `separator` with arrow resize, remappable shortcuts, focus movement between tabsets. Documented gap: keyboard *moving/reordering* of tabs not described. No WCAG level claimed |
| rc-dock 5.0.0 | Apache-2.0, passes | yes | yes | **no keyboard/ARIA statement found in README; unconfirmed. Treat as failing** until audited |
| Golden Layout 2.6.0 | MIT (1.0.x of the npm package was CC BY-NC; 1.5+ MIT) passes | yes | yes | no a11y statement found; last release 26 Sep 2022. **Treat as failing/unmaintained** |
| Lumino `DockPanel` | BSD-3-Clause (npm + LICENSE) passes | yes | yes | TabBar has `tablist`/`tab`/`aria-selected`/roving tabindex/arrow keys (source), but DockPanel has **no keyboard-driven move or resize** (source) |
| Module Federation 2.0 runtime | MIT | plugin built separately: yes | n/a | n/a |
| Native ES modules + import maps | web platform | yes | n/a | n/a |
| SystemJS 6.15.1 | MIT | yes | n/a | n/a |
| single-spa | licence type not shown by my fetch: **unconfirmed** | yes | n/a | n/a |

Plain statements:
- **No docking library passes Gate 4 as shipped, with complete keyboard operation including rearranging the layout.** FlexLayout comes nearest. Dockview's free package has WAI-ARIA tabs semantics and in-strip arrows; its F6 group cycling and keyboard docking are labelled Enterprise.
- A gap can be closed by the project's own named commands calling the layout model API (for example "move tab to group", "split", "resize by step"), which also satisfies WCAG 2.2 SC 2.5.7 (dragging alternative) and fits the brief's "every action is a command". That needs the model API to expose those moves; I verified this for none of them. **Unconfirmed.**
- Dockview's licence split exists since 7 Aug 2026 (8.0.0); the core's stated promise is that nothing previously free was removed.

## Upstream

### React
- Owner: since 24 Feb 2026 the **React Foundation under the Linux Foundation** (announced 7 Oct 2025). Eight Platinum members: Amazon, Callstack, Expo, Huawei, Meta, Microsoft, Software Mansion, Vercel. Meta committed five years and over USD 3 million (via Linux Foundation / press summary). Technical governance is separate from the board; at launch it was a provisional leadership council with a structure still to be announced, and repository transfer was incomplete. Critics (The New Stack) note Meta keeps a supermajority on the corporate governance committee for about 2.5 years and employs most of the core team.
- Releases (react.dev/versions): 18.3.0 25 Apr 2024; **19.0.0 5 Dec 2024**; 19.1.0 28 Mar 2025; 19.2.0 1 Oct 2025; **19.3.0 9 Sep 2026**. No React 20 announced on the blog index as of today.
- Breaking changes at 19.0: removed `propTypes`/`defaultProps` on function components, legacy context, string refs, `createFactory`, `ReactDOM.render`/`hydrate`/`unmountComponentAtNode`/`findDOMNode`, `react-dom/test-utils`; **UMD builds removed**; new JSX transform required; TypeScript changes (global `JSX` namespace removed, `useRef` needs an argument); uncaught render errors no longer rethrown. Consequence for a plugin platform: the shared-React-by-script-tag route is gone; sharing has to be by import map or bundler externals.
- Security: critical RCE in React Server Components 3 Dec 2025 plus two more 11 Dec 2025 (fixed 19.0.1, 19.1.2, 19.2.1). Server Components are not used by a client-only SPA, but it is a recent incident.
- React Compiler: **v1.0 stable 7 Oct 2025** (beta 21 Oct 2024). Optional.
- Create React App deprecated 14 Feb 2025; Vite, Parcel or Rsbuild recommended.
- Documentation: react.dev, versioning policy page exists (not opened). Maximum mainstream for AI coding agents.

### React Aria Components (Adobe)
- Owner: Adobe (`adobe/react-spectrum`, Apache-2.0, 16.1k stars, 571 open issues, 150 open PRs on the repo page 4 Dec 2026; this repo also holds React Spectrum, React Stately, Internationalized). Funding is Adobe; no foundation. Maintainer count **unconfirmed**.
- Releases (deps.dev npm): ~25 stable versions from 1.6.0 (15 Jan 2025) to **1.23.0 (2 Dec 2026)**, roughly one minor every 4 to 8 weeks. Latest notable: 1.20.0 added PreviewTrigger, TokenField (alpha), context menu trigger.
- Stability policy: **no versioning or stability policy page found** in the docs index; some releases carry `UNSTABLE_` APIs (for example `UNSTABLE_Toast`). Toolbar and Autocomplete hook packages appeared as pre-release (`3.0.0-beta`, `3.0.0-rc`) in 2025 release notes; whether they are stable now is **unconfirmed**. A `3.0.0-nightly` npm tag exists (suggests a 3.0 line is in preparation; unconfirmed).
- Controls (react-aria.adobe.com/llms.txt, current index): Tree, NavigationTree, Table, Tabs, NumberField, Select, ComboBox, Menu (including context menu), Modal/Popover (dialog), **Autocomplete** (its page says it builds command palettes), Toolbar, Drag and Drop guide (+ DropZone), Disclosure, TagGroup, GridList, ListBox, Virtualizer, Toast, Slider, DatePicker, ColorPicker. **No Splitter / resizable-panels component in the index**; that comes from the docking library.
- Accessibility claims: behaviour follows WAI-ARIA Authoring Practices; tested with VoiceOver (macOS, iOS), JAWS and NVDA (Windows, Firefox/Chrome), TalkBack. **No WCAG conformance claim** on the quality page; it points to WCAG 2.2 for design. Documents false positives from automated tools.
- A11y issue tracking: label `accessibility` shows 146 results; recent ones answered/closed (for example #10220 closed 12 Oct 2026, #9916 closed 25 Jun 2026) while some stay open (#10917 opened 4 Nov 2026, #10310 opened 7 Jul 2026, #9737 opened 4 Mar 2026). Responsiveness is visible in closed items; speed not measured.
- Docs: extensive, with testing guides per component and an `llms.txt`/`.md` doc set, good for AI agents.

### Docking libraries

**Dockview** (`dockview-react`/`dockview-core` 8.11.1, 3 Dec 2026)
- Owner: `dockview` GitHub org / "Dockview Ltd" (site footer 2026); creator Matt (mathuo) is the only named person. npm maintainer: one (mathuo). Funding: now commercial enterprise licences. 3.6k stars, 73 open issues, 28 open PRs.
- **Licence split**: 7 Aug 2026 blog and 8.0.0. Everything MIT except `dockview-enterprise` (proprietary; source readable in the same repo; per developer per year, unlimited apps; local evaluation with watermark, production needs a key; 30-day trial; npm package first published 3 Jul 2026, latest 8.11.1).
- **Enterprise-only per licence table**: advanced overflow (search/recent-first), multi-row tabs, pinned tabs, DnD compass, smart guides, auto-hide edge groups, dock-to-edge groups, layout history, **spatial keyboard navigation, keyboard docking**. The keyboard page and `keyboardNavigation` option are labelled Enterprise. Free: tab context menus (briefly mislabelled enterprise, corrected), popout windows, floating groups.
- Free a11y (accessibility page): tablist/tab/tabpanel with `aria-selected`/`aria-controls`; groups are regions; floating groups non-modal dialogs; roving tabindex with arrows, Home/End, Enter/Space "always on"; `:focus-visible` outlines; live-region announcements per window. **No WCAG claim.** Open a11y bugs on 4 Dec 2026: #1802 invalid `aria-level` on floating dialog (opened 3 Dec 2026), #1012 titlebar buttons not keyboard focusable (opened 25 Sep 2025), #1052 keyboard navigation question (opened 27 Dec 2025); #1372 `:focus-visible` closed 23 Jun 2026. Responsiveness: improvements shipped, but older a11y issues closed in a batch on 10 Sep 2026.
- Release history (npm `time`): 1.6.0 Mar 2023; 1.15.x Jul 2024; **2.0.0 3 Nov 2024; 3.0.0 29 Dec 2024; 4.0.0 12 Mar 2025; 5.0.0 16 Feb 2026; 6.0.0 2 May 2026; 8.0.0 10 Aug 2026**; 8.11.1 3 Dec 2026. Eight major versions in about 24 months; 8.7 to 8.11 shipped between 26 Oct and 3 Dec 2026. 8.0 was described as additive, with two listed breaking changes (reported panel dimensions now exclude the header; `moveToNext/Previous` renamed, old names deprecated). What broke in 2.x to 7.x: **unconfirmed** (I did not open the migration guides).
- Content mounting: default `onlyWhenVisible` removes hidden panels from the DOM (state lost); `always` keeps them hidden by CSS. Docs warn that re-parenting an iframe reloads it. Popouts: native window with its own nested layout, needs same-origin blank `/popout.html`, CSS copied automatically, overlays render in the popout document (use `ownerDocument`); no statement on remount or state preservation in popouts. **Layout save/restore**: yes (serialisation API; not opened). No ARIA/keyboard claim beyond above.
- Matches the known facts supplied: `keyboardNavigation` needs the enterprise package.

**FlexLayout** (`flexlayout-react` 0.11.2, 16 Nov 2026)
- Owner: Caplin Systems Ltd (copyright 2017). npm maintainer: `nealus` (one). 1.4k stars, 7 open issues, 5 open PRs (4 Dec 2026). Licence: MIT file; npm says ISC; both fine.
- Releases: 0.5.0 Sep 2020; 0.6.0 Nov 2021; 0.7.0 Apr 2022; 0.7.15 14 Nov 2023; **0.8.0 12 Sep 2024; 0.9.0 25 Apr 2026; 0.10.0 14 Jul 2026; 0.11.0 11 Sep 2026**; 35 releases since Dec 2023 (30+ of them in 2026). Still 0.x: no stability promise; breaking changes at 0.8, 0.9, 0.10 **unconfirmed**.
- A11y: README lists ARIA roles, keyboard operation with configurable keymap, visible focus; `docs/accessibility.md` details: tablist/tab/tabpanel, splitters as `separator` with `aria-value*` and arrow resizing, menus with `menuitem`, `aria-keyshortcuts`, focus movement between tabsets (off by default). Only WCAG reference: 2.1.4 Character Key Shortcuts. **Known gaps: none listed; moving/reordering tabs by keyboard not described; popout a11y not mentioned.** Issue #511 "Accessibility support and roadmap" closed 2 Oct 2026, which tracks the 2026 release burst. Many issues closed in one batch on 2 Oct 2026; two 2025 issues (#512 popouts with shadcn dialogs, #513) open and stale.
- README: preserved component state when tabs move; popout external windows (`enablePopout`); floating panels; tab groups; sublayouts; save/restore via model JSON (**unconfirmed in detail**). Past issue #482 "Mount/Unmount problem on MOVE_NODE" closed Apr 2025; open #532 (12 Nov 2026) says a deleted tab's `moveableElement` stays in memory.

**rc-dock** (5.0.0, 3 Dec 2026)
- Owner: individual (Rick Zhou, npm `rinick`), Apache-2.0, 816 stars, 28 open issues, 2 open PRs. Releases: **16 since Dec 2023**, but 4.0.0-alpha.3 (10 Dec 2025) then 5.0.0-alpha series Oct 2026 and 5.0.0 on 3 Dec 2026, i.e. a long quiet period then a burst. README: layout save/restore (`saveTab`/`loadTab`), popup windows, light/dark theme, SCSS variables. Keyboard/ARIA: **not mentioned**.

**Golden Layout** (2.6.0, 26 Sep 2022)
- 6.7k stars, 96 open issues; no release in over four years; README says 3.0 work is on an unstable `dev` branch; React support not mentioned (Angular, Vue named). Maintainer set on npm: six accounts including a company. Effectively dormant as a React choice.

**Lumino** (`@lumino/widgets` 2.11.0, BSD-3-Clause)
- Project Jupyter (copyright "Project Jupyter Contributors", formerly PhosphorJS). 768 stars, 90 open issues, 27 open PRs. Releases are calendar-versioned, frequent: 2026.2.5, 2026.5.25, 2026.7.3, 2026.10.8, 2026.11.26 (adds menus in secondary windows, resizable panel groups). No release flagged as breaking; 2025.3.31 changed `Widget.isVisible`. Not React: widgets are imperative DOM objects; hosting React inside means mounting React roots into widget nodes (e.g. `ReactWidget`; **unconfirmed**).
- `TabBar`: `role=tablist`/`tab`, `aria-selected`, roving tabindex, arrow/Home/End keys, Enter/Space (tabbar.ts source). `DockPanel`: `saveLayout()`/`restoreLayout()` yes; no popout API (a `document` option lets it render into another document); **no keyboard-driven move/resize** (dockpanel.ts source). No a11y or WCAG statement in the README.

### Honest summary of the docking weak spot
Free options each lack one of: maintained and mainstream (Golden Layout), a stable 1.0 contract (FlexLayout 0.x, rc-dock), keyboard layout operation in the free package (Dockview), React-native model (Lumino). A bus factor of one holds for Dockview, FlexLayout and rc-dock on npm maintainer lists; Lumino has Project Jupyter behind it.

## Run-time plugins

Requirement: a plugin built elsewhere, shipped as static files in a Python wheel, loaded by the installed app.

| Mechanism | Maturity and upstream | Shared deps and versions | Framework-neutral plugin? | Plugin author's build |
|---|---|---|---|---|
| **Module Federation 2.0** (`@module-federation/runtime` 2.9.6; core repo MIT, 2.7k stars, 29 open issues, 116 open PRs; eight npm maintainers) | Webpack 5 built-in feature since 2020 extended into "2.0" with manifest, runtime and runtime plugins; docs list Webpack and Rspack | Runtime negotiates shared versions; singleton sharing; React must be a singleton | Remote exposes a module; can export `mount(el)`; the host-side registration (`registerRemotes`/`loadRemote`, per docs mirrors) is framework-neutral | Webpack/Rspack, or `@module-federation/vite` 1.25.3 (3 Dec 2026; first version Dec 2022; MIT; 901 stars). Vite plugin README lists limitations: some options ignored on Vite 8, `hostProvidesAllShared` mode drops version negotiation and `loadRemote`, runtime-only remotes may be missing from manifest, no stable/experimental label |
| **Native Federation** (`@softarc/native-federation` 4.9.0 28 Oct 2026, 5.0.0-next in Nov/Dec 2026; first release Aug 2022) | Angular Architects (Manfred Steyer); built on ES modules and import maps; targets esbuild/Vite | Shared versions via federation manifest | Yes, any ESM exports | esbuild/Vite adapters. Repo page unreachable (404), licence **unconfirmed** |
| **Plain ES modules + import map** | MDN: import maps **Baseline widely available since March 2023**; multiple maps merge; **a map must be present before the first module that uses its specifiers loads and an already-resolved specifier cannot be changed**; `integrity` and `scopes` supported | Host maps `react` etc. to one URL (React 19 removed UMD, so this is the standard route); version compatibility is the host's job, not negotiated | Yes: plugin default-exports `mount(el, api)` | Any bundler with externals (Vite/esbuild/Rollup) |
| **SystemJS 6.15.1** (MIT; last release 27 Apr 2024; 13.1k stars) | Stable, but release-quiet 2.5 years | Import maps | Yes | Output as `system` format |
| **single-spa** (13.9k stars; default npm version 6.0.3; 7.0.0 beta series through Sep 2025) | Active but 7.0 still beta; orchestrator for micro-frontends, not a plugin contract | via import maps/SystemJS | Yes, framework-agnostic lifecycle (mount/unmount) | per-app config |

Precedents, with the mechanism they use:
- **Grafana**: SystemJS lazily loads each plugin's `module.js`; shared dependencies must be in Grafana's import map and externalised by the plugin; changing externals is "not supported". One shared React for all plugins. Grafana 13 (planned April 2026) moves to React 19: breaking list includes `__SECRET_INTERNALS` rename, the most likely loading failure; plugins must set `grafanaDependency >=12.3.0` and add externals for `react/jsx-runtime`. A plugin loader from 2017-era design survived a React major only with a migration programme.
- **Backstage / Red Hat Developer Hub**: dynamic frontend plugins by Scalprum (module federation); Red Hat notes upstream Backstage module federation support is "experimental"; **RHDH 2.1 (20 Oct 2026) removed Scalprum and the old frontend system (about 40,000 lines)** and now uses Backstage's new frontend system with extension blueprints; older plugins cannot load. Backstage's frontend architecture page I read makes no mention of module federation. Shows the churn risk of tying plugins to a federation library.
- **OHIF Viewer** (React, medical imaging): extensions and modes are chosen at **build time** through `pluginConfig.json` ("only entries listed here are compiled in"); **runtime loading of prebuilt UMD plugins was merged only on 18 Nov 2026** (PR #6168, with shared externals list of 16 packages, origin allowlist, `coreVersionRange` fail-closed check). Brand new, not yet field-tested.
- **Kibana**: plugins matched to the exact Kibana version and rebuilt per release (6.8 docs, old); an 8.19 "external plugin development" page exists, details not read.
- **VS Code webviews**: iframe plus `postMessage`; hidden webviews are destroyed unless `retainContextWhenHidden` (high memory). **Theia**: extensions compile in with the application; runtime plugins are VS Code-style and "under discussion" for Theia-specific ones. **Figma**: logic in a sandbox, UI in an iframe, message passing. **Obsidian**: built `main.js` + `manifest.json` in the vault plugin folder (loading details beyond that **unconfirmed**).
- **Framework-neutral mount-into-element contracts in the wild**: **anywidget** (MIT, 956 stars; PyPI 0.11.0 on 27 Apr 2026; ESM `render({model, el})`; hosts Jupyter, JupyterLab, Colab, VS Code, marimo) and **Streamlit Custom Components v2** (mounts in the page with `parentElement`, shadow root by default; v1 iframes deprecated in 1.56.0). Both match the brief's "hand the plugin a DOM element".

## Accessibility

- Controls layer: React Aria Components (APG patterns, screen-reader matrix above, no formal WCAG conformance claim; Adobe positions WCAG 2.2 as design reference). Per the brief's known facts, a small build needed no workaround.
- Layout layer: see the Gate 4 table. Neither free docking option claims WCAG; FlexLayout has the richest documented keyboard model; Dockview's free package covers the tab strip only.
- WCAG 2.2 items that fall on the project: 2.5.7 Dragging Movements (alternative for drag docking, and for the drag editors on the canvas), 2.4.11 Focus Not Obscured, 2.5.8 Target Size, 4.1.3 Status Messages (Dockview live regions help). Plotly, Mol* and vtk.js canvases are not covered by React Aria; no accessibility claims for them were checked.

## What must be added

(All "usual library" names below are from memory except where a version/date is given from deps.dev; their suitability is unconfirmed.)
- **Command registry with key bindings**: none in React Aria beyond `useKeyboard` (simpler API since 1.20.0) and an Autocomplete-based palette. Options: `tinykeys` (4.0.1, 25 Sep 2026; previous 3.0.0 Aug 2024, then 3.1.0 and 4.0.0 in May 2026), `react-hotkeys-hook` 5.4.0 (9 Nov 2026), `cmdk` (1.1.1, 14 Mar 2025, **no release in 20 months**). FlexLayout has its own remappable keymap but only for layout actions.
- **Settings and forms from a case schema**: `@rjsf/core` 6.11.1 (5 Nov 2026; 7.0.0-beta.2 on 1 Dec 2026; 6.0.0 31 Oct 2025; licence **unconfirmed**) is the usual JSON-Schema forms library; its theming and a11y against React Aria were not examined.
- **Theming**: CSS variables from the project's tokens; React Aria is unstyled; Dockview/FlexLayout bring CSS themes to override (FlexLayout exposes `--fl-color-focus`).
- **Login and multi-user sessions**: server side (FastAPI OAuth2/OIDC, session storage); nothing from React stack. Unexamined.
- **Desktop wrapper**: Tauri (MIT/Apache-2.0, 113.5k stars, 1.3k open issues; CLI 2.13.0 on 28 Nov 2026, 3.0 alpha running; "a Programme within the Commons Conservancy"; uses WebView2 on Windows, WKWebView on macOS, **WebKitGTK on Linux whose version depends on the distribution**, e.g. Ubuntu 22.04 ships 2.36); needs a Rust toolchain to build, not for users. Electron (MIT: **unconfirmed**; supports the three latest majors, new major about every 8 weeks tracking Chromium; bundles Chromium so no engine variance; latest version not confirmed). pywebview 6.2.1 (15 Apr 2026; BSD-3-Clause; 6.2k stars; created and maintained by one person, Roman Sirokov; WinForms/Cocoa/Qt or GTK; pip installable, which fits the no-Node user, but uses the system web engine, so WebGL and WebKitGTK behaviour vary). Which engine renders WebGL3D reliably across them is **unconfirmed**.
- **Notebook embedding**: anywidget (above): the React app's views would need to be exposed as ESM `render(el)` modules. How it handles a shared React and CSS in notebook themes is **unconfirmed**; its `_css` loads in global scope.
- **Remote access and sharing**: nothing in the front-end stack.
- **Command API for scripts/AI**: the command registry above is the project's own contract.
- **Plugin loader**: the project writes it; no off-the-shelf neutral-contract loader besides the mechanisms listed.

## Graphics hosting

- Mol*: own UI is React; docs show `createPluginUI` in a `useEffect` with `renderReact18` from `molstar/lib/mol-plugin-ui/react18`, cleanup calls `dispose()`; docs warn **StrictMode double-invokes the effect and recommend disabling StrictMode**. Releases about every 2 to 3 weeks (5.13.1, 8 Oct 2026). Whether it works with React 19 beyond the `renderReact18` helper: **unconfirmed**.
- Browser limit: Chromium and Firefox cap active WebGL contexts at 16 per page and discard the oldest; Chromium developers say they will not raise it (Chromium graphics-dev thread, WebKit/Mozilla bug trackers). Several Plotly `scattergl`/3D graphs plus Mol* plus a 3D renderer, across hidden tabs, can hit this. Plotly has `onWebGlContextLost`.
- Dockview `onlyWhenVisible` default destroys and later re-creates hidden panels: a renderer inside needs full dispose and re-init and loses camera state; the `always` mode keeps hidden panels running `requestAnimationFrame` loops (docs say to pause on `onDidVisibilityChange`). Sizes read 0 px while hidden.
- Popout: moving a panel into another window changes the owning `document`/`window`; docs and community advise `ownerDocument` and `ownerDocument.defaultView` rather than globals; stylesheet copying is needed; contexts and canvases moved across documents: **unconfirmed behaviour; test required**.
- React Plotly: `react-plotly.js` 4.1.0 (29 Jul 2026); versions jumped 2.6.0 (Sep 2022) to 3.0.0 (9 Jun 2026) to 4.0.0 (18 Jun 2026): near four years without a release. MIT; plotly.js full bundle about 2 MB minified, partial bundles recommended; React 19 stopped shipping UMD builds.
- three.js releases roughly monthly (0.187.0, 30 Oct 2026, pre-1.0 so no stability promise). vtk.js (Kitware) `@kitware/vtk.js` 35.15.2 on 18 May 2026 was the newest in the part of the listing I could read; latest version and React-specific pitfalls: **unconfirmed**.
- Pattern that avoids remounting a canvas: keep the renderer container outside React (reverse portal, e.g. `react-reverse-portal`, from search results only) or in a persistent host node. Unverified for this stack.

## Precedents

- **Mol\*** (React UI, MIT per brief; scientific viewer): active, frequent releases.
- **OHIF Viewer** (React, medical imaging; build-time extensions until Nov 2026).
- **Grafana** (React, SystemJS plugins since long; React 19 transition pain in 2026).
- **Backstage / Developer Hub** (React; plugin mechanism replaced in 2026).
- **Foxglove Studio** (React, robotics visualisation with a panel extension API; extension tooling MIT). Announced on 11 Mar 2024 that the open-source edition was discontinued, "future development will be closed source"; the 1.x source remains on GitHub; earlier licence was MPL-2.0. A direct example of a front-end workbench whose licence changed.
- **JupyterLab** (Lumino, not React): the longest-lived desktop-like scientific web workbench, with docking, tabs, command registry and plugins all in Lumino.
- Mol*, OHIF and Foxglove are React workbenches with docking-style panels; I did not verify which docking libraries they use (Foxglove's own, unconfirmed).
- No scientific React workbench I found uses Dockview, FlexLayout or rc-dock by name; **unconfirmed** beyond not having found any in these searches.

## Unknowns a build must settle

1. **Keyboard and WCAG 2.2 operation of layout** with the chosen docking library: whether the model API lets the project's own commands do every move/split/resize, and an independent audit with a screen reader (neither Dockview nor FlexLayout claims WCAG).
2. **Plugin loader contract**: whether to use plain ESM + import map (host controls one React singleton; import map must exist before any plugin module loads, and cannot be extended afterwards for already-resolved specifiers) or Module Federation runtime (version negotiation, but Vite-plugin limits and Backstage-style churn), and who owns the shared-dependency version policy across React majors.
3. **WebGL panels under docking**: remount cost, context-count limit, StrictMode, popout across documents, hidden-panel rAF.
4. **Docking library durability**: Dockview has 8 majors in two years and a new commercial tier with a single named maintainer; FlexLayout 0.x with one npm maintainer and a recent release burst; both could change terms or pace.
5. **React Aria stability**: no published stability policy; Autocomplete/Toolbar/Tree maturity labels should be re-read at build time.
6. Desktop engine variance (WebKitGTK on Linux), Jupyter embedding of a shared-React app, and licence confirmation of React, Electron, single-spa, Native Federation, `@rjsf/core`, FlexLayout npm ISC-vs-MIT discrepancy.

## Sources

React and governance
- https://react.dev/versions
- https://react.dev/blog
- https://react.dev/blog/2026/02/24/the-react-foundation
- https://react.dev/blog/2024/04/25/react-19-upgrade-guide
- https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-react-foundation (search result only)
- https://thenewstack.io/react-foundation-open-source-governance/ (search result only)

React Aria
- https://github.com/adobe/react-spectrum
- https://react-aria.adobe.com/
- https://react-aria.adobe.com/llms.txt
- https://react-aria.adobe.com/quality.md
- https://react-aria.adobe.com/Autocomplete.md
- https://react-aria.adobe.com/Toolbar.md
- https://react-aria.adobe.com/releases/v1-20-0
- https://api.deps.dev/v3/systems/npm/packages/react-aria-components
- https://registry.npmjs.org/react-aria-components
- https://github.com/adobe/react-spectrum/issues?q=is%3Aissue+label%3Aaccessibility

Docking
- https://github.com/mathuo/dockview (redirects to dockview/dockview)
- https://registry.npmjs.org/dockview-core
- https://registry.npmjs.org/dockview-enterprise
- https://dockview.dev
- https://dockview.dev/docs/overview/licence
- https://dockview.dev/blog/dockview-enterprise
- https://dockview.dev/docs/releases/whats-new/whats-new-v8
- https://dockview.dev/docs/advanced/accessibility
- https://dockview.dev/docs/advanced/focus-navigation
- https://dockview.dev/docs/core/panels/rendering
- https://dockview.dev/docs/core/groups/popoutGroups
- https://github.com/dockview/dockview/issues?q=is%3Aissue+accessibility+OR+aria+OR+keyboard
- https://github.com/caplin/FlexLayout
- https://github.com/caplin/FlexLayout/blob/master/docs/accessibility.md
- https://github.com/caplin/FlexLayout/blob/master/LICENSE
- https://github.com/caplin/FlexLayout/issues?q=is%3Aissue
- https://registry.npmjs.org/flexlayout-react
- https://github.com/ticlo/rc-dock
- https://registry.npmjs.org/rc-dock
- https://github.com/golden-layout/golden-layout
- https://registry.npmjs.org/golden-layout
- https://github.com/jupyterlab/lumino
- https://github.com/jupyterlab/lumino/releases
- https://github.com/jupyterlab/lumino/blob/main/LICENSE
- https://raw.githubusercontent.com/jupyterlab/lumino/main/packages/widgets/src/tabbar.ts
- https://raw.githubusercontent.com/jupyterlab/lumino/main/packages/widgets/src/dockpanel.ts
- https://registry.npmjs.org/@lumino/widgets

Plugins
- https://github.com/module-federation/core
- https://module-federation.io/guide/start/index.html
- https://registry.npmjs.org/@module-federation/runtime
- https://github.com/module-federation/vite
- https://registry.npmjs.org/@module-federation/vite
- https://api.deps.dev/v3/systems/npm/packages/%40module-federation%2Fvite
- https://api.deps.dev/v3/systems/npm/packages/%40softarc%2Fnative-federation
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script/type/importmap
- https://github.com/systemjs/systemjs
- https://api.deps.dev/v3/systems/npm/packages/systemjs
- https://github.com/single-spa/single-spa
- https://api.deps.dev/v3/systems/npm/packages/single-spa
- https://grafana.com/developers/plugin-tools/key-concepts/npm-dependencies
- https://grafana.com/blog/react-19-is-coming-to-grafana-what-plugin-developers-need-to-know
- https://developers.redhat.com/articles/2026/10/20/migrate-your-custom-plug-ins-red-hat-developer-hub-21
- https://backstage.io/docs/frontend-system/architecture/index
- https://github.com/OHIF/Viewers/pull/6168
- https://docs.ohif.org/platform/extensions/pluginConfig
- https://code.visualstudio.com/api/extension-guides/webview
- https://theia-ide.org/docs/extensions/
- https://developers.figma.com/docs/plugins/how-plugins-run/
- https://docs.obsidian.md/Plugins/Getting+started/Build+a+plugin
- https://www.elastic.co/guide/en/kibana/6.8/plugin-development.html (search result only)
- https://discourse.openrobotics.org/t/foxglove-2-0-integrated-ui-new-pricing-and-open-source-changes/36583
- https://anywidget.dev/en/getting-started/
- https://github.com/manzt/anywidget
- https://api.deps.dev/v3/systems/pypi/packages/anywidget
- https://docs.streamlit.io/develop/concepts/custom-components/components-v2 (search result only)

Add-ons, desktop, graphics
- https://api.deps.dev/v3/systems/npm/packages/tinykeys
- https://api.deps.dev/v3/systems/npm/packages/react-hotkeys-hook
- https://api.deps.dev/v3/systems/npm/packages/cmdk
- https://api.deps.dev/v3/systems/npm/packages/%40rjsf%2Fcore
- https://github.com/tauri-apps/tauri
- https://api.deps.dev/v3/systems/npm/packages/%40tauri-apps%2Fcli
- https://v2.tauri.app/reference/webview-versions/
- https://www.electronjs.org/docs/latest/tutorial/electron-timelines
- https://github.com/r0x0r/pywebview
- https://api.deps.dev/v3/systems/pypi/packages/pywebview
- https://molstar.org/docs/v5/plugin/instance/
- https://api.deps.dev/v3/systems/npm/packages/molstar
- https://github.com/plotly/react-plotly.js
- https://api.deps.dev/v3/systems/npm/packages/react-plotly.js
- https://api.deps.dev/v3/systems/npm/packages/three
- https://api.deps.dev/v3/systems/npm/packages/%40kitware%2Fvtk.js
- https://community.plotly.com/t/too-many-active-webgl-contexts/16379 (search result only)
- https://groups.google.com/a/chromium.org/g/graphics-dev/c/fmNedEEAYpA (search result only)
- https://github.com/httptoolkit/react-reverse-portal (search result only)
