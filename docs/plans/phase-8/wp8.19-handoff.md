# WP8.19 hand-off, implement, part 1

- **Step:** Implement. Part 1 of the stack (D2), on the package's own branch `claude/loving-ride-9az0rw`. Items 1 to 4
  are ticked; the two lanes, items 5 to 19, come next. No pull request is open yet: item 28 opens part 1's.
- **Done:** `14acb9e` item 1, a saved figure follows *Charge colours*; `b893ea4` item 2, a difference's two scales and
  a saved map's scale and range; `78f929b` item 3, a difference's contours, arrows and streamlines; this commit, item 4.
- **Measured:** `plot.data.grid_contours` traces 12 levels over a grid of 750,000 cells in 57 ms on this machine.
  Three rendered states of a difference (linear; symmetric log with arrows and streamlines; relative with both), in
  both themes: K1, K2 and `cut` met, no page error.
- **Decided:**
  - `MapScale` replaces `limits` in `plot/groups.py:map_figure`, and `map_scale` turns a `log` asked for with
    `centred` into `symlog`, so the screen and a saved figure share the rule.
  - A bar's head carries `scales`, the scales it offers, and a grid layer may carry `contours` with the array `lines`.
  - A group that names one of the workbench's own maps (`diverging` and the like) is saved in Matplotlib's `RdBu` the
    same way round.
  - `Project.results.script` and `notebook` take `positive` too, and the notebook names it, as the script does.
- **Carry to item 22:** after the plan was reviewed, the author wrote of OPM "License is Apache 2.0 it says on the
  site." Asked whether that covers the structure files or only the interface, they chose "Not sure", whose description
  was: "The plan stays as it is. The build looks for the statement on the site when it writes the fetch, and corrects
  the guide if the files are covered."
- **Carry to item 26:** the description of the setting *Charge colours* (`gui/web/settings.py`) still says "In the 3D
  view and the charge map."; it now also covers the signed maps and a saved figure. It is changed there because item 26
  records the settings' answers again.
- **For every helper:**
  - Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, since Playwright's own
    browser is absent.
  - The commit hook checks the tree before the command runs, so format in an earlier call than the commit.
  - `uv run just web-answers all` takes 87 s and changes the times and the solve's rounding in about 110 files; keep
    those whose shape or words changed, and restore the rest.
- **Open:** Nothing blocks. The questions of items 24, 38 and 50, and perhaps 27, are asked where the plan places them.
- **Next:** Item 5 is the first lane item, and no lane has started. After this lands, the next helper hands back
  `LANES` (`.claude/workflow/lanes.md`, *The fan-out*, steps 1 and 3), its base the landed head, in join order A then B,
  with these prompts, and sets this line to the join, item 20:
  - A: "Build lane A of WP8.19 as a lane worker. Read .claude/workflow/lane-worker.md, then the plan
    docs/plans/phase-8/wp8.19-the-close.md, items 5 to 11, and build them. The base is `<sha>`."
  - B: "Build lane B of WP8.19 as a lane worker. Read .claude/workflow/lane-worker.md, then the plan
    docs/plans/phase-8/wp8.19-the-close.md, items 12 to 19, and build them. The base is `<sha>`."
