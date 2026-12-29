---
id: REV-8.07-1
title: A colour scale's range set by the user
area: interface
severity: low
status: fixed
ruling: 'a design wish from WP8.07''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); moved by RUL-P8.4-11 to WP8.21, which builds it as RUL-8.21-2 rules (D3; WB-111; VER-103 (t))'
---

# REV-8.07-1: A colour scale's range set by the user

*Area:* interface. *Severity:* low. *Found:* WP8.07's digest, round 1, the card `sicn`
([the record](../../design/reviews/2026-12-10-continuum.md)).

The card asked whether Mesh's map, coloured by SICN, should span the mesh's own range rather than 0 to 1, as a good
mesh is all one pale colour. The author: "You should be able to adjust the range as is desired. That should be
inherent to the plotting system though." Today each colour bar of `views:map` takes its range from the server's
scene (`scenes.py:_bar`, the layer's `scale`), and no view lets a user set it; the plot's axes have no range of the
user's either (REV-8.06-2).

**Deferred** to WP8.16: a range of the user's for every colour scale of the plotting system, `views:map` and the
plots alike, set from the bar's ends or the view's properties, with the keyboard, and a reset to the scene's range;
put to the author with a drawn board first. Mesh's SICN and gamma keep 0 to 1 until then. The rule is general
beyond Continuum, so the chore after WP8.07's merge folds it into the design document and the GUI reviewer's
checklist (RUL-p801-5), and a review names a colour scale without it against this item until WP8.16 builds it.

**Moved** (RUL-P8.4-11, 13 December 2026): WP8.21, the shared views' second pass, where the workbench audit of that day repeats it ([the ledger](../../plans/phase-8/audit-ledger.md)).

**Fixed** by WP8.21 (D3, items 1, 2 and 6; WB-111, RUL-8.21-2). Every colour bar of `views:map` takes a colour
map, a scale (linear, log or symmetric log), its ends and a symmetric log's linear width, sent as its read's
parameters `<bar>.palette`, `<bar>.scale`, `<bar>.low` with `<bar>.high` and `<bar>.width`
(`scenes.py:colours_of`). The server draws the values, contour levels and ticks in the bar's coordinate, and a log
asked of a bar with no value above zero falls back to linear and says so. The properties pane gives each bar a
section, every field with its reset, and each of the bar's ends is a button that focuses its box. Every map the
suites serve passes its view's parameters, so Mesh's SICN and gamma keep 0 to 1 by default and take any range
typed. A plot's axes take a range of the user's under REV-8.06-2. Tested by
`tests/tier1/test_gui_scenes.py::test_scenes_a_log_bar_draws_its_values_levels_and_ticks_in_log10_of_the_value`,
`test_scenes_a_symmetric_log_bar_spreads_both_signs_about_its_linear_width`,
`test_scenes_a_planes_cells_and_grid_bars_take_the_chosen_colours_and_a_log_falls_back` and
`tests/tier1/test_gui_views_map.py::test_ver103_t_a_bar_set_to_log_and_symlog_is_read_with_them_and_draws_the_servers_scale`.
