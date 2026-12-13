---
id: REV-8.04-5
title: Reset and Reset the layout write at once, though the settings say they ask first (WCAG 2.2 3.3.4)
area: interface
severity: medium
status: fixed
ruling: 'none; found by K4''s walk of WP8.04''s frame (item 12), at 1e38b4c; fixed in WP8.04 (item 12) at 3d9b802: a value''s Reset and Reset the layout ask first, Cancel focused, unless the setting `confirm` is off; Quit follows it too'
---

# REV-8.04-5: Reset and Reset the layout write at once, though the settings say they ask first

Found by K4's walk of the frame ([the walk](../../design/audit/wp8.04-criteria.md), row 3.3.4). WCAG 2.2 3.3.4 asks that
an action that modifies or deletes user-controllable data in storage be reversible, checked or confirmed. The frame
writes the project on disk: a value's *Reset* in the changed values' list and table (`BottomPanel.tsx:240-246,301-307`,
`store.write("reset")`) and in the form (`Form.tsx:122-126`, `field.reset`) drops the value the user set at once, and
*Reset the layout* (`commands.ts`, `workspace:reset-layout`) closes every view and writes the workspace. Nothing undoes
either. The settings list *Ask before resetting or quitting*, "Reset, Reset layout and Quit ask first", on by default
(`src/nanopnp/gui/web/settings.py`, `confirm`), and today's workbench honours it (`gui/web/frame.py`'s `ask_reset` and
`layout-reset`); the rebuilt frame reads it nowhere, so only *Quit* asks (`Dialogs.tsx:321-347`). Import, a new project
and Export pass the criterion: each is a dialog the user fills and confirms.

*Recommendation:* honour `confirm` in the frame: an `alertdialog` like Quit's before a value's *Reset* ("Reset
Reservoir radius to 250 nm?") and before *Reset the layout*, with Cancel focused, skipped where the setting is off. About
40 lines in `Dialogs.tsx` and the store; more than a small edit, so left to the package's author.
