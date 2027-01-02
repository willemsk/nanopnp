# WP0.1299 hand-off: stretch 1 is built (items 1 to 3)

- **Step:** Implement. Stretch 1 (items 1 to 3) is done. Stretch 2 is items 4 to 7, on Sonnet 5.6 at high (D10).
- **Done:** `f4972ca46 feat: warm neutral colours in both themes of the workbench (WP0.1299 item 1)`,
  `1f6e920ca feat: accent colour setting, violet or amber (WP0.1299 item 2)`, and this note with item 3's tick.
- **Measured:** In violet, the least text contrast is 4.60:1 (`code-comment` on `sel`, light) and the least edge 3.16:1
  (`control-edge` on `sel`, dark). Under the route's 10 % dimming the least text is 4.59:1. Amber to warning is 7.3
  (light, normal vision), 0.3 protan, 3.4 deutan. The full component suite ran once over the new answers; its one failure, the old revolved grey
  in `analysis.test.ts`, is fixed.
- **Decided:** The route's dimming went from 12 % to 10 %, because the quiet text on a selection fell to 4.45:1 in the
  dark theme, below VER-126 (l)'s 4.5:1 (the Outcome on item 1). `theme.own_accent` holds the setting only for an
  accent that is a valid `#rrggbb`, since `theme.css` drops any other. Amber's followed-dark block has its own media
  query after the dark blocks.
- **Open:** Nothing.
- **Where things are:** The *before* shots for item 9's cards are in `<git common dir>/np-wp0.1299-before/all/`, named
  `<states file>-frame-<state>-<theme>.png`. Item 9's `earlier.render` is that folder.
- **This machine:** Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. The render scripts need
  `npm ci` in `.claude/scripts/gui` once per worktree. `uv run just web-answers all` records every folder in about
  2.6 minutes. Two component tests assert the revolved view's grey (`revolved.test.ts`, `analysis.test.ts`).
- **Next:** Item 4 of the plan. Fetch the fonts named under *Item 4, the fonts* into `web/vendor/fonts/`, check each
  sha256 prefix against the plan's table, and then write `web/fonts.css`. The plan's *Implementation details* list the
  files to change. `uv run just web` builds the front end.
