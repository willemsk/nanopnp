---
id: REV-8.28-3
title: Before the run misses a store cleaned by another process
area: interface
severity: low
status: fixed
ruling: RUL-8.15-3
---

# REV-8.28-3: before the run misses a store cleaned by another process

*Area:* interface. *Severity:* low. *Found:* WP8.28's review of part 2
([the report](../../code_reviews/wp8.28-3.md)).

*Before the run* (`preflight`, `src/nanopnp/gui/web/study.py`) keeps its answer by the study's texts, its input
files, its run records, the queue's ended entries and the store's clean-ups that the window makes itself. A store
cleaned by another process is not seen until the tool is shown again, a queue entry ends or a file is edited, so the
summary can go on saying that a stage is reused. The workbench follows no other process's clean-up anywhere.

*Recommendation:* leave it to WP8.15, which measures the map, as watching the store's folders costs a look at each. Taken by the main session under the author's delegation of 22 December 2026.

*Fixed (WP8.15, RUL-8.15-3):* each clean-up by nanopnp that removes an entry writes the file `cleaned` in the store,
which the workbench's follower reads each second, and the setting *Notice files deleted from the store by hand* also
looks through the store's folders every 5 s. *Before the run* and the sweep's forecast are then worked out again
(VER-124 (e), (f)).
