# WP8.24 hand-off, ship: review requested

- **Step:** Ship. Preflight (§1) passed: `changelog.d/wp8.24.md` and `knowledge/log.d/2026-12-18-wp8.24.md` exist,
  `CHANGELOG.md` and `knowledge/log.md` are untouched, the branch is not behind `main`, and PR #904 (head
  `claude/vibrant-lamport-tsmrjo`) is open and mergeable. The PR's **Verification** now records the review's base
  `f72b241f9d15de4daf4693f41d830c402fc482b9` and head `38dc2edf46141c1b531ed8d4fab8b3ec2af05e9e`. The helper handed
  back `REVIEW`; the main session runs the `/code-review` hunt and `np-reviewer`.
- **Done:** None this step beyond the PR body edit (the branch was already landed at `38dc2ed`).
- **Measured:** None.
- **Decided:** Nothing new. REV-8.24-1 stays open for the review; REV-8.24-2 and REV-8.24-3 are the author's.
  The PR has no screen to review further: round 3 of `analysis` is already collected (`docs/design/reviews/2026-12-18-analysis.md`).
- **Open:** None.
- **Next:** Start at `.claude/skills/np-ship/wp.md` §4 after the review reply: have `np-builder` fix any small
  finding the reviewer left (then `np-reviewer` at medium on its diff), record other findings as `REV-8.24-<k>`,
  delete this note, update `docs/plans/phase-8/current.md` and both **Status** lines, commit
  `docs: WP8.24 review recorded` with the Outcome and `uv run .claude/scripts/usage.py --summary`, update the PR's
  **Measured** and **Verification**, and hand back `WAIT` with `land: yes` for PR #904.
