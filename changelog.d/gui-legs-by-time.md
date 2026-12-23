Contributors' browser tests run in CI legs of about equal time.

- **Changed**: for contributors, a pull request's browser tests run in CI legs cut by each test's recorded time,
  `tests (gui-1)` onwards, where four legs split them by file and the longest took about 12 minutes; `uv run just
  gui-seconds <run>` records the times again from a CI run.
