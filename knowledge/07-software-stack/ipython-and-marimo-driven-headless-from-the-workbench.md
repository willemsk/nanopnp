---
type: Library Behaviour
title: IPython and marimo driven headless from the workbench
description: How IPython's shell gives plain text with no terminal, and how a marimo edit server takes its token without showing it.
tags:
- software
- library-behaviour
- workbench
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-12-18T00:00:00Z'
verified:
- by: process:tests/tier1/gui/test_gui_console.py::test_ver115_g_ipythons_prompt_sends_plain_text_and_names_itself
  at: '2026-12-18T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_console.py::test_ver115_h_an_interrupt_ends_a_loop_a_restart_forgets_and_descriptor_1_arrives
  at: '2026-12-18T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_notebooks.py::test_ver115_k_a_notebook_server_serves_by_its_token_alone_once_and_ends_at_its_stop
  at: '2026-12-18T00:00:00Z'
- by: process:tests/tier1/api/test_project_scripts.py::test_ver146_a_notebook_of_one_run_compares_nothing
  at: '2026-12-31T00:00:00Z'
---

## IPython and marimo driven headless from the workbench

The workbench's Python console and *Open in Marimo* (WB-121 to WB-123) drive two libraries with no
terminal and no browser of their own. ADR-004's *Built in Phase 8* NOTE and §2.6 govern what they
may do; this note holds what the libraries were found to do.

**IPython 9.19.1 runs with no terminal.** `InteractiveShell.instance(config=c, colors="nocolor",
user_ns=namespace)`, with `c.HistoryManager.hist_file = ":memory:"`, writes no history file, and its
`run_cell(source, store_history=True)` writes a value as `Out[1]: 2`, a traceback, `%timeit`'s line
and `?` help to `sys.stdout` as plain text: a test reads no escape sequence in any line, even after a
source printed one of its own, which the console's reader strips
**[tested: tests/tier1/gui/test_gui_console.py::test_ver115_g_ipythons_prompt_sends_plain_text_and_names_itself]**.
`_thread.interrupt_main()` from another thread ends a running loop with `KeyboardInterrupt` printed,
and the same shell runs the next source with its names kept; a library that writes to descriptor 1
past `sys.stdout`, as NGSolve's C++ does, reaches the console only because the worker points
descriptors 1 and 2 into its pipe
**[tested: tests/tier1/gui/test_gui_console.py::test_ver115_h_an_interrupt_ends_a_loop_a_restart_forgets_and_descriptor_1_arrives]**.

**marimo 0.26.0 takes its token from standard input.** `python -m marimo -q edit <folder> --headless
--host 127.0.0.1 --port <p> --token-password-file - --skip-update-check --no-sandbox`, with the token
written to its standard input and that closed, serves every notebook of the folder; the token is on
no command line a process listing shows, `GET /health` answers `{"status": "healthy"}`,
`/?file=<name>.py&access_token=<token>` sets a cookie and redirects to the notebook's page, and a
request without it is sent to the login
**[tested: tests/tier1/gui/test_gui_notebooks.py::test_ver115_k_a_notebook_server_serves_by_its_token_alone_once_and_ends_at_its_stop]**.

**On Windows, importing marimo changes the process's event loop.** In marimo 0.26.0,
`marimo/_islands/_island_generator.py` calls
`asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())`, whose loop starts no
subprocess, so Playwright fails with `NotImplementedError` in the same process afterwards. Python
3.14 deprecates both names, so there the import fails instead where a warning is an error. The
workbench starts marimo in a process of its own and is not touched. The tests that run a notebook in
their own process import marimo first and put the policy back, which only their runs on Windows show
**[tested: tests/tier1/api/test_project_scripts.py::test_ver146_a_notebook_of_one_run_compares_nothing]**.
