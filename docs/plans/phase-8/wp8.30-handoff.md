# WP8.30 hand-off, implement item 7

- **Step:** Implement. Item 7 is ticked; item 8 is next. This stretch ended after item 7 because item 8 converts
  seven files of about 6,200 lines, which a fresh context does better.
- **Done:** `e19e9c6 test: the frame's tests split into four over the worker's servers, waiting on conditions
  (WP8.30 item 7)`; `56deb1f docs: tick WP8.30 item 7`.
- **Measured:** The four frame files: 81 passed in 66 s, 71 s and 66 s with `-n 4 --dist load`, 70 s with `-n 2`,
  and 106 s in one process. On the fake clock, `run_for(10_000)` took 0.7 s. The static Tier 1 checks: 38 passed
  in 24 s.
- **Decided:**
  - `gui_frame.shared(servers, state)` is the pattern for a shared server: `servers.get(state, PANES_SITE)`, then
    `gui_server.reset` and the suite's reset, from a function-scoped fixture (`charged`) or at the test's entry.
    Own servers (`tight`, `robust`, `undoing`) get only the suite's reset. Item-changing tests on an own server
    stay there, since no `reset` reaches it; only those on a shared server go `private`.
  - A save before a reload is `_written(page, act)` in `test_gui_frame.py`: `quiet`, then `expect_response` on
    `/api/write/` around `act`, then `quiet` again. "Nothing more happens" is `quiet`, or `_settled` (two
    animation frames, `quiet`, two frames) where a key or command draws.
  - The idle test pauses the context's clock through `_pause`, which retries when a page has run past the
    target. Before it, the idle test failed in two of six runs, one read as `pause_at`'s "Cannot fast-forward
    to the past"; after it, four runs passed.
  - Playwright's sync API fires `page.on(...)` handlers only inside a Playwright call, so a `gui_server.until`
    over a list those handlers fill must call Playwright in its test. Waits on such lists use `quiet` instead.
  - `knowledge/07-software-stack/the-workbench-frame-tightened-and-made-robust.md` and FR-34's row of
    `specification/a-traceability-matrix.md` name the tests' new files.
  - REV-p822-2's item 1, the idle window opened before the molecular view settled, is met by `quiet` before the
    window. Item 9 may close the REV once its item 3, VER-103 (j), is converted.
  - On this host, set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
    and run `uv run just web` first in a fresh worktree.
- **Open:** None.
- **Next:** Start item 8 from the plan's *Items 7 to 10, the conversions*. For each of `test_gui_analysis.py`,
  `test_gui_study.py`, `test_gui_physics.py` and `test_gui_molecular.py` (shared servers), move the `shown`
  fixture's teardown writes into a `reset_<suite>(served)` in the suite's helper, called at the test's entry
  after `gui_server.reset`. Keep `test_gui_continuum.py` and `test_gui_meso.py` on their own servers with
  today's resets. Point `test_gui_history.py:pored` at `fixture_project`. Replace the local `until` copies in
  `test_gui_analysis.py`, `test_gui_study.py` and `test_gui_physics.py` with `gui_server.until`, and convert
  each `wait_for_timeout` and `time.sleep`. Then run
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_{analysis,continuum,meso,molecular,physics,study,history}.py -n 4 --dist load`,
  handing back `RUN` if it would exceed about 4 minutes. The next stretch runs on Opus 5.5 at high.
