---
id: REV-8.10-5
title: Runs reads each ended sweep point's record at every read
area: interface
severity: low
status: open
ruling: 'found by the review of WP8.10''s second fix (finding 1, a nit), left to the author because a cap or a fold of the points moves RUL-8.10-7; the reviewer recommends accepting as is'
---

# REV-8.10-5: Runs reads each ended sweep point's record at every read

*Area:* interface. *Severity:* low. *Found:* the review of the fix of RUL-8.10-7
([the report](../../code_reviews/wp8.10-3.md), finding 1, `src/nanopnp/gui/web/study.py:824` and
`src/nanopnp/gui/workbench/suites/study.py:366`).

`listed_points` lists every point the queue holds for the study, of every sweep queued this session, and
`_run_cells` reads each ended point's record (`reached`, `record_quantities`) at each read of *Runs*, which follows
`RUN_TOPIC` every `POLL_S` while an entry of the study runs. A sweep of a few hundred points makes *Runs* that long
and its read that many record reads per tick. Not measured; the study's own records are read the same way, and the
group header keeps the points apart from the study's runs.

*Recommendation:* accept as is. Should a long sweep prove slow, keep each ended point's cells by its `run.json` time,
as `QueuePlaces` keeps the places; that moves no ruling. A cap or a fold of the points would move RUL-8.10-7, which
lists each point the queue holds.
