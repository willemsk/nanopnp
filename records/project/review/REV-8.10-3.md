---
id: REV-8.10-3
title: A run's place in its queue line and in Runs is one count
area: interface
severity: medium
status: fixed
ruling: 'found by WP8.10''s review (finding 1); it moves RUL-8.10-5, which states the place as a recount, so the author rules it; fix it with REV-8.10-4; the author pulled it in after the review and it is fixed in `e6393e47`: one count names a run in its queue line and in Runs, a sweep''s points and a rebuild not counted (RUL-8.10-6, WB-98, WB-102)'
---

# REV-8.10-3: A run's place in its queue line and in Runs is one count

*Area:* interface. *Severity:* medium. *Found:* WP8.10's review, the hunt's finding 1
([the report](../../code_reviews/wp8.10.md), `src/nanopnp/gui/web/runs.py:142`).

RUL-8.10-5 and WB-102 name a run by its place in the study, in the queue line ("Run 2 of charged-tube") and in
*Runs*' row. `run_place` fixes the place in the entry's label when the entry is queued; `listed_runs` recounts at
each read, by records in the order written, then entries not ended. The two parts where a run fails before it writes
a record, where runs end out of queue order (`solves_at_once` above 1) and where a sweep's or a rebuild's entries,
counted while they wait, leave no record under `runs/<study>`. The names then differ, and two entries can share a
number.

*Recommendation:* build the queue line's name from `listed_runs` when the queue is sent (`FrameSide`'s `EntryView`),
so one count names both, and leave a sweep's points and a rebuild out of that count, as their records are. Do it with
[REV-8.10-4](REV-8.10-4.md); the fix moves RUL-8.10-5.

*Fixed* in `e6393e47`, on the author's ruling RUL-8.10-6, as recommended.
