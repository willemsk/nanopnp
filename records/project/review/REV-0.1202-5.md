---
id: REV-0.1202-5
title: At 320 x 256 a wide equation scrolls in its view with no keyboard stop of its own
area: workbench
severity: low
status: fixed
ruling: none; found by WP0.1202's item 8, 30 December 2026, on today's workbench at b6d427c
---

# REV-0.1202-5: a wide equation that the keyboard may not scroll

In a window of 320 × 256 px, axe-core reports `scrollable-region-focusable` on an equation wider than its view: it scrolls
sideways, and neither it nor anything in it takes the focus. A keyboard may then not reach the equation's end in every browser
(WCAG 2.1.1). It was found by the walk of the criteria on both of WP0.1202's copies, so the dock has no part in it, and
the marks do not see it because none of them runs at that size. It was not looked into further.

*Recommendation:* give such an equation a stop and a name where it overflows, in a chore for the open phase.

**Fixed** on 30 December 2026. The equations view makes each equation wider than its card or column a named stop of the Tab
key, which the arrow keys scroll, and takes the stop away once it fits.
