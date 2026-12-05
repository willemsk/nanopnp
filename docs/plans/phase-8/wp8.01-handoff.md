# WP8.01 hand-off

## Step

Implement, item 1: its files are committed; its solve is handed back as a `RUN`, and its tick waits on the
log.

## Done

- `f4f3390 feat: the trial's fixture, example 07's 2WCD at size scale 0.6 (WP8.01 item 1)`
- `docs: WP8.01 hand-off, implement item 1`: this note.

## Measured

- Nothing yet: the `RUN`'s log holds the solve's time, rung by rung, and the triangle counts.

## Decided

- `fixture.sh` copies `trial.case.yaml` and example 07's `2wcd.case.yaml`, as `coarse.case.yaml`, into
  `<git common dir>/wp8.01/fixture/`, beside `2wcd-prepared.pdb`, which it prepares only where it is missing.
  It walks `coarse` first, into `coarse/`, then `trial`, into `run/`, and skips a run whose `fields.npz` is
  held. `THREADS` sets `--threads`, 4 by default, the container's cores, in place of the grounding's 2.
- `trial.case.yaml`'s header comment says what the trial's case is; its keys are the draft's, so the store's
  stages 1 to 8 may be read again.
- The draft's dead run left `store/tmp/run-0au7i1ei`; it is harmless.

## Open

None.

## Next

Read the `RUN`'s log, `<git common dir>/wp8.01/fixture.log`. Where it ends `exit 0` and prints `run:` with at
least 100,000 triangles and `coarse:` with its fields file, tick item 1 in
`docs/plans/phase-8/wp8.01-the-kits-trial.md` in its own commit, with the triangle counts and the solve's
minutes as an Outcome; where a gate stopped `trial`'s solve, set `physics: {model: pnp, ...}` in
`spikes/wp8.01/fixture/trial.case.yaml` as D1 says, commit, and hand back the `RUN` again. Then item 2:
`git fetch origin claude/kit-spike-1796411154` and copy `spikes/kit-spike-2/thin/` at `c672c997` into
`spikes/wp8.01/` by the plan's *Layout*.
