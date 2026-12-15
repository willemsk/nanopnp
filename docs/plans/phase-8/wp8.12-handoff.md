# WP8.12 hand-off, implement items 3 and 4

- **Step:** Implement. Item 3 is built, tested and ticked; item 4, the compaction checkpoint, is ticked. Item 5, the
  boards, is next. Opus 5.5 at high.
- **Done:**
  - `7e34d27` feat: Analysis's layouts tiles and bar for the design round (WP8.12 item 3, part 2).
  - `a92aafd` docs: tick WP8.12 item 3.
  - `6bca93f` docs: WP8.12's knowledge-log line in its note, not the log.
  - `390a2bd` docs: tick WP8.12 item 4, the compaction checkpoint.
- **Measured:** `test_gui_analysis_side.py` with `test_project_results.py`: 50 tests in 14.5 s. `test_gui_plugins.py`
  with `test_gui_frame.py`, a browser, 4 workers, `--dist load`: 84 tests in 79 s. VER-88, VER-61, VER-45: 38 tests in
  44 s. At 1440 × 900 on `solved`, `tiles` gives four areas of 604 × 404 px; `bar` a Data bar 148 px tall over a map
  and a line of 473 × 660 px; a press of the bar redraws the map and the line for the run pressed.
- **Decided:**
  - The plan's Outcome under item 3 holds the seam `Tree.layOut()`, the toggles' `{folded, px}`, the reads `values` and
    `picks`, the fields lock and the two fixes. The knowledge base's 8.1.7 holds the NGSolve crash.
  - `bar` keeps the tree whole, Data included, so that a run's form and deviations stay one click away; the round
    judges whether Data leaves the tree.
  - The kit's address already carries `layout=a`, the frame round's; the plugin reads any value but `tiles` and `bar`
    as `b`.
  - No browser test covers the layouts: two of the three go at item 7, and VER-112's browser tests are item 11.
  - Seen on the boards' fixture and left to the round: the tree's labels wrap word by word at 160 to 188 px (*Shown
    run: Newest of charged-tube: charged-tube, +50 mV*), and the sweep's folder name heads the bar's group.
- **Open:** None.
- **Next:** Item 5: write `.claude/scripts/gui/analysis.states.json` after `study.states.json`, each state on the
  `solved` server. A state picks its layout by the page's query: `render_workbench.py:with_layout(address, layout)`
  sets `layout`, so `tiles` and `bar` need an address of their own; then `app:suite-analysis`, then
  `workspace:reset-layout` with `{"asked": true}`, which lays out the shown suite again and so runs the plugin's
  `layOut()` (`web/plugins/analysis/index.ts`).
  Grouping by study is `grouping=study` in the same query. Then the drawn boards (D3's list in the plan's item 5),
  `/np-gui render`, `review`, and `publish`, which a helper hands back as `PUBLISH` (`helper.md`). Run `uv run just web`
  first.
