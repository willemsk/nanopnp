---
id: REV-8.05-3
title: The views' icons are Lucide's and the frame's are drawn by hand (WB-22, one set)
area: interface
severity: low
status: fixed
ruling: 'none; found at WP8.05''s item 10; fixed in WP8.06 (item 3): the frame''s icons are Lucide''s, its picks put to the author in WP8.06''s digest'
---

# REV-8.05-3: The views' icons are Lucide's and the frame's are drawn by hand

*Area:* interface. *Severity:* low. *Found:* WP8.05 item 10.

WB-22 asks one open-source icon set across the suites. The author chose Lucide's icons for the views'
strips (8 December 2026, "Lucide's icons (Recommended)"), and `lucide-static` 1.89.0 is pinned in `web/`.
The frame's icons, the suites' in the activity bar and the kinds' in the tree (`web/src/frame/Rail.tsx`,
`KIND_ICONS`; `ActivityBar.tsx`), are paths drawn by hand on Lucide's grid, 24 units with a stroke of 2, so
they sit beside them without a seam, but they are not the set.

*Recommendation:* draw the frame's icons from Lucide's too, each picked to read as its suite or kind, in the
package that next changes the frame or a suite's look, WP8.06; the author approves the picks, as the frame's
round approved its own.

**Fixed** (WP8.06, item 3, 8 December 2026): the frame's icons are Lucide's, from `lucide-static` 1.89.0, in
`web/src/frame/icons.tsx`: Atom for Molecular, Layers for Meso, Triangle for Continuum, Sigma for Physics,
FlaskConical for Study and ChartLine for Analysis, each its suite's in the bar and its items' kind in the tree. The
picks are put to the author on WP8.06's digest.
