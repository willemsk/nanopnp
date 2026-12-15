---
id: REV-8.12-2
title: A probe's row in the bottom panel's Probes table does not edit its r or z
area: interface
severity: low
status: open
ruling: 'none; found at WP8.12''s item 8, building the Probes tab as the plan''s views:table, which draws no editable cell'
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
