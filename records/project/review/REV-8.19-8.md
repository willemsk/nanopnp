---
id: REV-8.19-8
title: Analysis' tree, data forms, tables and empty view area
area: interface
severity: medium
status: fixed
ruling: 'none; found by the screen review and the plugin''s critique of WP8.19''s stack at its ship. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-8: analysis' tree, data forms, tables and empty view area

*Area:* interface. *Severity:* medium. *Found:* WP8.19's ship, on 27 December 2026, in the shots of the stack's screens.
All are older than WP8.19, except that its wrapping names make the tree's gaps longer.

- On entry, and after *Reset layout*, with no plot group opened, the view area is blank, with no words and no action. A live render of 8 s shows it is not a matter of timing. A plot group's form can also stand there with no view (WB-113).
- *Numbers* runs both values, the difference and its share into one sentence, and lists equal pairs such as `0 and 0: +0, the first is zero`. WB-141 and WB-143 give Runs columns and leave equal numbers out.
- A sweep's points have no guide line, since `frame.css` draws guides for levels 2 and 3 only (WB-83). A tool's name also starts about 6 px left of its model's name.
- Runs nested under a study repeat the study's name, so that a run's name takes three or four lines.
- The results tree's *Project* head scrolls away, and its counts stand in two columns.
- The form's head cuts the item's name and keeps the type `Plot group`, and a chooser cuts the time that tells two runs apart.
- The *Quantities* table's title wraps at the table's width in a wide panel, and `currents (Cl⁻)` there is `Cl⁻ current` in *Numbers*.
- No link from an Analysis map back to Study's *Runs* was seen (WB-61); this was not checked on the live page.

*Recommendation:* give the empty view area the words *No plot is open.* with a button that opens the first plot group, give *Numbers* columns as Runs has them, and draw the guide of level 4.

*Carried* (27 December 2026). Deferred to the project's re-plan by the session that carries WP8.19, not by the author, on
the author's delegation, and open to their change. The re-plan holds it next.

**Fixed** by WP0.1201's items 2 and 8 (WB-61, WB-83, WB-113, WB-160). Analysis opens on a plot, its closed area says
*No plot open* with a button, two runs' numbers stand in a table, and a run under its study leaves the study's name
out. Item 2 did the guide of level 4, the head that stays, the counts' column and the names shown whole. A table's title
takes the view's width, an ion's current has one name, and a plot group over one run offers *Open in Runs*. The list of
a view's strip takes the view's width, so that a run's time stays in sight. VER-142 (d) and (k) hold the two larger
points.
