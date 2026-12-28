---
id: REV-8.19-12
title: What an Analysis map draws is hard to read or to tell apart
area: interface
severity: low
status: deferred
ruling: 'none; found by the screen review and the plugin''s critique of WP8.19''s stack at its ship. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change; placed by RUL-p1144-11, 28 December 2026: the standalone polish package of the review items with no owning phase'
---

# REV-8.19-12: what an Analysis map draws is hard to read or to tell apart

*Area:* interface. *Severity:* low. *Found:* WP8.19's ship, on 27 December 2026, in the shots of the stack's screens.
Most of these are older than WP8.19; the contours of a difference are its own.

- Arrows are mostly one or two pixels long, since their length follows the speed, and no scale is given.
- Contours, streamlines, arrows and the outline share one ink and no key names them. Contours carry no value.
- Arrows and streamlines are traced near the pore only. The map now says so; tracing the whole domain is open.
- A relative difference is mostly saturated, and its contours, new in WP8.19, bunch near the outer boundary where the first field is near zero. *Contours* switches them off.
- The cut on the axis lies on the plot's frame and cannot be seen under its label.
- Colour-bar titles differ in capitals, `u_z` shows an underscore, and `µm/s` stands beside `C m⁻²`.
- The note under a single run's colour bar is two sentences and eight lines long (WB-119).
- The strip's *Data*, *Two runs* and *Zoom to* choosers are drawn in the browser's font, not the page's.
- The switches have no knob: a filled or empty pill, with the word *On* or *Off*.

*Recommendation:* settle with the plotting work of REV-8.16-4: a least arrow length with a reference arrow, a key entry for each drawn layer, and `font: inherit` for the choosers.

*Carried* (27 December 2026). Deferred to the project's re-plan by the session that carries WP8.19, not by the author, on
the author's delegation, and open to their change. The re-plan holds it next.
