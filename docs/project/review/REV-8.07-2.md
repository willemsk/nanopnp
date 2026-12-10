---
id: REV-8.07-2
title: One lock over the queue's polls
area: interface
severity: low
status: open
ruling: 'a finding of WP8.07''s review, left to the author (§8.2.58 BH1: a fix beyond a small edit)'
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
