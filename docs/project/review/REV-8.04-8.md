---
id: REV-8.04-8
title: The detach test's "no child process" assertion cannot fail
area: tests
severity: low
status: fixed
ruling: none; found by np-reviewer at WP8.04's review, left to the author
---

# REV-8.04-8: `--stop` leaving no child process is not tested

`tests/tier1/test_gui_detach.py:102`. The plan says `--stop` leaves no child process, but the server under test has
no children, so that assertion cannot fail.

*Recommendation:* cover it in WP8.10, with a detached server that has a run going.

*Fixed* by the chore that closes WP8.04's review items, not left to WP8.10:
`test_stop_ends_the_detached_server_and_its_runs_children_and_removes_its_record` starts a detached server through
`background.start` whose entry first starts a run: a `SolverProcess`, spawned and tracked as the queue's runs are,
whose stage sleeps until it is cancelled. Neither workbench starts a run over HTTP without a browser, so the test
injects the run into the server's own entry rather than add a hook to `src/`. It finds the server's children before
`--stop` (`ps` on Linux and macOS; on Windows the run's child alone, by its process id) and asserts each has ended
after it. It takes about 2 s. With the server's cancel of its solves disabled and the server ending without Python's
exit handlers, the assertion fails, naming the run's child and the `multiprocessing` resource tracker.
