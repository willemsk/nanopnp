# WP8.20 hand-off

**Step:** implement. Items 1 to 8 are built and ticked, item 8 being the compaction checkpoint. Item 9 comes next.

**Done:**
- `0ba887b` feat: the dock's close, next-area and tab-bar menu, tabs named by their item only when needed (WP8.20
  item 7)
- `b5f929d` docs: tick WP8.20 item 7, the dock
- `60a03f4` docs: tick WP8.20 item 8, the compaction checkpoint

**Measured:**
- `test_gui_frame.py` with `test_gui_screens.py`: 203 passed in 261 s (`-n 4 --dist load`, `NANOPNP_REQUIRE_BROWSER=1`).
  Five of them are new: (c)'s pressed tab, and (q)'s close-view, next-group, the tab bar's menu and the labels.
- `test_error_base.py`, `test_layering.py`, `test_public_api.py`: 38 passed in 60 s.
- `uv run just web`: no warning.
- The suites' own browser tests (`test_gui_{physics,continuum,molecular,meso,study}.py`) were not run here. CI's
  `ci` legs run them.

**Decided:**
- Each tab bar ends in `button.np-TabMenu` (`dock.ts:AREA_MENU`, "Arrange this area", icon `more`). The button is made
  by `Renderer.createTabBar` and reported through `Dock.onMenu` and `workspace.onMenu`. `ViewArea.tsx:AreaMenu` draws
  one React Aria `Popover` (`data-area-menu`) holding a `Menu`, positioned by `triggerRef`. Before opening it makes the
  area's shown view the active one (`workspace.activateArea`), then disables the entries that do not apply. After an
  action that removes the button, the focus goes to the active tab (`workspace.focusActive`).
- The commands `workspace:close-view` (Accel Alt W), `workspace:next-group` (Accel Alt G), `workspace:maximise` (a
  toggle) and `workspace:close-others` (the area's other views) are added, and the title bar's *View* menu lists them.
- `icons.tsx:iconNode(name, size)` is factored out of `Icon` so that `dock.ts` can draw the menu's icon.
- `workspace.relabel()` runs on each layout change and on each open. `activeTitle` reads `title.caption`.
- The fixture's `panes:open` takes `item`. The label test makes the physics model `second` on the `tight` server
  through `api/write/frame/new-model`.
- The plan's item 7 Outcome holds the rest: the scoped press flag, `releaseMouse`, and maximise's grafted save.

**Open:** none.

**Next:** the main session lands these commits, then reaches the compaction pause. The next helper then starts item
9. First it reads the plan's *Item 9* details and D7, D9 and D10, then `web/src/platform/server.ts` (`listen`, `on`,
`write`), `web/src/frame/store.ts` (its reads), `web/src/platform/served.ts:servedForm`, `web/src/frame/Rail.tsx` (the
model rows and `np-HeadAdd`), `web/src/frame/Dialogs.tsx`, `web/src/platform/notices.ts` and
`web/src/platform/workspace.ts`. It needs a `workspace.forget(item)` that closes the item's views, kept trees
included. It runs `uv run just web` before any browser test. Item 9's test is `test_gui_frame.py`'s (r), each test on
its own `_serve(site, "charged-tube", tmp_path_factory)`, and it cuts the stream as the plan's *Tests* says. Run browser
tests with `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
Item 14's records must name the four new commands and their chords in the guide (`docs/guide/`).
