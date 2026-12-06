# WP8.02 hand-off

**Step.** Implement: items 1 to 8 of [the plan](wp8.02-the-alternative-measured.md) are ticked. Item 8's walk fixed
the trial's code (`c3103a8`), so the marks it touches are measured again on that tree (D7): handed back as a `RUN`;
this note waits on its logs.

**Done.**

- Items 1 to 7: as in item 7's hand-off (`6da95a5`) and `6f2c441 docs: tick WP8.02 item 7, the T4's run`.
- Item 8, by the `np-reviewer` worker: `c3103a8 fix: the map's text reads each title before its numbers (WP8.02
  item 8)`, `a3e1a51 docs: the map's criteria walked on canvas and vtk (WP8.02 item 8)`; then `docs: tick WP8.02
  item 8, the walk`.
- This note.

**Measured.**

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 6 M cached,
  claude-opus-5-5 0.03 M out, 4 M cached.
- Implement, items 1 to 5: 1 session, 2 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.10 M out,
  16 M cached.
- Reading before the first edit: item 1's helper 9,129 words; items 2 to 5's helper 4,655 words.
- The fixture's `RUN`: 36 minutes of machine time. The `fields` bundle: 5.75 MB with vtk.js.
- Item 6's `RUN`: both runs under 9 minutes, the vtk run 3. Item 7's T4 run: 0.05 compute units.
- On `c3103a8`'s build: the static build again 25 MB; the live server ready in 20 s; `kit.cjs --phase full
  --only k1 --shots` 23, 22 and 23 s on `heatmap`, `canvas` and `vtk`, 0 of 12 runs failing each.

**Decided.**

- A text answer, `/api/structure`'s PDB, ends `.txt`, a third ending beside the plan's two; the server picks the
  ending by the answer's media type.
- After `c3103a8` the report stands on one tree: both container runs whole again (the plan's *Item 6*) and the
  T4's run again, since C1, C2 and P2 run the furniture's paint every frame on both machines. The earlier results
  in `docs/design/trial/results/` are replaced by the new ones.
- Made again on `c3103a8` and ready: the static build in `spikes/wp8.02/host/static/` (ignored), its frozen
  answers unchanged in `.git/wp8.02-freeze/`; K1's shots in `.git/wp8.02-shots/{heatmap,canvas,vtk}/`, each with
  its `index.json`. The five wheels of `c3103a8` are installed in `spikes/wp8.02/.venv`. Item 7's `--freeze`
  server on port 8822 is stopped; no server runs.
- The walk's two findings for the report's *what none of it shows*: K3's map actions ran on `heatmap` on every
  route; at 320 px in two groups both new routes draw 0 × 0 (`furniture.ts:154`), where `heatmap` draws
  35 × 88 px.

**Open.** None.

**Next.** The prompt names the logs `.git/wp8.02-kit2-canvas.log`, `.git/wp8.02-kit2-vtk.log` and
`.git/wp8.02-t4-2.log`. In `/home/user/nanopnp`: check each ends `exit 0` and read its mark lines; then
`cp .git/wp8.02-results-2/container-canvas.json .git/wp8.02-results-2/container-vtk.json .git/wp8.02-results-2/t4-map.json docs/design/trial/results/`
(or `t4-map-failed.json`, where the T4 stopped). Rewrite the numbers of items 6 and 7's Outcomes in
`docs/plans/phase-8/wp8.02-the-alternative-measured.md` to the new runs, adding to each that they stand on
`c3103a8`; commit as `docs: WP8.02 items 6 and 7 measured again on c3103a8`. Where a mark fails on the trial's own
code, fix it and hand back a `RUN` of that mark. Then item 9: copy `trial-map-and-cut-in-two-groups-{light,dark}.png`
from `.git/wp8.02-shots/{heatmap,canvas,vtk}/` into `docs/design/trial/map-renders/`, write
`docs/design/trial/map-report.md` as the plan's *Item 9* says, run `uv run just docs`, and publish the page by
`/np-gui publish`'s Artifact route.
