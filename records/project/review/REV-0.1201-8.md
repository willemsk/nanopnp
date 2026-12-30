---
id: REV-0.1201-8
title: Three comments count the frame's bottom tabs as four
area: interface
severity: low
status: open
ruling: 'none; older than WP0.1201, found by the review of its rebases (RUL-p988-4)'
---

# REV-0.1201-8: Three comments say that the plugins' tabs follow "the frame's four"

WP15.03 added the *Requests* tab, so the frame now has five tabs in the bottom panel. The comments stand in
`web/src/frame/frame.css`, `web/src/platform/bottom.ts` and `web/src/workbench-api.d.ts`
([wp0.1201-5](../../code_reviews/wp0.1201-5.md), finding 1). Nothing that the workbench does is wrong.

*Recommendation:* drop the number from the three comments, so that the next tab does not make them stale again.
