# WP8.12 hand-off, item 8 done

- **Step:** Implement. Item 8 (the side as ruled) is complete and ticked; next is item 9. Opus 5.5 at high.
- **Done:**
  - `5f8843c` feat: Analysis draws two runs, a revolution's numbers, a point graph and a sweep's scrubbed point
    (WP8.12 item 8, part 5)
  - `18becb2` feat: a plot group's views choose its data, its sweep's point and its two runs' view in their
    strips (WP8.12 item 8, part 6)
  - `9282679` feat: a global group's strip checks each of its sweeps and runs (WP8.12 item 8, part 7)
  - the tick and this note's commits
- **Measured:** `test_gui_analysis_side.py` 46 passed (15 s, `-n 4 --dist load`); `test_gui_frame.py`,
  `test_gui_study_side.py`, `test_gui_views_map.py`, `test_gui_views_linked.py`, `test_gui_views_others.py` and
  `test_gui_scenes.py` 171 passed (150 s); `test_project.py` and `test_project_results.py` 34 passed (25 s); the
  static checks and `test_gui_plugins.py` passed. Browser tests ran under `NANOPNP_REQUIRE_BROWSER=1` with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  `render_workbench.py --kit <r> --states .claude/scripts/gui/analysis.states.json --only k1 --state-ids
  b-map,b-comparison,b-line,b-global`: K1 0 of 10 runs with a violation, no page error; the kit needs
  `npm ci` in `.claude/scripts/gui/` first in a fresh worktree.
- **Decided:**
  - The plan's item 8 Outcome *two runs, a revolution, a point graph and the strip's choices* records the
    reads, writes and scene fields.
  - A group's tree node carries `draws` (`map`, `mirrored`, `side_by_side`, `difference`, `revolved`, `line`,
    `point`, `global`); `web/plugins/analysis/index.ts:GROUP_VIEWS` opens the views by it. A subject
    `linked: "yes"` mounts `views:map` linked; an unlinked map keeps `linked: false`.
  - The scrubber's point is 0-based, held per (project folder, group id) in `AnalysisSide.scrubbed`; the
    tools' topics include `analysis:scrub`, so the form follows the strip.
  - `scenes.revolved` (with `RevolvedHead`) is written: item 9 owes the view, `scenes.d.ts`'s revolved
    head, and WB-118's materials (opacity per material, grey where unmapped). Until item 9, a map group
    over a revolution opens `views:revolved`, which no plugin registers yet.
  - `point` reads its quantity as a field at the probes; a name the fields lack is a definition, read
    through `ProjectResults.values` in its own unit, shown with no unit.
- **Open:** None.
- **Next:** Start item 9 (`views:revolved`): read `scenes.revolved` and `RevolvedHead` in
  `src/nanopnp/gui/workbench/scenes.py`, then write `web/plugins/views/revolved/view.ts` after
  `web/plugins/views/map/view.ts` and `map/draw.ts`, registering the kind in `web/plugins/views/index.ts:chunks`,
  and add the revolved head to `web/src/scenes.d.ts`. Item 9 is done when `uv run just web`, then
  `uv run pytest tests/tier1/test_gui_scenes.py tests/tier1/test_gui_views_others.py`, pass (the latter under
  `NANOPNP_REQUIRE_BROWSER=1`).
