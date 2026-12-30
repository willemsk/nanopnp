---
id: REV-0.1202-3
title: Closing, moving or splitting off a view by its focused tab leaves the keyboard focus on the page
area: workbench
severity: low
status: fixed
ruling: none; found by WP0.1202's item 8, 30 December 2026, on today's workbench at b6d427c
---

# REV-0.1202-3: the focus leaves a tab whose view closes or moves

With the focus on a tab in the view area, two actions leave it on the page's `body`, so the next key acts on nothing:

- *Delete*, where the area holds other tabs. Where the tab is its area's only one, the focus goes to a tab of the first area.
- A command that moves the view, splits it off or maximises its area, such as *Split down*.

*Delete* and *Split down* were each run twice, by the walk of the criteria and by the build's own script; the move and the
maximising by the walk alone. No cause was looked for. [WP8.19's walk](../../design/audit/wp8.19-criteria.md) passes 2.4.3 for
this workbench, and nothing here changes that verdict: the next Tab goes back into the page.

*Recommendation:* give the focus to the tab that is current after the action, in a chore for the open phase
([WP0.1202](../../plans/standalone/wp0.1202-dockview-trial.md), item 10: Lumino stays).

**Fixed** on 30 December 2026. `keepingFocus` of `web/src/platform/dock.ts` focuses the current tab after a view is closed,
moved, split off or maximised where the focus was on the view or its area's tabs, and after the palette has given the focus
back to a tab that the change replaced. *Delete* on a tab, the close mark, *Close view* and *Close other views* all close a
view through `ViewWidget.onCloseRequest`, which keeps the focus in the same way.
