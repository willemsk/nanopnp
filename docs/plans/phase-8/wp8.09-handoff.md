# WP8.09 hand-off

**Step**: implement, done: item 12 ticked and the package delivered; the PR's title and body written for the main
session to open after the land.

**Done**

- `b7fa5f10` fix: the round-1 verdicts acted on (WP8.09 item 12)
- `91cd3a61` docs: WP8.09 item 12 ticked (WP8.09 item 12)
- `ed2ddc0f` docs: WP8.09 delivered: both plans' status and the stream's position

**Measured**

- The charge map's lattice on the pore's whole project, reshot (`render_workbench.py --kit --only k1 --state-ids
  charge,charge-deployed`): opens at 30.74 C m⁻²; K1 0 of 4 runs failing; no page error; 38 s.
- `test_gui_meso.py`, `test_gui_views_map.py`, `test_meso_charge.py`, `test_meso.py`, `test_gui_charge.py` at `-n 4
  --dist load`, the browser required: 52 of 53 passed in 143 s; `test_ver103_e`'s drag failed, then passed alone in 20 s
  and in its file's 16 in 61 s serially.
- `uv run just docs`: exit 0, 30 s.

**Decided**

- The `molecule` card's `keep` answers its question "should it open larger?" as no: the molecule's size is unchanged.
- The deployed charge's map note while drawing: three texts in `plane.py` (`NO_DEPLOYED`, `DRAWING_DEPLOYED`,
  `UNDRAWN_DEPLOYED`), chosen by `meso.py:deployed_note`; the classic shell keeps its own. The note's overlap was the
  map column's `display: flex` outdoing `hidden`: `.np-map-column[hidden]` in `map.css`, and `view.ts:place` puts
  `.np-map-empty` in the plot's box.
- Analysis's field maps keep `MAP_PERCENTILE` at 99: no card asked about them.
- The browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`: Playwright's
  own headless shell is absent. The kit needs `.claude/scripts/gui/node_modules`, linked from the main checkout and
  removed after.
- The PR's title and body are in `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`; the merge would take
  `v0.9.0-alpha.7` if it merges first.

**Open**

None put to the author.

**Next**

The main session opens the PR from `np-pr-title` and `np-pr.md` after the land; then `/np-ship wp 8.09` on it, Sonnet
5.5 at medium effort. First command: `git log --oneline -5`.
