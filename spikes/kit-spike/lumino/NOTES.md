# Lumino candidate: notes

TypeScript, Vite 8.4.1, `@lumino/widgets` 2.11.0, `@lumino/commands` 2.3.4, `@lumino/messaging` 2.0.5.
Every check in `results.json` passes.

## What Lumino gave

`DockPanel`: tabbed groups, split by drag, moving a widget between areas without disposing it, empty areas
closing, `saveLayout`/`restoreLayout` with relative sizes, `layoutModified`. `TabBar`: tablist/tab roles,
`aria-selected`, roving tabindex, arrows/Home/End and Enter (manual activation), `aria-labelledby` on the panel.
`BoxPanel` for the frame. `CommandRegistry`: commands, key bindings by selector, `formatKeystroke` for the help
list. `onResize`/`onAfterShow` for fitting plots.

## Hand-written (non-blank, non-comment lines)

- Tree (WAI-ARIA tree view, flat with `aria-level/setsize/posinset`, arrows, Home, End, type-ahead): 110 TS + ~22 CSS.
- Form (labelled native controls, Enter commits, Escape reverts): 71 TS + ~14 CSS.
- Table (native `<table>`, caption, `scope=col`, 20 rows, focusable scroll region): ~14 TS + 7 CSS.
- Keyboard split, move, resize and group focus, which Lumino lacks: ~37 TS plus 15 binding lines. Resize edits
  the relative `sizes` of the enclosing split from `saveLayout()` and calls `restoreLayout()`.
- A theme for Lumino's tab bars, handles and overlay: most of `style.css`.
- `size.cjs`: 546 TS, 109 CSS, 5 HTML; 660 in all.

## Workarounds

1. Key bindings run in the capture phase: `TabBar` takes ArrowLeft/Right whatever the modifiers and stops
   propagation, so Alt+Shift+ArrowRight never reached the registry.
2. `BoxPanel` shares space equally when every stretch is 0 (the default); dock and body need stretch 1.
3. Methods named `fit`, `show`, `activate` clash with `Widget`'s; renamed.
4. Focusing a tab right after `addWidget` needs `MessageLoop.flush()`: tab bars render on the next frame.
5. `restoreLayout` replaces every tab bar, so group ids change after a keyboard resize (views and boxes stay).

## Not fixable through Lumino's options

- The tab close icon is a plain `div`, not focusable or named; keyboard close is Alt+Shift+W. Its target is styled to 24 px.
- Tabs carry no `aria-controls`; only the panel's `aria-labelledby` links them.
- Split handles have no keyboard role; the resize commands stand in.

## Shared files

I hit the Plotly 4.3.1 contour fault independently: a second `plotMap` with contours and the same `MapData`
threw "reading 'z'", so set-cut lost its map redraw. I first worked around it in `views.ts` by passing a fresh
`values` array. That workaround is removed. `src/shared/` is a fresh copy of the fixed `shared/web/`, and every
check passes on it.

## Vetting

Neither Lumino's README nor readthedocs gives an install command. The packages are the ones its API reference and
`example-dockpanel` import, and `npm view` confirms each comes from `github.com/jupyterlab/lumino`. Installed with
`npm install --save-exact` at the current releases (plus Vite 8.4.1, TypeScript 7.0.2, plotly.js-dist-min 4.3.1).
`npm audit signatures`: 31 verified registry signatures, 23 verified attestations, no mismatch.

## Demo

`npm run demo` writes `demo/`. Served by `python3 -m http.server` and checked in headless Chromium: no console
error, no request outside its origin and none after load, a map opens by mouse, "Simulate: run finishes" turns
p2-r3 to solved, and it starts with `sessionStorage` throwing.
