# WP7.15 hand-off

**Step.** Implement, done: items 1 to 8 ticked (item 6 `not run`, mark 1 missed, D6). PR #739 is open against `main`,
`feat: WP7.15 — the continuation trial, NUM-18's ladder kept`. Next is `/np-ship wp 7.15`.

**Done.** Items 1 to 7 as the plan's ticks and `git log` hold them; this step's commits: `d192401` docs: tick WP7.15
item 7, the kept test passes (WP7.15 item 7); `659ffa9` docs: the continuation trial's records (WP7.15 item 8);
`271df52` docs: tick WP7.15 item 8 (WP7.15 item 8); and docs: WP7.15 hand-off, implement done.

**Measured.** The kept test's `RUN`, `--slow -n 4`: 4 passed in 127.53 s, exit 0 (`<git dir>/trial/kept.log`).
`uv run just docs`: passed. PR #739's Measured holds the plan's and items 1 to 5's lines as the main session gave
them; the main session adds the line for items 6 to 8 and this window's reading (this helper read about 9,000 words
of project text before its first edit).

**Decided.**

- The records of item 8: `knowledge/06-numerics-fem/the-continuation-trial.md`, `[tested: …]` the kept test;
  `knowledge/log.d/2026-12-05-wp7.15.md`; `changelog.d/wp7.15.md` (Changed: specification, NUM-18 stands; Added:
  `fold`'s `bound`); REV-283 `fixed` with a **Resolved** paragraph; both Status lines, the phase plan's
  `### WP7.15 — delivered` row and `current.md`.
- The nightly walks are not run with `--nightly` before the merge, though the phase plan's VER-62 paragraph names
  WP7.15 among the packages that do: against `main` the branch changes no solve code, only
  `validation/stability.py:fold`, which the merge tool alone calls, so no walk can move. D6 runs them only on mark
  1's pass. PR #739's *Deliberately not done* says so; the review may ask for them as a `RUN`.

**Open.** None.

**Next.** `/np-ship wp 7.15` on PR #739, from `np-ship/wp.md` §0; this note is deleted in the ship's commit after the
review.
