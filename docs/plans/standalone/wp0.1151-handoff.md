# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 6 of 8 are built. Part 6 is for the branch `claude/serene-volta-6tp9jg-part6` and holds items
  28 to 31. Its pull request is written for the main session to open, on the base `claude/serene-volta-6tp9jg-part5`. The parts
  below are #1153, #1154, #1156, #1157 and #1158.
- **Done:** `chore: part the workbench's layers (item 28)`, `chore: split the workbench's scenes into parts (item 29)`, `chore:
  merge the workbench's six repeated blocks (item 30)`, `chore: delete a measure that nothing calls (item 30)`, and this note's
  commit, which closes the part.
- **Measured:** After item 30: 667 Tier 1 tests over the suites, the recorded answers, the history and the structure's checks
  passed in 194 s, and 22 browser tests of four suites and the map in 84 s. After the deletion: 253 more Tier 1 tests of `gui/`
  in 89 s, 59 of the static checks, and `just docs`.
- **Decided:** By the session, none of it a ruling of the author's:
  - `function_literals` is deleted, as the review of part 4 recommended; the author had not answered.
  - REV-0.1151-6 records a test that can fail on a busy machine. The land may meet it: rerun
    `test_worker_ended.py` alone before looking for a cause in the change.
- **Open:** Nothing blocks. REV-0.1151-1 to -6 are open review items.
- **Next:** The main session opens part 6's pull request, reviews part 5 and carries its fixes up. Part 7 then starts with its two
  lanes, items 32 and 33 in lane A, and 34 and 35 in lane B, so its first helper hands back `LANES` (`lanes.md`, *The fan-out*).
  1. Each lane's prompt names the search for tests that read a split module's source, as *Implementation details* gives it.
  2. A form's methods `blocked` and `refused_at` are gone: call `blocked_note` and `field_refusal` of `suites/served.py`. The
     classes' table names each side's new `_states`, to which `states` hands an item.
  3. A part of a side holds no dictionary and no set, because `tests/gui/gui_named.py:held_by_parts` now refuses one.
  4. A part of `gui/web/` imports nothing of `gui/workbench/` (VER-134 (b)): take `Look` from `gui/web/look.py` and the forms
     from `gui/web/forms.py`.
  5. The size test's counts of the suites follow item 30. A lane leaves the list to the join.
  6. For the changelog note of item 44: `python -m nanopnp.gui.web.server` is now `python -m nanopnp.gui.workbench.server`.
  7. For browser tests in this container, set `NANOPNP_CHROMIUM` to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`, and run
     `uv run just web` once in a new worktree, which the recorded answers' test needs too.
