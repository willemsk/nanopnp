---
id: REV-8.04-1
title: The design round's board findings that the boards cannot settle, carried to item 8
area: interface
severity: medium
status: fixed
ruling: none; found by the gui-reviewer over the boards of 4ceba7e and the impeccable critique of e070aeb's boards at WP8.04's item 5; each is item 8's, built as the round rules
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


The `impeccable` critique of the boards of `e070aeb` (render `workbench-r4`) adds four that need the same:

8. **The tree and the form (critique F1).** The boards open a tree row, so the open item's edge shows, but the
   form follows the active view, and Analysis shows the models' tree where WB-54 rules a tree of results. Whether
   a row selected drives the form, and C's cost of hiding the tree while a value is set, are the round's to rule.
9. **The queue's rows and the status line (F10, F11; with 4).** A queue entry has no time and no link to its
   result, and one refusal counts twice in the folded status line, as one blocked entry and one problem.
10. **The rail's strip and icons (F9, F16).** The folded strip's marks have no word on hover, a group's item count
    is drawn like a mark, and Physics's glyph is near Analysis's.
11. **Empty panes and fixed heights (F3, F14, F17).** The help dialog keeps its height when its section is short;
    the properties pane stays open for a suite with no tools (with 1); layout C's Properties tab gives no badge
    for a changed or blocked value; the start's three actions have one weight.

*Recommendation:* item 8 builds 1, 2, 4, 9, 10 and 11 with the layout the round keeps, and settles 6 and 8 with
the author's ruling; 3 closes with WP8.06's first suite; 5 is asked in the round; 7 gets a check in the frame's
test or the docs build.

**Ruled** (WP8.04's design round, 7 December 2026; [the record](../../design/reviews/2026-12-07-wp8.04-frame.md)):
5 by WB-70, the suites' keys kept and never fired in a text field; 6 by WB-71, the suite's own default views first;
8 by WB-67, the tree's selection driving the form, linked to the views; 10 by WB-68, one mark per branch, named on
hover. Layout C's tab and its badge (11) leave with C (WB-65). 7, the glossary's one source, is put to the author
again: asked it, the author asked whether the glossary can be generated from markers in the prose, as LaTeX's
`\gls` does. Ruled at the round's third call by WB-72: each meaning written once, in the program's list, from
which the documentation renders the design document's glossary, and each term marked on screen, a marker naming
no listed term failing the frame's test; item 8 builds it.

**Fixed** (WP8.04's item 8): 1, each suite's own dock, saved by suite in the project file, *Reset the layout*
resetting the shown suite's; 2, the changed list's toggle, and a command, filtering the tree to the changed items and
the form to the changed fields; 4, a failed queue entry kept with its cause, *Blocked* for a case's or a gate's
refusal, *Failed* for a fault, *Dropped* for one dropped or stopped; 9, each entry's last time, its item's link and a
finished run's folder, and a blocked entry counted once, among the problems; 10, the folded strip's names on hover
(WB-68) and Analysis's glyph, now a chart's axes; 11, the help's height following its section, the start's *New
project* its one primary action, and a properties pane with nothing to set folded away. 6, 7 and 8 were built as
ruled (WB-71, WB-72, WB-67), 5 by WB-70. 3, the jump to a field, stays with WP8.06's first suite.
