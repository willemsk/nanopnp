---
id: REV-8.04-2
title: In a split dock, Tab reaches the second area's panel before its separator and its tab (WCAG 2.2 2.4.3)
area: interface
severity: medium
status: fixed
ruling: 'none; found by K4''s walk of WP8.04''s frame (item 12), at 1e38b4c; fixed in WP8.04 (item 12) at 3d9b802: Tab and Shift+Tab follow the dock''s layout tree, the trial''s fourth repair (`web/src/platform/dock.ts`)'
---

# REV-8.04-2: In a split dock, Tab reaches the second area's panel before its separator and its tab

Found by K4's walk of the frame ([the walk](../../design/audit/wp8.04-criteria.md), row 2.4.3). Lumino 2.11.0 appends a
new area's tab bar to the dock after the panels it already holds, and Tab follows the document. With the boards' map and
cut split side by side (`frame.states.json`'s `@open-split`), Tab from the map's tab went over the map's tools, then
the cut's tools (Pan, Zoom, Reset view at x = 1041), then the separator between the areas (x = 1020), then the cut's
tab (x = 1024), then the bottom bar: the second area's content before the separator that bounds it and before the tab
that names it. The dock's DOM order read `overlay, tab bar (610), panel (610), panel (1024), separator (1020), tab bar
(1024)`. Shift+Tab runs the same order back. K3 passes, since it counts the regions reached, not the order inside the
view area.

The trial's dock held this as its fourth repair: Tab and Shift+Tab, caught on the document, follow the dock's layout
tree, each tab before its panel (`spikes/wp8.01/host/src/platform/dock-a11y.ts:165-254` at `2da6e04`; the trial's
walk, row 2.4.3). WP8.03 left the repairs to the frame (its D7: "The dock keeps Lumino's defaults; its repairs are the
frame's"), and `web/src/platform/dock.ts` carries the first three alone.

*Recommendation:* port the fourth repair into `dock.ts`, a keydown handler on the dock's node that moves Tab and
Shift+Tab through the areas in the layout tree's order (each tab, its panel's stops, the next separator), about 85
lines, and add the order to `kit.cjs`'s K3 as a walk of a split. More than a small edit, so left to the package's
author.
