---
id: REV-90
title: VER-72 (d) and the planned-xfail logic guard a marker the workflow no longer writes
area: documentation
severity: low
status: fixed
ruling: '[WP44](../../plans/phase-4/wp44-simplify-the-loop.md)'
---

# REV-90 — VER-72 (d) and the planned-xfail logic guard a marker the workflow no longer writes

*Area:* documentation. *Severity:* low. *Found:* WP44 review (`/code-review xhigh`).

VER-72 (d) and the planned-xfail handling in `tests/tier1/test_plan_records.py` still guard `planned: WP<n>` markers, while §8.2.11 L7 and the rewritten skills retire planned tests. Removing a VER clause is a specification ruling.

**Fixed.** The author's ruling, taken on the recommendation: VER-72 (d) is withdrawn (the letter is not reused) and the planned-marker check, its helpers and its tests are deleted from `tests/tier1/test_plan_records.py`, which keeps (e).
