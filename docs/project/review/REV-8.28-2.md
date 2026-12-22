---
id: REV-8.28-2
title: The shared views' state cut-table is never measured, its second split refused
area: interface
severity: low
status: open
ruling: none; owned by Phase 8, for the next package that changes the shared views' states
---

# REV-8.28-2: the kit cannot set up `cut-table`

*Area:* interface. *Severity:* low. *Found:* WP8.28's measures over every states file (item 17), in older code: the kit's
states of the shared views, `.claude/scripts/gui/gallery/views.states.json`.

`kit.cjs` runs the macro `map-and-cut` for the state `map-and-cut` and again, on the same server, for `cut-table`. The
second time `workspace:split-right` is refused, "the command workspace:split-right does not apply now", in both
themes, so K1, K2 and `cut` hold no result for a cut's table and the kit counts the state as failed. The front end as it
stood before item 17 (`5d57e4c0`) fails the same way over these two states. The cause was not looked for; no screen a
user sees is known to be at fault, and VER-103 (f) covers the cut's table itself.

*Recommendation:* find what the first state leaves in the layout that *Reset layout* does not take back, or give
`cut-table` a server of its own, as Study's states that write have.
