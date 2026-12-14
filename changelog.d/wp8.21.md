WP8.21: the shared views' second pass (ADR-004's NOTE on the front end rebuilt, its *Plugins* and *Renderers*; QR-16;
VER-102 (s); VER-103 (j), (q) to (x); WB-06, WB-26, WB-85, WB-105, WB-106, WB-111, WB-112; RUL-P8.4-7, RUL-P8.4-8,
RUL-P8.4-12; RUL-8.21-1 to RUL-8.21-3; REV-8.06-2, REV-8.07-1). The
[plan](../docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a map reads out the value under the pointer after r and z, measures with a *Ruler*
  (R), moves the chosen cut, vertex or grip to the next click with *Move* (M), clears its marks, and pans with the
  middle button in every mode. Every colour bar takes its colour map, a linear, log or symmetric log scale, its range
  and a symmetric log's linear width in the properties pane, each with its reset; a bar's ends are buttons that focus
  their boxes, and its column fits its content. *Colours from* typed above *Colours to* reverses the colour map.
- **Added**: a plot zooms to a dragged box, pans with *Pan* or Shift and a drag, zooms with the wheel and fits back
  with *Fit* or a double click; each panel keeps its range through a read and takes one typed in the properties. A
  legend entry hides its series, and a double click leaves it alone shown.
- **Added**: a table sorts by a column's head within each group, ascending, descending or as read, sets its number
  columns in tabular figures and folds a group's rows under its header; the sort, the folds and the scroll stand
  through a read and the filter. A form's table folds its rows by group alike.
- **Added**: the molecule keeps its camera through a change of look, and gains *Front*, *Top (cis)*, *Bottom
  (trans)*, *Orthographic* and *Focus picked* on one strip with its switches; with no structure it says so in place
  of its canvas. *Link* on a map or a molecule shares the camera moved among the views of its kind pinned.
- **Added**: plots and tables copy as CSV (RFC 4180) and LaTeX, the equations as LaTeX; maps, plots and molecules
  save as PNG, a map and a plot on white at twice the view's pixels with their axes, bars and key, a plot also as
  SVG. A copy is said to screen readers.
- **Added**: to the plugin interface, still version 0: a map scene's `values` read (`scenes.field(values=…)`,
  `scenes.from_plane(values=…)`), answered by `scenes.hovered(value, text)`; the shared read `views/ruler`; a table
  scene's `values`, by which its columns sort (`scenes.table(values=…)`); a molecule scene's `framing`, `axis` and
  `empty` (`scenes.molecule(…)`); a form table row's `group` (`forms.TableRow.group`, `Row.group`); `Grid.at(r_nm,
  z_nm)`. `nanopnp.plot.data.map_scale` takes `kind` (`linear`, `log` or `symlog`) and `width`, and `MapScale` gains
  `span`, `coordinate`, `value_of` and `ticks`.
- **Changed**: the plugin interface, version 0, in two ways a plugin may need to follow. A map's bar is now asked
  for its colours by the read's parameters `<bar>.palette`, `<bar>.scale`, `<bar>.low` with `<bar>.high`, and
  `<bar>.width`, `<bar>` the bar's name, in place of `palette`, `low` and `high`; `scenes.field` takes them as
  `colours=scenes.colours_of(parameters)` in place of `typed=` and `palette=`, and `scenes.from_plane` takes the same
  `colours=`. A map scene's values and contour levels are in their bar's coordinate, the value itself on a linear
  scale, and `scenes.d.ts`'s `Bar` gains `scale`, `span`, `ticks`, `reversed` and `clipped_ends`, the last marking each end beyond which values lie, its `low` always the lesser end.
- **Changed**: a click on a map's empty canvas with a mark chosen lets the mark go rather than moving it there;
  *Move* (M) moves it (WB-105).
