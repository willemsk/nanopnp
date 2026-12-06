# WP8.02 hand-off

**Step.** Implement, item 1 of [the plan](wp8.02-the-alternative-measured.md): `spikes/wp8.02/` is restored and
committed; the fixture's solve is handed back as a `RUN`. Item 1 is not ticked: its done-criterion is the `RUN`'s
log.

**Done.**

- `6548774 chore: restore the kit's trial as spikes/wp8.02 (WP8.02 item 1)`: `spikes/wp8.01` from `2da6e04d`,
  moved whole; `spikes/wp8.01` reads `spikes/wp8.02` in the comments of `env.sh`, `fixture/fixture.sh`,
  `failcheck/run.sh` and `server/server.py`; the fixture's path stays `<git common dir>/wp8.01/fixture`. The plan's
  status reads *in progress*.
- This note.

**Measured.**

- 100 files restored under `spikes/wp8.02/`, 15,360 lines.
- The container: 4 cores, Node 22.23.5, npm 10.9.9, as the plan's *Grounding* says.

**Decided.**

- `server.py`'s first docstring line was shortened to stay within ruff's 100 columns; nothing else of the trial's
  code changed.
- The package's PR is opened at the build's end (`.claude/workflow/finish.md`, *The PR contract*), not before.

**Open.** None.

**Next.** Read the `RUN`'s log, `/home/user/nanopnp/.git/wp8.02-fixture.log`, which the prompt names. Where it ends
`exit 0` and its `run:` line counts at least 100,000 triangles, tick item 1 in
`docs/plans/phase-8/wp8.02-the-alternative-measured.md` in its own commit, with the count and the walk's minutes
(its `start` and `end` epochs) as an Outcome, then start item 2: `bash spikes/wp8.02/env.sh`. Where a gate stopped
`trial`'s solve, set `physics.model: pnp` in `spikes/wp8.02/fixture/trial.case.yaml` (WP8.01's D1), commit, and
hand back the same `RUN` again.
