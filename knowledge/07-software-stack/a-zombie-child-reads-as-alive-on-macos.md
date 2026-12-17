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
---

## A zombie child reads as alive on macOS

`os.kill(pid, 0)` succeeds on a process that has ended and is not yet reaped, so on its own it
cannot tell a zombie from a running process. `background.process_alive` reads the state from
`/proc/<pid>/stat` for that, which Linux has and macOS does not; on macOS a zombie counts as
alive **[verified]**[^zombie].

A command started as `nanopnp gui --detach` exits once its server is ready, so the server is
reparented and reaped, and no zombie stays. A test that calls `background.start` in its own
process is the server's parent instead: unless the test reaps the server (a thread blocked in
`os.waitpid`), the server stays a zombie after `--stop` ends it, and on macOS the stop waits its
full 30 s and reports the server *ended*, not *stopped*.

[^zombie]: CI runs on `main` from 15 to 17 December 2026, job `tier 1-2 (macos-latest, py3.14)`,
    `test_stop_ends_the_detached_server_and_its_runs_children_and_removes_its_record`; reproduced
    on Linux with the `/proc` read disabled, and passed there with the reaper (chore PR #893).
