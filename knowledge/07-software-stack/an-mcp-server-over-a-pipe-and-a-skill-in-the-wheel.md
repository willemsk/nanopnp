---
type: Library Behaviour
title: An MCP server over a pipe, and a skill in the wheel
description: What the mcp library 2.4.1 does under nanopnp's agent server on standard input and output, how it asks the user a question under both versions of the protocol, what it loads and which bound its packages need, and where assistant programs look for a skill.
tags:
- software
- library-behaviour
- agent-interface
sources:
- id: mcp
  resource: https://github.com/modelcontextprotocol/python-sdk
  title: The MCP Python SDK, release 2.4.1, read from the installed package
- id: agentskills
  resource: https://agentskills.io/specification
  title: The Agent Skills format's specification
generated:
  by: claude-code/2.1.358
  at: '2026-12-30T00:00:00Z'
verified:
- by: process:tests/tier1/agent/test_agent_server.py::test_an_interrupt_ends_the_server_while_its_input_is_open
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver141_a_a_name_that_is_not_utf_8_ends_no_server
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver141_d_a_release_that_takes_no_skill_still_serves_the_actions
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver141_a_of_two_calls_at_once_the_second_finds_what_the_first_left
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver141_d_the_server_lists_the_skill_and_returns_its_file_byte_for_byte
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_skill.py::test_ver141_d_the_front_matter_meets_the_format
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/architecture/test_connections.py::test_ver137_e_ver141_b_the_agents_server_answers_over_its_pipes_and_reaches_no_other_host
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_a_an_accepted_question_starts_one_solve_and_the_question_names_it
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_a_no_other_answer_starts_a_solve_and_the_command_is_given_where_none_came
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_b_only_the_answer_to_an_open_question_starts_its_solve_and_only_once
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_d_another_call_is_answered_while_a_question_is_open
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_d_a_question_that_the_program_breaks_off_leaves_its_line_and_starts_nothing
  at: '2026-12-30T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_server.py::test_ver143_d_a_signal_while_a_question_is_open_leaves_its_line_and_starts_nothing
  at: '2026-12-30T00:00:00Z'
---

## An MCP server over a pipe, and a skill in the wheel

Found while nanopnp got its agent server and its skill (FR-56; VER-141), with `mcp` 2.4.1 on Python
3.14.6 on Linux unless a line says otherwise.

### The server

- **An interrupt does not end it.** The library reads standard input in a worker thread, and that
  thread holds the process until the input closes. `nanopnp.agent.server.serve` therefore ends the
  process itself on an interrupt, a request to end or the closing of its terminal, once the action that runs has left its line
  **[tested: tests/tier1/agent/test_agent_server.py::test_an_interrupt_ends_the_server_while_its_input_is_open]**.
- **Two calls can overlap.** The low-level `Server` starts a second call while the first is in its
  worker thread, so a server whose calls read and then write holds a lock of its own
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver141_a_of_two_calls_at_once_the_second_finds_what_the_first_left]**.
- **A lone surrogate in an answer ends it.** Python reads a file name that is not UTF-8 with one, and
  the library's writer raises on it outside any call, so that every task of the server ends. The
  server therefore sends U+FFFD in its place
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver141_a_a_name_that_is_not_utf_8_ends_no_server]**.
- **A stray print stays out of the protocol.** While it serves, `stdio_server` points file
  descriptor 1 at standard error and keeps the pipe on a private copy, so a line that a compiled
  library prints does no harm **[verified]**[^mcp].
- **A tool without a hint reads as destructive.** `ToolAnnotations.destructive_hint` defaults to
  true, and false promises that a tool only adds **[verified]**[^mcp]. The hints are advice, which a
  program may ignore.
- **It reaches no other host** on standard input and output
  **[tested: tests/tier1/architecture/test_connections.py::test_ver137_e_ver141_b_the_agents_server_answers_over_its_pipes_and_reaches_no_other_host]**.

### Asking the user

A server can put a question to the user through the program that connects, which the protocol calls
elicitation. The library serves two ways of it, and `nanopnp.agent.asking` uses both (FR-56; VER-143).

