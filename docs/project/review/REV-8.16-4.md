---
id: REV-8.16-4
title: Every aspect of a plot to be customised, where a few can be set today
area: interface
severity: low
status: deferred
ruling: 'none; the author''s note on WP8.16''s digest, round 1, the card contours: a review item for a later package on plotting. Deferred to the project''s re-plan (RUL-8.19-4); placed by RUL-p1144-11, 28 December 2026: the standalone polish package of the review items with no owning phase'
---

# REV-8.16-4: customising every aspect of a plot

*Area:* interface. *Severity:* low. *Found:* WP8.16's digest, round 1, the card `contours`
([the record](../../design/reviews/2026-12-24-polish.md)).

The author kept the card and wrote: "Add a REV for future WP dealing plotting that we look at customizing all aspects of
the plots."

**What can be set today**

| What | Where | Kept |
|---|---|---|
| A map's data, quantity, view of two runs, colour scale (linear, log, symmetric log), relative floor, and its surface, contours, outline, mesh, arrows and streamlines, each on or off or by its vector | The group's form (`gui/workbench/suites/analysis.py`) | In `results.yaml` |
| A revolution's opacity and colour for each material and for the fluid's boundary | The group's form | In `results.yaml` |
| A plot's data, quantities, cut, probes, measure over a section, residuals, and its label | The group's form | In `results.yaml` |
| A saved figure's format, its width (85 or 175 mm) and its resolution (300 or 600 dpi) | The form's *Export* (`io/results.py:ExportLook`) | In `results.yaml` |
| A map's colour map (its own or one of five), scale, two ends and linear width; a layer shown | The view's own section (`web/plugins/views/map/view.ts`) | While the browser's tab is open |
| A plot's ranges and the series shown | The view's own section (`web/plugins/views/plot/view.ts`) | While the browser's tab is open |
| The sign that is blue, the number style, the significant figures, the units and the theme | The settings | For the user; the numbers' settings for a project too |

A group's `colour_map` and `range` are keys of `results.yaml` with no field in the form, so a colour map or a range chosen
in the view reaches neither the project nor a saved figure.

**What cannot be set**

- **Contours:** their number (`scenes.py:CONTOUR_LEVELS`, 12), levels, colour, width (`map/draw.ts:CONTOUR_WIDTH`) and
  labels.
- **Arrows and streamlines:** their density (`plot/data.py:ARROWS_ACROSS`, 24; `post/streamlines.py:STREAMLINES_ACROSS`,
  12), size, width and colour.
- **A plot's series:** colour, order, width (`plot/view.ts:CURVE_WIDTH`, 2), dash, markers and name in the key.
- **Texts:** a title, an axis's name, a colour bar's name, the font and its size, and a note or a mark of the user's own.
- **Axes and frame:** ticks, grid, a linear or logarithmic axis, the shape of the plot, and the places of the key and of
  the colour bar.
- **A saved figure** (`plot/groups.py`, `api/project/exports.py`): all of the above, its height, and its background, which
  is white. It draws no contours, no mesh and no logarithmic colours, whatever the group asks for, and gives a sweep's
  points no common range. It draws a positive value red, where the map draws it blue by default (REV-p973-1).

**Beside it:** [REV-8.24-3](REV-8.24-3.md) asks for a fuller *Export*, [REV-8.16-2](REV-8.16-2.md) names the layers that a
difference offers and does not draw, and [REV-p973-1](REV-p973-1.md) lists the faults of a saved map's colours. One
package can take the four.

*Recommendation:* ask the author at the next plan which aspects come first. Keep each one in the plot's group in
`results.yaml`, so that the view, *Copy Python*, the notebook and a saved figure draw the same, and give each a default
that changes no plot of today.

*Carried* (27 December 2026). The author deferred this to the project's re-plan (RUL-8.19-4). Customising a plot opens
with a design round, so it is not built at the close. The project's re-plan holds it next.

*Widened* (27 December 2026, WP8.19's item 53). The ledger's line 4.6-3 asks for colour controls and a log scale on every
layer. Every colour bar of a map has them (RUL-8.21-2). The 3D revolution's bar has none: its view gives no properties
(`web/plugins/views/revolved/view.ts`), and its group's form sets no scale, no colour map and no range
(`suites/analysis.py`). The re-plan takes the revolution's colour map, scale and ends with the rest of this item. The
carrying session decided it, and it is open to the author's change (the last NOTE of
[WP8.19's record](../../../specification/history/wp8.19-the-close.md)).
