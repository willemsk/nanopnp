# WP8.09 hand-off

**Step**: implement. Items 1 to 9 are done; item 10, the measures over `meso.states.json`, is next. This helper
ended after item 9 to leave item 10 a fresh context.

**Done**

- `bf1bd75` fix: Meso's form read leaves the tool its views follow (item 9)
- `6f074e7` test: Meso's served tools in a headless Chromium, (a) to (n) (item 9)
- `f40dee9` its tick, with its Outcome

**Measured**

- `tests/tier1/test_gui_meso.py` with the browser required: 15 passed in 312 s, serially; the slowest test is
  (i), 49 s. Each test's restore takes 1 s.
- `test_gui_plugins.py` and `test_meso.py` after the fix: 23 passed in 5 s.
- On residues 100 to 130: the stage 3 map's largest value is 0.847. An isolevel of 0.01 is refused by the
  radius profile check, the lumen 0.123 nm inside the probe radius at (2.805, −0.375) nm. An isolevel of 0.45 or
  0.5 leaves two pieces. The whole range 0.05 to 0.4 builds. A sharpness of 1.2 builds to the charge in 14 s.

**Decided**

- The pane read no longer sets `_Held.tool`. `MesoSide.look(context, model, tool=None)` gives the form the look
  of its own tool. The write `shown` alone moves the tool the views follow, and it publishes `meso:look`.
  Before, the pane read could reach the server ahead of `shown`. Then `shown` found no change and the map kept
  drawing the tool before (VER-107 (b), one run in two).
- The tests read the map's scene with `MAP_POINTS`, which decodes the binary read in the page. They compare a
  layer's points as float32 of the points rounded to `ROUND_NM`.
- A typed vertex snaps to the field's 0.01 nm step. The box shows the vertex to its step, and the pane's value
  to four places.
- Delete leaves no vertex chosen, and so do Undo and Redo after it.
- (j) moves the last vertex, chosen by `[`, to the axis. Moving the first vertex there moves no residue.
- (k) saves the model `pore-saved`, which stays in the served project.

**Open**

None.

**Next**

Item 10 of `docs/plans/phase-8/wp8.09-meso.md`. First read its *Implementation details* (*The measures and the
digest*) and the Phase 8 plan's marks K4, P1, P2, C1 and C2. Then read how WP8.08 measured, in
`docs/design/audit/wp8.08.json`, `docs/design/audit/wp8.08-criteria.md` and `.claude/scripts/gui/molecular.states.json`. Write `meso.states.json` over the whole chains
(`uv run python .claude/scripts/gui/pore.py <folder>`, no `--residues`). A measure of over about 4 minutes is
handed back as `RUN`. K4's walk is an `np-reviewer`'s, so it is handed back as `WORKER`.
