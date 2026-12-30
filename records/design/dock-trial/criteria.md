# The criteria's walk: WCAG 2.2 A and AA over the Dockview copy

This walks WCAG 2.2's 31 A and 24 AA criteria over the copy of today's workbench whose dock is Dockview (WP0.1202's
D9, for the mark K4; QR-16). The copy is commit `b6d427c5c1a39ba7167a2224ba621029c9523e34` with `dockview.patch`
applied, whose SHA-256 is `8f10a795e3dada6420522bc93ed661daede4106c5bbd9d0c3fc3e5f299774a67`. 43 pass (A 25, AA 18), 3
fail (A 1, AA 2) and 9 are not applicable (A 5, AA 4), so K4 is not met. Today's workbench, on Lumino, passes the
three that fail:

- **1.4.10, four areas side by side.** Dockview lets no area be narrower or lower than 100 px, and the copy leaves
  that limit as it is. At 320 × 256 four areas in a row need 406 px, so the page scrolls sideways, and the separators,
  which can move nothing, are hidden. Three areas in a row fit.
  *To see it:* at 1440 × 900 open four views, giving each one after the first *Split right*, then make the window 320
  × 256. Lumino's page stays 320 px wide, its areas 148, 74, 37 and 37 px.
- **2.5.2, the edge of a tab.** A tab becomes current on the release everywhere but on its border, 1 px at the left,
  the right and the top of a tab 66 × 30 px. There the press brings it to the front, and a release elsewhere leaves it
  there.
  *To see it:* press the outermost pixel of a tab behind another, move off the bar and let go. On Lumino the tab in
  front stays.
- **2.5.7, a separator moved without a drag.** *Grow active area* and *Shrink active area* are the way for a pointer
  that does not drag. Chosen in the *View* menu or in the *Commands* palette, they do nothing. The copy plays a drag
  on the separator, and the menu or the palette, still open, stops the press before it arrives. The arrows on a
  separator work, and so does the command run with no menu open.
  *To see it:* put two views side by side and choose *View*, *Grow active area*: the areas stay 473 and 473 px wide.
  On Lumino they become 409 and 537 px. Lumino does not move them from the palette either, for a cause not found.

Three faults of the copy fail no criterion. Backspace on the only tab of an area closes it and leaves the focus on the
page, where Delete gives it to a tab; the next Tab goes back to the views. A tab narrowed to fit shows one or two
letters, fewer than Lumino's by the width of the close mark, which Lumino does not draw
([REV-0.1202-1](../../project/review/REV-0.1202-1.md)). And at 320 px the shares of narrow areas are changed to fit
the 100 px, and saved so with the next change of the layout.

