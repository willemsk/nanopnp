---
id: REV-8.28-2
title: The shared views' state cut-table is never measured, its second split refused
area: interface
severity: low
status: fixed
ruling: none; no longer shown at WP8.19's item 43 (D10)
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

*Closed:* WP8.19's item 43, 27 December 2026, with no change of its own. The kit's run of `k1`, `k2`, `cut` and `words`
over the whole of `views.states.json` measures `cut-table` in both themes with no failure (21 states; K1 42 runs, K2 and
`cut` 84 each, none failing), and four runs of `map-and-cut` and `cut-table` alone pass too. The refusal does not show
with the front end and the server of `4dd6cbf` (before this package) or of `c69d7f1` (25 December 2026) either, so a
change between WP8.28's ship and that day ended it; which one was not found, because this clone holds no older commit.
Should it come back, `cut-table` takes a server of its own.
