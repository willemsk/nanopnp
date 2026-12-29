---
type: Library Behaviour
title: The workbench's frame against WCAG 2.2, and its server in the background (WP8.04)
description: What Lumino 2.11.0's dock and React Aria Components 1.23.0 do by default that WCAG 2.2 refuses, the repairs the rebuilt workbench's frame carries, and how its background server starts, is found and stops on each system.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.04-plan
  resource: records/plans/phase-8/wp8.04-the-frame.md
  title: WP8.04 plan, D3, D10 and D13, and the Outcomes of items 10 and 12
- id: wp8.04-walk
  resource: records/design/audit/wp8.04-criteria.md
  title: K4's walk of the frame against WCAG 2.2 A and AA
generated:
  by: claude-code/0.9.0-alpha.1
  at: '2026-12-07T00:00:00Z'
---

## The workbench's frame against WCAG 2.2, and its server in the background (WP8.04)

The rebuilt workbench's frame is drawn by React 19.3.1 and React Aria Components 1.23.0 around Lumino 2.11.0's
dock (ADR-004; WP8.04's D3). Each library's defaults pass most of WCAG 2.2's A and AA criteria; five did not, and
the frame carries a repair for each.

### What the libraries do by default

- **Lumino's tab order in a split.** Lumino 2.11.0 appends a new area's tab bar to the dock after the panels it
  already holds, and Tab follows the document: in two areas side by side, Tab reaches the second area's panel
  before the separator that bounds it and the tab that names it (2.4.3). `web/src/platform/dock.ts` catches Tab and
  Shift+Tab on the dock and moves through the layout tree, each tab before its panel.[^rev2] [verified]
- **Lumino's tab on the press.** `TabBar._evtPointerDown` makes the pressed tab current and shows its panel before
  any release, and a drag then tears it into an area of its own (2.5.2). The frame's tab bar holds the change until a
  release over the pressed tab.[^rev3] [verified]
- **React Aria's selection on the press.** `Tab` and `Tree` select on a mouse's press, and the project tree opens
  an item on its selection. Both take `shouldSelectOnPressUp`; `Tab` takes it through its props, though `TabProps`
  does not declare it.[^rev3] [verified]
- **A fixed grid at 320 px.** A frame of fixed columns with `body { overflow: hidden }` is 642 px wide at 320 CSS px
  and cannot scroll (1.4.10). Below 960 px the frame stacks its regions and the page scrolls down; the dock's tabs
  shrink to an ellipsis, as a title cut at the edge fails the same criterion (RUL-8.04-5; WB-73).[^rev4] [verified]
- **A write with no question.** A value's *Reset* and *Reset the layout* wrote the project at once (3.3.4). Each asks
  first, Cancel focused, unless the setting `confirm` is off.[^rev5] [verified]

`kit.cjs --phase frame` measures K1 to K3 and K11 over the frame's 24 states, and `np-reviewer` walks K4; the
measures after the repairs are the plan's Outcome of item 12 and `records/design/audit/wp8.04.json`.

### The server in the background

`nanopnp gui --detach` starts the command line's own entry with `--no-browser`, in a session of its own on Linux
and macOS (`start_new_session`) and as a detached process of a new group on Windows, with no standard input and
its output in `gui-server.log`. The server writes `gui-server.json` (its address, port, token, process id, the
process's start time and log) in the configuration folder as it binds, both files mode 600, as the ready line names
the token. The command returns once the log's ready line names the record's address (`gui/workbench/background.py`).
[tested: test_detached_server_returns_ready_and_its_record_names_its_address]

The start time tells the server's process from another that later takes its id. The server reads its own: on Linux
field 22 of `/proc/<pid>/stat`, its clock ticks after boot; on Windows the creation time `GetProcessTimes` gives,
through `ctypes`; elsewhere, macOS among them, `ps -o lstart= -p <pid>` under `LC_ALL=C` and `TZ=UTC0`. `ps` is
chosen over libproc's `proc_pidinfo` through `ctypes`, whose struct's layout could not be checked off a Mac; its
one second's resolution suffices, as an id comes back only after the system has used its others. Only equality is
compared, so the three forms need no common unit.

A server is found by its health route answering the record's token, asked with no proxy, since one set in the
environment would be asked for the loopback port. A record that does not answer is dropped where it does not read
or its process has ended [tested: test_a_record_whose_server_is_gone_is_dropped], and where its process id is held
by a process with another start time, a process that is never signalled.
[tested: test_a_record_whose_process_id_another_process_took_is_dropped_and_that_process_spared] Where the
record's own process lives but does not answer within 3 s, a server too busy to, `nanopnp gui`, with or without a
project or an option, refuses with exit 2, naming the address and `nanopnp gui --stop`, rather than start a second
server beside it; the record is kept, so `--stop` still ends it.
[tested: test_a_silent_background_server_is_refused_not_doubled_and_stop_still_ends_it] A record of the format
before the start time, or a process whose start time cannot be read, cannot be told apart: it is refused as the
server's own, and `--stop` asks it to stop and ends it by force only where it took the stop or answers the record's
token, which the server alone holds; otherwise it removes the record and leaves the process.

`--stop` posts `/api/stop`, which ends serving as an interrupt does, and waits up to 30 s for the process before it
ends it, its start time checked again before the signal; on Linux a zombie counts as ended, read from
`/proc/<pid>/stat`. A run's child process ends before the server does: the server cancels the solves it tracks as
serving ends, and Python's `multiprocessing` ends a daemonic child still running as the server exits; only a server
ended by force leaves one. [tested:
test_stop_ends_the_detached_server_and_its_runs_children_and_removes_its_record] The guard
admits `localhost:<port>`, the `Host` an `ssh -L` forward presents, so another computer reaches the server through
the user's own channel with no login of the workbench's own (RUL-8.04-4).
[tested: test_detached_server_answers_the_host_a_forwarded_port_presents]

[^rev2]: `records/project/review/REV-8.04-2.md`, found by K4's walk, row 2.4.3, and fixed at WP8.04's item 12.
[^rev3]: `records/project/review/REV-8.04-3.md`, row 2.5.2.
[^rev4]: `records/project/review/REV-8.04-4.md`, row 1.4.10.
[^rev5]: `records/project/review/REV-8.04-5.md`, row 3.3.4.