- **Up to the version of 25 November 2025** the server asks within the call.
  `ServerSession.elicit_form` returns the user's `accept`, `decline` or `cancel`, and raises `MCPError`
  where the program answers with an error
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_a_an_accepted_question_starts_one_solve_and_the_question_names_it]**.
- **From the version of 28 July 2026** the server cannot send a request (`can_send_request` is false).
  The call returns an `InputRequiredResult` with the question and a `request_state`, and the program
  makes the same call again with the answer and that state. The state comes back through the program,
  so a server believes only one that it holds itself, for the same arguments, and once
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_b_only_the_answer_to_an_open_question_starts_its_solve_and_only_once]**.
- **A question that is never shown is not always told.** Under the older version the program's error
  comes back within the call. Under the newer one a program that fails to show the question never
  calls again, so the server learns nothing, and the first call has to leave its line in the record
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_a_no_other_answer_starts_a_solve_and_the_command_is_given_where_none_came]**.
- **The model cannot give the answer.** Under both versions the answer lies beside the call's
  `arguments`, where the model's own words go **[verified]**[^mcp]. The program can give one with no
  dialog, such as by a hook, which the server cannot tell from the user's.
- **Which programs can ask** is what `check_client_capability` says of the form mode. It holds too for
  a program that declares elicitation without naming a mode **[verified]**[^mcp].
- **A question holds no other call,** so a lock that a server holds around each call must be free
  while the question is open
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_d_another_call_is_answered_while_a_question_is_open]**.
- **A call that the program withdraws, or an input that closes, cancels the handler,** so the wait for
  the answer raises. What must still be written is written there, shielded from the cancel
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_d_a_question_that_the_program_breaks_off_leaves_its_line_and_starts_nothing]**.
  A signal that ends the process passes that handler by, and needs its own way to the same line
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver143_d_a_signal_while_a_question_is_open_leaves_its_line_and_starts_nothing]**.

Which programs show a question rests on passages of their documentation that a researcher quoted on
30 December 2026, and none was tried. Claude Code shows forms from a server over a pipe under both
versions, lets a hook answer, and stops a silent call after 30 minutes. VS Code, Cursor and Codex
document elicitation, Claude Desktop states it for remote servers alone, and Gemini CLI does not
state it.

### What it installs and loads

- **It loads a web server that it never uses.** Importing `mcp.server.lowlevel` runs
  `mcp/server/__init__.py`, which imports the high-level server and with it Starlette, uvicorn,
  httpx2, sse-starlette and cryptography. The library offers no smaller install. `agent/server.py`
  alone imports `mcp`, so nothing else of nanopnp pays for it.
- **`cryptography` needs a bound on a Mac with an Intel processor.** From 49.0 on it has no wheel
  there, so an install would build it from source (CON-07). The `mcp` extra holds it below 49 on that
  platform. The licences are in [6. Licence summary](06-licence-summary.md).

### The skills extension

- **It is provisional.** Its docstrings say that it may change in a minor release of 2.x
  **[verified]**[^mcp]. `mcp.extensions.skills` itself exports no name, so its classes come from the
  modules `catalog`, `server` and `client`. The server imports them where it offers the skill, and
  goes without it where they fail
  **[tested: tests/tier1/agent/test_agent_server.py::test_ver141_d_a_release_that_takes_no_skill_still_serves_the_actions]**.
- **Its catalogue refuses a linked file** unless it is made with `follow_symlinks=True`, and the
  refusal takes down the whole server. An installer that links files from its cache leaves such a
  package **[tested: tests/tier1/agent/test_agent_server.py::test_ver141_d_the_server_lists_the_skill_and_returns_its_file_byte_for_byte]**.

### Where a program finds a skill

- **A skill is a folder of its own name.** `SKILL.md` opens with front matter whose `name` equals the
  folder's name and holds at most 64 lower-case letters, digits and hyphens, and whose `description`
  holds at most 1,024 characters **[verified]**[^agentskills]
  **[tested: tests/tier1/agent/test_agent_skill.py::test_ver141_d_the_front_matter_meets_the_format]**.
- **Claude Code reads `.claude/skills/`;** Codex, Gemini CLI, Antigravity and Cursor read
  `.agents/skills/`. Each does so in the project and in the home folder, and none reads an installed
  Python package, hence `nanopnp agent skill`. This rests on passages of the programs' documentation
  that a researcher quoted on 30 December 2026, and so does the claim that Claude Code takes a skill
  from a server. Neither was tried with the programs themselves.

[^mcp]: Release 2.4.1 as installed: `mcp/server/stdio.py`, `mcp/server/__init__.py`,
    `mcp/server/session.py`, `mcp/shared/jsonrpc_dispatcher.py`, `mcp/extensions/skills/` and
    `mcp_types/_types.py`.

[^agentskills]: The format's specification, as a researcher quoted it on 30 December 2026.
