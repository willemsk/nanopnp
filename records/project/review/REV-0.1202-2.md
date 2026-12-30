---
id: REV-0.1202-2
title: After a tool opens several views as tabs, the active view is one that stands behind another
area: workbench
severity: low
status: fixed
ruling: none; found by WP0.1202's item 5, 30 December 2026, on today's workbench at b6d427c
---

# REV-0.1202-2: the active view is not the one in front

At 320 px, with *Overview*, *Setup*, *Sweep* and *Runs* selected in turn in Study, `state().activeView` is *Rungs* while the
tab in front is *Convergence*. The properties then follow a view that nobody sees, and the form of the one in front appears
only once its tab is pressed. `test_ver121_j_a_tab_dragged_in_a_bar_scrolled_sideways_lands_where_it_is_let_go` begins with
that press for this reason.

**Cause, by reading.** `openViews` of `web/src/frame/selecting.ts` opens the first view, the others, and the first again. Each
`workspace.open` calls Lumino's `activateWidget`, whose activate request is posted for later and conflated with one that the
same view already waits on. The first view's request therefore keeps its early place, and the last view's comes after it and
makes that view the active one.

A second gap hides behind it: a view that is active before it is mounted is not asked for its form again once it is, so the
properties stay without it until something else draws them.

*Recommendation:* have `ViewWidget` take no part in the activate request and leave the active view to `workspace.open`, and
tell the properties once a view is mounted, in a chore for the open phase
([WP0.1202](../../plans/standalone/wp0.1202-dockview-trial.md), item 10: Lumino stays, RUL-0.1202-4). Dockview's copy does both.

**Fixed** on 30 December 2026. The workspace's own calls now select a view (`selectWidget`) and set the active one at once,
so they post no activate request that would be answered later. `ViewWidget` still answers that request, because Lumino sends
it for a tab pressed or dropped. A view mounted after it became active now has the properties pane read its form. The drag
test of `web/tests/suites/study.test.ts` no longer begins with a press.
