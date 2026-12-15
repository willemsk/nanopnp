# WP8.22 hand-off

**Step:** implement, finished: item 10 done and ticked, the package's records written (*Finishing* in
`.claude/skills/np-implement/finish.md`); the PR is written for the main session to open, and `/np-ship` is next.
Written by Opus 5.5 at high, a `/np-carry` helper, on the branch whose last push was `cfce907`.

**Done:**

- `2c2a9ec` docs: the frame's round 3 marks, nine cards kept (WP8.22 item 10)
- `611fc96` docs: tick WP8.22 item 10
- `5051086` docs: WP8.22 delivered: its summary, the phase plan's line and the position page
- `docs: WP8.22 hand-off, implement finished` (this commit)

**Measured:** the static Tier 1 checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`) 38 passed;
`uv run pytest -m records` 3 passed; `uv run just docs` built. The digest: 9 cards standing for 11 of 90 shots, 9
`keep`, 0 notes, 0 pins.

**Decided:**

- All nine round-3 cards were kept with no note or pin, so nothing on screen changes: the Edit menu stays between
  File and View, the palette's Edit group stays alphabetical (Redo before Undo), the setting keeps the name *Ask
  before resetting or quitting*, and D7 stands. No rule beyond a screen, so no RUL-p801-5 chore.
- The package's PR is written to `$(git rev-parse --git-common-dir)/np-pr-title` (`feat: WP8.22 — undo and redo`)
  and `np-pr.md`; no package PR is open yet (the plan's PR #867 is merged).
- The merge is expected to take `v0.9.0-alpha.12` (the last tag is `v0.9.0-alpha.11`), if no other package merges
  first.

**Open:** none.

**Next:** The main session lands this branch, opens the package's PR from `np-pr-title` and `np-pr.md` in
`$(git rev-parse --git-common-dir)` against `main`, and starts `/np-ship wp 8.22` (Sonnet 5.5 at medium effort,
§8.2.56 BF1), which begins at `.claude/skills/np-ship/wp.md` §0 on that PR's head.
