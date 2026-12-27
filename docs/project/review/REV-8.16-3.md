---
id: REV-8.16-3
title: Lumino misplaces a tab dragged in a scrolled tab bar; the patch file and the pull request to it are to be drafted
area: interface
severity: low
status: fixed
ruling: RUL-8.16-15; WP8.19's item 29, as recommended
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

*Fixed:* WP8.19's item 29. The change is `web/patches/@lumino+widgets+2.11.0.patch`, which each `npm ci` applies and each
build checks, and `dock.ts` has lost its repair. VER-121 (j) passes on the patch alone and fails without it.

## The pull request's text

For the author to send to `jupyterlab/lumino`. Nothing has been sent. A search of that repository's issues and pull
requests for "tab scroll drag", "offsetLeft" and "TabBar scroll" on 27 December 2026 found two closed pull requests, 297
(*Implement tab scrolling on tabbar*) and 319 (*Lumino 2 - meta PR*), and none on this fault by its title. Neither they
nor the repository's present source were read, so look first whether `tabbar.ts` still reads as below.

**Title:** Fix the drag of a tab in a scrolled `TabBar`

**Body:**

> When the content node of a `TabBar` is scrolled, a dragged tab lands in the wrong place.
>
> To reproduce it with a `TabBar` or a `DockPanel` whose tabs are wider than the bar:
>
> 1. Style the bar with `.lm-TabBar-content { overflow-x: auto; }` and scroll it to its end.
> 2. Press the last tab and drag it a few pixels to the left, less than half its neighbour's width.
> 3. Release it.
>
> The tab lands several places to the left, although it should stay the last. The other tabs also move aside from the
> first `pointermove`.
>
> **Cause.** The drag mixes two origins. `tabPos` and each `tabLayout[i].pos` come from `offsetLeft`, which counts from
> the start of the content whatever is scrolled. `layoutTabs` counts the pointer from `contentRect.left`, the edge in
> sight, and compares the two. A vertical bar has the same fault with `offsetTop`.
>
> **Change.** As the drag begins, the content node's scroll is subtracted from every position, so that all of them count
> from the edge in sight. Without a scroll it is zero, and nothing changes. A bar that scrolls during a drag is not
> covered.
>
> We have used this change on 2.11.0 with a horizontal bar. The vertical case follows from the source.

**The change to `packages/widgets/src/tabbar.ts`:**

```diff
       let tabRect = data.tab.getBoundingClientRect();
+      let scroll =
+        this._orientation === 'horizontal'
+          ? this.contentNode.scrollLeft
+          : this.contentNode.scrollTop;
       if (this._orientation === 'horizontal') {
-        data.tabPos = data.tab.offsetLeft;
+        data.tabPos = data.tab.offsetLeft - scroll;
@@
-        data.tabPos = data.tab.offsetTop;
+        data.tabPos = data.tab.offsetTop - scroll;
@@
-      data.tabLayout = Private.snapTabLayout(tabs, this._orientation);
+      data.tabLayout = Private.snapTabLayout(tabs, this._orientation, scroll);
@@
   export function snapTabLayout(
     tabs: HTMLCollection,
-    orientation: TabBar.Orientation
+    orientation: TabBar.Orientation,
+    scroll: number
   ): ITabLayout[] {
@@
-          pos: node.offsetLeft,
+          pos: node.offsetLeft - scroll,
@@
-          pos: node.offsetTop,
+          pos: node.offsetTop - scroll,
```

**The test it needs,** beside Lumino's own of `TabBar`: a bar narrower than its tabs, scrolled to its end, in both
orientations. The last tab, dragged by 15 % of its neighbour's width, stays the last; dragged by the whole width, it
changes places with its neighbour.
