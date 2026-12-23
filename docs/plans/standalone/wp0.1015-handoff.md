# WP0.1015 hand-off

- **Step:** Implement, part 3 of 3, on `claude/awesome-galileo-kxtn5l-part3`. Parts 1 and 2 have landed as drafts 1027
  and 1028, linked as GitHub stack 1029. The two lanes of part 3 are handed to the main session to start; no lane item
  is built yet.
- **Done:** This note's commit, which also sets the plan's status line to part 3 of 3. No earlier fan-out left a
  worktree or a branch. The chain in both descriptions names both numbers; 1028's **Measured** has the component stage's
  time, and 1027's **Cost** now gives part 2's 40 seconds in place of a minute and a half.
- **Measured:** The land of part 2: the component stage took 45 s, the whole push gate 223 s.
- **Decided:**
  - The lanes' base is `fa233c4c6fe9ede9c43271995a7efe5811fb624d`, part 2's landed head. This note's commit follows it
    on the branch and touches no lane's file.
  - The answers may grow by 3.9 MB before `MOST_BYTES`, 8 MB, which each lane's own guard cannot see for both. Lane A
    may add 2.4 MB and lane B 1.5 MB, by `du -sb`.
  - `specification/a-traceability-matrix.md` belongs to the join. Its one path in `tests/gui/suites/`, of
    `test_gui_analysis.py`, stays valid, because three of that file's tests stay.
- **Open:** None.
- **Next:** Item 21, *The join* in `.claude/workflow/lanes.md`, with both lanes' replies in the prompt: cherry-pick
  `fa233c4..<lane A's branch>`, then `fa233c4..<lane B's branch>`. Then:
  1. Run `uv sync --all-extras --frozen` and `uv run just web`.
  2. Run every component test, `uv run just web-test --reporter=json --outputFile=<file>`, twice, with nothing else
     running. Give the tag `ci` to each test over 3 s in either run (RUL-0.1015-4), then time
     `uv run just web-test --tags-filter='!ci'`: `gate.sh` prints a line past 120 s, and does not fail. Run what may
     take over 4 minutes in the background.
  3. Run `uv run pytest` on `test_gui_answers.py` and the seven `test_gui_*_side.py` files of items 14 to 20 in
     `tests/tier1/gui/`, and on `test_written_architecture.py` and `test_fixed_waits.py` in
     `tests/tier1/architecture/`; then the seven files of `tests/gui/suites/` with `NANOPNP_REQUIRE_BROWSER=1` and
     `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, `-n auto --dist load`.
  4. Run criterion 1's command with `B=5be778d`; it must print nothing. `tests/gui/` holds 193 test functions now, and
     66 once the 127 have moved, more by each test a lane's reply keeps.
  5. Tick items 14 to 21, add to *What stays* what the replies name, correct any count, and set the plan's next step to
     item 22.

  If a reply is missing, or is neither a `LANE` nor `NO WORKTREE`, restart at step 1 of *The fan-out*.
