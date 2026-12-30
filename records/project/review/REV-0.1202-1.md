---
id: REV-0.1202-1
title: No tab in the view area draws its close mark, so a view is closed only by a key, a command or a menu
area: workbench
severity: low
status: fixed
ruling: RUL-p1225-1; found by WP0.1202's item 5, 30 December 2026, on today's workbench at b6d427c
---

# REV-0.1202-1: the tabs' close mark is never drawn

A tab in the view area shows its label and nothing after it. `web/src/host.css` styles a cross for it, and
`web/src/platform/dock.ts` means to hide that cross from a screen reader alone. Read in the page on 30 December 2026, a tab
holds `.lm-TabBar-tabIcon` and `.lm-TabBar-tabLabel` and no `.lm-TabBar-tabCloseIcon`.

**Cause.** `TabRenderer.renderCloseIcon` returns `{ ...icon, attrs: … }`. The copy is a plain object and no longer Lumino's
`VirtualElement`, so its virtual DOM leaves it out, by reading; no fix was tried. Lumino's `h.div` with the attribute among
its own would keep the class. K11 counts the close controls that are good against those that stand, so none at all passes.

A pointer still closes a view through the *Commands* palette, and the other views of an area through its menu.

*Recommendation:* draw the mark with `h.div`, in a chore for the open phase
([WP0.1202](../../plans/standalone/wp0.1202-dockview-trial.md), item 10: Lumino stays, RUL-0.1202-4). Dockview's copy draws it.

**Fixed** on 30 December 2026, in pull request 1225. The mark is the element Lumino makes, given `aria-hidden` in place, so
no dependency is added for `h.div`. It is a 24 px target, and only the tab in front draws it (RUL-p1225-1), with a least
width of 7 em.
