---
id: REV-7.18-1
title: A map's, a cut's and a plot's labels, and the Analysis suite's lists, keep the library's names of the fields
area: interface
severity: low
status: fixed
ruling: 'deferred by WP7.18''s plan (D7) to Phase 8''s rebuild of the results side; RUL-7.05-4 asks that every run, map and formula of a physics model carry its names, and WP7.18 delivers the formulas; RUL-P8.3-4: WP8.12, the tree of results; fixed in WP8.12 (its D9; VER-112 (f))'
---

# REV-7.18-1: A map's, a cut's and a plot's labels, and the Analysis suite's lists, keep the library's names of the fields

Left by [WP7.18's plan](../../plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md), D7. From WP7.18 a
physics model names its solved fields in `physics.names` (RUL-7.18-1), and a formula over its runs reads them by
those names. RUL-7.05-4 has "every run, map and formula of that model" carry the name. What does not follow:

- `gui/web/analysis.py:quantities_of` lists a run's stored keys, and the Analysis suite labels its maps, cuts and
  probes by them; `plot/data.py`'s menu is written by hand. A map of a field the model calls `sodium` is still
  labelled by `c_Na+`.
- `post/fields.py:FIELD_ALIASES` and a comparison file's `quantity` name a field by its stored key or an alias,
  which RUL-7.18-2 keeps: a comparison matches stored keys.

**Deferred** to Phase 8's rebuild of the results side, whose tree draws every map and cut through the definitions
(RUL-P7.1-1); its plan labels a field by `RunData.names()` and decides how a pair of runs is labelled under
RUL-7.18-2's first-run rule.

**Placed** (RUL-P8.3-4, 6 December 2026): WP8.12, the tree of results.

**Fixed** (WP8.12, 16 December 2026; its D9): the rebuilt workbench's Analysis titles a map and a cut by the
name the run's `physics.names` gives the field, else by the catalogue's label
(`post/fields.py:quantity_name`); over two runs, the first run's names, as RUL-7.18-2's first-run rule has it. A
comparison still matches stored keys. VER-112 (f) checks both a map's and a cut's titles. Today's Analysis screen keeps
the stored keys until WP8.13 removes it with the classic workbench.
