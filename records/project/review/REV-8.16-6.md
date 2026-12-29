---
id: REV-8.16-6
title: A number typed in a tool's form may be lost when a key brings another item's view forward
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 30, as recommended
---

# REV-8.16-6: a number typed in a tool's form and not sent

*Area:* interface. *Severity:* low. *Found:* the review of WP8.16's part 4 ([the report](../../code_reviews/wp8.16-5.md),
*Left to the author*), in older code, which was read and not run.

A box sends what was typed in it as it loses the focus. A tool's form goes with its item, so where a key brings a view of
another item forward while a box of that form holds a number that was not sent, the box may go with its text. A press
sends the number first, and since that review a change of the active view takes the focus from a view's form
(`web/src/platform/workspace.ts:setActive`), but not from a tool's.

*Recommendation:* first try the case in a component test. If the number is lost, have `setActive` take the focus from the
whole properties pane where the item changes.

*Fixed:* WP8.19's item 30. A component test beside VER-102 (q)'s showed the number lost. Where the item changes, `setActive`
now takes the focus from the whole pane before the form goes, so the box sends its number, and gives the focus back.
