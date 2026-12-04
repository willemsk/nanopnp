# React 19 + React Aria Components + Dockview

**Every check passes.** Keyboard: 10 of 10 (light) and 9 of 9 (dark), with focus on a ringed element after each. axe: no violation in six audits. Tab and Shift+Tab reach all four regions. Cut redraw: median 81 ms, p95 104 ms. Browser tabs stay separate. A reload restores the workspace exactly, building each view once. No idle requests; the push shows within 2 s.

## What the libraries gave for free

- **React Aria**: the treegrid (arrows, Home, End, type-ahead, expand), Table, NumberField (commits on Enter or blur, −10 to 10), Select, Switch, ToggleButtonGroup, and Modal and Dialog (focus trap, Escape, focus return).
- **Dockview** (free, MIT): groups, splits, drag-to-dock, mouse resizing, `toJSON`/`fromJSON`, `renderer: "always"`. The tab strip has ARIA roles and a roving tabindex: arrows, Home, End and Enter, and Delete closes. Moving a panel keeps its React component, so no plot is rebuilt.

## Hand-written: 626 lines

tsx 419, css 147, ts 48, html 12: `Workspace.tsx` 195 (views, commands), `main.tsx` 119 (header, key map, help, `__spike`), `ResultsTree.tsx` 58, `Properties.tsx` 53, `store.ts` 49 (state, sessionStorage, counters), `app.css` 147 (the look, a Dockview theme from the tokens).

## Workarounds

1. **Dockview's `keyboardNavigation` is enterprise-only.** In 8.11.1 the KeyboardNavigation and KeyboardDocking modules ship only in the commercial `dockview-enterprise`. In the free package the option does nothing but log an error; the docs' keyboard page omits this. I hand-wrote the bindings on the free API (`moveTo`, `setSize`, `setActive`): tab switching (Ctrl+] / Ctrl+[), F6 group focus, split, move, resize and close.
2. **Dockview's default tab nests `role="button"` in `role="tab"`.** axe rates this nested-interactive, serious. A custom tab keeps the × for the mouse, marked `aria-hidden`. The keyboard closes a tab with Delete (Dockview) or Alt+Shift+W.
3. **Plotly error in map redraws.** Changing only the cut on a map with contours makes `Plotly.react` throw "reading 'z'" in the contour redraw; the z arrays were unchanged. `MapView` passes a fresh outer `values` array on each draw, which forces a recalculation.

## The shared files

- `plots.ts` with Plotly 4.3.1: workaround 3. Not patched.
- `size.cjs` `ownGzip` excludes only files named after Plotly. Vite bundles Plotly into the one JS file, so ownGzip equals distGzip.

## Vetting

Installed with each upstream site's own command, pinned exactly at the current release: react and react-dom 19.3.1, react-aria-components 1.23.0, dockview-react 8.11.1, vite 8.4.1, typescript 7.0.2, @vitejs/plugin-react 6.3.1, plotly.js-dist-min 4.3.1.

`@types/react` 19.3.3 and `@types/react-dom` 19.3.0 were added; strict TypeScript needs them. `npm audit signatures`: 41 registry signatures and 19 attestations verified, no mismatch. React's registry entry now points to `github.com/react/react`; its maintainers are still `fb` and `react-bot`. 87 packages are installed.

## Demo

`demo/` was checked in headless Chromium from `python3 -m http.server`:

- no console error, and no request beyond its own files;
- a map and a table open by keyboard;
- "Simulate: run finishes" turns `p2-r3` solved;
- it loads while `sessionStorage` throws.
