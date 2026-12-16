---
id: REV-8.12-2
title: A probe's row in the bottom panel's Probes table does not edit its r or z
area: interface
severity: low
status: fixed
ruling: 'RUL-8.12-7; found at WP8.12''s item 8, building the Probes tab as the plan''s views:table, which drew no editable cell; fixed at WP8.12''s item 13'
---

# REV-8.12-2: A probe's row in the bottom panel's Probes table does not edit its r or z

*Area:* interface. *Severity:* low. *Found:* WP8.12's item 8, building the bottom panel's *Probes* tab.

WB-59 says that editing a probe's r or z in its row repositions it on the map. The plan's D10 builds *Probes*,
*Quantities* and *Cut values* as `views:table` scenes (`suites/analysis.py:AnalysisSide.probes`), and
`views:table` draws each cell as text with no field to edit. A probe is moved today by dragging it on a map or by
its r and z in its node's form under *Probes and cuts*; its row follows either move.

*Recommendation:* either give `views:table` an editable number cell, written through the scene's writes as a
row pick is, or amend WB-59 so that the row selects the probe's node, whose form edits r and z. Put it to the
author with WP8.12's review.

*Resolution (WP8.12's item 13; RUL-8.12-7):* `views:table` takes editable number cells (`edits=` and `edit=`). A
probe's row in *Probes* holds boxes for its r and z, written through `analysis/edit` as its node's form writes them,
each edit one step of the history; WB-59 holds as written.
