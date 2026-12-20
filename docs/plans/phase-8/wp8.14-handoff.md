# WP8.14 hand-off, implement finished

- **Step:** Implement, finished. All 23 items are ticked, the records are straight (`np-implement/finish.md`,
  *Keeping the record straight* and *Finishing*), and the PR's title and body are written to `np-pr-title` and
  `np-pr.md` under `$(git rev-parse --git-common-dir)` for the main session to open after the land. No package PR is
  open yet. The ship (`/np-ship wp 8.14`, Sonnet 5.5 at medium; §8.2.56 BF1) is next.
- **Done:** this step's commit, *docs: WP8.14 hand-off, implement finished*: the plan's **Status** line
  (`delivered, 20 December 2026`) and its *Delivered* summary; the phase plan's status roll-up (WP8.01 to WP8.14
  delivered) and WP8.14's entry replaced by its *Delivered … Live:* line; `current.md` (496 words, its In brief 174);
  this note.
- **Measured:** Tier 1, `-k 'ver116 or ver104'` over the plan's thirteen Tier 1 files: 64 passed in 27 s. Browser,
  the VER-116 and VER-104 (b) tests of `test_gui_molecular.py`, `test_gui_meso.py` and `test_gui_physics.py`: 7
  passed in 43 s. `uv run just docs` passed; `-m records` 7 passed; `duplicates.py` exit 0. The branch's measures log
  (`.claude/measures/claude-serene-euler-had90v`): 1 session, 19 sub-agents, 6.2 agent hours, 10 touches.
- **Decided:**
  - The merge's tag is `v0.9.0-alpha.19` if WP8.14 is the next package merged: no `changelog.d/wp*.md` was added on
    `main` since `v0.9.0-alpha.18`.
  - The PR names the follow-up chore for the digest's legend rule: REV-8.24-2's language polishing package folds it
    into `docs/design/workbench.md` and the GUI reviewer's checklist after the merge (RUL-p801-5).
  - The browser suite here needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` and
    `uv run just web` first.
- **Open:** none.
- **Next:** the main session lands this commit, opens the PR from `np-pr-title` and `np-pr.md`, and starts
  `/np-ship wp 8.14` (Sonnet 5.5 at medium), whose first action is `.claude/skills/np-ship/wp.md` §0 on that PR.
