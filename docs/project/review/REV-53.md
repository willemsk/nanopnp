---
id: REV-53
title: Some walk rules stay as case logic
area: interface
severity: low
status: declined
ruling: §8.2.9 I3
---

# REV-53 — Some walk rules stay as case logic

*Area:* interface. *Severity:* low. *Found:* PR #79 (WP36).

**Measured.** Not every walk rule is a declared stage fact; some remain conditions in the case.

**Declined.** WP36 ruled the drop rules of `selected_stages` case logic (§8.2.9 I3). REV-63, the cost of the walk, is WP38's.
