# The kit for the rebuilt workbench: research and two spikes

4 December 2026. The evidence on which the author ruled the rebuilt workbench's front end (ADR-004's NOTE on
the front end rebuilt; RUL-P8.2-1 to RUL-P8.2-10). It was gathered informally, at the author's request, between
the Phase 8 plan's review and its first amendment. It is not Phase 8's trial: that trial builds the hardest view
on the kit ruled here and measures it on registered marks
([the plan](../../plans/phase-8/phase-8-the-workbench-rebuilt.md#the-pass-marks)).

The spikes' code is not in this tree. It is on the branch `claude/kit-spike-1796411154`, at `c672c997`:
`spikes/kit-spike/` (the first spike), `spikes/kit-spike-2/` (the second) and `spikes/kit-research/` (the
research and its brief). Each spike's `measure/` rebuilds its numbers. The trial starts from
`spikes/kit-spike-2/thin/` (RUL-P8.2-11).

## The question

Which front-end kit the workbench commits to for about five years, kept by sessions, judged on what it can do
(response, graphics, connections to other tools), on modularity (layers, modules, plugins), on upkeep (a solid
upstream, documentation, clean practice) and on fit with this repository.

**Gates**, each of which a candidate passes or leaves: CON-09's licences; CON-07, with plugins shipped prebuilt;
the design document kept; QR-16, where a gap may be repaired upstream. **Ranking** among those that pass: a
solid upstream first. **Built in Phase 8:** the workbench as plugins loaded at run time. **Not precluded:**
plugins by third parties in any tools, a remote server and shared use, views in notebooks, a desktop
application, 3D with animation drawn in the browser, every action a command, the exchange of files.

## The research

Three reports by Sonnet 5.5 agents, each claim with a source its agent opened and what it could not confirm
marked so. Nothing was installed or run for them.

- [React, React Aria, the docking libraries and plugin loaders](kit-research/react-stack.md)
- [JupyterLab's framework and Lumino](kit-research/jupyterlab-framework.md)
- [NiceGUI and trame](kit-research/nicegui-and-trame.md)

What decided the finalists:

| Candidate | Finding |
|---|---|
| NiceGUI, the incumbent | One company; two people made about 78% of a year's commits; a breaking major release a year (2.0 in August 2024, 3.0 in October 2025, 4.0 in November 2026) and no long-term-support line; no docking; no plugins loaded at run time; a 1 MB cap on a message; one worker |
| trame | Kitware, two or three people; its bundled component libraries and Plotly one or two major versions behind; one process a session |
| React with React Aria Components | React under a foundation since February 2026; React Aria Components 1.23.0 under Apache-2.0, by Adobe |
| The docking libraries | Dockview, FlexLayout and rc-dock each have one maintainer; Golden Layout's last release is of 2022. Dockview's keyboard docking is in a commercial package since its 8.0 of August 2026. Lumino, under Project Jupyter, has three or four maintainers |
| JupyterLab's framework | BSD-3; majors in December 2020 and May 2023; its own accessibility statement says "nonconforming", with fixes merged in 2026; Notebook 7 and JupyterLite show a shell of one's own and no Jupyter Server |

## The first spike: one screen, three ways

A results workspace (a tree, a properties pane, a dock of a map and a cut line) on a shared server, data layer
and drawings, built by three Opus 5.5 agents and measured by one script in one container, four cores, Chromium
drawing in software.

| Measure | React, React Aria, Dockview | Vue, Quasar, Dockview | Lumino, controls by hand |
|---|---|---|---|
| Keyboard actions, light and dark | 10 of 10, 9 of 9 | 10 of 10, 9 of 9 | 10 of 10, 9 of 9 |
| axe-core, A and AA, 3 states, 2 themes | no violation | no violation | no violation |
| Typed cut to redrawn line, median / p95 (ms) | 83 / 106 | 73 / 114 | 79 / 117 |
| Two browser tabs apart; workspace restored | yes | yes | yes |
| Hand-written lines | 626 | 517 | 660 |
| Own code and libraries beyond Plotly, gzip (kB) | 281 | 230 | 57 |

The measures did not separate the three. The builds did:

1. Dockview's keyboard operation is not in its free package, and its default tab, a button inside a tab, fails
   the audit. Both Dockview builds wrote their keys and their tab by hand.
2. Quasar removes focus outlines with `!important`, colours a selected tree node at about 2.7:1 and puts a
   select's focus on a hidden input; each needed an override. Vue's type checker could not run on TypeScript 7.
3. Lumino's dock has three accessibility gaps that axe-core does not report: a tab's close icon is unreachable
   and unnamed, split handles are unreachable, and tabs do not point to their panels. It gives no tree, form
   or table.
4. React Aria Components needed no accessibility workaround in its tree, table, number field, select or dialog.
5. Plotly 4.3.1 throws on a map with contours when only a shape of the layout changed and the same arrays are
   passed again; a fresh outer array avoids it.

## The second spike: a workbench of plugins, two ways

The two finalists, chosen by the author on the research: **JupyterLab's framework** under a shell of the
project's own, and **the project's own thin platform**. Both use Lumino's dock and React Aria Components. Each
is a shell that draws no view; three plugins, each an installed Python wheel found through an entry point,
give the views: fields in React with Plotly, a table in plain DOM, and a 3D volume in vtk.js. The same plugin
source ran on both.

| Measure | JupyterLab's framework | The thin platform |
|---|---|---|
| Host files after installing two more plugin wheels | unchanged, by hash | unchanged, by hash |
| Keyboard actions, light and dark | 11 of 11, 10 of 10 | 11 of 11, 10 of 10 |
| axe-core, A and AA, 4 states, 2 themes | no violation | no violation |
| Dock: tabs wired to panels; separators named, focusable, valued; close controls | 2 of 2; 1 of 1; 2 of 2 | 2 of 2; 1 of 1; 2 of 2 |
| 3D view moved, hidden, shown: built once, same canvas, context kept | yes | yes |
| 3D playback, frames a second in software | 17.2 | 24.7 |
| Commands asked for by the server | yes | yes |
| Typed cut to redrawn line, median / p95 (ms) | 95 / 133 | 122 / 132 |
| Host: hand-written lines | 855 | 1,138 |
| Host: built, gzip (kB); files | 354; 19 | 206; 3 |
| npm packages installed: host; a plugin's build | 168; 164 to 215 | 95; 63 to 123 |

Both passed every check. What separated them:

1. **Lumino's three dock gaps close without a patch**, through its tab bar's and dock panel's own renderers and
   30 to 70 lines: `aria-controls` by `createTabARIA`; the close icon hidden, with Delete on a tab; the handles
   made separators in `createHandle` and moved through `DockLayout.moveHandle`.
2. **JupyterLab's application layer brings much that never runs here**: the document registry, rendermime,
   kernel services, yjs, Microsoft's FAST components, a form library and an HTML sanitiser with a moderate
   advisory. It holds the shell at React 18.
3. **A plugin's author needs far less on the thin platform**: any bundler and one type file, against
   JupyterLab's builder of about 160 packages, a wrapper, three pieces of metadata and a setting without which
   a React plugin fails at run time.
4. **The same plugin source runs on both**: on JupyterLab's framework through a 13-line wrapper. A move from
   one host to the other later would keep the plugins.
5. **Two copies of React on one page worked**, the host's and a plugin's own, each in its own root.
6. **A plugin that fails does not take the thin host down**: one that throws, one written for another
   interface version and one whose file is missing were each refused and named, and the rest loaded.
7. **The thin platform's own parts are about 600 lines**: the loader 44, the interface object 37, the command
   wrapper over `@lumino/commands` 61, the palette 73, the state per tab 85, the workspace's glue 226 and the
   dock repairs 73.

## What none of it shows

- No person with a screen reader tried any build; axe-core and the structural checks find a part of the faults.
- No graphics card: the frame rates say the 3D view survives the dock, not how fast it is.
- No molecule viewer, no dragged outline and no map of 100,000 triangles on the new kit: Phase 8's trial.
- FlexLayout, the fallback dock, was not built. No NiceGUI build was measured on either harness.
- Each build was made once, by one builder: a difference of 100 lines is within what a second would change.

## The recommendation and the ruling

The session recommended the thin platform: both finalists passed, and the thin platform carried no code that
never runs, asked least of a plugin's author, and kept JupyterLab's framework as a way out through the same
plugin source. Its risk is Lumino's three or four maintainers. Offered beside it JupyterLab's framework,
NiceGUI's trial as planned and more evidence first, the author chose "Our own thin platform" on 4 December 2026
(RUL-P8.2-10).
