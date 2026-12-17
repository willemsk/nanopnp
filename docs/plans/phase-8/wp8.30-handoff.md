# WP8.30 hand-off, implement item 11

- **Step:** Implement. Items 9, 10 and the compaction checkpoint 11 are ticked; item 12 is next.
- **Done:** `62ffa48 test: the views' browser tests reset the shared server at entry and wait on conditions (WP8.30
  item 9)`; `a52447e docs: tick WP8.30 item 9`; `bd8f72c fix: a zombie reads as ended without /proc; the server and
  process tests wait on conditions (WP8.30 item 10)`; `f3f3929 docs: tick WP8.30 item 10`; `cdc12f7 docs: tick
  WP8.30 item 11, compaction checkpoint`.
- **Measured:** The three views files: 75 passed in 109 s with `-n 4 --dist load`, twice. The others file alone:
  setup 109 s summed over 47 tests, about 52 s of it four first server boots. The six item 10 files: 46 passed in
  19 s. Item 8's five `solved` and pore files rerun after the `fixture_project` change: 114 passed in 159 s; an
  earlier run of the same, with the host's load near 7, failed once on `test_gui_meso.py::test_ver107_l_…`, its
  second outline build over the 120 s `BUILD_WAIT_MS`, and the file passed alone (16 in 64 s). Static Tier 1
  checks: 38 passed.
- **Decided:**
  - `fixture_project` builds in place, marked whole by `gui-<key>.built` beside it, not renamed from a staging
    folder: the run records name their folder and store, and a reader given no store (`RunData.mesh()`,
    `fields(write=True)`) found none. The plan's *Items 5* paragraph says so.
  - The gallery gains a write `reset` (`clear`, plus the outline's vertices and the molecule's framing), sent by
    `gui_views.reset_views` after `gui_server.reset` at each entry; its `fields` reads through
    `project.results.fields`, the open project's store first.
  - `gui_views.stands(page, measure, arg, timeout_ms)` replaces `test_gui_analysis.py`'s `_stands`.
  - `test_gui_views_others.py`'s page is one per test; `test_gui_views_map.py`'s `run_fields` takes `servers` and
    `gui_views.shared(servers)`.
  - `test_gui_continuum_side.py:Bench.run`'s condition parameter is now `done`.
  - On this host, set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
    and run `uv run just web` first in a fresh worktree.
- **Open:** None.
- **Next:** Start item 12 from the plan's *Item 12* paragraph: in `pyproject.toml`, add `"TID251"` to ruff's
  `select`, `[tool.ruff.lint.flake8-tidy-imports.banned-api] "time.sleep"` with a message naming
  `gui_server.until`, and the per-file ignore `"!tests/tier1/{test_gui_*,gui_*}.py" = ["TID251"]`; mark
  `gui_server.until`'s sleep `# noqa: TID251 - the poll's interval, in a loop that ends on its condition or its
  deadline`. Write `tests/tier1/test_fixed_waits.py`; the one allowed text hit is
  `test_gui_plugin_side.py:56`, already marked; `gui_server.py:81` is the only other `time.sleep` left. Then `.claude/rules/tests.md` and `ci.yml`'s worksteal and cache.
  Run `uv run ruff check tests/tier1` and `uv run pytest tests/tier1/test_fixed_waits.py`. The next stretch runs on
  Opus 5.5 at high.
