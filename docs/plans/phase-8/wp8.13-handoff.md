# WP8.13 hand-off, ship before the review

- **Step:** Ship, at `np-ship/wp.md` §4. PR #886 is open against `main` (base `6844f1cd`, head `956c9251`, the branch
  is not behind `main`). The PR's **Verification** now records that base and head. The hunt has not run.
- **Done:** No commit beyond this note; the PR body's **Verification** line was patched through `gh api`.
- **Measured:** None.
- **Decided:** The screens' marks were collected in the implement step (round 4 of the frame's digest,
  `docs/design/reviews/2026-12-16-frame.md`), so no second `/np-gui review` or `publish` is run at the ship.
- **Open:** None.
- **Next:** Serve the `REVIEW` the reviewer's reply to this hand-back; then, per `wp.md` §4, handle left findings
  (small ones to `np-builder`), delete this note, update `docs/plans/phase-8/current.md` and the two **Status** lines,
  commit `docs: WP8.13 review recorded` with `uv run .claude/scripts/usage.py --summary` in the Outcome and the PR's
  **Measured**, and hand back `WAIT` with `land: yes`.
