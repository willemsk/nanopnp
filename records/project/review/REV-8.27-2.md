---
id: REV-8.27-2
title: The project's own parameter sets are read and validated at every history snapshot
area: performance
severity: low
status: wontfix
ruling: 'none; a doubt of WP8.27''s review, cost only. Closed with no change as the reviewer advises (RUL-8.19-1)'
---

# REV-8.27-2: the project's own parameter sets are read and validated at every history snapshot

*Area:* performance. *Severity:* low. *Found:* WP8.27's review ([the report](../../code_reviews/wp8.27-2.md), finding 7).

`History.tracked` (`src/nanopnp/gui/workbench/history.py`) calls `own_sets`, which reads and validates every
`inputs/*.yaml` at each snapshot, twice a write; Electrolyte's form reads them twice (`own_set` and `_own_sets` in
`src/nanopnp/gui/web/physics.py`). The parse is cached by text, so the cost is each file's read and a model
validation. A project holding large outline edits in `inputs/` pays it on every write.

*Recommendation:* nothing now. Key a cache by each file's size and modification time if a project's writes slow down.

*Closed* (27 December 2026). No change, as the reviewer advises, under the author's rule for the close (RUL-8.19-1). The
fault is one of cost only: the parse is cached by text, so each snapshot pays for each file's read and a model
validation. No one holds it next. If a project's writes slow down, the recommendation says how to cache them.
