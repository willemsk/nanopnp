---
id: REV-0.1299-4
title: "Modified only in Settings does not look like a control"
area: interface
severity: low
status: open
ruling: "none; finding 8 of the screen review of WP0.1299, in older code (RUL-p988-4)"
---

# REV-0.1299-4: Modified only does not look like a control

Owner: Phase 12, the open phase.

*Modified only* in *Settings* is a quiet button, so at rest it reads as a line of text
(`web/src/frame/Settings.tsx`).

*Recommendation.* Draw a control's edge at rest, or make it a check box.
