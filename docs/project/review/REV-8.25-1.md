---
id: REV-8.25-1
title: A served write waits behind the slowest write in flight, a first Open in Marimo or a long export
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 15, as recommended
---

# REV-8.25-1: a write waits behind the slowest write in flight

*Area:* interface. *Severity:* low. *Found:* the review of WP8.25
([the report](../../code_reviews/wp8.25-2.md), finding 1).

`app.py`'s `_write_followed` holds the one `Follow.lock` across every served write's handler, as WP8.25's D4 decides,
so that the follower attributes a change to the write that made it. Writes the history never ordered now wait on
each other: any write waits behind a first *Open in Marimo*, whose server `Notebooks.address` starts while holding
its own `_lock` (up to `READY_S`, 30 s), or behind a long export, and *Quit* waits behind an export. The review fixed
the console's three writes (*Run*, *Interrupt*, *Restart*): they write none of the project's files and take no
lock, so *Interrupt* and *Restart* wait on nothing.

*Recommendation:* start Marimo's server outside the lock, so that the write saves the notebook and answers once a
thread of its own has the server up, or count the writes in flight as `reading` counts reads, so that the follower
settles when the last one ends. Take it with REV-8.24-3's *Export* rework or in a chore.

*Fixed:* WP8.19's item 15. The write *notebook* saves the notebook and answers, a thread starts Marimo's server, and
the page reads the address once the topic `analysis:notebook` says that the start has ended. A long export still holds
the writes behind it, as WP8.25's D4 decides.
