# WP8.30 hand-off, implement item 8

- **Step:** Implement. Item 8 is ticked; item 9 is next. This stretch ended after item 8 so that item 9's three
  views files start in a fresh context.
- **Done:** `13c315a test: the suites' browser tests reset their shared servers at entry and wait on conditions
  (WP8.30 item 8)`; `b9a4b26 docs: tick WP8.30 item 8`.
- **Measured:** The seven item 8 files: 137 passed in 181 s with `-n 4 --dist load`. Apart, with four workers:
  Physics and History 29 s, Study and Analysis 80 s, Molecular 58 s, Continuum and Meso 76 s.
- **Decided:**
  - A shared suite server is a function-scoped fixture that calls `servers.get(...)`, then `gui_server.reset` and
    the suite's reset: `reset_physics` (`gui_physics.py`, Dismiss on each physics model), `reset_study`
    (`gui_study.py`, Setup's `BOXES` emptied and no run picked, for each study) and `reset_molecular`
    (`gui_molecular.py`, Prepare's and View's cancel on the pore's models; `PREPARED` moved there). Analysis has
    no suite reset: its teardown only restored the results file, which `reset` puts back.
  - A test that adds an item uses `servers.private(...)` through a `_shown(browser, url)` context manager: Physics
    (h), Molecular (h). Molecular (h) passes on a private copy of the pore, which holds the builds it reads.
  - Study's run tests, (i), (j), (k) and VER-112 (l), take the fixture `alone`: `servers.get("solved",
    own="study")`, `reset_study` only, the study's files put back on leaving. A reset would delete the run's
    folder and clear its queue entry, so each `_ran` would solve again.
  - A window before a pointer or key acts on a view that a layout change moves is `_stands(page, measure, arg)` in
    `test_gui_analysis.py`: `quiet`, then the measure's JSON equal over two animation frames (`MAP_BOX`,
    `GRAPH_POINTS`).
  - Continuum's teardown starts with `quiet`; `_rebuilt` also starts with `quiet`, so a rebuild waited for follows
    the grip's last write.
  - On this host, set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
    and run `uv run just web` first in a fresh worktree.
- **Open:** None.
- **Next:** Start item 9 from the plan's *Items 7 to 10, the conversions*. `gui_views.served` is
  `servers.get(SOLVED, GALLERY_SITE)`, shared by `test_gui_views_map.py`, `test_gui_views_others.py` and
  `test_gui_views_linked.py`. Make each file's server fixture function-scoped, calling `gui_server.reset` at
  entry, plus a `reset_views` in `gui_views.py` if a `shown` teardown sends writes. Convert the
  `wait_for_timeout` calls: `test_gui_views_linked.py` 131, 150 and 162 (100 ms, in poll loops:
  `wait_for_function`); `test_gui_views_map.py` 759, 793, 858 (300 ms) and 1028, 1082 (500 ms);
  `test_gui_views_others.py` 265 (1000 ms) and 458 (500 ms), using `quiet` or `_stands`'s pattern. Then run
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_views_{map,others,linked}.py -n 4 --dist load`.
  The next stretch runs on Opus 5.5 at high.
