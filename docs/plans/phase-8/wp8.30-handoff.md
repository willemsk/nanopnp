# WP8.30 hand-off, implement items 14 to 16

- **Step:** Implement. Items 14 and 15 are built and ticked, and item 16, the compaction checkpoint, is ticked. Item 17
  comes next.
- **Done:**
  - `d40c1ea docs: WP8.30's item 14 counts three runs of the same code (RUL-8.30-9)`
  - `2e330fd docs: the browser cache's verdict, kept (WP8.30 item 14)`, `b395951 docs: tick WP8.30 item 14`
  - `c2f8993 test: the browser tests on pytest-playwright's fixtures (WP8.30 item 15)`
  - `ef53217 docs: item 15's Outcome (WP8.30 item 15)`, `c9eac19 docs: tick WP8.30 item 15`
  - `2e5fed3 docs: tick WP8.30 item 16`
- **Measured:**
  - Run 50151799294 (`317d71e`): `tests (tier1)` took 922 s (2,556 passed in 919.53 s). The cache steps summed
    0 + 4 + 175 = 179 s, because `install-deps` fetched 22.7 MB at 139 kB/s. The cache median over the three runs
    is 21 s, and the converted suite's `tests (tier1)` median is 1,083 s. Both are in item 14's Outcome.
  - Item 15's file timings, collection counts and planted failure are in its Outcome.
- **Decided:**
  - The author answered "Count the three (Recommended)", recorded as RUL-8.30-9, with its holds line `spent`. D1,
    D10, the measures' method, item 14 and the In brief now say so. RUL-8.30-2's holds line still reads "open:
    WP8.30's items 12 and 14". Item 21 sets it to the cache kept in `ci.yml`.
  - `.github/workflows/ci.yml` keeps the cache unchanged. The `tests` step passes `$BROWSER_FLAGS` unquoted
    (tier1 only). It is followed by `actions/upload-artifact@v7` with `if: failure()`. Item 17 moves both onto the
    `gui-*` legs.
  - A test never closes a page the plugin gave it. Where a test closes a context early, it calls `context.close()`
    on a context from `context` or `new_context`, and the plugin's wrapper keeps the trace and screenshot.
  - Local browser runs need
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
    Add `-W ignore::pytest.PytestRemovedIn10Warning` to quiet the plugin's `base_url` warning.
- **Open:** None.
- **Next:**
  1. Read the plan's *Item 17, the suite*, then capture the starting collection:
     `uv run pytest --collect-only -q --nightly --slow -m "" > <git common dir>/wp8.30-collect-before-17.txt`
  2. `git mv` the 17 browser files and the ten `gui_*.py` helpers into `tests/gui/{frame,states,suites,views}/` and
     `tests/gui/`. Move the browser fixtures (`browser_type_launch_args`, `browser`, `browser_context_args`,
     `servers`) from `tests/tier1/conftest.py` into `tests/gui/conftest.py`.
