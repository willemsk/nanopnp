---
id: REV-8.16-1
title: A press in a view that kept the focus does not make it the active view again
area: interface
severity: low
status: fixed
ruling: WP8.16's item 23
---

# REV-8.16-1: a press in a view that kept the focus does not make it the active view again

*Area:* interface. *Severity:* low. *Found:* WP8.16's item 15, in older code, while its component test was written.

With two views side by side, a press in the first gives it the focus and makes it the active view. A press on the
second one's tab makes that view active but leaves the focus in the first, where the second view's content takes no
focus. A second press in the first view then moves no focus, so nothing makes it active again: `workspace.ts` calls
`setActive` on `focusin` alone. The properties pane and the keys that act on the active view stay with the second
view until the focus moves. Traced in `web/tests/frame/layout.test.ts` with a view of plain text; no view that a suite
opens was tried.

*Recommendation:* call `setActive` on a press in a view too, beside the dock's `focusin` in
`web/src/platform/workspace.ts`, with a component test of the two presses.

**Fixed in WP8.16, item 23.** `workspace.ts` makes a view active on a press in it too; VER-102 (q) in
`web/tests/frame/layout.test.ts` presses the view, the other's tab and the view again.
