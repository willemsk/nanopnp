---
id: REV-8.04-3
title: A press on a dock tab, a bottom panel tab or a tree row acts before the release (WCAG 2.2 2.5.2)
area: interface
severity: medium
status: fixed
ruling: 'none; found by K4''s walk of WP8.04''s frame (item 12), at 1e38b4c; fixed in WP8.04 (item 12) at 3d9b802: a dock tab becomes current on a release over it, the trial''s fifth repair, and the bottom panel''s tabs and the tree''s rows select on the release'
---

# REV-8.04-3: A press acts before the release on the dock's tabs, the bottom panel's tabs and the project tree

Found by K4's walk of the frame ([the walk](../../design/audit/wp8.04-criteria.md), row 2.5.2). WCAG 2.2 2.5.2 asks that
a single-pointer function complete on the up-event, or be aborted or undone, unless the down-event is essential. Walked
with Playwright at 1440 × 900 on the `charged-tube` fixture:

1. **The dock's tabs.** Lumino 2.11.0's `TabBar._evtPointerDown` sets `currentIndex` and emits
   `tabActivateRequested` on the press. During a press on the map's tab it read `aria-selected="true"` and its panel
   showed, before any release; a drag away from it then tore the tab into an area of its own. The trial held this as
   its fifth repair, a tab bar that holds the press's change until a release over the pressed tab
   (`spikes/wp8.01/host/src/platform/dock-a11y.ts:40-82` at `2da6e04`), which the rebuilt `dock.ts` does not carry
   (WP8.03's D7 left the repairs to the frame).
2. **The bottom panel's tabs.** React Aria's `Tab` selects on the mouse's press (`useSelectableItem`, no
   `shouldSelectOnPressUp` on `Tab`): during a press on *Log* it was selected and its panel shown, and a release 200 px
   above left it so.
3. **The project tree.** React Aria's `Tree` selects a row on the mouse's press, and the rail opens the item on the
   selection (`Rail.tsx`'s `onSelectionChange`: `state.select`, `workspace.showItem`, the server's `open-item`). During a
   press on *Physics models › charged-tube* it was selected; after a release 600 px away it read "open".

The menus' triggers open on the press too, as React Aria's do; an item runs on its release, so the walk counts no
fault there.

*Recommendation:* port the trial's fifth repair into `dock.ts` (about 50 lines); give the rail an action on the
release (`onAction`, with selection kept to the keys and the tree's mark), and wrap the bottom panel's tabs so that a
pointer selects on `onPress`. Whether React Aria's select-on-press for a tree or a tab list is a down-event the frame must
undo is the author's to rule if the second and third are not built; the first the trial already ruled a fault.
