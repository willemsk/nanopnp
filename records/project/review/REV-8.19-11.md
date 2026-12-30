---
id: REV-8.19-11
title: The frame in a narrow window, and the bottom panel's button
area: interface
severity: low
status: fixed
ruling: 'none; found by the screen review and the plugin''s critique of WP8.19''s stack at its ship. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-11: the frame in a narrow window, and the bottom panel's button

*Area:* interface. *Severity:* low. *Found:* WP8.19's ship, on 27 December 2026, in the shots of the stack's screens.
All are older than WP8.19.

- Below 768 px the expanded tree fills the first screen, and picking a tool changes nothing in sight.
- Between 768 and 960 px the open drawer covers the suite bar and its own button, where WB-104 has the suite bar stay, and it has no visible way to close.
- Laid out as a row, the suite bar still marks the active suite on its left edge, and *Commands* wraps alone to a second row of the title bar.
- At 600 px the *Runs* page rested scrolled by 12 px, with the title bar cut; its cause was not looked for.
- *Show the panel* and *Hide the panel* carry an article (WB-127).

*Recommendation:* start the drawer under the title bar and give it a close button, and fold the tree after a pick below 768 px.

*Carried* (27 December 2026). Deferred to the project's re-plan by the session that carries WP8.19, not by the author, on
the author's delegation, and open to their change. The re-plan holds it next.

**Fixed** by WP0.1201's item 3. The drawer starts under the title bar and beside the suite bar, with *Close* at its head;
a pick below 768 px folds the tree to its head; the suite shown is marked on the lower edge of a bar laid out as a row,
and *Commands* wraps with the count of changes. The 12 px came from the tree, which scrolled its selected row into sight
where the page is what scrolls. The buttons are *Show panel* and *Hide panel*. VER-142 (i) holds each.
