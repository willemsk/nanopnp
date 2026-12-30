---
id: REV-0.1201-6
title: Tiles laid out in Analysis can open in another suite
area: interface
severity: low
status: fixed
ruling: 'none; older than WP0.1201, found by its package review (RUL-p988-4). Owned by Phase 16'
---

# REV-0.1201-6: *Lay out as tiles* opens its views without asking whether Analysis is shown

Owner: Phase 16, which next changes Analysis' layouts.

`layOutTiles` in `web/plugins/analysis/index.ts` waits for the tree and then opens its views, so a user who leaves
Analysis at once has them in the other suite's dock ([wp0.1201-2](../../code_reviews/wp0.1201-2.md), finding 12).

*Recommendation:* take `shown`, which the package review added for Analysis' default layout, and return where it is false.

**Fixed** in WP0.1201, on the author's word of 30 December 2026: *"Fix the older faults too please."* `layOutTiles` takes
`shown` and returns where Analysis is no longer shown once the tree is read. VER-142 (k) holds it for both layouts.
