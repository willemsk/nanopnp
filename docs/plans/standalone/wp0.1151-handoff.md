# WP0.1151 hand-off

- **Step:** Implement, part 8 of 8, the last, for the branch `claude/serene-volta-6tp9jg-part8` on the base
  `claude/serene-volta-6tp9jg-part7`. The two lanes are handed back to start; none of the part's items is built. The parts below
  are #1153, #1154, #1156, #1157, #1158, #1159 and #1160.
- **Done:** This note alone. No lane's worktree was left over from an earlier start.
- **Measured:** On part 7's joined tree, all of `tests/tier1/gui/` and `tests/tier1/architecture/`: 1,156 passed in 179 s.
  Of part 8, by a count of the definitions alone, without a part's imports: the largest parts that the plan's tables give are
  Physics's `PhysicsModel` (about 830 lines), Molecular's `_Form` (770) and Library's **side** (717).
- **Decided:** By the session, none of it a ruling of the author's:
  - The plan's tables of parts still fit the ten modules after part 6: every name in them exists, and each table's ranges cover
    every function and class.
  - `register` of `frame.py`, which the table does not name, goes with `FrameSide` in a part **side**, and the package exports it.
- **Open:** Nothing blocks. REV-0.1151-1 to -6 are open review items.
- **Next:** With both lanes' replies in the prompt, do item 42, *The join* of `.claude/workflow/lanes.md`. The base is the commit
  that adds this note, or the later one that the prompt names. Without both replies, go back to *The fan-out*, step 1.
  1. Cherry-pick lane A, then lane B, and take the ten files of `src/nanopnp/` off `OVER` in
     `tests/tier1/architecture/test_file_sizes.py`, with the assertion that item 42 asks for.
  2. Search `tests/` for reads of a split module's source, as *Implementation details* says.
  3. Correct the documents as in item 19. Five knowledge notes under `knowledge/07-software-stack/` name the split files:
     `the-{physics-suite-served-to,molecular-suite-in,meso-suite-in,continuum-suite-in}-the-rebuilt-workbench.md` and
     `the-structures-layers-and-moleculars-second-pass.md`. `docs/design/concepts/tree/draw.js`
     names one, and line 105 of `specification/07-verification/02-tier-1.md` names `suites/molecular.py:_float` and
     `suites/meso.py:_float`, which become the parts that lane A put them in.
     `docs/project/architecture-survey.md`, the review items and the design reviews keep the old paths, as in item 25.
  4. Run all of `tests/tier1/gui/` and `tests/tier1/architecture/` on the joined tree, 3 minutes on four workers, after
     `uv run just web`, without which `test_gui_answers.py` skips.
  5. Run item 42's browser tests with `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM` set to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  6. Run the static checks that the skill names before a checkpoint, and `uv run just docs`.
- **For the items after the join and the ship:**
  - Items 43 and 44 are `main`. The changelog note of item 44 says that `python -m nanopnp.gui.web.server` is now
    `python -m nanopnp.gui.workbench.server`.
  - The pull request gives the differences that `same_tree.py --moved` lists for each split (D2), which each lane's commits hold,
    and the lanes' estimates beside the measured time.
  - REV-0.1151-6: `test_worker_ended.py` can fail on a busy machine. Rerun it alone before looking for a cause in the change.
