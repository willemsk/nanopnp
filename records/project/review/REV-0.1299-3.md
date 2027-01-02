---
id: REV-0.1299-3
title: "A setting stored at its default is marked as changed"
area: interface
severity: low
status: open
ruling: "none; finding 6 of the screen review of WP0.1299, in older code (RUL-p988-4)"
---

# REV-0.1299-3: a setting stored at its default is marked as changed

Owner: Phase 12, the open phase.

In *Settings*, a setting whose stored value equals its default carries the changed mark and a reset button, and *Modified
only* lists it (`web/src/frame/Settings.tsx` tests where the value comes from, not the value). WB-28 marks modified
values only.

*Recommendation.* Compare the value with the default, for the mark and for the filter.
