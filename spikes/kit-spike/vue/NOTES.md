# Vue 3 + Quasar + Dockview: notes

**Given free.** Quasar 2.36: QTree is a real WAI-ARIA tree (roles, roving tabindex, arrows, Home/End, aria states), so the keyboard doubt is out of date. It has no type-ahead. Also QInput, QSelect (combobox and listbox), QToggle (`role="switch"`), QBtn, QMarkupTable, QDialog (focus trap, Esc, focus return) and SVG icons, so no font and no CDN. Dockview 8.11.1 (free): groups, splits, sashes, drag and drop, `toJSON`/`fromJSON` (exact sizes), `renderer: 'always'` (one mount through moves), and a tablist with arrows, Enter and Delete.

**Not free.** In 8.11.1 the `keyboardNavigation` option needs modules that ship only in the commercially licensed `dockview-enterprise`, so it does nothing here. The workspace keys are hand-written in `App.vue` with `moveTo`, `addGroup`, `setSize` and `setActive`: about 45 lines, plus a 13-line binding table that also feeds the help dialog.

**Hand-written:** 517 lines (vue 285, css 176, ts 51, html 5), plus 13 lines of keyboard.json.

**Workarounds**
- *Type checking:* vue-tsc 3.3.14 cannot run on TypeScript 7.0.2, which has no `lib/tsc` JS API. TypeScript is pinned to 6.0.3, the last line with that API. vue-tsc, outside the named list, is needed to check `.vue` files.
- *Focus rings, about 10 CSS lines:* Quasar removes outlines with `!important` (`.no-outline` on QBtn and QToggle, `.q-field__native`), so the token ring needs `!important` to show. QSelect focuses a hidden 1 px input, so its ring is drawn on the visible control through `.q-field--focused`. A check reading the focused element would find no ring there.
- *Contrast, 1 line:* QTree colours a selected node `#9e9e9e`, which is 2.7:1. It now inherits `--ink`.
- *Nested interactive, 4 lines:* Dockview's close control (`role="button"`) sits inside `role="tab"`. A `#defaultTab` slot replaces it with a pointer-only, `aria-hidden` ×. Keyboard users close a view with Delete on the tab or Alt+W.
- *Hidden tabs:* Plotly throws when it draws into a hidden tab. A redraw there waits until the tab is shown: the ResizeObserver then draws it; the rev counts then.
- *Keys:* QTree swallows Alt+Shift+arrows, so the binding listener runs in the capture phase.
- *Styling:* Quasar's prebuilt `quasar/dist/quasar.css` is used instead of the Sass entry, so sass-embedded is not needed. It is not tree-shaken, which makes the CSS 361 kB (49 kB gzip). The `--q-*` brand variables and the `--dv-*` variables are pointed at the tokens.

**Checks:** every check passes; the run.cjs lines are in `results.json`.

**Shared files:** the `plotMap` contour fault, where a redraw with only z changed threw on "reading 'z'". My own workaround in `PlotView.vue` was removed after the coordinator's fix. `src/shared` now matches `shared/web` byte for byte. Plotly is split into its own chunk (`vite.config.ts`), so `ownGzip` (233 kB) is comparable.

**Vetting.** Install commands from each upstream's docs (dockview-vue README, Quasar's Vite-plugin page). Pinned exactly: vue 3.5.47, quasar 2.36.0, @quasar/extras 2.1.0, @quasar/vite-plugin 2.0.2, dockview-vue 8.11.1, @vitejs/plugin-vue 6.1.1, vite 8.4.1, vue-tsc 3.3.14, plotly.js-dist-min 4.3.1, typescript 6.0.3 (see above). `npm audit signatures` passed: 59 registry signatures verified, 36 attestations, 0 vulnerabilities.
