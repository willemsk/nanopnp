---
id: REV-8.28-4
title: Runs does not list a run made outside the workbench until it is read again
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 26, as recommended
---

# REV-8.28-4: runs does not list a run made outside the workbench until it is read again

*Area:* interface. *Severity:* low. *Found:* WP8.28's review of part 2
([the report](../../code_reviews/wp8.28-3.md)), by reading, in older code.

The server's follower names `study:run` and `analysis:results` where another process writes a run
(`src/nanopnp/gui/workbench/follow.py`), but *Runs* and Study's forms read again on `LIST_TOPICS`
(`src/nanopnp/gui/workbench/suites/study.py`), which holds neither. The run is listed at the next read for another
reason. The project map already listens on `analysis:results`.

*Recommendation:* add `analysis:results` to `LIST_TOPICS`. Taken by the main session under the author's delegation of 22 December 2026.

*Fixed:* WP8.19's item 26. `LIST_TOPICS` holds `analysis:results`, so *Runs* and Study's forms read again as another
process writes a run.
