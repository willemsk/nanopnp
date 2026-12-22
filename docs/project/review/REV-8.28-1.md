---
id: REV-8.28-1
title: A value the study sets itself widens Values past the pane at 1440 px, and every row's box is cut
area: interface
severity: low
status: fixed
ruling: none; owned by Phase 8, for the next package that changes the shared form tables
---

# REV-8.28-1: a study's own value cuts the boxes of *Values*

*Area:* interface. *Severity:* low. *Found:* WP8.28's measures (item 16; [the record](../../design/audit/wp8.28.json),
`cut`), in older code: the shared form table, `web/src/frame/frame.css`, `.np-TableBox[data-boxes]`.

At 1440 by 900 px the properties pane is 230 px wide. A row of Study setup's *Values* whose value the study sets itself
holds its label, the mark ◇, its box, its unit and its reset on one line (WB-82), about 235 px, so the table is wider than
the pane and scrolls sideways. The boxes of pH, *Size scale* and *Concentration* then run past the pane's edge, as do the
sentences under them, although each fitted before; the values themselves are whole. In a wider pane nothing is cut.
Before WP8.28 no measured state set such a value, so `cut` never saw it; *Before the run*'s link to such a value now leads
there.

*Recommendation:* in a pane narrower than 280 px, stand a table row's label above its box, as a form's own fields
already stand there, so that the mark, the box, the unit and the reset have the pane's width. It touches every suite's
form tables, so `--only cut` runs over every states file.

**Fixed** in WP8.28 itself: the author marked the card `own-value` of its digest change, "Above"
([the verdicts](../../design/reviews/2026-12-22-study.md)). In a pane narrower than 280 px each row's label stands above
its box and the columns' heads go (WB-82; VER-121 (l)), and `cut` fails in no state the kit measured
([the record](../../design/audit/wp8.28.json)).
