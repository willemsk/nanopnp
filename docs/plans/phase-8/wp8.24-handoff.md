# WP8.24 hand-off, implement

- **Step:** Implement. Items 1 to 10 are built and ticked; the next is item 11. The package's PR is not open yet.
- **Done:** `6d98fc0` fix: end a streamline where its step stalls (WP8.24 item 10); `50247b3` feat: streamlines, the
  relative view, a two-point cut and the numbers' differences on Analysis's maps (WP8.24 item 10); `2031fa8` docs:
  tick WP8.24 item 10; this note.
- **Measured:**
  - `field_streamlines` on `solved`'s `u_m_s` over the map's window `(0, 12.5, −13, 13)` nm: 9.5 s before the stall
    stop (one line of 576 took 2000 steps of 3.4 × 10⁻⁷ nm, 22 252 located reads at about 0.45 ms each), 0.79 s after
    it (longest line 65 vertices). Item 14 still measures it as its plan says.
  - The `solved` mesh has 1047 whole and 815 fluid cells, so a located read's cost is numpy's per-call overhead, not
    the cell count.
  - `tests/gui/suites/test_gui_analysis.py`: 19 passed in 61 s under `-n 4 --dist load`.
- **Decided:**
  - `post/streamlines.py:_STALLED = 0.5`: a step whose chord is under half its length ends its line. The plan's item 2
    detail carries an Outcome note, and `test_streamlines.py` has a fourth test, which fails with the stop removed.
  - The outcome of item 10 is recorded in the plan under *Items 10 to 12*. A two-point cut is made by its form's
    *Line* choice "Between two points", which places the ends at the shown run's close-up. Its form types
    `end1_r_nm`, `end1_z_nm`, `end2_r_nm` and `end2_z_nm` and refuses `axis` and `at_nm`. The write `ends`
    (`index`, `r_nm`, `z_nm`, the marks' context `cut`) clamps r at 0. The relative view's form adds
    `relative_floor`, typed in the display unit. `_draws` answers `difference` for `relative`. Two-point cuts use
    the map role `cut` (added to `ROLES` in `web/plugins/views/map/view.ts`, ink at 1.5 px). Streamline traces are
    kept in `suites/analysis.py:_STREAMLINES`, eight at most, keyed by a weak reference to the fields, the vector
    and the window. `streamline_segments` is public beside `arrow_segments`.
  - The ends of a two-point cut are written with a true minus (`_ends_words`).
  - WB-56's amendment remains item 11's, as the plan says.
- **Open:** None.
- **Environment:** This host's Playwright looks for `chromium_headless_shell-1255`, but `/opt/pw-browsers` holds
  1243. Run the browser tests with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  With that browser, 10 tests of `tests/gui/views/test_gui_views_map.py` time out (`test_ver103_s_*` among them).
  `test_ver103_s_a_click_on_empty_canvas_lets_a_chosen_vertex_go_and_moves_nothing` times out on base `1f2f949` as
  well, so the cause is the host and not item 10. CI's browser legs decide.
- **Next:** Start item 11. Read `.claude/skills/np-implement/screens.md`, then `suites/analysis.py`'s `line`,
  `global_`, `_group_form`, `_set_group`, `_act_data`, the plan's *Items 10 to 12*, `gui/web/chart.py:Series`,
  `web/src/scenes.d.ts` and `web/plugins/views/plot/view.ts`. Also read `api/project/exports.py`'s section and
  global sampling, which the section plot and the residuals' note should share. Build item 11, amend WB-56 in
  `docs/design/workbench.md`, then run `uv run just web`,
  `uv run pytest tests/tier1/gui/test_gui_analysis_side.py`, and
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_analysis.py tests/gui/views/`
  (with `NANOPNP_CHROMIUM` as above).
