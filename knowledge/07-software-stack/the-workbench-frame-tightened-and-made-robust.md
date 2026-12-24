---
type: Library Behaviour
title: The workbench's frame tightened and made robust (WP8.20)
description: What React Aria Components 1.23.0, Lumino 2.11.0, the browser's EventSource and Playwright did as WP8.20 tightened the rebuilt workbench's frame, and how its server keeps a queue per project and reads once a write.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.20-plan
  resource: docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md
  title: WP8.20 plan, D1 to D13, and the Outcomes of items 5 to 11
- id: wp8.20-measures
  resource: docs/design/audit/wp8.20.json
  title: The record of WP8.20's measures, K1 to K3, K11 and criterion 15's view area
- id: wp8.20-walk
  resource: docs/design/audit/wp8.20-criteria.md
  title: K4's walk of the frame tightened against WCAG 2.2 A and AA
verified:
- by: process:tests/tier1/sweep/test_variables.py::test_ver110_c_a_number_typed_with_its_unit_is_read_exactly_in_its_fields_unit
  at: '2026-12-14T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_frame_side.py::test_ver110_d_a_thread_adding_entries_while_the_queue_ticks_raises_nothing
  at: '2026-12-14T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_frame_side.py::test_ver110_e_one_write_walks_the_problems_once_and_lists_the_changes_once
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/frame/test_gui_frame_layout.py::test_ver102_q_at_900_the_drawer_holds_the_tree_and_properties_over_the_views
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/frame/test_gui_frame_robust.py::test_ver102_r_a_cut_stream_is_said_and_once_it_reopens_each_topic_is_read_again
  at: '2026-12-14T00:00:00Z'
- by: process:tests/gui/frame/test_gui_frame_robust.py::test_ver102_r_the_log_finds_a_typed_word_and_copies_the_lines_shown
  at: '2026-12-14T00:00:00Z'
generated:
  by: claude-code/0.9.0-alpha.9
  at: '2026-12-14T00:00:00Z'
---

## The workbench's frame tightened and made robust (WP8.20)

WP8.20 rebuilt the frame's chrome around Wireframe A (WB-103) and made its talk with the server robust
([The workbench's frame against WCAG 2.2](the-workbench-frame-against-wcag-and-in-the-background.md) holds WP8.04's
frame). The libraries it rests on, React Aria Components 1.23.0, Lumino 2.11.0 and the browser's `EventSource`, did
the following by default, and the frame carries a repair for each.[^plan] [verified]

### What the libraries do by default

- **React Aria's `Button` drops `aria-keyshortcuts`.** Its `filterDOMProps` passes `aria-label` and its kin alone,
  so the suite bar writes each button's chord on the element in a layout effect (`ActivityBar.tsx`). [verified]
- **React Aria's `NumberField` refuses `e` and takes no unit.** A number box is a `TextField` with
  `inputMode="decimal"` that sends the text typed; the library reads it with `io/variables.py:typed_number`, pint
  over exact fractions, in the field's unit, so `"100 mM"` on a path in M is 1/10 exactly.
  [tested: test_ver110_c_a_number_typed_with_its_unit_is_read_exactly_in_its_fields_unit]
- **React Aria's `Tree` keeps Escape to clear its selection** (`escapeKeyBehavior`'s default), so Escape from the
  selected row of the tree inside a `Modal` left the drawer open. The tree sets it to `none`, as the frame never
  empties the selection there. A drawer's grid names its areas, or both panes, each with its own `grid-area`, fall
  into one implicit cell. [tested: test_ver102_q_at_900_the_drawer_holds_the_tree_and_properties_over_the_views]
- **Chromium lays boxes out in 1/64 px.** Two boxes' float edges from `getBoundingClientRect` differ below that
  unit, so a test that compares edges rounds them to it. [verified]
- **React Aria's `Virtualizer` over a `ListBox` cannot hold a button.** A log line holding a notice's link is a
  `GridList` row instead; with `estimatedRowSize` and `shouldObserveItemSize` a wrapped line is measured as drawn, so
  a long line is never cut. [tested: test_ver102_r_the_log_finds_a_typed_word_and_copies_the_lines_shown]
