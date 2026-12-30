---
id: REV-0.1201-2
title: A name of one long word breaks inside the word in Analysis' tree beside the tiles
area: interface
severity: low
status: deferred
ruling: 'none; older than WP0.1201, found on its renders. Owned by Phase 16, whose work on the views next changes the tree'
---

# REV-0.1201-2: *conductance* breaks as *conducta* and *nce*

Owner: Phase 16, which next changes Analysis' views.

*Lay out as tiles* leaves the tree 160 px wide. A row of a suite's tree with no mark keeps 24 px at its right end for the
button of its menu, which is hidden until the row is selected or pointed at
(`web/src/frame/frame.css`, `[data-suite-tree] .np-RowText > .np-RowMenuPlace`). The quantity *conductance* and an entry such
as *Measured, measured.csv* then break inside a word (WB-160). At the tree's usual 188 px they stand whole.

*Recommendation:* in a tree under 170 px, stand the button under the name, as a row with marks has it, only while the row is
selected or pointed at, once a row that changes its height so has been looked at.
