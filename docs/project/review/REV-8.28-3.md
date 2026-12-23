---
id: REV-8.28-3
title: Before the run misses a store cleaned by another process
area: interface
severity: low
status: open
ruling: none; owned by WP8.15
---

# REV-8.28-3: before the run misses a store cleaned by another process

*Area:* interface. *Severity:* low. *Found:* WP8.28's review of part 2
([the report](../../code_reviews/wp8.28-3.md)).

*Before the run* (`preflight`, `src/nanopnp/gui/web/study.py`) keeps its answer by the study's texts, its input
files, its run records, the queue's ended entries and the store's clean-ups that the window makes itself. A store
cleaned by another process is not seen until the tool is shown again, a queue entry ends or a file is edited, so the
summary can go on saying that a stage is reused. The workbench follows no other process's clean-up anywhere.

*Recommendation:* leave it to WP8.15, which measures the map, as watching the store's folders costs a look at each. Taken by the main session under the author's delegation of 22 December 2026.
