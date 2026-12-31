---
type: Library Behaviour
title: Two chat formats spoken with the standard library
description: What OpenAI's chat format and Anthropic's message format ask of a program that writes both itself, and what Python's http.client does with a redirect, a proxy, a key and a connection that another thread ends.
tags:
- software
- library-behaviour
- agent-interface
sources:
- id: cpython
  resource: https://github.com/python/cpython/blob/v3.14.6/Lib/http/client.py
  title: CPython 3.14.6, http/client.py and ssl.py, read from the installed interpreter
- id: closesocket
  resource: https://learn.microsoft.com/en-us/windows/win32/api/winsock2/nf-winsock2-closesocket
  title: Microsoft, closesocket function (winsock2.h)
generated:
  by: claude-code/2.1.358
  at: '2026-12-31T00:00:00Z'
verified:
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_redirect_is_not_followed
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_proxy_learns_the_services_host_and_nothing_that_is_sent
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_host_that_the_computer_exempts_goes_past_the_proxy
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_b_an_address_of_ipv6_is_not_read_as_another_host_and_port
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_the_wait_for_an_answer
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_a_request_that_the_service_does_not_take
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_an_answer_whose_connection_the_service_closes
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_request_is_as_openais_format_states
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_request_is_as_anthropics_format_states
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_the_next_request_holds_the_result_of_each_call_in_order
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_thinking_block_goes_back_as_it_came
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_arguments_that_are_no_json_are_given_as_their_text
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_an_empty_text_does_not_go_back_to_the_service
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver147_d_an_answer_under_another_role_is_kept_as_the_assistants
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/agent/test_agent_formats.py::test_ver148_the_key_is_struck_out_of_each_part_of_an_answer
  at: '2026-12-31T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_assistant_key.py::test_ver148_no_process_that_the_server_starts_has_the_key
  at: '2026-12-31T00:00:00Z'
---

## Two chat formats spoken with the standard library

Found while the assistant in the workbench got its way to a model service (FR-57; CON-15; VER-147,
VER-148), on Python 3.14.6 on Linux. `agent/chat/formats.py` writes and reads the two formats and
`agent/chat/sending.py` sends, with nothing installed for either. FR-57's NOTEs say what may be sent.

A stand-in service of the tests' own answered every request, and no real service was tried. The
formats were read in the services' documentation on 30 December 2026. A line below that says *quoted*
rests on a passage of such a page, or of a program's source, that a researcher quoted, and on no test
of nanopnp's.

### The two formats

- **OpenAI's `/chat/completions`** gives `choices[0].message` with `content` and `tool_calls`. Each call
  has an `id` and a `function`, whose `arguments` are a text of JSON. Each result goes back as a message
  of the role `tool` with the call's id **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_request_is_as_openais_format_states]**.
- **Its limit on the answer has two names.** `max_tokens` is deprecated and some models refuse it, while
  some local servers know that name alone (quoted). nanopnp sends neither.
- **Anthropic's `/v1/messages`** requires `max_tokens` and the header `anthropic-version`, and takes a key
  as `Authorization: Bearer` too. The instructions stand beside the messages and not among them. The
  results of an answer's calls stand together in the next user message, before any words of the user's
  **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_request_is_as_anthropics_format_states]**.
- **Each call needs its result in the next request,** in both formats, or the service refuses it. A
  conversation that was stopped between a call and its result therefore needs one written in before it
  can go on **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_the_next_request_holds_the_result_of_each_call_in_order]**.
- **A thinking block goes back unmodified and in its place** (quoted), so the answer is kept as it came
  and not rebuilt from what was read of it **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_a_thinking_block_goes_back_as_it_came]**.
- **Three things of an answer are not sent back as they came.** Arguments that are no JSON object, which a
  model can write, become an empty object **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_arguments_that_are_no_json_are_given_as_their_text]**. An empty text block of Anthropic's is left out **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_an_empty_text_does_not_go_back_to_the_service]**. The role is
  always the assistant's, because a message under another would read as the user's words or as an
  action's answer **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_d_an_answer_under_another_role_is_kept_as_the_assistants]**. That a service refuses the first two was not tried.
