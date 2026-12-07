---
id: REV-8.04-4
title: At 320 CSS px the frame does not reflow, and the page hides what lies past its edge (WCAG 2.2 1.4.10)
area: interface
severity: medium
status: open
ruling: none; found by K4's walk of WP8.04's frame (item 12), at 1e38b4c
---

# REV-8.04-4: At 320 CSS px the frame does not reflow, and the page hides what lies past its edge

Found by K4's walk of the frame ([the walk](../../design/audit/wp8.04-criteria.md), row 1.4.10). The frame is one grid
of fixed columns, `76px var(--np-rail) 4px var(--np-properties) 4px minmax(0, 1fr)` (`web/src/frame/frame.css:47-58`),
with no media query, and `body` is `overflow: hidden` (`frame.css:7-10`). At 320 × 256, the criterion's 1280 px at
400 %, walked on `@open-split`: the document is 642 px wide and cannot scroll; the properties pane (x = 320 to 600), the
view area (0 px wide), the title bar's changed count and *Commands*, and the lower suites and tree rows lie past the
viewport, 49 text elements out of reach by pointer. Folded and narrowed to its limits (rail 44 px, properties 200 px),
the frame still needs 328 px before the views.

At 720 × 450, 200 %, the frame holds once the rail is folded (Ctrl B) and the properties narrowed by their size menu:
the views take 396 px and the frame's text is whole (row 1.4.4). The trial's frame stacked its regions under 960 px and
let the page scroll down (`spikes/wp8.01/host/src/frame/frame.css:138` at `2da6e04`; the trial's walk, row 1.4.10).
WB-65 ruled layout A at 1440 and 2560 wide; no row rules the frame under about 960.

*Recommendation:* the author rules how the frame stands at a narrow width, then a media query below it stacks the title
bar, the suites' bar as a row, the tree, the properties, the views at a height of their own and the bottom panel, and
lets the page scroll down, as the trial's did. A layout change outside WB-65's ruling, so left to the author.
