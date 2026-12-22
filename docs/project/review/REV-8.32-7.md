---
id: REV-8.32-7
title: An unlocked save just after a served results write is taken as the server's
area: interface
severity: low
status: open
ruling: 'none; left by WP8.32''s review, finding 23'
---

# REV-8.32-7: an unlocked save just after a served results write is taken as the server's

*Area:* interface. *Severity:* low. *Found:* WP8.32's review of its CI fix
([the report](../../code_reviews/wp8.32-2.md), finding 23), in `src/nanopnp/api/project/results.py`.

A program that takes no project lock, and saves `results.yaml` between the server's write and the stat just after it, is
taken as the server (VER-115 (d)). The gap lasts one stat call, and the next change shows both.

*Recommendation:* keep it. To close it, `atomic_write_bytes` would return the temporary file's stat from before its
rename, which every caller in `io/` shares.
