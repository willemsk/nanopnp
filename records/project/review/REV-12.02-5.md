---
id: REV-12.02-5
title: "A solved map's colour bar breaks a number, and an axis ends without a tick"
area: software
severity: low
status: open
ruling: 'none; older screen, left by the screen review of WP12.02, 31 December 2026'
---

# REV-12.02-5: the colour bar and the axis ends of a map

*Area:* software. *Severity:* low. *Found:* the screen review of WP12.02, on screens that it did not change.

In the light theme's map of a run's quantities the low end of the colour bar breaks inside its number, `≤ −98.` over
`67`, and the ±50 labels are missing; the dark theme's shot draws both (WB-120, WB-159). On the same screens an axis
ends without a tick (WB-161, a doubt).

*Recommendation:* size the bar's column to its widest label before drawing, and check the axis ends against WB-161.
