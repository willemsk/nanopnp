# WP8.07 hand-off

## Step

plan, finished: the rulings are recorded, the plan is complete and self-checked, and its PR #802 is open. The
build follows the author's merge.

## Done

- `7d03107` docs: WP8.07 plan draft
- `9486893` docs: WP8.07 implementation plan

## Measured

- The plan's words: 3,693 (cap 3,850); outside *Grounding* and the details 1,650 (cap 1,650); *Implementation
  details* 1,093 (cap 1,100); *In brief* 249 (cap 275).
- Lanes: serial 430 minutes, lanes 400; 30 saved, 7 % of serial. The build is serial (D13).
- `uv run just docs`: passes, 0 broken paths.

## Decided

- D3, "Drag, and rebuild on release" (RUL-8.07-1): the server waits 0.5 s after the last `handle` write
  (`REBUILD_PAUSE_S`) before it starts `build("region")`, through a timer on `Opened` (`later`, `run_due`) that
  `pump` runs after each tick. A `handle` write cancels the model's build in progress, whichever stage it builds.
  A value typed in the form starts no build. The plan's *Implementation details*, *The side*, holds the steps.
- D7, "A size box in every row" (RUL-8.07-2): as drafted.
- REV-8.05-2 is placed in WP8.09; its status stays `deferred`.

## Open

None.

## Next

After the author merges #802: a fresh build helper runs `/np-implement wp 8.07` from `main`, starting at item 1 of
`docs/plans/phase-8/wp8.07-continuum.md`. First command: `git fetch origin && git log --oneline -3 origin/main`.
