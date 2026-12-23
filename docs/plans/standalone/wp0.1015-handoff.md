# WP0.1015 hand-off

- **Step:** Implement, part 2 of 3. Part 1 (items 1 to 5) has landed. The two lanes of part 2 are handed to the main
  session to start; no lane item is built yet.
- **Done:** This note's commit alone. No earlier fan-out left a worktree or a branch.
- **Measured:** Nothing in this step.
- **Decided:**
  - The lanes' base is `5e47a2ba7338af544259bf3fa66a528cc322dab7`, part 1's landed head. This note's commit follows it
    on the branch and touches no lane's file.
  - A lane that finds a test which must stay in the browser names it in its reply, because *What stays* is in the plan,
    which the join writes.
  - The `verified:` lines of the knowledge notes record past runs, so they keep the paths of tests that move. The
    `[tested: …]` tags with a path in `a-click-while-mol-star-reads-its-pick-buffer.md` change in item 8.
- **Open:** None.
- **Next:** Item 12, *The join* in `.claude/workflow/lanes.md`, with both lanes' replies in the prompt: cherry-pick
  `5e47a2b..<lane A's branch>`, then `5e47a2b..<lane B's branch>`. Then:
  1. Run `uv sync --all-extras --frozen` and `uv run just web`. The test files are those of items 6 to 11:
     `uv run just web-test`; `uv run pytest` on `test_gui_answers.py`, `test_gui_scenes.py`, `test_gui_frame_side.py`,
     `test_gui_settings.py` and `test_gui_history.py` of `tests/tier1/gui/`, and on `test_written_architecture.py` and
     `test_fixed_waits.py` of `tests/tier1/architecture/`; and the browser files kept in `tests/gui/views/` and
     `tests/gui/frame/`, with `NANOPNP_REQUIRE_BROWSER=1` and
     `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`. Split what takes over 4 minutes.
  2. Run criterion 1's command with `B=5be778d`; it must print nothing.
  3. Tick items 6 to 12, add to *What stays* what the replies name, correct any count, and set the plan's status line to
     part 2 of 3 with item 13 next.

  If a reply is missing, or is neither a `LANE` nor `NO WORKTREE`, restart at step 1 of *The fan-out*.
