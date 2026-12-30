---
id: REV-8.19-5
title: Views laid side by side on a wide page stay side by side when it is zoomed to 320 px
area: interface
severity: low
status: fixed
ruling: 'none; found by the criteria''s walk of WP8.19''s item 54. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-5: views laid side by side stay side by side at 320 px

*Area:* interface. *Severity:* low. *Found:* the walk of WCAG 2.2's criteria at WP8.19's item 54
([the walk](../../design/audit/wp8.19-criteria.md)), on 27 December 2026. It is older than WP8.19.

Under 640 px a tool opens the views that it names beside another as tabs of one area (RUL-8.09-4). A layout made on a
wide page keeps its areas when the page is then made narrow, as a zoom to 400 % does. Meso's *Structure* and *Map* are
then each about 150 px wide, and so is each of Analysis' four tiles. A strip's buttons take four rows there, a molecule
is left with no height, a table shows one column and a half, and the plot of a run's steps loses the ends of its
numbers.

Nothing is lost. The page is 320 px wide, a table and a map's key scroll in their own box, and *Maximise* in the menu of
an area gives its view the whole width. So no criterion fails, but the views are of little use until it is pressed. A plot whose key has many entries, as
Electrolyte's, keeps some 35 px for its curves even at the whole width of 320 px. Its table holds the numbers.

*Recommendation:* in the stacked frame (WB-73) lay the areas one under another, and put the wide page's arrangement back
once the page is wide again. `web/src/platform/workspace.ts` holds the whole arrangement in the same way while an area is
maximised. What a view opened, closed or moved meanwhile does to the kept arrangement has to be settled first, which is
why it was not built at the close. A key of many entries would then stand under its plot, as a map's does (WB-159).

*Carried* (27 December 2026). Deferred to the project's re-plan. The session that carries WP8.19 decided this and not
the author, on the author's delegation. The stacked arrangement needs a design of its own, and *Maximise* serves until
then. The re-plan holds it next, and its design round settles what a view opened, closed or moved in the stacked
arrangement does to the wide one. The decision is open to the author's change, and is recorded in [WP8.19's ruling
record](../../../specification/history/wp8.19-the-close.md).

**Fixed** by WP0.1201's item 4, as the author ruled (RUL-0.1201-3; WB-162). `web/src/platform/stacking.ts` makes the
column of the wide arrangement and the wide arrangement of the column, `web/src/platform/workspace.ts` lays the one or
the other by the window's width, and a narrow plot has its key under its panels. VER-142 (h) and VER-125 (o) hold it.
