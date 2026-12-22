Contributors' browser tests run in eight CI legs of about equal time.

- **Changed**: for contributors, a pull request's browser tests run in eight CI legs, `tests (gui-1)` to
  `tests (gui-8)`, cut by each test's recorded time, where four legs split them by file and the longest took
  about 12 minutes; `uv run just gui-seconds <run>` records the times again from a CI run.
