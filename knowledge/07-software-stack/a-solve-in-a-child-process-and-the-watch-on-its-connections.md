---
type: Library Behaviour
title: A solve in a child process, and the watch on its connections
description: What Python's spawned daemon child, process pool and process groups do that a solve with a time limit meets, and what an audit hook sees of the connections that a process and its children open.
tags:
- software
- library-behaviour
- python
sources:
- id: multiprocessing
  resource: https://docs.python.org/3.14/library/multiprocessing.html
  title: Python 3.14 documentation, multiprocessing, the spawn method and daemon processes
- id: audit
  resource: https://docs.python.org/3.14/library/audit_events.html
  title: Python 3.14 documentation, audit events table
generated:
  by: claude-code/2.1.358
  at: '2026-12-30T00:00:00Z'
verified:
- by: process:tests/tier1/api/test_api_study_run.py::test_ver135_c_a_script_with_no_main_guard_is_told_of_it
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/api/test_killed_workers.py::test_fr24_a_killed_workers_points_run_again_alone_and_the_sweep_goes_on
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/architecture/test_connections.py::test_ver137_d_a_planted_request_leaves_its_line_and_is_refused
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/architecture/test_connections.py::test_ver137_a_a_study_run_through_the_library_reaches_no_other_host
  at: '2026-12-30T00:00:00Z'
---

## A solve in a child process, and the watch on its connections

Found while a study's run got a time limit (IF-02; VER-135) and nanopnp a check that nothing of it
reaches another host (CON-15; VER-137), on Python 3.14.6 on Linux unless a line says otherwise.

### The child that solves

- **A cancel alone keeps no time limit.** A flag is read between two Newton steps, and one
  factorisation can take half a minute. `SolverProcess` therefore runs a solve in a spawned child
  that is ended after a grace.
- **A spawned child imports the caller's main file again.** A run started at the top level of a
  script, outside `if __name__ == "__main__":`, starts a second run inside the child. Python refuses
  that one while the child still starts up, so the child exits with 1 and has posted nothing. No
  event but the missing first one tells the caller, which has to name the guard itself
  **[tested: tests/tier1/api/test_api_study_run.py::test_ver135_c_a_script_with_no_main_guard_is_told_of_it]**.
- **A daemon process may start no process through `multiprocessing`** **[verified]**[^multiprocessing].
  The child is a daemon, so that it ends with its parent, and it therefore runs a sweep's points one
  at a time.
- **A child leads no process group until it has called `os.setsid`.** `os.killpg` on its pid before
  that, while it still imports, reaches nothing. `end_tree` waited its full 5 s there, and now
  signals such a child by its own pid: the test that ends one fell from 5.5 s to at most 1.1 s.

### The pool that runs a sweep's points

`ProcessPoolExecutor.submit` wakes the pool's watcher thread first and starts the new worker after.
The watcher can then wait on a list of processes that lacks the new worker, and see that worker's
end only once another point ends. A sweep whose last worker was killed hung in 3 of 14 loaded runs.
`_Workers._submit` wakes the watcher once more after the start, and 30 loaded runs passed
**[tested: tests/tier1/api/test_killed_workers.py::test_fr24_a_killed_workers_points_run_again_alone_and_the_sweep_goes_on]**.

### The watch on connections

`sys.addaudithook` sees each use of Python's `socket` module, in the standard library and in every
package above it. A hook that raises stops the call, so nothing is sent
**[tested: tests/tier1/architecture/test_connections.py::test_ver137_d_a_planted_request_leaves_its_line_and_is_refused]**.
`nanopnp_dev/connections.py` holds the hook.

- **It reaches the children through `sitecustomize`.** Python imports that module at its start from
  `PYTHONPATH`, also under `-P`, which leaves out the current folder alone. An error in it is
  printed and the process goes on without the hook, so a check must see that each process it cares
  about was watched.
- **On Windows the process that was started is not the watched one.** `python.exe` of a virtual
  environment is a launcher that runs the interpreter as its child, so `Popen.pid` is the
  launcher's and `os.getpid()` in the program is the child's. No test shows this by itself: the
  checks that compared the two failed on the Windows runners of 30 December 2026, on Python 3.12 to
  3.14, and passed on Linux. The watch therefore writes each process's parent beside it, and a check
  takes the one watched child of the process that it started. It gives each process that it starts a
  log of its own, because the system may give a later process the number of one that ended.
- **A count of watched processes does not show the solving child.** On Linux and macOS, spawning a
  child also starts `multiprocessing`'s resource tracker, a Python process that imports
  `sitecustomize` too.
  `multiprocessing` names the child before it imports the module of the child's target, so at that
  import's audit event `current_process().name` is the name that the parent gave
  **[tested: tests/tier1/architecture/test_connections.py::test_ver137_a_a_study_run_through_the_library_reaches_no_other_host]**.
- **A proxy hides the host.** A request through a proxy at `127.0.0.1` connects to the machine
  itself. The watch therefore empties the proxy variables; `urllib` reads an empty one as no proxy.
- **A reverse lookup has an event of its own**, `socket.getnameinfo`, beside `getaddrinfo`,
  `gethostbyname` and `gethostbyaddr` **[verified]**[^audit].
- **It does not see compiled code.** A library that opens a socket by itself, without Python's
  `socket` module, raises no event. A hook also cannot be taken out again, so it belongs in a process
  started for the check.

[^multiprocessing]: Python 3.14's documentation of `multiprocessing`, `Process.daemon`: "a daemonic
    process is not allowed to create child processes".

[^audit]: Python 3.14's table of audit events. The test named under *The watch on connections* plants
    each of these lookups, a connection and a datagram.
