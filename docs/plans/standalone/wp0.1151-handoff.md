# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 7 of 8 are built. Part 7 is for the branch `claude/serene-volta-6tp9jg-part7` and holds items
  32 to 37. Its pull request is written for the main session to open, on the base `claude/serene-volta-6tp9jg-part6`. The parts
  below are #1153, #1154, #1156, #1157, #1158 and #1159.
- **Done:** The lanes' four commits (items 32 to 35), `fix: name a changed attribute in a class that no split cut (item 36)`,
  `docs: join lanes A and B (item 36)`, and this note's commit, which closes the part. The lanes' worktrees are removed.
- **Measured:** On the joined tree, all of `tests/tier1/gui/` and `tests/tier1/architecture/`: 1,156 passed in 179 s, none
  skipped. Eight files of the static checks and the callers outside `gui/`: 158 in 62 s. In a browser,
  `test_gui_{analysis,study}.py`: 6 in 32 s. `just docs` passed.
- **Decided:** By the session, none of it a ruling of the author's:
  - `comparable`, `other` and `keeps_linked` of Study are in **read**, and a sweep's form is a part **sweep_form**. The plan's
    table says so now.
  - `docs/project/architecture-survey.md`, the review items and the design reviews keep the old paths, as in item 25.
- **Open:** Nothing blocks. REV-0.1151-1 to -6 are open review items.
- **Next:** The main session opens part 7's pull request and reviews it. Part 8 then starts with its two lanes, items 38 and 39 in
  lane A, and 40 and 41 in lane B, so its first helper hands back `LANES` (`lanes.md`, *The fan-out*). Put these in both prompts:
  1. The search for tests that read a split module's source, as *Implementation details* gives it.
  2. A form's methods `blocked` and `refused_at` are gone: call `blocked_note` and `field_refusal` of `suites/served.py`.
  3. A side's attribute for a part starts with an underscore, because the sides have methods of the same names.
  4. A part of a side holds no dictionary and no set (`tests/gui/gui_named.py:held_by_parts`), and a part of `gui/web/` imports
     nothing of `gui/workbench/` (VER-134 (b)).
  5. `tools`, `pane` and `states` stay on every side's class. `tests/gui/gui_heard.py:formed` checks `states` only on a
     side that has it, so moving it drops the check with no failure.
  6. The answers in `web/tests/answers/` name the scene models by module, such as `gui.workbench.suites.study.MapScene`. A
     package exports each such name.
  7. Count a part's lines with its imports: `_Form` passed the limit by them.
  8. Run `uv run just web` once first in a new worktree, without which `test_gui_answers.py` skips.
  9. A lane leaves the size test's list to the join.
- **For the join of part 8 and the ship:**
  - Run all of `tests/tier1/gui/` and `tests/tier1/architecture/` on the joined tree, 3 minutes on four workers.
  - For browser tests, set `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM` to
    `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - For the changelog note of item 44: `python -m nanopnp.gui.web.server` is now `python -m nanopnp.gui.workbench.server`.
  - REV-0.1151-6: `test_worker_ended.py` can fail on a busy machine. Rerun it alone before looking for a cause in the change.
