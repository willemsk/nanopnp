# WP8.02 hand-off

**Step.** Implement: items 1 to 6 of [the plan](wp8.02-the-alternative-measured.md) are ticked; item 7's code is
committed and its static build made. The T4's run is handed back as a `RUN`; this note waits on its log.

**Done.**

- Items 1 to 5: `a800b89`, `01323e0`, `6a6621a`, `405792d`, `6a2f5c0`, `bfcef67`, `4ee960e`, `37e01f7`, `974b4da`,
  `8cc4442` (the last two hand-off notes).
- `aae4301 docs: tick WP8.02 item 6, the measured runs`
- `80843d3 feat: plain frozen names for the trial's static build (WP8.02 item 7)`
- This note.

**Measured.**

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 6 M cached,
  claude-opus-5-5 0.03 M out, 4 M cached.
- Implement, items 1 to 5: 1 session, 2 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.10 M out,
  16 M cached.
- Reading before the first edit: item 1's helper 9,129 words; items 2 to 5's helper 4,655 words.
- The fixture's `RUN`: 36 minutes of machine time; its walk 2,143 s, `trial`'s solve 1,941 s at 109,694 triangles.
- The canvas route's crisp bitmap: 40 ms (item 3). The `fields` bundle: 5.75 MB with vtk.js.
- Item 6's results are in its Outcome.
- The freeze session, server `--freeze` on port 8822, ready in under 45 s: `frames.cjs --marks c1,c2,p2 --pages 1`
  122 s; `kit.cjs --phase full --only k1 --shots` 23, 21 and 22 s on `heatmap`, `canvas` and `vtk`, 0 of 12 runs
  failing each. 10 frozen files, none with `%`; the static build 25 MB (WP8.01's 19 MB).
- The static build served by `python3 -m http.server` here, `frames.cjs --marks c1,c2 --pages 1`: every route
  drew, no 404 and no page error, `chosen` `canvas`. A check of the build, not a measure.

**Decided.**

- A text answer, `/api/structure`'s PDB, ends `.txt`: a third ending beside the plan's `.json` and `.b64.txt`.
  The server picks the ending by the answer's media type.
- Item 6's runs stand on the report's tree: item 7 changed only the static path (`STATIC` false leaves the live
  fetch as it was) and the licence's file name; the freeze session's frames on the new build read as item 6's.
- Untracked and ready: the frozen answers in `.git/wp8.02-freeze/`; the static build in
  `spikes/wp8.02/host/static/` (ignored); K1's shots of this build in `.git/wp8.02-shots/{heatmap,canvas,vtk}/`,
  each with its `index.json`, for item 9's renders where no code changes before it. The build of `80843d3` is
  installed in `spikes/wp8.02/.venv` with the five wheels.
- The `RUN` sends `colab.sh`'s results under the git folder through `NANOPNP_KIT_OUT`, as item 6 did.

**Open.** None.

**Next.** The prompt names the log `.git/wp8.02-t4.log`. In `/home/user/nanopnp`: read its end and
`.git/wp8.02-results/t4-map.json`, or `t4-map-failed.json` where the route stopped (its `failed_at`), and copy the
one that exists into `docs/design/trial/results/`. Tick item 7 in `docs/plans/phase-8/wp8.02-the-alternative-measured.md`
with an Outcome: the frozen names (REV-8.01-1), the static build's size, the T4's renderer string, C1 and C2 by
route with the drag and the zoom apart and C2's 33 ms line, P2, `colab usage` before and after, and the VM's step
times from the log; or the step that failed, the software mark then gating alone (RUL-P8.1-5). Commit as
`docs: tick WP8.02 item 7, the T4's run`. Then item 8, whose executor is `np-reviewer` as a worker: hand back
`WORKER` with the plan's *Item 8* as its prompt.
