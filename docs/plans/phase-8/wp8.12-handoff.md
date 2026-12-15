# WP8.12 hand-off, implement item 3, part 1

- **Step:** Implement. Item 3's first part is built and tested but not ticked: the Python side, the plugin with the
  default layout `b`, and the tests. Its second part, the design round's layouts `tiles` and `bar`, is next. Opus 5.5
  at high.
- **Done:**
  - `1ddac9d` feat: Analysis's tree of results, its side and plugin, a first cut (WP8.12 item 3, part 1).
- **Measured:** `test_gui_analysis_side.py`: 27 tests in 16.5 s, including the `solved` boot (10.7 s). On `solved`,
  each node's form reads in 0.01 to 0.06 s, and a map read, arrows included, in 0.02 s. `test_gui_plugins.py` and the
  three static checks (VER-88, VER-61, VER-45): 47 tests in 32 s. `test_gui_frame.py`, `test_gui_scenes.py` and
  `test_analysis.py`: 98 tests in 90 s on 4 workers with a browser.
- **Decided:**
  - The plan's Outcome under item 3 holds the node keys, the answer `{select, tool, suite}`, and the new writes
    `picked` and `arrange`.
  - A tree's empty note is dumped with `exclude_none`: a note holding `null` lists made VER-102 (v)'s tree draw
    nothing.
  - A map over a comparison is refused until item 8 builds `pair` and `difference`. A `point` group opens no view
    until item 8.
  - The arrows' test compares float32 segments within 10⁻⁵ nm, their spacing at tens of nm, not a physics tolerance.
  - The (h) bench restores `results.yaml` and clears `opened.histories` per test over one module boot, because a
    copied `solved` names its sweep's points by absolute path.
- **Open:** None.
- **Next:** Build item 3's second part in `web/plugins/analysis/index.ts`, after the page query `grouping` it already
  reads: the query `layout` picks D3's layout, with `b` the default and today's behaviour.
  - `tiles`: the rail narrowest, the properties folded, and four areas showing the map `potential`, the line
    `axial`, the global `current-bias` and a quantities table. Open the views with `workbench.views.open` and the
    commands `workspace:split-right` and `workspace:split-down` (`web/src/frame/commands.ts`). The frame offers no
    plugin call to fold the properties or narrow the rail: add one to `web/src/workbench-api.d.ts`, both copies, and
    `docs/guide/plugins.md`, or run the frame's fold command, `grep -n properties_folded web/src/frame/commands.ts`.
  - `bar`: a view kind `analysis:pick` lists *Data*'s entries as buttons whose press writes `show`, docked above the
    other views.
  - Serve the quantities table as a read `values` of `suites/analysis.py`, a `views:table` of the shown run's
    recorded quantities in the file's order.
  - Then run `uv run just web` and `tests/tier1/test_gui_analysis_side.py` with `tests/tier1/test_gui_plugins.py`,
    under `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
    Check each layout in a browser on `--state solved`, as a scratch test over `gui_views.serve`. Commit, and tick
    item 3.
