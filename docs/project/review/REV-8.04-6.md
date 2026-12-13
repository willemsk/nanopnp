---
id: REV-8.04-6
title: A background server that does not answer within 3 s is not found, so a second server starts
area: interface
severity: medium
status: fixed
ruling: none; found by np-reviewer at WP8.04's review, left to the author
---

# REV-8.04-6: A busy background server is not found

`src/nanopnp/cli/workbench.py:187`. The review fixed the record's loss while the server lives: the record is now
dropped only if it cannot be read or its process has ended. A background server whose process is alive but does not
answer `/api/health` within 3 s is still not found, so `nanopnp gui` starts a second foreground server.

*Recommendation:* store the process start time in the record, so that a reused process id is told from the server's
own. Where the record's process is alive but silent, refuse, naming its address and `--stop`.

*Fixed* as recommended: the record names the server's process start time, which the server reads of itself
(`/proc/<pid>/stat`'s field 22 on Linux, `GetProcessTimes` on Windows, `ps -o lstart=` elsewhere). `find()` tells a
server that answers, the record's own process alive but silent, and no server, a record whose process id another
process holds being dropped. `nanopnp gui` refuses beside a silent server with exit 2, naming its address and
`nanopnp gui --stop`; `--stop` checks the start time again before it ends a process by force. ADR-004's NOTE on the
background server says so.
