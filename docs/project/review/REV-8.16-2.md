---
id: REV-8.16-2
title: A difference's map offers contours, a mesh, arrows and streamlines, and draws none
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 3, as recommended
---

# REV-8.16-2: a difference's map offers contours, a mesh, arrows and streamlines, and draws none

*Area:* interface. *Severity:* low. *Found:* WP8.16's audit of every screen (item 23), in older code.

Analysis's form of a map group shows *Contours*, *Mesh*, *Arrows* and *Streamlines* for each view of two runs. Under
*Difference* and *Relative difference* the map draws none of them, whatever they are set to: `scenes.difference` gives
the field no contours and `suites/analysis.py:difference` passes `_layered` no run. A figure that the project saves of
the same group draws the first run's arrows and streamlines (`api/project/exports.py:_layers`), so leaving the four
out of the form would take away the only place where a saved figure's are set.

*Recommendation:* draw the difference's own contours, and its first run's arrows and streamlines as the saved figure
does, and leave *Mesh* out of the form for these two views.

*Fixed:* WP8.19's item 3. A difference draws its own contours, traced on its grid, and its first run's arrows and
streamlines, on the screen as in a saved figure; its form offers no *Mesh*.
