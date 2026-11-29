---
id: REV-95
title: VER-75 (a) states a check on derivations and history that no test makes
area: verification
severity: low
status: fixed
ruling: '[WP45](../../plans/phase-4/wp45-prose-strip.md)'
---

# REV-95 — VER-75 (a) states a check on derivations and history that no test makes

*Area:* verification. *Severity:* low. *Found:* WP45 review (finding 5).

VER-75 opens "Read from the source", and (a) includes "no docstring holds a derivation or a history". `test_prose_share.py` cannot check that, so the identifier claims more than its test discharges.

**Fixed** in WP45 (§8.2.11 L10): the clause left VER-75; L4 keeps it, for review.
