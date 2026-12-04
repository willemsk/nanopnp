# The second kit spike: results

4 December 2026. Two builds of the workbench in `SPIKE2.md`, each by its own builder on Opus at high
effort, measured by `measure/spike2.sh` in one container (4 cores, Chromium drawing in software). The
numbers are from the coordinating session's own run on each build in turn, after both builders had
stopped. Informal: it changes no ruling.

## Demos

- Our own thin platform: https://claude.ai/artifact/BX5g6WZzdUuko6A6Zo8d3r
- JupyterLab's framework: https://claude.ai/artifact/9bTddUzuVqxvQxdx6Fa5Ej

## The measures

| Measure | JupyterLab's framework (`jlab/`) | Thin platform (`thin/`) |
|---|---|---|
| With `fields` alone: other plugins' commands absent | yes | yes |
| Host files after installing two more plugin wheels | unchanged, by hash | unchanged, by hash |
| Plugins loaded at run time | fields, table, volume | fields, table, volume |
| Keyboard actions, light and dark | 11 of 11, 10 of 10 | 11 of 11, 10 of 10 |
| axe-core, A and AA, 4 states, 2 themes | no violation | no violation |
| Dock: tabs wired to panels; separators named, focusable, valued; close controls | 2 of 2; 1 of 1; 2 of 2 | 2 of 2; 1 of 1; 2 of 2 |
| A split handle moved by arrow keys | yes | yes |
| Six regions by Tab and Shift+Tab | yes | yes |
| 3D view moved, hidden, shown: built once, same canvas, context kept | yes | yes |
| 3D playback, frames a second in software | 17.2 | 24.7 |
| Commands asked for by the server: theme, a view opened | yes | yes |
| Typed cut to redrawn line, median / p95 (ms) | 95 / 133 | 122 / 132 |
| Two browser tabs apart; workspace restored; pushed event, idle quiet | yes | yes |
| Host: hand-written lines | 855 | 1,138 |
| Host: built, gzip (kB); files | 354; 19 | 206; 3 |
| Plugins: hand-written lines (fields, table, volume) | 126, 87, 169 | 172, 80, 195 |
| Plugins: built, gzip (kB) | 1,492; 6; 239 | 1,484; 1; 232 |
| npm packages installed: host; a plugin's build | 168; 164 to 215 | 95; 63 to 123 |
| Builder's time; tool calls | 29 min; 104 | 31 min; 114 |

Every check passes on both. The measures do not separate them; what each drags in and asks of a
plugin's author does.

## What the builds taught

1. **Run-time plugins work both ways**, from an installed wheel, through the spike's own server, with
   the host's files unchanged. JupyterLab's federation loader runs without Jupyter Server: the page reads
   the plugin list from the server and initialises the share scope itself, with a bootstrap adapted from
   JupyterLab's own `staging/bootstrap.js`.
2. **The same plugin source ran on both hosts.** On JupyterLab's framework a 13-line wrapper turns it
   into a `JupyterFrontEndPlugin`. A move from one host to the other later would keep the plugins.
3. **Lumino's three dock gaps close without a patch**, through its `TabBar` and `DockPanel` renderers
   and 30 to 70 lines: `aria-controls` by `createTabARIA`; the close icon hidden, with Delete on a tab;
   the handles made separators in `createHandle` and moved through the public `DockLayout.moveHandle`.
4. **JupyterLab's application layer brings much that never runs here**: the document registry,
   rendermime, kernel services, yjs, Microsoft's FAST components, a form library and an HTML sanitiser
   with a moderate advisory. `JupyterFrontEnd`'s constructor imports them, and sharing the package as a
   singleton stops tree-shaking. It also holds the shell at React 18.
5. **A plugin's author needs far less on the thin platform**: any bundler and one type file, against
   JupyterLab's builder (about 160 packages), a wrapper, three pieces of metadata, and a setting without
   which a React plugin fails at run time.
6. **Two Reacts on one page worked** on both: the host's and the `fields` plugin's own, each in its own
   root. A React plugin carries about 70 kB gzip for it.
7. **A plugin that fails does not take the thin host down**: one that throws, one written for another
   interface version and one whose file is missing were each refused and named, and the rest loaded.
   Not shown on `jlab/`.
8. **vtk.js as a plugin's renderer survived the dock**: moved between groups, hidden and shown, it kept
   its canvas and its WebGL context, and played eight frames in a loop.
9. **The thin platform's own parts are about 600 lines**: the loader 44, the interface object 37, the
   command wrapper over `@lumino/commands` 61, the palette 73, the per-tab state 85, the workspace's
   glue 226, the dock repairs 73.

## What this does not show

No graphics card: the frame rates say the 3D view survives, not how fast it is. axe-core and the
structural checks find a part of the accessibility faults; no person with a screen reader tried either
build, and the 3D view has no keyboard path to rotate it. Each build was made once, by one builder.
No molecule viewer, no dragged outline, no map of 100,000 triangles: those stay Phase 8's trial.
`npm audit signatures` stops on one build-time package's missing registry key under npm 10.9.9, and
passes under npm 12.2.3.
