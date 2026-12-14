# WP8.20 hand-off

**Step:** implement. Items 1 to 6 are built and ticked; item 7 comes next.

**Done:**
- `26c6103` feat: the drawer from 768 to 960 px, the frame's sizes on the tokens (WP8.20 item 6)
- `6ea6ac7` docs: tick WP8.20 item 6, the drawer and the tokens

**Measured:**
- `test_gui_frame.py` with `test_gui_screens.py`: 198 passed in 256 s (`-n 4 --dist load`, `NANOPNP_REQUIRE_BROWSER=1`).
  The nine (q) tests, two of them new, pass in about 25 s.
- At 900 × 800: the view area is 848 px; the drawer draws the tree at 188 px and the properties at 230 px, side by
  side; 12 presses of Tab stay in the drawer. At 700 × 800 the suite bar and the views are 700 px wide and the page
  scrolls no wider than 700 px.
- `test_error_base.py`, `test_layering.py`, `test_public_api.py`: 38 passed in 47 s.
- `uv run just web`: no warning (nine before). `render_workbench.py --only layouts`: 4 of 4 shots clean in 21 s.

**Decided:**
- The drawer lives in `App.tsx:Drawer`, a `DialogTrigger` whose `button[data-drawer]` (`np-Suite np-DrawerButton`,
  icon `drawer`, Lucide's `PanelLeftOpen`) is handed to `ActivityBar` as its `head`. `useMedia("(768px <= width <
  960px)")` decides it. In those widths the frame draws `Rail` and `Properties` hidden while the drawer is closed, so
  their reads continue, and only in the drawer while it is open, so no id or `data-region` is doubled. Leaving those
  widths closes the drawer. The drawer shows both panes whatever their folds, at `drawnWidths(window, rail_px,
  properties_px)`.
- `Rail.tsx`'s tree sets `escapeKeyBehavior="none"`: its selection is controlled and never emptied, and the default
  kept Escape from the drawer (the plan's D4 Outcome).
- The sizes now on the tokens are `.np-TitleBar`, `.np-Suite`, `.np-PaneHead`, `.np-Button`, `.np-Input`,
  `.np-Field`, `.np-StatusLine` and `.np-ToolHead`, each the same in pixels at the medium density. The 52 px track
  stays fixed, as WB-103 rules it.
- `_at_defaults(page, url, state)` in `test_gui_frame.py` waits for the served field `attached` where the drawer
  hides it.

**Open:** none.

**Next:** the main session lands these commits. The next helper then starts item 7. First it reads the plan's
*Item 7* details and D5 and D8, then `web/src/platform/dock.ts` (`PressedTabBar`, `Renderer.createTabBar`),
`web/src/platform/workspace.ts` (`ViewWidget`, `activeTitle`, `viewId`), `web/src/frame/ViewArea.tsx` and
`commands.ts:WORKSPACE`. It runs `uv run just web` before any browser test. Item 7's tests extend
`tests/tier1/test_gui_frame.py`'s (c) and add (q)'s dock tests (close-view, next-group, the tab bar's menu, the
tabs' labels) on the module's `tight` server with `_at_defaults`. It also updates the tab selectors in
`.claude/scripts/gui/meso.states.json` and `molecular.states.json` to `.lm-TabBar-tab[title="…"]`. Run browser
tests with `NANOPNP_REQUIRE_BROWSER=1` and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
