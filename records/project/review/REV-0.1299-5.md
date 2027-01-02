---
id: REV-0.1299-5
title: "The map views' axes do not yet follow the rules of WB-161"
area: interface
severity: low
status: open
ruling: "none; a doubt of the screen review of WP0.1299, in older code (RUL-p988-4)"
---

# REV-0.1299-5: the map views' axes

Owner: Phase 12, the open phase.

The axes of the (r, z) map views lack a tick at the ends of their range, and a colour bar ends in a label such as
*≥ 49.97*. WB-161 brings such a view into line when it is next changed. WP0.1299 changes their colours and typefaces
and no axis, so it was not taken as that change.

*Recommendation.* Apply the rules under *Axes* in [`figures.md`](../../../docs/design/figures.md#axes) in a change of
its own, because they need tests of their own.
