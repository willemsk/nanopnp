Contributors' push gate leaves its slowest tests to CI.

- **Changed**: for contributors, `.claude/hooks/gate.sh run` leaves the tests that `tests/ci_tests.txt` lists,
  each of 1.5 s or more, to the CI run of a pull request that is ready; `uv run just ci-tests` records the
  list again.
