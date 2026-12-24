---
id: REV-8.15-3
title: A run record or a run's files that refuse once are kept as read
area: interface
severity: low
status: open
ruling: 'none; older code, left open by WP8.15''s review for the author to pull in (RUL-p988-4)'
---

# REV-8.15-3: a run record or a run's files that refuse once are kept as read

*Area:* interface. *Severity:* low. *Found:* WP8.15's review of part 1
([the report](../../code_reviews/wp8.15-2.md), findings 9 and 10), by reading, in older code and behaviour.

Two answers about a run are kept until something in their stamp moves, also where the read that made them failed once
for a passing reason:

- `record_of` (`src/nanopnp/gui/web/study.py:170`) keeps None for a run record that does not open, so the run leaves the
  lists until its record is written again or the server restarts. The marks, the impacts and the results tree read
  records through it too.
- A run whose files refuse once, or whose study does not read, is kept as not out of date
  (`src/nanopnp/gui/workbench/outdated.py:132`) until its signature moves.

*Recommendation:* have `record_of` keep nothing where the file does not open. Read a run whose files refused again after
a growing pause, since one that never reads would otherwise be read at every look.