- **React Aria returns the focus to the element that opened a dialog,** and where that element is gone, a menu's
  item after the menu closed, the focus falls to the page's body (WCAG 2.2 2.4.3). The frame moves it to the menu's
  button, and after a rename or a deletion to the tree; *Focus*, a pane's fold and *Clear finished* likewise move it
  to a control that remains.[^walk] [verified]
- **Lumino's pressed tab, repaired without its internals.** WP8.04's repair read `TabBar.prototype`'s
  `currentIndex` descriptor and the private `_dragData`. A `TabBar` subclass, given through `DockPanel`'s `renderer`
  option, now reads and writes `currentIndex` through `super` and holds a change only while Lumino handles the
  `pointerdown`; Escape drops the held change, and so does `releaseMouse`, which the dock calls when a tab is dragged
  out of its bar (RUL-P8.2-9).[^plan] [verified]
- **Lumino's drag in a scrolled tab bar, repaired with one private member.** `TabBar` measures each tab's place by
  `offsetLeft`, from the start of the bar's content, and the pointer from the bar's edge in sight, so in a bar scrolled
  sideways a dragged tab jumps over its neighbours by the width scrolled. No option of Lumino 2.11.0 changes this, so
  since WP8.28 the same subclass reads the private `_dragData` as a drag begins and takes the scroll from its `tabPos`
  and from each `tabLayout[i].pos`. It is the one private member of Lumino that the frame touches, a named exception to
  the rule that it touches none (RUL-P8.4-12, RUL-8.16-15); the change to propose to Lumino is in REV-8.16-3.
  [tested: test_ver121_j_a_tab_dragged_in_a_bar_scrolled_sideways_lands_where_it_is_let_go]
- **React Aria announces a waiting button through a node that outlives it.** A button with `isPending` is said through a
  node in `[data-live-announcer]` that has the role `img`, points at the button by `aria-labelledby` and stays for 7 s;
  the first one is made 100 ms late. Where the action takes the button off the page, as *Create* in a dialog does, the
  node names nothing, and axe-core reports `role-img-alt` or not by whether it reads the page within those 7 s. The
  frame's `PendingButton` takes the node away with its button.
  [tested: test_ver102_r_a_button_that_leaves_with_its_dialog_leaves_no_announcement_that_names_nothing]
- **A focus that scrolls an area is a frame ahead of its `scroll` event.** Tab pressed in that frame still meets what the
  event would have hidden, so a control that shows only while something lies past an edge reads the edge at the focus
  itself. [tested: test_ver103_aa_a_tab_through_the_heads_leaves_the_table_and_meets_none_twice]
- **An `EventSource` reconnects only where its response ends.** It opens again after its `retry:` time, but one
  refused by an HTTP status closes (`readyState` 2) and stays closed. The page opens a closed source again after
  1 s, shows a notice until it opens, and then runs each topic's listeners once, since no topic was heard meanwhile.
  Playwright's `page.route` sees only requests made after it is set, so a test routes `**/api/events` before
  `page.goto`. [tested: test_ver102_r_a_cut_stream_is_said_and_once_it_reopens_each_topic_is_read_again]

### The server's queue and reads

The server keeps a queue per project (`gui/workbench/opened.py:Opened.queues`), each ticked by the pump, each
queue's limit what the others' running entries leave of *Solves at once*. One re-entrant lock,
`gui/web/queue.py:LOCK`, is taken by the queue's every change and by `builds.py`'s polls and refusals, as the pump
ticks on the server's loop while writes add entries from the thread pool (REV-8.07-2).
[tested: test_ver110_d_a_thread_adding_entries_while_the_queue_ticks_raises_nothing]

The frame's reads `project`, `problems` and `changes` share one walk of the problems and one listing of the changes,
kept by `FrameSide` under a key of the count of published events, the project's root and the stamps (name,
`st_mtime_ns`, size) of the project file and its item files, so an edit walks once whichever read comes first.
[tested: test_ver110_e_one_write_walks_the_problems_once_and_lists_the_changes_once] A write's answer names the
topics it changed, and the page reads the tool's form again only where none of them is the tool's own, so a write is
followed by one read.[^plan] [verified]

[^plan]: `docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md`, the Grounding of D1, D5, D6, D8 to D10
    and the Outcomes of items 5 to 11.
[^walk]: `docs/design/audit/wp8.20-criteria.md`, the seven faults fixed at `5cfee43`.
