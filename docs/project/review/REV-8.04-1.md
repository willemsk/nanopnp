---
id: REV-8.04-1
title: The design round's board findings that the boards cannot settle, carried to item 8
area: interface
severity: medium
status: open
ruling: none; found by the gui-reviewer over the boards of 4ceba7e at WP8.04's item 5; each is item 8's, built as the round rules
---

# REV-8.04-1: The design round's board findings that the boards cannot settle, carried to item 8

The gui-reviewer read the round's 40 shots of `4ceba7e` and confirmed 22 findings and 7 doubts. Item 5 fixed on the
boards what a board can show: the one form, the changed count and the menus in the title bar, the active area, the
rail's icons and folded strip, the panes' size menus, the settings' sections and keys, the changed list, the problems'
line, the queue's states, each dialog's own content, the start and the not-moved banner in the view area, the help
page, the palette, Inter's figures, the shots reset and on Analysis, and every board at 2560 × 1440 too. These remain,
each needing more than the frame holds before the round rules:

1. **Each suite's own dock (WB-13; finding 3).** The dock is one for every suite: a suite's views stay up when
   another is shown, and *Reset the layout* closes them all rather than laying out the suite's default (doubt D6).
2. **The changed list filters the panes (finding 1).** The count opens the list; the list does not filter the tree or
   the properties.
3. **A link reaches its field (findings 11 and 13; WB-12).** The changed list's and the problems' labels open the
   item; the jump to the field needs the suite's tools, which move from WP8.06. A label is derived from the case path
   (`geometry.reservoir.radius_nm` as *Reservoir radius*); the suites' own labels replace it.
4. **Blocked and failed (finding 13; WB-40).** The frame shows a failed queue entry as *Blocked*, since the boot's
   walk marks a refusal failed. The queue does not yet tell a refusal from a fault.
5. **The suites' chords (doubt D1).** Ctrl Alt 1 to 6 and Ctrl Alt S are AltGr on many European layouts. Not
   tested; the round's questions on REV-236 carry it.
6. **The first view (finding 22).** The workbench still opens the plugins' table when no view is saved, as VER-101's
   test reads; the boards close it. The round decides the first view, and VER-101's assertion follows.
7. **One glossary, checked (finding 18).** `gui/web/glossary.py` now says what the design document's glossary says;
   nothing checks that the two stay the same.

*Recommendation:* item 8 builds 1, 2 and 4 with the layout the round keeps, and settles 6 with the author's ruling;
3 closes with WP8.06's first suite; 5 is asked in the round; 7 gets a check in the frame's test or the docs build.
