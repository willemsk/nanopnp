# WP7.12 hand-off

**Step.** Implement, finished: items 1 to 9 ticked, the records written, PR #727 opened. Next is `/np-ship wp 7.12`.

**Done.**

- `681329f` docs: the dielectric decrement's order, REV-6.17-2 fixed and the notes (WP7.12 item 9)
- `36e3dea` docs: tick WP7.12 item 9
- `90e4899` docs: WP7.12 delivered, its plan's summary, the phase plan and the stream's page
- this note's commit.

Items 1 to 8: `git log --oneline 636f873..HEAD`.

**Measured.**

- Reading (fourth implement helper, item 9 and the finish): about 7,000 words of project text before the first edit.
- VER-98 and VER-99's numbers are in the plan's Outcomes (items 4 and 5), the PR's Measured and
  `knowledge/06-numerics-fem/the-dielectric-decrements-order.md`.

**Decided.**

- The package's PR is #727, `feat: WP7.12 — the verification ledger`, opened at `12c48df`; the land brings it to
  this note's commit. Its body ticks the gate and the docs build as not yet run; the ship ticks them once CI is green.
- The phase plan's Status line now also names WP7.12's amendment of its entry at its plan (RUL-7.12-1 to RUL-7.12-3).
- The rulings' records keep `Open: WP7.12`, as WP7.10's and WP7.11's do.
- `uv run just docs` was not run here; CI's `docs` job checks the new concept and the page.

**Open.** None.

**Next.** Run `/np-ship wp 7.12` on PR #727 (`.claude/skills/np-ship/SKILL.md`), Sonnet 5.5 at medium effort; the
ship's review deletes this note in its commit after the review.
