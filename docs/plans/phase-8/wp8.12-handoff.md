# WP8.12 hand-off, item 19 built: the author's two answers, ready to ship

- **Step:** Implement, item 19 done and ticked. The ship follows: `.claude/skills/np-ship/wp.md` §4 steps 3 to 5
  (this note deleted, the records brought to their merged state, `docs: WP8.12 review recorded`). PR #876 is open;
  CI last ran at `beb35fa`, so its checks reflect an old head until this land's push.
- **Done:** `de050b9` fix: maps framed from r = 0, the difference to the fluid's end, a banded map icon. This note's
  commit also updates `docs/plans/phase-8/current.md` (Next: `/np-ship wp 8.12`; nothing waits on the author).
- **Measured:** On the render's shown run (`charged-tube/0fd529ddf956`), the fluids' shared box reaches r = 29.97 nm;
  `difference_grid` gives (0, 29.97, −13, 13) nm with 599,347 cells (832 × 722, spacing 0.036 nm) read in 1.76 s,
  against 250,000 cells and 0.79 s over the close-up alone; the whole overlap at that spacing would be 1,383,107 cells
  in 2.96 s. The re-shoot (`render_workbench.py --kit <git dir>/wp8.12/render-4 --states analysis.states.json --only
  k1 --shots …`): K1 0 of 24 runs with a violation; `frame-map-light`, `frame-tiles-light` and
  `frame-comparison-light` start at r = 0 at the left edge, the difference filling to about 27.6 nm, and the tree's
  map rows show the banded square in light and dark. Browser runs with `NANOPNP_REQUIRE_BROWSER=1`:
  `test_gui_views_map.py` 27 passed; `test_gui_frame.py`, `test_gui_analysis.py`, `test_gui_analysis_side.py` 146
  passed; `test_gui_continuum.py`, `test_gui_meso.py`, `test_gui_physics.py`, `test_gui_views_linked.py`,
  `test_gui_views_others.py` 87 passed.
- **Decided:** The difference's grid runs on in r only, not over the whole overlap in z: the framed plot is wider
  than the close-up in every layout the author pinned, and the whole overlap costs 1.7 times the read time and a
  5.5 MB read. REV-8.12-4 records the gap (a tall or zoomed-out plot) against WB-53. VER-103 (c) and (r) now read the
  mark's start from the page's `pending` after the key, since a map framed from r = 0 moves its camera's centre when
  the readout changes the plot's height (the cause of the earlier trial's break). The icon's bands are 20, 50 and
  85 % of the text's colour, inside Lucide's `square`; WB-22 is unchanged. REV-8.12-4 stays open for its second and
  third points (WP8.16). The `--help` flag of `render_workbench.py` is not a flag: it starts the servers with
  `--help` as the output folder.
- **Open:** None.
- **Next:** Run `/np-ship wp 8.12` from `.claude/skills/np-ship/wp.md` §4 step 3: delete
  `docs/plans/phase-8/wp8.12-handoff.md`, bring the records to their merged state, and commit as
  `docs: WP8.12 review recorded`; then read CI on PR #876 at the landed head.
