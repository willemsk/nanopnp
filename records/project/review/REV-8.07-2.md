---
id: REV-8.07-2
title: One lock over the queue's polls
area: interface
severity: low
status: fixed
ruling: 'a finding of WP8.07''s review, left to the author (§8.2.58 BH1: a fix beyond a small edit); moved by RUL-P8.4-11 to WP8.20, which fixes it as the recommendation asks (D11; VER-110 (d))'
---

# REV-8.07-2: One lock over the queue's polls

*Area:* interface. *Severity:* low. *Found:* WP8.07's review, the hunt's finding on `opened.py:103`
([the report](../../code_reviews/wp8.07.md)).

`BuiltModel.poll`, `Queue.pump` and `Queue.tick` read and write `_MODELS` and the queue without a lock, on the
server's loop beside the thread pool's reads. It predates WP8.07: `queue.tick()` has polled on the loop next to the
thread pool since WP8.04. WP8.07's review moved the grip's delayed rebuild (`run_due`) into a worker thread
(`asyncio.to_thread`), which keeps the loop free while a case resolves but does not synchronise the polls.

*Recommendation:* one lock over `BuiltModel.poll`, `Queue.pump` and `Queue.tick`, taken by the next package that
touches the queue.

**Moved** (RUL-P8.4-11, 13 December 2026): WP8.20, the frame tightened and made robust, where the workbench audit of that day repeats it ([the ledger](../../plans/phase-8/audit-ledger.md)).

**Fixed** by WP8.20 (D11, items 2 and 3). `gui/web/queue.py:LOCK`, one re-entrant lock, is taken by `Queue`'s
`add`, `set`, `say`, `pump`, `tick`, `drop` and `stop`, by `BuiltModel.poll` and by `builds.refusals`, which
iterates a copy of `_MODELS`. `Opened` keeps a queue per project, `switch` under its own lock, and `tick` gives each
queue what the others' running entries leave of *Solves at once*, so the limit holds over every project. A thread
adding entries while the queue ticks raises nothing over 200 rounds
(`tests/tier1/test_gui_frame_side.py::test_ver110_d_a_thread_adding_entries_while_the_queue_ticks_raises_nothing`),
and a switch to a second project and back keeps each project's queue and log
(`test_ver110_d_each_project_keeps_its_queue_and_solves_at_once_caps_them_together`).
