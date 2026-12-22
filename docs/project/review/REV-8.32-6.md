---
id: REV-8.32-6
title: A model another program changes during a served write is not forgotten
area: interface
severity: low
status: open
ruling: 'none; left by WP8.32''s review, finding 24'
---

# REV-8.32-6: a model another program changes during a served write is not forgotten

*Area:* interface. *Severity:* low. *Found:* WP8.32's review of its CI fix
([the report](../../code_reviews/wp8.32-2.md), finding 24), in `src/nanopnp/gui/workbench/follow.py`, older code.

Where another program changes or removes a model while a served write of the same kind runs, `Follow.settle` takes the
file, and the pages read it again, but `forget` is not called: a refused build stays refused, and a removed model's held
build stays (ADR-004). Read, not run.

*Recommendation:* a chore in which `settle` leaves to the next catch-up an item the write did not itself record.
