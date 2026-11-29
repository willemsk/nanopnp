---
id: REV-22
title: write_dx formats with %
area: process
severity: low
status: declined
ruling: §8.2.8 H12
---

# REV-22 — write_dx formats with %

*Area:* process. *Severity:* low. *Found:* PR #58 (WP29), the author's call.

**Measured.** `validation/apbs.py`'s `write_dx` formats the map body with one `%` over the whole
array, against `CLAUDE.md`'s f-string rule, because one pass is what keeps the write fast.

**Declined.** `CLAUDE.md` allows one `%` over a whole numeric array, naming this case.
