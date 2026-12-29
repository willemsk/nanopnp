# WP0.1151 hand-off

- **Step:** Implement, finished. All 45 items are ticked, and part 8 of 8 is built for the branch
  `claude/serene-volta-6tp9jg-part8` on the base `claude/serene-volta-6tp9jg-part7`. The parts below are #1153, #1154, #1156,
  #1157, #1158, #1159 and #1160, each reviewed.
- **Done:** The lanes' four commits (items 38 to 41), two commits that delete unused code, the join (item 42), the four review
  items (item 43) and the records (item 44).
- **Measured:** In the pull request's body, under *Measured* and *Verification*.
- **Decided:** By the session, none of it a ruling of the author's:
  - `frame.py:_refused` is deleted, as D1 has dead code go, and with it three more names that a wider search found:
    `gui/web/builds.py:covering`, `charge/deposit.py:NM_TO_M` and `nanopnp_dev/paper.py:RELATIVE`.
  - What is left of REV-267 is REV-0.1151-7, with the package for the screen items (RUL-p1150-18) as its owner.
  - The steps by which a module is split, and what goes in `src/nanopnp_dev/`, are rules in `.claude/rules/python.md`.
- **Open:** Nothing blocks. REV-0.1151-1 to REV-0.1151-7 are open review items. The author may still ask for the seven
  TypeScript files to be split.
- **Next:** The main session lands this and opens part 8's pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`, links it
  to the stack, and ticks its gate's box. Then `/np-ship wp 0.1151` reviews the top part:
  1. The review compares each moved definition with its original. `same_tree.py 6129acb --moved` names only the differences that
     the pull request lists. Parts 6 and 7 were also checked by recording `web/tests/answers/` from both trees and comparing the
     values, which `test_gui_answers.py` does not do.
  2. The ship puts the measured cost beside the estimate in the plan's *In brief* and summary, with
     `uv run .claude/scripts/usage.py --summary`.
  3. The deletions came after the full run of `tests/tier1/gui/` and `tests/tier1/architecture/`, and only the tests of the files
     that they touch ran again. The land's push gate runs the rest.
  4. REV-0.1151-6: `test_worker_ended.py` can fail on a busy machine. Rerun it alone before looking for a cause in the change.
