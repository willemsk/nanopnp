# WP8.02 hand-off

**Step.** Implement: items 1 to 7 of [the plan](wp8.02-the-alternative-measured.md) are ticked. Item 8, the walk, is
handed back as a `WORKER` to `np-reviewer`; this note waits on its reply.

**Done.**

- Items 1 to 6: `a800b89`, `01323e0`, `6a6621a`, `405792d`, `6a2f5c0`, `bfcef67`, `4ee960e`, `37e01f7`, `974b4da`,
  `8cc4442`, `aae4301`.
- Item 7: `80843d3 feat: plain frozen names for the trial's static build (WP8.02 item 7)`, `6da95a5` (the last
  hand-off note), and `docs: tick WP8.02 item 7, the T4's run`, which copies `results/t4-map.json`.
- This note.

**Measured.**

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 6 M cached,
  claude-opus-5-5 0.03 M out, 4 M cached.
- Implement, items 1 to 5: 1 session, 2 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.10 M out,
  16 M cached.
- Reading before the first edit: item 1's helper 9,129 words; items 2 to 5's helper 4,655 words.
- The fixture's `RUN`: 36 minutes of machine time. The `fields` bundle: 5.75 MB with vtk.js.
- The freeze session, server `--freeze` on port 8822, ready in under 45 s: `frames.cjs --marks c1,c2,p2 --pages 1`
  122 s; `kit.cjs --phase full --only k1 --shots` 23, 21 and 22 s on `heatmap`, `canvas` and `vtk`, 0 of 12 runs
  failing each.
- The T4's results are in item 7's Outcome. WP8.01's T4 run, for the report: C2 `heatmap` 28.9 and 266.0 ms,
  `contour` 66.6 and 441.3, `mesh3d` 31.8 and 115.6 (median and p95), each missed (`results/t4.json`).

**Decided.**

- A text answer, `/api/structure`'s PDB, ends `.txt`, a third ending beside the plan's two; the server picks the
  ending by the answer's media type.
- Item 6's runs stand on the report's tree: item 7 changed only the static path and the licence's file name.
- Untracked and ready: the static build in `spikes/wp8.02/host/static/` (ignored); the frozen answers in
  `.git/wp8.02-freeze/`; K1's shots of this build in `.git/wp8.02-shots/{heatmap,canvas,vtk}/`, each with its
  `index.json`, for item 9's renders where no code changes before it. The build of `80843d3` is installed in
  `spikes/wp8.02/.venv` with the five wheels.
- Item 8's worker may fix a fail of the trial's code and walk it again once; where it does, the marks that code
  touches are measured again before item 9 (D7), and the shots and the static build are made again.

**Open.** None.

**Next.** The prompt holds the walk worker's reply. In `/home/user/nanopnp`: check that
`docs/design/trial/map-criteria.md` is committed with a line for each criterion that names the map on `canvas` and
on `vtk` (`git log --oneline -5`). Where the reply names a fix under `spikes/wp8.02/`, measure again the marks it
touches as item 6 did, a `RUN`. Otherwise tick item 8 in `docs/plans/phase-8/wp8.02-the-alternative-measured.md`
with an Outcome (the counts by route, pass, fail and not applicable), commit as `docs: tick WP8.02 item 8, the
walk`, and go on to item 9: copy the renders of the state *map and cut in two groups* from `.git/wp8.02-shots/`
into `docs/design/trial/map-renders/` and write `docs/design/trial/map-report.md`.
