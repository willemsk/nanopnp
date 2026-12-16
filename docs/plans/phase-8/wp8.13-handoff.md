# WP8.13 hand-off, the finish

- **Step:** Implement, finished (`.claude/skills/np-implement/finish.md`). All 15 items are ticked, the records are
  straight, and the package's PR is written for the main session to open. Next comes `/np-ship wp 8.13`.
- **Done:** `30bf4b68` `docs: WP8.13 delivered, the records straight`: the WP plan's **Status** line and delivered
  summary, the phase plan's status roll-up and WP8.13's delivered line with its `Live:`, and
  `docs/plans/phase-8/current.md`'s In brief and Position.
- **Measured:** Before the records, after `uv run just web`: `test_gui_frame_side.py`, `test_gui_history.py`,
  `test_project_results.py`, `test_project.py`, `test_gui_selftest.py`, `test_gui_server.py`, `test_cli.py`,
  `test_gui_settings.py` and `test_error_base.py`, 155 passed and 7 skipped unbuilt in 52 s (`-n 4`); the 7 rerun built,
  35 passed over the self-test, server and CLI files. `uv run just docs` exit 0; `duplicates.py` exit 0;
  `pytest -m records` 3 passed. `current.md`: 497 words, its In brief 219.
- **Decided:**
  - No WP8.13 PR was open (`gh api repos/{owner}/{repo}/pulls?state=open` listed only #685), so the title and body are
    in `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md` for the main session to open against `main`
    after the land. The body names REV-8.13-1 and the follow-up chore.
  - The tag on merge: `v0.9.0-alpha.14`, counted from `v0.9.0-alpha.13` at `f8714cb`, unless another package merges
    first (the plan PR's merge took none).
  - The phase plan's WP8.13 entry is replaced in place by its delivered line, as `finish.md` says; WP8.12's planned
    entry, which its finish left beside its delivered line, is untouched.
- **Open:** None.
- **Next:** After the land pushes and the main session opens the PR from `np-pr-title` and `np-pr.md`, start
  `/np-ship wp 8.13` (Sonnet 5.5 at medium effort; §8.2.56 BF1). Its first action: `np-ship/wp.md` §0, reading the PR
  by number from `gh api 'repos/{owner}/{repo}/pulls?state=open'`. After the merge, run the follow-up chore
  (`/np-chore`): fold the two general rules from the round-4 record (`docs/design/reviews/2026-12-16-frame.md`),
  short setting descriptions and no box cutting its value, into `docs/design/workbench.md` and the GUI reviewer's
  checklist (RUL-p801-5).