- **A small model's memory is short, and it does not say so.** Ollama takes 4,096 tokens by default on a
  small graphics card and cuts a longer prompt from its front (quoted). The forms of the 33 offered
  actions are 21,400 characters, about 5,000 tokens, so what is cut first is the instructions.

### The key

- **A service's own words can hold a part of it.** OpenAI's words on a refused key end with the key's last
  characters (quoted), so none of a service's words on a status of 401 or 403 are shown, and the key is
  struck out of every text that a service returns **[tested: tests/tier1/agent/test_agent_formats.py::test_ver148_the_key_is_struck_out_of_each_part_of_an_answer]**.
- **`http.client` names a header's whole value** in the `ValueError` for one that it cannot send, such as
  one with a line feed **[verified]**[^cpython]. A key is therefore checked before it is held, and the
  library's words are never shown.
- **An environment variable outlives its removal.** Once a process has taken a variable out of
  `os.environ`, its children lack it **[tested: tests/tier1/gui/test_gui_assistant_key.py::test_ver148_no_process_that_the_server_starts_has_the_key]**. On Linux its own `/proc/<pid>/environ` still shows what
  it was started with, to every program of the same user.

### The connection

- **`http.client` follows no redirect,** where `urllib.request` follows one with the request's headers, the
  key among them **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_redirect_is_not_followed]**.
- **It never reads the computer's proxy settings.** `urllib.request.getproxies()` and `proxy_bypass()`
  give them. `HTTPSConnection.set_tunnel` then asks the proxy for a tunnel in the clear and speaks TLS
  with the service itself, so the proxy learns the service's host and no more. A user and a password in
  the proxy's address have to be made into a `Proxy-Authorization` header by the caller
  **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_proxy_learns_the_services_host_and_nothing_that_is_sent]** **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_b_a_host_that_the_computer_exempts_goes_past_the_proxy]**.
- **It reads a port out of an IPv6 address** that is given without brackets and without a port of its own
  **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_b_an_address_of_ipv6_is_not_read_as_another_host_and_port]**.
- **On Windows a shutdown of the socket does not end another thread's wait for an answer,** as it does on
  Linux and on macOS. Nor may the socket be closed there while another thread uses it
  **[verified]**[^closesocket]. The read therefore times out every half second and looks whether the
  request was ended **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_the_wait_for_an_answer]**. The library's own file of a socket
  refuses every read after a timeout, so `sending.py` reads the socket itself. CI showed the wait on
  Windows on 31 December 2026; on Linux the test imitates it with a shutdown that does nothing.
- **A write that waits is ended by the shutdown on Windows too,** seen there on a plain connection
  **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_a_request_that_the_service_does_not_take]**.
- **The connection lets go of its socket early:** it drops its `sock` once it has the headers of an
  answer whose connection the service will close, so the caller keeps the socket from the start **[tested: tests/tier1/agent/test_agent_formats.py::test_ver147_a_a_cut_line_ends_an_answer_whose_connection_the_service_closes]**.
- **`SSLSocket.shutdown` drops the encryption first:** it sets `_sslobj` to None, after which a write that
  still goes on would send its bytes in the clear **[verified]**[^cpython]. `socket.socket.shutdown`,
  called on the same object, ends the connection and leaves the encryption.
- **A body that ends early can read as a whole one.** `read` with a limit raises nothing where fewer bytes
  came than the answer's length, and `length` then holds what is missing **[verified]**[^cpython].
- **It connects again by itself** where a request finds no socket, unless `auto_open` is 0
  **[verified]**[^cpython]. A request that was ended would so be sent after all.

[^cpython]: CPython 3.14.6, [`Lib/http/client.py`](https://github.com/python/cpython/blob/v3.14.6/Lib/http/client.py)
    and [`Lib/ssl.py`](https://github.com/python/cpython/blob/v3.14.6/Lib/ssl.py), read on 31 December 2026.
[^closesocket]: Microsoft, [closesocket function](https://learn.microsoft.com/en-us/windows/win32/api/winsock2/nf-winsock2-closesocket),
    read on 31 December 2026: "A Winsock client must never issue closesocket on s concurrently with
    another Winsock function call."
