# Candidate: own application on JupyterLab's framework (Lumino + @jupyterlab/application + prebuilt extensions)

Researched 4 December 2026, desk research only. Nothing installed or run. GitHub data came through the GitHub MCP tools (the `gh` CLI and `api.github.com` were refused in this session). Claims I could not confirm are marked **unconfirmed**.

## Gate verdicts

1. **Licence: pass, with one caveat.**
   - Lumino's LICENSE is BSD 3-clause. Copyright is "Project Jupyter Contributors" and "PhosphorJS Contributors" (https://github.com/jupyterlab/lumino/blob/main/LICENSE).
   - `@jupyterlab/application` is declared `BSD-3-Clause` (https://github.com/jupyterlab/jupyterlab/blob/main/packages/application/package.json).
   - Nothing open-core or paid was found. I did not audit the licences of every transitive dependency of `@jupyterlab/*` (React, CodeMirror, xterm, FontAwesome and others): **unconfirmed**. `@fortawesome/fontawesome-free` is a direct dependency of `@jupyterlab/application`; its licence mix is not checked here.
   - Caveat: JupyterLab itself ships no Plotly, Mol* or vtk.js, so those licences are the project's own question.
2. **End users build nothing: pass.**
   - Prebuilt extensions install with pip into `<prefix>/share/jupyter/labextensions/<name>`. "Installing a prebuilt extensions does not require Node.js" (https://jupyterlab.readthedocs.io/en/stable/extension/extension_dev.html).
   - The project's own application shell must itself be built and bundled once, by the project, and shipped in its wheel. That is the usual route, as Jupyter Notebook 7 and JupyterLite do.
3. **Own layout and look: pass in principle, at a real cost.**
   - Notebook 7 does exactly this. `NotebookApp extends JupyterFrontEnd<INotebookShell>` and supplies its own `NotebookShell` (https://github.com/jupyter/notebook/blob/main/packages/application/src/app.ts).
   - The shell is an interface the application owns, so there is no imposed chrome. The cost is that the project writes and maintains that shell.
   - Theming goes through CSS variables in a theme extension (`IThemeManager`), but the stock `@jupyterlab/*` widgets carry their own CSS.
   - JupyterLab 4.3 stopped leaking global CSS; elements outside the app shell need `jp-ThemedContainer`. That fits a framework-neutral panel (https://jupyterlab.readthedocs.io/en/stable/extension/extension_migration.html).
4. **WCAG 2.2 AA with full keyboard operation: not met today, closable only by carried work.**
   - The project's own statement says: "JupyterLab is nonconforming with WCAG 2.0 Level AA" (https://jupyterlab.readthedocs.io/en/stable/getting_started/accessibility.html). An older 4.2 page says WCAG 2.1 AA; the statement is inconsistent between versions.
   - The audits it lists are old: WCAG 2.1 on v2.2.6 (2020), 400% zoom on v3.4.5 (2022), Notebook WCAG 2.0 (2019). There is no WCAG 2.2 audit.
   - The gaps sit in Lumino widgets the project would use (see Accessibility). A custom shell could replace those widgets, but then the framework is not carrying them.
   - Verdict: not a gate failure by the brief's wording, since gaps may be closed by upstream contribution or a carried patch. Upstream is responsive but small.

## Upstream (JupyterLab; Lumino)

### Ownership and governance
- Both are Project Jupyter subprojects under the `jupyterlab` GitHub organisation.
- Lumino's README says it is a Jupyter project following the Jupyter community guides (https://github.com/jupyterlab/lumino).
- Jupyter governance documents are CC0 and cover Steering Council and subproject rules (https://jupyter.org/governance/).
- I did not open the pages naming the fiscal sponsor or who pays maintainers: **unconfirmed**.
- A Lumino maintainer wrote in a Discourse thread that "@lumino isn't going anywhere anytime soon" and that Lumino maintainers are mostly JupyterLab contributors (https://discourse.jupyter.org/t/adopting-lumino/23901). That is a personal statement, February 2024.

### Lumino: maintainers, last 12 months
- 91 commits on the default branch from 2025-12-16 to 2026-11-26 (https://github.com/jupyterlab/lumino/commits/main, read through the GitHub MCP commits listing).
- Of these, 32 were dependabot.
- Human authors:
  - krassowski: 15
  - jasongrout: 12
  - MUFFANUJ: 8
  - jtpio: 6
  - r0c0y: 4
  - taekop: 2
  - obaseyi2: 2
  - Darshan808: 2
  - sdirix: 1
- About 59 human commits in 12 months: about 5 per month. Two people (krassowski, jasongrout) account for about 46% of human commits, and with jtpio and the next group, 3 to 4 people carry it. The bus factor is low but not one.
- Open items on the front page: 90 issues and 27 pull requests, as the page showed (the page did not say open-only).

### Lumino: releases
- Calendar versions. Newest first from https://github.com/jupyterlab/lumino/releases:
  - v2026.11.26
  - v2026.10.8
  - v2026.7.3
  - v2026.5.25
  - v2026.2.5
  - v2025.1.30 (tagged 2026-01-30; the name looks like a typo for 2026)
  - v2026.1.15
  - v2025.11.13
  - v2025.4.30
  - v2025.3.31
  - v2025.2.1
  - v2024.8.13
  - v2024.6.28
  - v2024.3.25
  - v2023.11.5
- 11 tagged releases between November 2025 and November 2026 (counting the two in January). Within the last 36 months: about 20 including pre-releases. Activity is steady.
- The packages themselves are semver (e.g. `@lumino/widgets ^2.11.0`, `@lumino/commands ^2.3.4`, `@lumino/application ^2.4.12`, from the `@jupyterlab/application` package.json above). Lumino 1 to 2 had a migration guide.
- Docs: lumino.readthedocs.io has changelog, API reference, examples and the 1 to 2 migration guide, and **no install command** (https://lumino.readthedocs.io/en/latest/). This confirms the known gap.

### Lumino: future
- In the Discourse thread a maintainer gives personal, non-committal long-term ideas: standards alignment, Web Components for the "puts DOM on page" part of `Widget`, TC39 Signals possibly replacing `Signal`, import maps for the plugin system (https://discourse.jupyter.org/t/adopting-lumino/23901). No committed replacement was found.
- Eclipse Theia migrated from PhosphorJS to Lumino in 1.60 (https://eclipsesource.com/blogs/2025/04/10/eclipse-theia-1-60-release-news-and-noteworthy/ via search result). This is an outside adopter of the same library.
- No sunset, maintenance-mode notice or JupyterLab 5 plan was found in the pages I read: **unconfirmed** as an absence. The 4.5.1 migration note says `IDefaultContentProvider` "will be removed in 5.0", so a 5.0 is anticipated (https://jupyterlab.readthedocs.io/en/stable/extension/extension_migration.html).

### JupyterLab: history and cadence
- Releases from https://github.com/jupyterlab/jupyterlab/releases:
  - 4.2.0: 2024-05-06
  - 4.3.0: 2024-10-30
  - 4.4.0: 2025-04-03
  - 4.5.0: 2025-11-18
  - 4.6.0: 2026-06-18
  - 4.6.7: 2026-12-03
  - 4.7.0rc0: 2026-12-03
- 4.x minor releases come about every 5 to 7 months, with patch releases every few weeks. Older minor lines get patches for a while (4.5.11 on 2026-09-21, 4.3.8 on 2025-06-24).
- 3.6.8 was released 2024-08-26, after 4.0. Dates of the 3.0 and 4.0 majors are outside the list I fetched: **unconfirmed** from this source. Prebuilt extensions arrived in 3.0 (extension_dev page above).
- Policy (https://jupyterlab.readthedocs.io/en/stable/developer/contributing.html): semantic versioning, "Major version (X) number changes indicate breaking changes", "We maintain a major version of JupyterLab for one year after its successor's first release." No formal deprecation procedure is stated beyond this.
- Extension migration guide (https://jupyterlab.readthedocs.io/en/stable/extension/extension_migration.html), what broke:
  - 3 to 4: Yarn 3 tooling, packages removed (`docprovider`, `shared-models`, `vdom`), Blueprint JS removed from `ui-components`, many plugin IDs and commands renamed, React 18, `window.jupyterlab` to `window.jupyterapp`. The guide recommends a new extension major per JupyterLab major.
  - 4.1: toolbar became web components, windowing class names changed.
  - 4.3: CSS no longer leaks globally.
  - 4.4: plugin IDs renamed or split.
  - 4.5: `extra_labextensions_path` order changed.
  - 4.6: build moved to `jupyter-builder` and Rspack; custom Webpack configs may need migrating.
  - 4.6.7 (a patch): the HTML sanitizer now strips `jp-*`, `lm-*` and `var()` styles. Breaking changes do arrive in patch releases.
- Minor releases within 4.x therefore do break extensions that touch internals, despite the "compatible with 4.0 extensions" wording in the release notes.

## Run-time plugins

### How a prebuilt extension reaches the browser
(Source: https://jupyterlab.readthedocs.io/en/stable/extension/extension_dev.html unless stated.)
1. The author builds with `jupyter-builder build` (4.6 and later; older: `jlpm build:prod`). Output is a `remoteEntry.<hash>.js` plus bundled chunks, a `package.json` with build metadata, and optional settings and theme files, under `jupyterlab.outputDir` such as `mypackage/labextension`.
2. The Python package installs that directory to `<sys-prefix>/share/jupyter/labextensions/<npm-package-name>` (with optional `install.json`). The official template does this through pip or conda wheels.
3. The server exposes the files at a `/labextensions/` handler. The application's page config lists federated extensions, and the page loads each `remoteEntry`.
4. Loading uses Rspack Module Federation (Webpack before 4.6). Shared packages are deduplicated, choosing the highest available version. `jupyterlab.sharedPackages` sets `bundled`, `singleton`, `strictVersion` per package. A plugin that provides a service sets `singleton: true`; one that requires a service sets `bundled: false` and `singleton: true`.
5. What the plugin author needs:
   - Node and the JupyterLab build toolchain, once, at build time, on the author's machine.
   - The exported plugin is a `JupyterFrontEndPlugin` object: `id`, `requires`, `optional`, `provides`, `activate(app, ...)`.
   - Plugin versions track the JupyterLab major: the docs advise a `^` range and warn "Your extensions may break with new releases of JupyterLab".
- Must authors use Lumino or React? **No requirement found.** The `activate` function receives the app and may create a `Widget` and place it in the shell, but a Lumino `Widget` is only a DOM node wrapper. Any framework can render inside `widget.node`. The docs' Extension Tutorial uses TypeScript and Lumino widgets, and `ui-components` offers React helpers (https://jupyterlab.readthedocs.io/en/stable/extension/extension_tutorial.html). A framework-neutral contract of "here is a DOM element" is therefore easy to layer on top, but the project would define it, because JupyterLab's own contract is Lumino-shaped (widgets and tokens).

### Does it need Jupyter Server? Can FastAPI serve it?
- Documented path: the JupyterLab server handler serves `/labextensions/` (extension_dev page above). `jupyterlab_server` provides the REST handlers (settings, themes, listings, translations, workspaces) and "is a separate project in order to accommodate creating JupyterLab-like applications from a more limited scope". Subclass `LabServerApp` (https://github.com/jupyterlab/jupyterlab_server/blob/main/README.md). It sits on Jupyter Server, a Tornado application.
- JupyterLite proves a different server is possible: it serves a purely static site. It discovers installed labextensions at build time (`jupyter lite build`, `FederatedExtensionAddon`, `extra_labextensions_path`), copies them into the output, and lists them in `jupyter-lite.json` under `federated_extensions` (https://jupyterlite.readthedocs.io/en/latest/howto/configure/advanced/extensions.html). So the contract is: a static file tree plus a JSON listing in the page config. A FastAPI server could reimplement that: **plausible, no example found** (unconfirmed that anyone has done it for a non-Notebook app).
- The Notebook 7 app reads about 25 `PageConfig` options (URLs for settings, themes, translations, hub) and expects settings, theme and translation REST endpoints. A custom application would have to supply these, or replace the plugins that read them.

### How much of @jupyterlab/* comes along
- `@jupyterlab/application` 4.7.0-rc.0 depends directly on: `apputils`, `coreutils`, `docregistry`, `rendermime`, `rendermime-interfaces`, `services`, `statedb`, `translation`, `ui-components`, plus `@lumino/algorithm`, `application`, `commands`, `coreutils`, `disposable`, `messaging`, `polling`, `properties`, `signaling`, `widgets`, and `@fortawesome/fontawesome-free` (https://github.com/jupyterlab/jupyterlab/blob/main/packages/application/package.json). That is 10 `@jupyterlab` packages and 8 `@lumino` packages direct, before their own dependencies.
- It brings document registry and rendermime, which a non-document app may not want. Notebook 7 imports `docregistry` and `rendermime` pieces for the same reason.
- Bundle size and total transitive dependency count: **unconfirmed**, not measured.
- The lighter route is Lumino alone (`@lumino/widgets`, `commands`, `application`), with its own small plugin loader. Lumino's `Application` has a plugin registry with tokens, `requires` and `optional`. The module-federation loading would then have to be reimplemented, or the project could keep only the small part of `@jupyterlab/application` it needs.

### Real examples of non-notebook applications
- Jupyter Notebook 7: custom `NotebookShell`, same extension system. Frontend is JupyterLab components, server is Jupyter Server (https://jupyter.org/enhancement-proposals/79-notebook-v7/notebook-v7.html; app.ts above).
- JupyterLite: static, browser-only Lab, with its own `jupyter-lite.json` page config.
- RetroLab: **not opened**; **unconfirmed**.
- No documented guide titled "build a custom application" was found; the Extension Tutorial only mentions "customized JupyterLab distribution" in passing. The reference is source code of Notebook 7 and JupyterLite.

## Accessibility

- Project statement (https://jupyterlab.readthedocs.io/en/stable/getting_started/accessibility.html): "nonconforming with WCAG 2.0 Level AA"; community extensions "may not be accessible"; reports go to jupyter/accessibility or jupyterlab/jupyterlab with an Accessibility label; no private channel.
- Audits listed: WCAG 2.1 on v2.2.6 (2020); 400% zoom on v3.4.5 (2022); Notebook 2019. The Quansight Labs accessibility work produced issue trackers and a Playwright testing repo (https://blog.jupyter.org/recent-keyboard-navigation-improvements-in-jupyter-4df32f97628d). Per that post, menu bar and tab bar fixes were made in Lumino (#465, #612) and the toolbar in JupyterLab (#15021). I did not open the post's body beyond the search excerpt.
- JupyterLab 4.5 and 4.6 release notes list: status-bar keyboard navigation and tab order (4.5); terminal no longer traps focus, breadcrumb keyboard navigation, focus restored after closing the command palette, `aria-pressed` on toolbar buttons, screen-reader improvements in launcher and notebook (4.6) (https://jupyterlab.readthedocs.io/en/stable/getting_started/changelog.html). Fixes continue to land.
- Lumino accessibility-labelled issues (https://github.com/jupyterlab/lumino/issues?q=label%3Aaccessibility): 6 in total.
  - #870 AccordionPanel Tab order differs from visual order: closed 2026-11-25.
  - #755 `menuitemcheckbox` role: closed 2026-07-03.
  - #499 `aria-hidden` in hidden modes: closed 2023.
  - #374 menu bar traps Tab: closed 2022.
  - #528 "Focus new tab every time current tab is changed": **open** since Jan 2023.
  - #341 "Identify accessibility targets for Lumino 2": **open** since Aug 2022.
- DockPanel issues: #618 "`Tab` and `Shift+Tab` are moving the focus in strange way in DockPanel" was closed 2026-11-26. DockPanel drag-and-drop pointer fixes in 2026 (#847, #863, #833 closed). #674 (DockPanel drag & drop) and #77 (touch events) remain open (GitHub issue search via MCP).
- Not found: an upstream issue for the close icon's keyboard reach or name, split-handle keyboard operation, or `aria-controls` on tabs. The brief's known gaps may therefore be unreported upstream: **unconfirmed** (I searched; the search tool is semantic and may miss them).
- Reception: accessibility issues in the Lumino tracker get fixed, including two in 2026 (#755, #870) by named contributors, and the Discourse maintainer lists "significant regressions in ... accessibility" as a red flag for contributions. That is a stated sympathetic position, but staffing is small and there is no WCAG 2.2 target. An open "Identify accessibility targets" issue since 2022 shows no formal target.
- Also open from the brief: whether a stock `DockPanel` can reach WCAG 2.2 AA keyboard operation (e.g. 2.1.1, 2.5.7 dragging alternatives, 4.1.2 names) without carried patches. Likely not.

## What the platform brings

- **Commands.** One registry keyed by string IDs (`app.commands.addCommand`, `execute` returns a promise). Commands have `label`, `isEnabled`, `isVisible`, `isToggled`, `execute`, and an optional `describedBy` holding a JSON schema of the arguments, "useful for documentation, tooling, and ensuring consistency" (https://jupyterlab.readthedocs.io/en/stable/extension/extension_points.html). That is close to "every action a named command callable by a script or assistant". Driving it from outside the browser is not built in: **unconfirmed**; the command registry is in-browser, so a script needs a bridge (for example the project's own WebSocket). Not researched: JupyterLab's own assistant work.
- **Key bindings.** `addKeyBinding` for fixed shortcuts; settings-declared shortcuts (`jupyter.lab.shortcuts`) are user-editable (same page).
- **Settings.** `ISettingRegistry`, JSON-schema settings per plugin, with menu and toolbar contributions from schema.
- **Theming.** `IThemeManager`; theme extensions; CSS variables. 4.6 added font and focus-outline variables.
- **Jupyter Server and multi-user.** Jupyter Server is the stock backend; JupyterHub gives one single-user server per user (https://jupyterhub.readthedocs.io/en/stable/). Notebook 7's `paths` includes `hubHost`, `hubPrefix`, `hubUser`, so the app side supports Hub deployment. Authentication in the project's FastAPI server would be its own work. Licence and version of JupyterHub: not confirmed.
- **Desktop.** JupyterLab Desktop releases: 4.1.4-1 (2024-03), 4.2.5-1 (2024-08-29), then none for nearly two years, then 4.6.2-1 (2026-07-22), 4.6.3-1 (2026-08-26), 4.6.4-1 (2026-11-10) (https://github.com/jupyterlab/jupyterlab-desktop/releases). The gap and the restart after "critical security patches" are in the forum post (https://discourse.jupyter.org/t/jupyterlab-desktop-4-6-2-1-is-out-critical-security-patches/38799, via search result). It is Electron and bundles Python; it is not a framework for the project's own packaged app.
- **In notebooks.** ipywidgets and anywidget exist for that. I could not confirm anywidget's hosts or licence (its landing page was not informative). Reusing the same panel code in a notebook needs a separate widget wrapper that mounts the project's panel into the output node. The framework-neutral "panel = DOM element" contract helps here; Lumino is not needed inside notebook output.

## Graphics hosting

- Lumino `Widget` has `hiddenMode`: `Display` (default), `Scale` and `ContentVisibility`; `Scale` sets `aria-hidden` and keeps layout, which suits canvases that must keep their size (source: `packages/widgets/src/widget.ts`, https://github.com/jupyterlab/lumino/blob/main/packages/widgets/src/widget.ts; I read the hiddenMode lines only). Lumino issue #863 (closed 2026-11-21) concerned `hiddenMode` on the first widget of a tab area.
- Resize is delivered as a `ResizeMessage` to `onResize`, not by `ResizeObserver`, so a hosted canvas needs the widget to forward it, or its own observer.
- The general WebGL facts apply: context loss and restore invalidate textures and buffers (https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextrestored_event); `WEBGL_lose_context` simulates it for tests (https://registry.khronos.org/webgl/extensions/WEBGL_lose_context).
- The brief's finding that DockPanel moves widgets without rebuilding them is consistent with this: moving a node preserves a canvas and its context in the browsers I know of, but I found **no source** for DockPanel-specific WebGL pitfalls, and no worked example of vtk.js, three.js, Mol* or Plotly in a Lumino panel outside JupyterLab extensions. Not confirmed.

## Who builds on it

- Jupyter Notebook 7 (JupyterLab components, own shell). Source above.
- JupyterLite (static site). Source above.
- JupyterLab Desktop (wraps JupyterLab).
- Eclipse Theia (IDE platform, uses Lumino for widgets and layout since 1.60; Samsung's Sokatoa GPU profiling tool appears in the Theia adopter list) (https://eclipsesource.com/blogs/2025/04/10/eclipse-theia-1-60-release-news-and-noteworthy/; https://www.eclipse.org/topics/ide/articles/theia-adopter-story-samsung-sokatoa-gpu-profiling-and-debugging-for-android). Theia is not a Jupyter-style application and uses its own plugin system, not federated JupyterLab extensions.
- No scientific, non-notebook application built on `JupyterFrontEnd` was found by name. The searches returned none: **unconfirmed absence**. VOILA, RetroLab and Galata were not checked.

## Unknowns a build must settle

1. **Keyboard and ARIA coverage of Lumino's dock/tab/split widgets under WCAG 2.2 AA.** Needs a real audit with a screen reader of the actual widgets, then a decision: carry patches, contribute, or replace the dock. Lumino shows no target and 2 open accessibility issues.
2. **How little of `@jupyterlab/application` a custom shell can use**, and whether the module-federation loader can run from a FastAPI-served page config without `jupyterlab_server`/Jupyter Server. A spike should build a minimal `JupyterFrontEnd` subclass with a custom shell, serve the `labextensions` tree and settings/theme endpoints from FastAPI, and measure bundle size and dependency count. Include the 4.x minor-release breakage rate: the 4.6.7 patch changed sanitizing.
3. **Extension contract and version coupling.** Federated shared-module rules are tied to JupyterLab/Lumino versions and a third-party plugin authored in any framework still gets a Lumino-shaped contract unless the project wraps it. Decide whether the project's contract (DOM element + data/command/selection/theme interface) sits above the federation loader, and what happens when JupyterLab 5 arrives (a one-year support window for the old major after the new major's first release).
4. Lesser unknowns: whether Lumino's bus factor (about 3 to 4 active people) is tolerable; Lumino-only versus full `@jupyterlab/application`; scripted and assistant control of the in-browser command registry.

## Sources

- https://github.com/jupyterlab/lumino (README, issue and PR counts)
- https://github.com/jupyterlab/lumino/blob/main/LICENSE
- https://github.com/jupyterlab/lumino/releases (via GitHub MCP release listing)
- https://github.com/jupyterlab/lumino/commits/main (via GitHub MCP commit listing, 2025-12-04 to 2026-12-04)
- https://github.com/jupyterlab/lumino/issues?q=label%3Aaccessibility
- https://github.com/jupyterlab/lumino/blob/main/packages/widgets/src/widget.ts
- https://lumino.readthedocs.io/en/latest/
- https://discourse.jupyter.org/t/adopting-lumino/23901
- https://github.com/jupyterlab/jupyterlab/releases (via GitHub MCP)
- https://github.com/jupyterlab/jupyterlab/blob/main/packages/application/package.json
- https://jupyterlab.readthedocs.io/en/stable/extension/extension_dev.html
- https://jupyterlab.readthedocs.io/en/stable/extension/extension_migration.html
- https://jupyterlab.readthedocs.io/en/stable/extension/extension_points.html
- https://jupyterlab.readthedocs.io/en/stable/extension/extension_tutorial.html
- https://jupyterlab.readthedocs.io/en/stable/developer/contributing.html
- https://jupyterlab.readthedocs.io/en/stable/getting_started/changelog.html (first 100,000 characters only)
- https://jupyterlab.readthedocs.io/en/stable/getting_started/accessibility.html
- https://blog.jupyter.org/recent-keyboard-navigation-improvements-in-jupyter-4df32f97628d (seen as a search result excerpt only)
- https://github.com/jupyter/notebook/blob/main/packages/application/src/app.ts
- https://jupyter.org/enhancement-proposals/79-notebook-v7/notebook-v7.html (search excerpt)
- https://jupyterlite.readthedocs.io/en/latest/howto/configure/advanced/extensions.html
- https://github.com/jupyterlab/jupyterlab_server/blob/main/README.md
- https://github.com/jupyterlab/jupyterlab-desktop/releases (via GitHub MCP)
- https://discourse.jupyter.org/t/jupyterlab-desktop-4-6-2-1-is-out-critical-security-patches/38799 (search excerpt only)
- https://jupyter.org/governance/ (landing page only)
- https://jupyterhub.readthedocs.io/en/stable/ (landing page only)
- https://eclipsesource.com/blogs/2025/04/10/eclipse-theia-1-60-release-news-and-noteworthy/ (search excerpt only)
- https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextrestored_event and https://registry.khronos.org/webgl/extensions/WEBGL_lose_context (search excerpts only)
