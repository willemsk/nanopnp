# The kit spike: results

4 December 2026. Three builds of the screen in `SPIKE.md`, each by a separate builder on Opus at high
effort, measured by `measure/run.cjs` in one container (4 cores, Chromium drawing in software). The
numbers below are from the coordinating session's own run of the script on each build in turn, after
all three builders had stopped. Informal: it changes no ruling and is not Phase 8's trial.

## Demos

- React, React Aria and Dockview: https://claude.ai/artifact/5yZQS886j9rtU2ovQjjsyh
- Vue, Quasar and Dockview: https://claude.ai/artifact/4tJ822unhEpcgygmyDxgXs
- Lumino, with hand-written controls: https://claude.ai/artifact/LLd4MhVUTUM8BLZgkLEZKz

## The measures

| Measure | React | Vue | Lumino |
|---|---|---|---|
| Keyboard actions, light and dark | 10 of 10, 9 of 9 | 10 of 10, 9 of 9 | 10 of 10, 9 of 9 |
| Focus kept and ringed after each action | all | all | all |
| axe-core, A and AA rules, 3 states, 2 themes | no violation | no violation | no violation |
| Four regions reached by Tab and Shift+Tab | yes | yes | yes |
| Typed cut to redrawn line, median / p95 (ms) | 83 / 106 | 73 / 114 | 79 / 117 |
| Two browser tabs kept apart over a reload | yes | yes | yes |
| Workspace restored after a reload, each view built once | yes | yes | yes |
| Idle requests in 10 s; pushed event shown within 2 s | 0; yes | 0; yes | 0; yes |
| Hand-written lines (shared data layer and drawings excluded) | 626 | 517 | 660 |
| Own code and libraries, gzip, beyond Plotly (kB) | 281 | 230 | 57 |
| Packages npm installed; `node_modules` | 87; 159 MB | 84; 181 MB | 77; 82 MB |
| Builder's time and tool calls | 14 min; 77 | 19 min; 117 | 15 min; 77 |

The measures do not separate the three: the response times differ by less than their own spread.

## What the builds taught

1. **Dockview's keyboard operation is not in the free package.** In 8.11.1 the `keyboardNavigation`
   option needs modules that ship only in `dockview-enterprise`, under a commercial licence. Both
   Dockview builds wrote their workspace keys by hand on the free interface (about 45 lines).
2. **Dockview's default tab fails the audit**: a button inside a tab. Both builds replaced it with a
   custom tab whose close cross is for the pointer only, with a key to close.
3. **Quasar fights the project's style**: it removes focus outlines with `!important`, colours a
   selected tree node at about 2.7:1, and its select puts focus on a hidden input. Each needed an
   override. Its tree is a full keyboard tree, without type-ahead.
4. **Vue's type checker lags TypeScript**: `vue-tsc` 3.3.14 cannot run on TypeScript 7, so that build
   is pinned to TypeScript 6.
5. **Lumino has three accessibility gaps its options cannot close**, none of which axe-core reports:
   the tab's close icon is unreachable and unnamed, split handles are unreachable, and tabs do not
   point to their panels. It also gives no tree, form or table: about 230 lines by hand here.
6. **React Aria needed no accessibility workaround** in its tree, table, number field, select or dialog.
7. **Plotly 4.3.1 throws on a map with contours when only the cut's shape changes** and the same
   arrays are passed again. Fixed in `shared/web/plots.ts` by passing a fresh outer array.

## What this does not show

No NiceGUI build was measured on this harness. axe-core finds a part of the accessibility faults, and
no person with a screen reader tried any build. The screen is smaller than Phase 8's hardest view: no
molecule viewer, no dragged outline, no map of 100,000 triangles. One builder each, once: a
difference of 100 lines is within what a second builder would change.
