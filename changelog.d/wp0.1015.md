WP0.1015: most browser tests moved to fast component tests (VER-122, new; VER-79 (d); VER-102 to VER-108, VER-112,
VER-115 to VER-118, VER-120, VER-121 (i) to (m) and VER-123 (m), whose claims about the page change their place and not their content;
§7.1; §7.6; RUL-0.1015-1 to RUL-0.1015-4). The
[plan](../docs/plans/standalone/wp0.1015-browser-tests-to-component-tests.md) records the work and its measures.

- **Added**: for contributors, component tests of the workbench's front end in `web/tests/`, run by `uv run just
  web-test`. Each draws one view, or the whole page, in a headless Chromium over answers recorded from the workbench's
  server, with no server running. `vitest`, `@vitest/browser-playwright` and `playwright` join the development
  dependencies of `web/`; no build and no wheel holds them.
- **Added**: for contributors, `uv run just web-answers <suite>/<state>` records the server's answers again, and a
  Tier 1 test fails where a recorded answer's keys, fields, tools, columns, titles or labels, or its model, differ from
  what the server gives now. A component test also fails where the page sends a write that the server would refuse, by
  its name or an argument; `uv run just web-answers writes` records what each write takes.
- **Changed**: for contributors, 298 of the 364 browser test functions are component tests under the same names. The 66
  that stay in `tests/gui/` need the page and the server together, and run in two CI legs, `tests (gui-1)` and `tests
  (gui-2)`, where eight ran. What the moved tests asserted of a file, a scene or the library stands in
  `tests/tier1/gui/`.
- **Changed**: for contributors, a pull request that is ready runs the component tests in two legs of their own,
  `tests (web-1)` and `tests (web-2)`, cut by each file's recorded time. The push gate runs those of at most 3 s where a
  change reaches the workbench; a slower one carries the tag `ci`.
