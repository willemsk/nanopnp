# WP8.23 hand-off, implement

- **Step:** implement; items 1 to 9 are done. Item 10, the example and VER-101 (i) to (m), is next, and item 11 is
  the compaction checkpoint after it. No PR is open for the package yet.
- **Done:**
  - `792da71` feat: a plugin's bottom tabs, menu entries, row commands, bus and titles (WP8.23 item 8)
  - `a1edf52` docs: tick WP8.23 item 8
  - `f68d19c` feat: five kinds of form field, from slider to colour (WP8.23 item 9)
  - `bfd3197` docs: tick WP8.23 item 9
- **Measured:**
  - `test_gui_frame.py` with `test_gui_analysis.py`: 100 browser tests in 136.4 s (`-n 4 --dist load`).
  - `test_gui_frame.py` with `test_gui_plugins.py`: 92 tests in 95.5 s.
  - Tier 1 tests matching `gui or form or plugin`, not `ci`: 363 in 67.2 s.
  - The three fast static files: 38 tests in 26.5 s.
- **Decided:**
  - `platform/bottom.ts:bottombox` (`register(tab, owner)`, `of(suite)`, `on`) and `platform/bus.ts:bus`
    (`publish(topic, value, owner)`, `on`) are handed out as `WorkbenchApi.bottom` and `WorkbenchApi.bus`.
    - A tab's id is `<plugin>:<noun>` of at most 64 characters.
    - `BottomPanel.tsx:TabView` embeds a tab's `view.kind` once that kind is registered, marked
      `data-bottom-tab=<id>`.
    - The analysis plugin registers `analysis:probes`, `analysis:quantities` and `analysis:cut-values`.
    - `FrameSizes.bottom_tab` is a string matching `BOTTOM_TAB`. A project saved on an old id opens the queue,
      which the changelog records.
  - `commands.ofMenu(menu)` and `commands.ofKind(kind)` feed `TitleBar.tsx` and `Rail.tsx:RowMenu`.
    - `register` refuses a `menu` outside the five and an `items` entry that is not a kind.
    - A row menu shows where the kind is managed or a command lists it. The plugin's commands follow a
      separator, and each is run with `{item}`.
    - A right-click on the rail (`onContextMenu`) and Shift+F10 (`onKeyDownCapture`) open the row's menu.
  - `workspace.retitle(id, title)` sets the caption and the label, then runs `relabel()`. It does nothing for an
    embedded view and throws for a view that is not open.
  - `Command.group` is removed from the host, the about plugin, the example and the gallery and boards scripts.
  - `FormField` takes `min` and `max` by alias (`minimum`, `maximum`) and `lines` (1 to 60). Its `_shaped`
    validator refuses a slider or range without `min < max`, a range that is not two numbers with low ≤ high, a
    `multi` value that is not a list of texts, a colour other than `#rrggbb` in lower case, and a list on any other
    kind.
  - `Form.tsx` holds `SliderControl` (range thumbs *Low* and *High*, `.np-SliderOutput` words), `MultiControl`,
    `CodeControl` and `ColourControl`; the styles are in `frame.css` before `.np-StoreBlock`.
    - React Aria's `ColorField` accepts hex digits alone, so a refused colour text is a partial one such as `#12`.
  - The `panes` fixture plugin in `test_gui_frame.py` now carries a tab (Physics), `panes:say` (Help),
    `panes:mark` (continuum rows), `panes:retitle` and five fields on its *Other* tool. Two new tests cover them:
    `test_a_plugins_tab_menu_entry_row_command_bus_and_title_reach_the_frame` and
    `test_each_new_field_kind_sends_its_value_and_its_reset_and_a_code_box_lets_tab_move_on`.
  - `changelog.d/wp8.23.md` gains items 8 and 9; item 13 completes it.
  - No own screen moved, so no `/np-gui render` was run. Item 12's `RUN` and item 14's digest cover the new
    parts.
  - In this container a browser test needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
- **Open:** none.
- **Next:** start item 10 of `docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`.
  1. Read the item's *Implementation details* entry.
  2. Run `uv run .claude/scripts/clause.py VER-101`.
  3. Extend `examples/plugin/`: its Python `register`, `src/index.ts` and `public/example.svg` with
     `publicDir: "public"`.
  4. Add VER-101 (i) to (m) to `tests/tier1/test_gui_plugins.py` on a second module fixture on `charged-tube`.
  5. Run `uv run just web`.
  6. The item is done when
     `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_plugins.py -n 4 --dist load` passes.
