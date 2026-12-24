---
id: REV-8.16-3
title: Lumino misplaces a tab dragged in a scrolled tab bar; the patch file and the pull request to it are to be drafted
area: interface
severity: low
status: open
ruling: RUL-8.16-15; owned by a later chore
---

# REV-8.16-3: the patch file and the pull request to Lumino for a drag in a scrolled tab bar

*Area:* interface. *Severity:* low. *Found:* WP8.28's review ([finding 3](../../code_reviews/wp8.28-3.md)), and again by
WP8.16's walk of the audit's ledger (line 3-7).

The author ruled that the workbench keeps its own repair for now, as a named exception to RUL-P8.4-12, and that a later
chore drafts a patch file and a pull request to Lumino (RUL-8.16-15). This item holds what that chore needs. Nothing has
been sent to Lumino.

**The fault, and its steps.** A Lumino `DockPanel` or `TabBar` whose tabs are wider than the bar, with a style that lets
the bar's content scroll (`overflow-x: auto` on `.lm-TabBar-content`):

1. Scroll the bar to its end.
2. Press the last tab and drag it a few pixels to the left, less than half its neighbour's width.
3. Let it go. It lands several places to the left, where it should have stayed the last. Its neighbours move aside from
   the first move, and the dragged tab jumps left, held within the bar's width as if nothing were scrolled.

**The package.** `@lumino/widgets` 2.11.0, pinned in `web/package.json`, from the repository `jupyterlab/lumino`. Its
licence is BSD-3-Clause, so a patch kept as a file is allowed under CON-09.

**Where its source goes wrong.** `packages/widgets/src/tabbar.ts`, installed as
`web/node_modules/@lumino/widgets/src/tabbar.ts`. Two origins are mixed:

- `_evtPointerMove` sets `data.tabPos = data.tab.offsetLeft` as the drag begins, and `Private.snapTabLayout` sets each
  `pos: node.offsetLeft`. Both count from the start of the content, whatever is scrolled.
- `Private.layoutTabs` counts the pointer as `event.clientX - data.contentRect.left`, from the edge in sight, and
  compares it with those places. `finalizeTabPosition` and the limits `clientSize - (data.tabPos + data.tabSize)` mix the
  two in the same way.

The vertical orientation has the same fault with `offsetTop`, `clientY` and `scrollTop`, by the source; it was not run.

**The change to propose.** Count every place from the edge in sight, by taking the content's scroll as the drag begins:

- in `_evtPointerMove`, `data.tabPos = data.tab.offsetLeft - this.contentNode.scrollLeft`, and
  `data.tab.offsetTop - this.contentNode.scrollTop` where the bar is vertical;
- in `Private.snapTabLayout`, take the scroll as a further argument and subtract it from each `pos`.

With no scroll both are zero, so nothing changes for a bar that does not scroll. A bar that scrolls while a tab is
dragged stays outside this change. The pull request needs a test of its own beside Lumino's of `TabBar`, with a bar
narrower than its tabs, scrolled, in both orientations. Look first for an open issue or pull request on it, which this
package did not do.

**Our code and test.** `PressedTabBar.handleEvent` in `web/src/platform/dock.ts`, the branch `pointermove`: it reads
`_dragData` before and after Lumino's handler, and on the move that begins the drag takes the scroll from `tabPos` and
from each `tabLayout[i].pos`, then lets Lumino lay the tabs out again. It covers the horizontal bar alone, the only one
the workbench has. VER-121 (j) holds it, by
`test_ver121_j_a_tab_dragged_in_a_bar_scrolled_sideways_lands_where_it_is_let_go` in `web/tests/suites/study.test.ts`.

**The rule for a patch** (RUL-P8.2-9): a gap in a dependency is closed through its own options first, and else by a
contribution upstream or a small patch that the project keeps as a file and sends upstream. A file under the LGPL or the
MPL stays unmodified, which this one is not.

*Recommendation:* in one chore, write the change as a patch file against the pinned version, apply it where `just web`
installs the packages, take the branch `pointermove` and the interface `TabDrag` out of `dock.ts` with VER-121 (j) still
passing, and draft the pull request's text for the author to send. Once a release of Lumino holds the change, delete the
patch file and raise the pin.
