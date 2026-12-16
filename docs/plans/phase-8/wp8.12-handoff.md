# WP8.12 hand-off, item 18 ticked and the PR written

- **Step:** Implement, item 18 done; the PR's title and body are written for the main session to open the PR after
  this land, and the build's review is handed back as `REVIEW`. Item 19 (the verdicts) is unticked: the author has
  not marked the round-2 digest and asked that the review and the PR not wait for the marks. Opus 5.5 at high.
- **Done:**
  - `a0f8524` docs: the round-2 digest's URL in WP8.12 item 18's Outcome.
  - `a269011` docs: tick WP8.12 item 18.
  - this note's commit.
  - Written, not committed: `/home/user/nanopnp/.git/np-pr-title` and `/home/user/nanopnp/.git/np-pr.md`.
- **Measured:** The PR's In brief is 273 words. The branch is 97 commits over `origin/main` at `1b7160f`; 134 files
  changed. Nothing else measured in this step.
- **Decided:**
  - The round-2 digest is published as round 2 at round 1's URL, `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r`,
    with the db capability (the `verdicts` collection): `index.html`, `shots/` and `cards/`, no `try/`.
  - The author does not wait on the marks before the review and the PR; item 19's verdicts are served after the PR
    is open.
  - The PR body's Verification ticks the push gate at `1aa0ebf`, the docs build at item 18, no skip or loosened
    tolerance (checked on the diff of `tests/`) and the knowledge entry (8.1.7); it leaves unticked the test-scope
    line, for the review, and the plans line, since the phase plan's WP8.12 section and both **Status** lines wait
    for item 19 and the review.
  - The PR's In brief states the planned cost (about five sessions, 36 to 44 agent hours); the measured cost from
    `uv run .claude/scripts/usage.py --summary` is added at ship (`np-ship/wp.md` §5).
- **Open:** None.
- **Next:** The main session lands, opens the PR from `np-pr-title` and `np-pr.md`, runs the hunt on the landed head
  and starts `np-reviewer` with the `REVIEW` prompt, filling in the PR's number and the landed head. The next helper,
  given the reviewer's reply, follows `.claude/skills/np-ship/wp.md` steps 1 and 2 for its findings (open items as
  `REV-8.12-<k>` under **Deliberately not done**), then starts item 19 by handing back `MARKS` for the digest at
  `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r` (round 2; `/np-gui collect` step 1), and continues at
  `/np-gui collect` step 2 with the rows it receives: each wish becomes a WP8.16 review item in
  `docs/project/review/`, and the round's record goes beside `docs/design/reviews/2026-12-15-analysis.md`. Item 19
  then ticks as `docs: tick WP8.12 item 19`, and the PR's body is brought up to date with
  `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -F body=@<file>`.
