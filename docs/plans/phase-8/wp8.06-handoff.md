# WP8.06 hand-off

## Step

plan, finished. The plan is committed and its PR, #794 (`docs: plan WP8.06: Physics`), is open; it waits for the
author's merge. The build follows from `main`.

## Done

- `d41cdf4` docs: WP8.06 plan draft
- `13df905` docs: WP8.06 implementation plan

## Measured

- The plan's words: 3,460 (cap 3,850); outside *Grounding* and the details 1,649 (cap 1,650); *Implementation
  details* 1,099 (cap 1,100); *In brief* 249 (cap 275).
- The stream's page: 499 words (cap 500).
- Lanes, from the draft: serial 940 minutes, lanes 704; saved 236, 25.1% of serial.

## Decided

- The author took the three recommendations: RUL-8.06-1 (tools as rows under the item in the tree, WB-75),
  RUL-8.06-2 (the short name kept, the label shown first, WB-76), RUL-8.06-3 (a table in the view, the list as
  one box, WB-77). The plan's text was drafted as recommended, so no item moved.
- VER-104 names its states in the clause: `charged-tube`, `uncharged` and `refused`. `gui_physics.py:served`
  is `gui_views.py:serve` without the gallery.
- The self-check found nothing beyond the helper's states, now named. Close calls for the report: the lanes
  pass RUL-p722-2 by 0.1 of a point; C1 and C2 are measured on the gallery's plane under the fixture; D6's look
  is shared by a browser's tabs; D2 widens the interface's version 0 nine ways; item 9 holds its compaction
  checkpoint with the measures.

## Open

None.

## Next

After the author merges #794: the build, `/np-implement wp 8.06`, from `main`, as the core's *The package's PR
and branch* step 1 says (the branch still holds the plan's commits: restart it from `origin/main`). First
command: `git fetch origin main && git log --oneline -3 origin/main`, to confirm the plan's merge.
