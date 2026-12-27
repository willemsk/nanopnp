---
id: REV-8.22-2
title: A box typed in may keep Ctrl+Z after its value is committed
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 32, as recommended
---

# REV-8.22-2: A box typed in may keep Ctrl+Z after its value is committed

*Area:* interface. *Severity:* low. *Found:* WP8.22's package review, finding 7
([the report](../../code_reviews/wp8.22-2.md)).

`listen` in `web/src/platform/commands.ts` leaves Ctrl+Z to the box typed in since it took the focus. If Enter commits
the box's value and the form then rewrites the box's text, the browser's own undo has nothing left and the chord may do
nothing. The doubt holds only where a commit rewrites the box's text, which the review could not drive without a
browser.

*Recommendation:* forget the typed-in box once a write commits its value, and amend D5, ADR-004's *Plugins* and
VER-102 (t) together.

*Fixed:* WP8.19's item 32. A component test showed that the chord undid the box's text and no edit. The box is now
forgotten once a write takes its value, unless more was typed there meanwhile; a refused value keeps the chord.
