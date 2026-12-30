---
id: REV-0.1202-4
title: Grow active area and Shrink active area do nothing from the Commands palette
area: workbench
severity: low
status: fixed
ruling: none; found by WP0.1202's item 8, 30 December 2026, on today's workbench at b6d427c
---

# REV-0.1202-4: the palette does not move a separator

With two views side by side, *Grow active area* and *Shrink active area* chosen in the *Commands* palette leave the areas at 473
and 473 px, and nothing says why. The same commands chosen in the *View* menu, or run with nothing open, give 409 and 537 px,
or 537 and 409. A pointer that cannot drag therefore still has a way (WCAG 2.5.7), through the menu.

No cause was found. On Dockview's copy both the menu and the palette fail, because an open overlay of React Aria's stops the
press that the copy plays on the separator; whether the palette stops Lumino's in the same way was not tried.

*Recommendation:* find the cause and move the separator from the palette too, in a chore for the open phase
([WP0.1202](../../plans/standalone/wp0.1202-dockview-trial.md), item 10: Lumino stays).

**Fixed** on 30 December 2026. The cause: closing the palette redraws the frame, which reads the dock's rows and area count
through Lumino's `saveLayout` before Lumino's update has laid the move out, and that read puts the sizes from before back.
`Dock.moveHandle` now lays the move out at once.
