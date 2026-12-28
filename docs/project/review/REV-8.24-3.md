---
id: REV-8.24-3
title: Export saves a plot group's figure and data as a first cut, to be expanded and refined
area: interface
severity: low
status: deferred
ruling: 'none; the author''s note on WP8.24''s round 3, the card export: kept as functional for now, expanded and refined later. Deferred to the project''s re-plan (RUL-8.19-4); placed by RUL-p1144-11, 28 December 2026: the standalone polish package of the review items with no owning phase'
---

# REV-8.24-3: Export's figure and data, a first cut

*Area:* interface. *Severity:* low. *Found:* WP8.24's digest, round 3, the card `export`
([the record](../../design/reviews/2026-12-18-analysis.md)).

The author kept the card and wrote: "I think this needs expansion and refinement later on, but seems functional
enough for now." As built in WP8.24's items 8 and 12, a plot group's *Export* section chooses the figure's format
(SVG, PDF or PNG), its width (85 or 175 mm), its resolution and the data's format, and saves either; the plotting
library draws the figure on white (RUL-8.24-3, `api/project/exports.py`). Known limits the expansion may take up:
the figure resembles the view without matching it; a saved section figure writes its departure from the run's
current as `{:.1e}` (`exports.py`, the section panel's note), where the view writes a raised power of ten; and a
figure of the 3D revolution is out of the package's scope.

WP8.25's digest, round 2, the card `copy-python` ([the record](../../design/reviews/2026-12-18-python-2.md)), adds
one to the expansion. The author kept the card and wrote: "I meant to made them into toolbar icons, not just add an
icon next to the text. We can reopen this when we rework the export tool." As built in WP8.25's item 12, *Export*
holds four worded buttons, *Save the figure*, *Save the data*, *Copy Python* and *Open in Marimo*, the last two each
with its icon before its word (WB-122). The rework turns them into a toolbar of icons alone, each with its tooltip.

*Recommendation:* ask the author what the expansion holds (more formats or sizes, fonts, a figure's own labels,
several groups on one figure) when the phase is re-planned, and add it to the package that owns figures.

*Carried* (27 December 2026). The author deferred this to the project's re-plan (RUL-8.19-4). The expansion of *Export*
opens with a design round, so it is not built at the close. The project's re-plan holds it next.
