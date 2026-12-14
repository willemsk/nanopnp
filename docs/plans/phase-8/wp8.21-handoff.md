# WP8.21 hand-off

**Step:** plan, drafted: the survey, the grounding and the drafted `### Decisions` are in
[the plan](wp8.21-the-shared-views-second-pass.md); the author's three decisions (D3, D6, D10) are put in one
round and await answers. The sections after `### Grounding` are not yet written.

**Done:**
- `06fab9c docs: WP8.21 plan draft`: the plan's title, status, Execution brief, twelve Decisions and their Grounding at
  `783f39a`.
- `docs: WP8.21 hand-off, plan draft`: this note.

**Measured:**
- The draft: about 1,690 words; the Decisions table 805, the Grounding about 720.
- WP8.20, the comparable package: 1 session, 8.0 agent hours, 8 touches (`.claude/measures/`, its last line).

**Decided:**
- The author chose Opus 5.5 at `xhigh` for planning and "Lanes where they pay".
- Lanes, drafted from estimates in minutes: serial items 1 to 3 (the scenes and `plot/data.py` 90, the suites'
  reads and `views/ruler` 60, the shared strip, icons and camera store 30); lane A the map (210); lane B the plot
  (90), the tables with `FormTable.tsx` (60) and the molecule with the equations (90); after the join, the measures
  (75), the records (30) and the digest (45). Serial 780, lanes 585: 195 saved, exactly a quarter, so the split
  stands only if the drafted items hold these sizes. `icons.ts`, `chrome.ts`, `views.css`, both `.d.ts` files and
  the gallery belong to the serial items; lane A writes `map/*` and `test_gui_views_map.py`, lane B `plot/*`,
  `table/*`, `molecule/*`, `equations/*`, `FormTable.tsx`, `frame.css`, `test_gui_views_others.py` and
  `test_gui_frame.py`.
- A map's PNG is painted on a 2D canvas: the vtk.js drawing in the light look, then the furniture painted by a new
  `Furniture.paint`, as the furniture is HTML and SVG that no canvas capture holds.
- A plot keeps each panel's range in `workbench.state`, passed as the axes' `range` over the scene's, so a read
  keeps the zoom without relying on Plotly's `uirevision`.
- The scene interface's additions (`MapHead.values`, `Bar` scale, coordinate range and ticks, per-bar read
  parameters, `TableScene.values`, `Row.group`, `MoleculeScene.framing`, `axis`, `empty`) are version 0 breaks
  for the changelog; the gallery's `field` moves from `palette`, `low`, `high` to the per-bar parameters.
- Amendments expected with the plan, as WP8.20 made them: VER-103's new letters; WB-85 as answered; a new WB row
  for the views' tools (hover, ruler, scales, link, copy and save, the molecule's directions); the phase plan's
  criterion 8 naming the hover.

**Open:** the round's three questions, as handed back:
- "How should you zoom and pan a plot?"
- "Where should you set a map's colour scale?"
- "What should each view's copy and save buttons give?"

**Next:** record the answers as RUL-8.21-1 to RUL-8.21-3 in `specification/history/wp8.21-the-shared-views-second-pass.md`
with its `.holds.yaml` (`.claude/skills/np-plan/rulings.md`), update D3, D6 and D10's rows and the plan's Status line,
then write the remaining sections by `.claude/skills/np-plan/write.md`, starting with `## In brief`
(`.claude/workflow/in-brief.md`) in `docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`.
