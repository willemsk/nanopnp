# WP0.1151 hand-off

- **Step:** Implement, part 7 of 8, on the branch `claude/serene-volta-6tp9jg-part7`, whose pull request has the base
  `claude/serene-volta-6tp9jg-part6`. The parts below are #1153, #1154, #1156, #1157, #1158 and #1159. No item of part 7 is built.
  `LANES` was handed back: items 32 and 33 in lane A, 34 and 35 in lane B. No item had to come first.
- **Done:** This note's commit alone.
- **Measured:** Every name in the plan's *Implementation details* for the four modules still exists at `4cffa94`.
  `gui/web/analysis.py` is at 943 lines, so the size test's list loses three files at the join: `gui/web/study.py` and
  `suites/{analysis,study}.py`.
- **Decided:** By the session, none of it a ruling of the author's. The lanes' prompts say it too:
  - A side's attribute for a part starts with an underscore, because the sides have methods named `shown`, `marks` and `tree`.
  - Study's `_Form` is 910 lines. If its part passes 1,000 with its imports, one group of its methods goes to a second class of
    its own part, as step 5 of *How each split is made* says.
- **Open:** Nothing blocks. REV-0.1151-1 to -6 are open review items.
- **Next:** With both lanes' replies, item 36, *The join* of `.claude/workflow/lanes.md`. Without both, *The fan-out*, step 1.
  1. The lanes' base is the sha in their prompts, which is this branch's head once part 6's review fixes are carried up.
     Cherry-pick `<base>..<branch>`, lane A and then lane B.
  2. In `tests/tier1/architecture/test_file_sizes.py`, take the three files off the list and set `errors.py`'s count if it moved.
     That test fails in each lane until then.
  3. The search for paths found three: VER-125 in `specification/07-verification/02-tier-1.md` names
     `suites/analysis.py:_floor_of`, and `knowledge/07-software-stack/the-study-suite-in-the-rebuilt-workbench.md` names
     `gui/web/study.py` and `suites/study.py`. Search again, `docs/design/` and `docs/project/modularity-layering.yaml` included.
     The review items and audits keep the paths they were written with.
  4. Search `tests/` and `web/tests/` again for a test that reads a split module's source or replaces a name on it. At `4cffa94`
     none reads one of the four by its path; those that walk the whole of `gui/` find the parts by themselves.
  5. Run the two lanes' tests, the static checks, `uv run just docs`, and
     `tests/gui/suites/test_gui_{analysis,study}.py` with `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM` set to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`. Run `uv run just web`
     once first in a new worktree.
  6. Then item 37: write the pull request to `np-pr-title`, `np-pr.md` and `np-pr-base`, with every difference that
     `same_tree.py --moved` lists, and the lanes' estimates beside the measured time.
- **For part 8 and the ship:**
  - A form's methods `blocked` and `refused_at` are gone: call `blocked_note` and `field_refusal` of `suites/served.py`.
  - A part of a side holds no dictionary and no set (`tests/gui/gui_named.py:held_by_parts`), and a part of `gui/web/` imports
    nothing of `gui/workbench/` (VER-134 (b)).
  - For the changelog note of item 44: `python -m nanopnp.gui.web.server` is now `python -m nanopnp.gui.workbench.server`.
  - REV-0.1151-6: `test_worker_ended.py` can fail on a busy machine. Rerun it alone before looking for a cause in the change.
