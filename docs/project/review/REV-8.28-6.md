---
id: REV-8.28-6
title: The first press in a view moves a narrow page, so a drag begun there is lost
area: interface
severity: low
status: fixed
ruling: none; owned by Phase 8, for WP8.16's audit; fixed by WP8.16
---

# REV-8.28-6: the first press in a view moves a narrow page, so a drag begun there is lost

*Area:* interface. *Severity:* low. *Found:* WP8.28's review of part 2
([the report](../../code_reviews/wp8.28-3.md)), in older code.

At 320 px, where the frame stacks, the first press in a view makes it the active view, and the properties pane then
adds the *Active view* section above it (`ViewForm`, `web/src/frame/Properties.tsx`). The page moves some 600 px under
the pointer, so a drag begun in the view, such as of a table's column edge, is lost.

*Recommendation:* hold the view's place when the section appears, or put the section below the view in the stacked frame. Taken by the main session under the author's delegation of 22 December 2026.

**Fixed** by WP8.16 (item 15). In the stacked frame, a press in a view that adds the *Active view* section above it, or
takes it away, scrolls the page by as much, so that the view keeps its place under the pointer (WB-73; VER-125 (l)).
