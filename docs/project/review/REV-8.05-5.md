---
id: REV-8.05-5
title: Which names an outside plugin may import to build a plot scene
area: interface
severity: low
status: fixed
ruling: ''
---

# REV-8.05-5: The plugin interface's import surface for a plot

*Area:* interface. *Severity:* low. *Found:* WP8.05's review, finding 16 ([the report](../../code_reviews/wp8.05-2.md)).

The example plugin imports `nanopnp.gui.web.chart` and `nanopnp.core.scaling.debye_length_nm`.
`scenes.plot` takes a `Chart`, so a plugin cannot build a plot scene without importing today's shell module, which
WP8.13 may move. Which names join the plugin interface, version 0, is the author's to rule.

*Recommendation:* `nanopnp.gui.workbench.scenes` re-exports `Axis`, `Band`, `Chart`, `Panel`, `Rule` and `Series`,
and the guide and the example import from it; the example keeps `debye_length_nm`, a library function any Python
caller may use before v1.0.

**Fixed** (WP8.05's ship, the author's pull-in, as recommended): `nanopnp.gui.workbench.scenes` re-exports `Axis`,
`Band`, `Chart`, `Panel`, `Rule` and `Series`, the plugin interface's import surface for a plot, version 0, as the
plugin guide says; the guide and the example plugin import them from it, and the example keeps `debye_length_nm`.
