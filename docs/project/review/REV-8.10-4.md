---
id: REV-8.10-4
title: An ended run with no record has no row in Runs, and its queue line opens another run
area: interface
severity: medium
status: fixed
ruling: 'found by WP8.10''s review (finding 2); it moves D8 and the plan''s listed_runs, so the author rules it; fix it with REV-8.10-3; the author pulled it in after the review and it is fixed in `e6393e47`: an ended entry with no record listed as its own row, failed or stopped with its cause, kept picked while the queue holds it (RUL-8.10-6, WB-98, WB-102)'
---

# REV-8.10-4: An ended run with no record has no row in Runs, and its queue line opens another run

*Area:* interface. *Severity:* medium. *Found:* WP8.10's review, the hunt's finding 2
([the report](../../code_reviews/wp8.10.md), `src/nanopnp/gui/web/study.py:763`).

WB-98 lists each run once, and VER-108 (j) has a run's queue line open it. `listed_runs` lists the entries not ended
and the records, so an ended entry with no record under the study, a run refused before its record or a sweep's
point, leaves *Runs*. `StudySide.picked` turns its `entry:<n>` into None and falls back to the newest row: the line
opens another run's convergence, and the tree's state says the older record's *solved*.

*Recommendation:* with REV-8.10-3, list such an entry as its own row, *failed* or *stopped* with its cause, and keep
it picked while its queue line names it. It moves D8 and the plan's `listed_runs`, and its state, cause and place
change the tree's state and REV-8.10-3's count.

*Fixed* in `e6393e47`, on the author's ruling RUL-8.10-6, as recommended.
