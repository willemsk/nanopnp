---
type: Library Behaviour
title: pytest-playwright under the project's server pool
description: How pytest-playwright 0.10.0 fits the browser suite, which of its fixtures the suite overrides, and when it keeps a failing test's trace and screenshot.
tags:
- software
- library-behaviour
- testing
sources:
- id: wp830
  resource: records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md
  title: WP8.30 plan, D12 and the Outcome of item 15
- id: wp825
  resource: records/plans/phase-8/wp8.25-python-beside-the-workbench.md
  title: WP8.25 plan, the Outcome of item 4
- id: pr1211
  resource: https://github.com/willemsk/nanopnp/pull/1211
  title: Chore PR 1211, the agent server's tests beside a browser test
generated:
  by: claude-code
  at: '2026-12-17T00:00:00Z'
verified:
- by: process:the browser suite's 282 tests and a planted failure, at WP8.30's item 15
  at: '2026-12-17T00:00:00Z'
---

## pytest-playwright under the project's server pool

pytest-playwright 0.10.0, in the `dev` group, gives the browser suite in `tests/gui/` its pages, contexts and a
failing test's evidence, while the workbench's servers and the reset at each test's entry stay the project's
(RUL-8.30-6). Its wheel holds one module, `pytest_playwright/pytest_playwright.py`, registered as the `pytest11`
entry point `playwright`, so pytest loads it in every run, the tiers' too **[verified][^wp830]**.

### What the suite overrides

`tests/gui/conftest.py` overrides three of the plugin's session fixtures, each extending the plugin's own value
**[verified][^wp830]**:

- `browser_type_launch_args` adds the software GL flags and `NANOPNP_CHROMIUM`'s executable;
- `browser` launches through the plugin's `launch_browser` and keeps VER-78's rule: a browser that does not launch
  skips the test, or fails it under `NANOPNP_REQUIRE_BROWSER=1`; it also sets `expect`'s wait to 30 s;
- `browser_context_args` sizes every context at 1440 × 900.

A test takes `page`, `context` or `new_context`, which are function-scoped. The three module fixtures that open a page
for several tests open it from `browser` directly. One test takes its dark theme from
the plugin's `browser_context_args` marker (`@pytest.mark.browser_context_args(color_scheme="dark")`)
**[verified][^wp830]**.

### What a failure keeps

With `--tracing retain-on-failure --screenshot only-on-failure`, a failed test leaves `trace.zip` and
`test-failed-1.png` under `test-results/<the test's id, slugified>/`: a planted `assert False` left a 323 kB trace
and its screenshot **[verified][^wp830]**.

- The plugin screenshots the pages still open when it closes their context. A page the test closes itself leaves no
  screenshot, so no test closes a page the plugin opened, and a test that must close a context early closes one
  the plugin made, which still records its trace and screenshot **[verified][^wp830]**.
- An autouse session fixture deletes the `--output` folder, `test-results/`, at each worker's start, ignoring a
  folder another worker has already removed **[verified][^wp830]**.

### Quirks

- Without pytest-base-url, the plugin's fallback `base_url` fixture raises pytest 9.2's `PytestRemovedIn10Warning`
  once per run **[verified][^wp830]**.
- Playwright 1.65.2 wants its own headless shell, build 1255; where only an older build is installed, as in the
  sessions' container, `NANOPNP_CHROMIUM` names it (build 1243 there) **[verified][^wp830]**.
- `page.wait_for_function` does not await a promise its function returns: `"async () => false"` is met at once,
  as a promise is truthy, so a wait on an asynchronous read such as `navigator.clipboard.readText()` proves
  nothing. A test polls it from Python with `gui_server.until` instead **[verified][^wp825]**.
- The plugin's session fixture `playwright` starts Playwright's sync API, which leaves its event loop marked as
  running in the worker's main thread until the session ends, even where no browser launches and every browser test
  skips. A later test of that worker that calls `anyio.run` in the main thread then raises
  `RuntimeError: Already running asyncio in this thread`, and one that calls `asyncio.run` raises
  `RuntimeError: asyncio.run() cannot be called from a running event loop`. Whether a test meets this depends on how
  pytest-xdist spreads the files. A test runs its coroutine through `gui_server.run_apart`, which gives it a thread of
  its own **[verified][^pr1211]**.

[^wp830]: [WP8.30's plan](../../records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md), D12's grounding
    and the Outcome of item 15: the 17 browser files' 283 tests under `NANOPNP_REQUIRE_BROWSER=1`, the collection
    compared before and after, and a planted failure; the plugin's source read at 0.10.0.

[^wp825]: [WP8.25's plan](../../records/plans/phase-8/wp8.25-python-beside-the-workbench.md), the Outcome of item 4:
    `wait_for_function("async () => false", timeout=1500)` returned at once on Playwright's Chromium build 1243,
    and a clipboard filled after a request read empty past such a wait.

[^pr1211]: Chore PR #1211: CI run 52771555748, where nine tests of `tests/tier1/agent/test_agent_server.py` failed so on
    Ubuntu and on Windows. One skipped browser test run before them in the Linux development container gave the same
    failures, and none once they ran through `run_apart`. The message of `asyncio.run` was read there on Python 3.14
    with Playwright 1.65.2, by calling it after `sync_playwright().start()`.
