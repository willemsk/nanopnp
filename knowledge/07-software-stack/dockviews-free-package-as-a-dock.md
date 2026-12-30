---
type: Library Behaviour
title: Dockview's free package as a dock (WP0.1202)
description: What Dockview 8.11.1's free package gives a dock of tabs and split areas, what WCAG 2.2 and the workbench ask that it leaves to the project, and which of its options change that.
tags:
- software
- library-behaviour
- gui
sources:
- id: report
  resource: records/design/dock-trial/report.md
  title: "The trial of Dockview in Lumino's place: the report"
- id: walk
  resource: records/design/dock-trial/criteria.md
  title: "The criteria's walk: WCAG 2.2 A and AA over the Dockview copy"
- id: plan
  resource: records/plans/standalone/wp0.1202-dockview-trial.md
  title: "WP0.1202, the trial of Dockview in Lumino's place"
generated:
  by: claude-code/2.1.358
  at: '2026-12-30T00:00:00Z'
---

## Dockview's free package as a dock (WP0.1202)

The workbench's dock is Lumino's (ADR-004; RSK-20). WP0.1202 put `dockview-core` 8.11.1 under a copy of the workbench, with
no changed file and without the paid `dockview-enterprise`, and drove it in Chromium. The comparison with Lumino is in the
trial's report.[^report] This note holds what Dockview itself does.

**What it gives.** Tabs have their role, `aria-selected` and a roving stop, and answer the arrows, Home, End, Enter, Space,
Delete and Backspace. `maximizeGroup` is in the free package, and `toJSON` holds the whole arrangement while an area is
maximised.[^plan] [verified]

**What it leaves to the project:**

- **A tab is current on the press,** where WCAG 2.5.2 wants the release. Dockview passes over a `pointerdown` whose default is
  prevented, and with `dndStrategy: "pointer"` a drag still starts from it. The tab's own element can therefore prevent it
  and activate on `click`, but the tab's 1 px border lies outside that element and still acts on the press.[^walk] [verified]
- **A separator is a bare `div.dv-sash`:** it has no role, name, value, focus or key, and no option or renderer adds them.
  The project has to find it by its class, and can move it only by playing the pointer's drag on it, because `setSize` takes
  the room from the split's last area and not from the neighbour.[^plan] An open menu or palette of React Aria stops that
  played press, so a command chosen there moves nothing (2.5.7).[^walk] [verified]
- **The separators come before the areas in the document,** so Tab does not follow the areas as they are laid out
  (2.4.3).[^plan] [verified]
- **The default tab holds a `role="button"` inside the tab.** `createTabComponent` replaces it.[^plan] [verified]
- **Escape does not end a tab's drag.** A played `pointercancel` does.[^plan] [verified]

**Which options matter:**

- **`defaultRenderer`.** `"onlyWhenVisible"` takes the element of a hidden view out of the page, so its scroll position and
  the focus inside it are lost, and its canvas leaves the page with it. `"always"` keeps it, but draws every view outside the
  element that has the role `tabpanel`, so the project has to tie each view to its tab (`aria-controls`, `aria-owns`) for a
  screen reader.[^plan] [verified]
- **The least size of an area** is 100 px each way unless it is lowered. At 320 px, four areas side by side then make the page
  406 px wide (1.4.10), and an arrangement saved there holds the shares as changed to fit.[^walk] [verified]
- **`disableFloatingGroups`:** without it a press with Shift opens a floating area.[^plan] [verified]

**Sizes are whole pixels.** Shares written through `fromJSON` come back from `toJSON` within 0.001, and not
exactly.[^report] [verified]

**The paid package.** Docking and moving between areas by the keyboard ship in `dockview-enterprise` alone since 8.0, of
August 2026. In the free package the option `keyboardNavigation` only logs an error.[^plan] [verified]

[^report]: `records/design/dock-trial/report.md`, *The marks* and *The upkeep facts*.
[^walk]: `records/design/dock-trial/criteria.md`, its introduction.
[^plan]: `records/plans/standalone/wp0.1202-dockview-trial.md`, *Grounding* and the Outcomes of items 4, 5 and 7.
    The played `pointercancel` is `dropOnEscape` of `spikes/wp0.1202/dockview.patch`, at the commit that the report names.
