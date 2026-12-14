---
id: REV-8.20-1
title: The frame digest names a test that the review dropped
area: interface
severity: low
status: open
ruling: 'found by the review of WP8.20 (finding 14, a nit), left to the author because holding the growth by a test amends VER-102 (q); the reviewer recommends leaving the record as of its date unless the author wants the growth held'
---

# REV-8.20-1: The frame digest names a test that the review dropped

*Area:* interface. *Severity:* low. *Found:* the review of WP8.20
([the report](../../code_reviews/wp8.20-2.md), finding 14, `docs/design/reviews/2026-12-14-frame.md:33`).

The digest's record says `test_ver102_q_at_2560_the_panes_grow_by_their_shares_of_the_window` holds the panes' growth
at 2560 pixels, but the review dropped that test as outside the test scope (finding 13). The digest is a dated record.

**Recommendation:** if a test should hold the growth, amend VER-102 (q) with WB-103's 334 and 409 pixels at 2560
pixels and restore the test from `c67e1e5d`; otherwise leave the record as of its date.
