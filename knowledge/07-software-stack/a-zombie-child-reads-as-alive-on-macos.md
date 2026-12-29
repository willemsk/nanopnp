---
type: Library Behaviour
title: A zombie child reads as alive on macOS
description: os.kill(pid, 0) succeeds on a zombie, and macOS has no /proc to tell it apart.
tags:
- software
- library-behaviour
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-12-17T00:00:00Z'
verified:
- by: process:CI logs of main and a local reproduction without /proc
  at: '2026-12-17T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_detach.py::test_a_child_ended_and_not_reaped_reads_as_ended
  at: '2026-12-17T00:00:00Z'
---

## A zombie child reads as alive on macOS

`os.kill(pid, 0)` succeeds on a process that has ended and is not yet reaped, so on its own it
cannot tell a zombie from a running process. `background.process_alive` reads the state from
`/proc/<pid>/stat` for that, which Linux has and macOS does not; read so alone, on macOS a zombie
counts as alive **[verified]**[^zombie].

Where `/proc` is absent, `process_alive` asks `ps -o stat= -p <pid>` under `LC_ALL=C`: a state that
starts with `Z` has ended, and so has an empty reply with no error; a reply of an error alone, as
from a `ps` that cannot read the system's processes, leaves the process counted as running. A child
that has exited and is not reaped reads as ended within 10 s, before the test reaps it, on macOS, Linux and Windows in CI, and on
Linux with the `/proc` read hidden, which takes the `ps` branch
**[tested: tests/tier1/gui/test_gui_detach.py::test_a_child_ended_and_not_reaped_reads_as_ended]**[^wp830].

A command started as `nanopnp gui --detach` exits once its server is ready, so the server is
reparented and reaped, and no zombie stays. A test that calls `background.start` in its own
process is the server's parent instead: unless the test reaps the server (a thread blocked in
`os.waitpid`), the server stays a zombie after `--stop` ends it. Read by `os.kill` alone, on macOS
the stop then waited its full 30 s and reported the server *ended*, not *stopped*; the `ps` read
tells the zombie from a running server, and the test suite still reaps what it starts
(`.claude/rules/tests.md`, *Determinism and speed*).

[^zombie]: CI runs on `main` from 15 to 17 December 2026, job `tier 1-2 (macos-latest, py3.14)`,
    `test_stop_ends_the_detached_server_and_its_runs_children_and_removes_its_record`; reproduced
    on Linux with the `/proc` read disabled, and passed there with the reaper (chore PR #893).

[^wp830]: [WP8.30's plan](../../records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md),
    D7 and the Outcomes of items 10, 13 and 20: dispatched run 50124274109's ubuntu and Windows
    `tier 1-2` legs, run 50167905351's macOS leg, and this container with `/proc` hidden.