The walk drove the build in Playwright's Chromium on SwiftShader, at 320 × 256 (1280 × 1024 at 400 %), 720 × 450 (1440
× 900 at 200 %) and 1440 × 900 with and without the criterion's text spacing. Its states were one area of up to eight
tabs, two to five areas side by side and stacked, one area maximised, and a tab bar that scrolls. The page's width,
the areas and the tabs were read at every size, and the bar's keys tried at the two narrow ones. The presses released
elsewhere, the drags of a tab, an area and a separator, Escape during a drag, the menus, the palette and the browser's
accessibility tree were tried at 1440 × 900, and a tab's drag in the scrolled bar at 320 px too. The steps that found
a fault, and most of the others, were then run on Lumino's copy. Numbers named by a mark (K1, K2, K3, K11) are the
trial's own, measured on the same patch over the nine states files. A criterion that the dock does not reach keeps the
verdict of [WP8.19's walk](../audit/wp8.19-criteria.md). No person with a screen reader has tried the build: what a
screen reader would say is read from the accessibility tree alone.

At 320 × 256 axe-core also finds a wide equation that scrolls with no stop of its own (`scrollable-region-focusable`).
It does so on both copies, inside the view and not in the dock, so it is no verdict here.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: axe-core found nothing in 458 runs. Read in the tree, the button that ends each bar is named "Arrange this area", and a tab's close mark is hidden from a screen reader, its key given on the tab by `aria-keyshortcuts`. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.2.2 Captions (Prerecorded) | A | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.2.4 Captions (Live) | AA | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.3.1 Info and Relationships | A | pass | K1: nothing in 458 runs. K11: every tab names its panel and every panel its tab, in the nine states files. The tree at 1440 × 900 gives each area as a region named by its view, with a named tab list, its tabs, the menu's button and the panel shown. Dockview draws the views outside the areas; `aria-owns` puts the panel shown under its area in Chromium's tree, and the panels behind it are in no tree. |
| 1.3.2 Meaningful Sequence | A | pass | The tree of three areas reads each area as its tabs, its menu and then its own view, from the left and from the top. A separator is read before the areas that it parts, not between them. On Lumino two panels are read apart from their tabs. |
| 1.3.3 Sensory Characteristics | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.3.4 Orientation | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.3.5 Identify Input Purpose | AA | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.4.1 Use of Color | A | pass | At 1440 × 900 the current tab differs by a 2 px top edge where the others have 1 px, by its ground and by `aria-selected`, not by the colour of its text alone. The place where a dragged tab lands has a dashed outline. |
| 1.4.2 Audio Control | A | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: 0 of 916 checks failed. Measured in both themes: a tab's label and its close mark 6.97:1 or more, those of the current tab 13.57:1 or more, the menu's glyph 6.97:1 or more. |
| 1.4.4 Resize Text | AA | pass | At 720 × 450 the page is 720 px wide with up to five areas and with eight tabs. A label that does not fit ends in an ellipsis, whole in the tab's tooltip, and the bar scrolls by the arrows, Home and End. |
| 1.4.5 Images of Text | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 1.4.10 Reflow | AA | fail | At 320 × 256 with four areas side by side the page is 406 px wide, each area 97 px, and scrolls sideways; on Lumino it stays 320 px. With one area, two or three side by side, one maximised, three stacked, or a bar of eight tabs it is 320 px wide on Dockview too. |
| 1.4.11 Non-text Contrast | AA | pass | K2: 0 of 916 checks failed. Measured in both themes: the current tab's edge 3.59:1 or more against its bar, 6.27:1 or more in the active area, and the ring of the focus 6.27:1 or more. |
| 1.4.12 Text Spacing | AA | pass | With the criterion's spacing set at 1440 × 900, 720 × 450 and 320 × 256 no tab is cut in height and the page keeps its width. More labels end in an ellipsis, at the least 17 px of the word shown, whole in the tooltip; at least 30 px on Lumino. |
| 1.4.13 Content on Hover or Focus | AA | pass | The dock shows nothing of its own on hover or focus: a tab's and the menu button's tooltips are the browser's own. The mark of where a dragged tab lands goes on Escape. |
| 2.1.1 Keyboard | A | pass | K3: 440 of 440 actions by keys alone. By hand: the arrows, Home and End go along the tabs, Enter and Space show one, Delete closes it, the arrows move a separator by 16 px and with Shift by 64 px, and the area's menu opens on Enter. A view is moved, split off and maximised by commands. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach each of the six regions in both themes. By hand over three areas: 21 stops forward and the same 21 back, then out of the dock at each end; with an area maximised, its own stops and out. |
| 2.1.4 Character Key Shortcuts | A | pass | The dock binds no letter: seven letters, digits and signs typed on a focused tab changed nothing. Its keys act on a tab or a separator that has the focus, and the shortcuts of its commands hold a modifier, as before. |
| 2.2.1 Timing Adjustable | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.2.2 Pause, Stop, Hide | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.4.1 Bypass Blocks | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.4.2 Page Titled | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.4.3 Focus Order | A | pass | Tab goes through each area's tab, menu and view, and the separator between two areas, in the order in which they are laid out. The focus stays with a view and with a tab that a command moves, splits off or maximises, and Escape gives it back to the menu's button. Backspace on an area's only tab leaves it on the page, and the next Tab goes to a tab of the views. |
| 2.4.4 Link Purpose (In Context) | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.4.5 Multiple Ways | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.4.6 Headings and Labels | AA | pass | Read in the tree: each tab and each area is named by its view, each bar "Views in this area", each separator "Resize the areas" and each menu "Arrange this area". Two views of one name are told apart by their place alone, as before. |
| 2.4.7 Focus Visible | AA | pass | K3: the focus has its ring after each of its 440 actions. Looked at: a ring within the tab, and one along both sides of a separator. At 720 × 450 the last tab of a bar that scrolls has the focus with 30 of its 54 px out of sight, on Lumino too. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focused control lies on top after each of its 440 actions. By hand no separator lies over the open menu of an area, and a tab reached by Home or an arrow in a bar that scrolls is whole. |
| 2.5.1 Pointer Gestures | A | pass | Each drag of a tab, an area or a separator counts by where it ends, and none needs a path or a second finger. |
| 2.5.2 Pointer Cancellation | A | fail | A press on the outermost pixel at the left, right or top of a tab brings it to the front at once, and a release elsewhere does not undo it. Inside that border the tab in front changes on the release alone, a press moved off changes nothing, a close mark pressed and left closes nothing, and Escape during a drag puts the tab or the area back. |
| 2.5.3 Label in Name | A | pass | K1: axe-core's `label-content-name-mismatch` found nothing in 458 runs. Each tab's name in the tree is the text that it shows. |
| 2.5.4 Motion Actuation | A | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 2.5.7 Dragging Movements | AA | fail | *Grow active area* and *Shrink active area*, chosen in the *View* menu or in the palette, leave the areas as they were, so a pointer has no way but the drag to move a separator; on Lumino the menu's work. A tab's drag has its other ways: the area's menu splits it off, and *Split right* and *Move view to next area* pressed in the palette made the first of three tabs the last. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: 0 of 916 checks failed. A tab is 30 px high and 54 px wide or more, the menu's button 24 × 24 px and its entries 28 px high. The close mark, 13.5 × 13.5 px within its tab, passes by its equivalent: *Close view*, in the *View* menu and the palette, closes the same view. |
| 3.1.1 Language of Page | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.1.2 Language of Parts | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.2.1 On Focus | A | pass | A focused tab is not brought to the front. Its view becomes the active one, whose section the properties show, as on Lumino. A focused separator changes nothing. |
| 3.2.2 On Input | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.2.3 Consistent Navigation | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.2.4 Consistent Identification | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.2.6 Consistent Help | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.1 Error Identification | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.2 Labels or Instructions | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.3 Error Suggestion | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.7 Redundant Entry | A | pass | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | Not reached by the dock; [WP8.19's walk](../audit/wp8.19-criteria.md). |
| 4.1.2 Name, Role, Value | A | pass | K1: axe-core found nothing in 458 runs, nor in nine more of three areas, one maximised and a bar of eight tabs at the three sizes, the equation above aside. K11: each separator has its name, its orientation and its value, which moves with it; the menu's button states whether it is open. |
| 4.1.3 Status Messages | AA | pass | Read in the page: a view opened or closed and an area maximised or restored are said in a `status` of Dockview's, "Plot maximised", and the focus stays on the tab of an area maximised. Lumino says none of these. |
