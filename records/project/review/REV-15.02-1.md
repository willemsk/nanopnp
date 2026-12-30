---
id: REV-15.02-1
title: "The connection guard's log is appended without binary mode or a lock"
area: verification
severity: low
status: fixed
ruling: 'none; found at the review of WP15.02''s plan, 30 December 2026'
---

# REV-15.02-1: on Windows the guard's log can lose a line that two processes write at once

Owner: Phase 15, at its close, which runs the guard on the three platforms (RUL-P7.1-5).

`src/nanopnp_dev/connections.py:_write` opens the log with `os.open` and `O_WRONLY | O_APPEND | O_CREAT` and writes
one line, on the comment that the lines of two processes then never mix. That holds on Linux and macOS. On Windows a
descriptor opened without `O_BINARY` writes the line feed as two bytes, and the C runtime appends by a seek and then a
write, so two processes that start together, such as a command and its solving child, can write over each other's
line. `Guard.read` reads the log as text, so the two bytes do no harm. A lost `watching` or `named` line would fail a
leg of VER-137 on the nightly Windows run, and a lost `outside` line would hide a refused connection from the leg
that should fail on it.

The finding was made while the review of WP15.02's plan was fixed, whose record of actions had the same fault
(finding 8 of [wp15.02](../../code_reviews/wp15.02.md)). It rests on the runtime's documented behaviour and was not
run on Windows. The plan neither touches nor breaks this code, so it is not fixed there (RUL-p988-4).

*Recommendation.* Add `getattr(os, "O_BINARY", 0)` to the flags, and hold a lock on the log's own file around the
write on Windows (`msvcrt.locking`), since the tool has no project whose lock it could take. It would change if the
nightly Windows legs of VER-137 have never lost a line by the phase's close and the author prefers to leave the tool
as it is.

**Fixed** on 30 December 2026, by the chore that made VER-137's tests pass on Windows, as the author chose there. `_write`
opens the log in binary mode and, on Windows, holds a lock on the log's first byte around its one write. The Windows
legs run that write, but no test makes two processes write at once, so they do not show that the race is gone.
