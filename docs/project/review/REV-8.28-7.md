---
id: REV-8.28-7
title: The browser suite's scheduler is unchecked for a send to an ended worker
area: tests
severity: low
status: open
ruling: none; owned by Phase 8, for the next package that changes the suite's configuration
---

# REV-8.28-7: the browser suite's scheduler is unchecked for a send to an ended worker

*Area:* tests. *Severity:* low. *Found:* WP8.28's ship, after the fix `7e12d395` of the `loadfile` scheduler.

pytest-xdist 3.9.0 can send work to a worker that has just ended, and the send's `OSError` stops the whole run with
an INTERNALERROR. `tests/conftest.py` returns the work to the queue for `--dist loadfile` alone. The browser suite runs
under `--dist load` by hand (`CLAUDE.md`) and under `worksteal` on a pull request's browser legs
(`.github/workflows/ci.yml`), both xdist's own schedulers, and neither has been checked for the same race. No failure
of it has been seen there.

*Recommendation:* read the sends of xdist's `load` and `worksteal` schedulers, and cover them as `loadfile` is where they can raise the
same way. Taken by the main session under the author's delegation of 22 December 2026.
