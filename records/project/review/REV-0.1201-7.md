---
id: REV-0.1201-7
title: The + of a suite tree's branch head passes a narrow pane's edge in a wide font
area: interface
severity: low
status: fixed
ruling: 'none; older than WP0.1201, found by the review of its CI fix (RUL-p988-4). Owned by Phase 16'
---

# REV-0.1201-7: In a tree 160 px wide the *+* of a branch's head passes the pane's edge

Owner: Phase 16, which next changes the suites' trees.

Where the page falls back to a font wider than Inter, such as DejaVu Sans, the *+* at the head of a branch passes the
pane's edge by up to 4 px with the tree's box at 160 px, about its width beside the tiles. The box then scrolls
sideways, though the icon stays whole. The head's styles stand in `web/src/frame/frame.css` and its parts in
`web/src/frame/SuiteTree.tsx` ([wp0.1201-3](../../code_reviews/wp0.1201-3.md), finding 2).

*Recommendation:* under 170 px, let the head's title shrink with an ellipsis, or drop the gap before the *+*.

**Fixed** in WP0.1201, on the author's word of 30 December 2026: *"Fix the older faults too please."* Under 170 px the
parts of a head stand closer, which gives them 14 px. A title breaks at its spaces, and a word that is still too wide
ends in an ellipsis. At 160 px, the narrowest that the pane goes, each title in Analysis' tree is whole in DejaVu Sans
and in Inter, and the box does not scroll. VER-112 (i) holds it (WB-160).
