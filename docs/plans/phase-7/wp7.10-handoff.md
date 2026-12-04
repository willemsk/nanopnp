# WP7.10 hand-off

## Step

Implement, finished: all nine items done and ticked, *Finishing* run, the package's PR open as #718
(`feat: WP7.10 — Unequal reservoirs`), its body by the PR contract. Next is the ship.

## Done

- First helper: `37018cde`, `2575ff15`, `26b836b8`, `e989ccfb`, `7fdebff8` (items 1 to 5) and their ticks.
- Second helper: `089661b2` (item 7), `6c128186` (item 9), their ticks.
- `312ef750 docs: the guides for unequal reservoirs (WP7.10 item 8)` (the worker's).
- `70bee0f1 docs: tick WP7.10 item 8`
- `a88744bc docs: WP7.10 delivered in its plans` (the WP plan's Status and summary, the phase plan's roll-up and
  WP7.10's delivered row, `docs/plans/phase-7/current.md`).
- This note.

## Measured

- `uv run just docs` on `312ef750`: passed, about 9 s build.
- The PR's **Measured** holds the plan's and the first implement helper's `usage.py` lines and the reading line;
  later helpers ran no `usage.py` (helpers skip it).

## Decided

- The PR's Specification changes name VER-95's NOTE alone; the rest of the specification moved in the plan's PR,
  #717.
- The merge takes `v0.8.0-alpha.11` if it merges first: the branch adds `changelog.d/wp7.10.md`.

## Open

None.

## Next

`/np-ship wp 7.10` on PR #718, Sonnet 5.5 at medium effort: read `.claude/skills/np-ship/SKILL.md` and its
`wp.md` §0, which resumes from the PR.
