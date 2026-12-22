# WP8.28 hand-off

- **Step:** implement, part 1 of 2 (D1), at the checkpoint of item 5. Items 1 to 4 are built and ticked; no pull
  request is open yet, because item 11 opens part 1's.
- **Done:** `55bbea32` item 1, `7c8497b2` item 2, `8073ed6a` item 3, `041cbcfe` item 4, and this note with item 5's tick.
- **Measured:** on one core, with the container's Chromium:
  - `test_gui_views_others.py`, `test_gui_frame.py` and `test_gui_plugins.py` together: 124 passed in 395 s.
  - 63 browser tests that read a table in the suites, *Study* to *Physics*, and in the tree: 62 passed in 525 s; the
    one that failed read `data-prefix`, which the new table had dropped, and passes since it is back. The 62 ran
    before that change and before `paint` was limited to one measurement; the views' own tests ran after both.
  - The four static Tier 1 files pass, 41 tests in 63 s.
- **Decided:**
  - A table of at most 200 rows keeps every row in the page, those the filter or a fold hides marked hidden, as
    before; one of more rows holds only the rows shown, and draws a window of them where more than 200 are shown. A
    browser test that counts a long table's rows in the page must read `probe().rows` instead.
  - The filter reads the scene's texts, and its count takes in a parent that stands for its row's sake.
  - A row's button covers its head's text, so a press on a sweep's name opens it, and a press on any other cell, or
    Enter on the row, picks it.
  - In a paced scene the view reads at once after its own fold is written, whatever the pace.
  - The focus stays on a row's button, a head's button or a group's header through a read, and giving it back no
    longer scrolls the table.
  - `scenes.table` also refuses a level-1 row in another group than its parent's, and an open mark on a level-1 row.
  - `manifest_differences` gives `{}` beside None for a group one run leaves empty (`inputs.overrides`), since it
    flattens as `differences` does; *Differences* (item 9) must word such a row.
  - `sweep_points` calls a member whose status is none of the three *unread*, and wraps any fault of `plan.json` as
    `SweepPlanError`. `sweep/collect.py` gains `read_member`.
  - The queue's spoken line is asserted by item 10's row (k) alone; no test holds it yet.
- **Open:** none.
- **Next:** item 6, in `src/nanopnp/gui/web/study.py`: write `Stamped` and `record_of(directory)`, then pass
  `record_of` as the plan's *Item 6* paragraph says. `ProjectRuns.sweep_points` and `member` already take `read`; `of`,
  `newest_first` and `staleness` do not yet. First run `uv sync --all-extras --frozen` and `uv run just web`. The
  browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium` with `NANOPNP_REQUIRE_BROWSER=1`, set in the same
  command. Rebuild with `just web` only while no browser test runs. The next checkpoint is item 11.
