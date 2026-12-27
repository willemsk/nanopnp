# WP8.19 hand-off, implement, part 1

- **Step:** Implement. Part 1 of the stack (D2), on the package's own branch `claude/loving-ride-9az0rw`. Items 1 to 20
  are ticked: lanes A and B are joined. Item 21 comes next. No pull request is open yet: item 28 opens part 1's.
- **Done:** lane A's items 5 to 11 and lane B's items 12 to 19, a commit each, picked with no conflict; this commit,
  item 20, with the records of the workers' replies. The lines for the changelog wait under item 58 in the plan.
- **Measured:** Lane A took 19 minutes of agent time for items 5 to 11; lane B's last commit is 20 minutes after
  lane A's. The plan's estimates were 1,120 minutes serial and 745 in lanes. On the joined tree: 804 tests in the
  test files that the lanes changed, with the static checks, 139 more of the workbench's server, session and
  quantities, and the 28 component tests of `analysis.test.ts` pass.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." Hand back
    an `ASK` as usual. The main session answers it under that word, and such an answer is recorded as the session's
    choice on the author's delegation, open to their change, and never as the author's own ruling. Not covered: the
    word that their other Colab session has ended, and any merge.
- **For part 1's pull request (item 28):**
  - `reproduce --strict-environment` refuses a moved counter as it does a moved version, the lane's choice (§5.3.2).
  - REV-p1001-1's fault is Windows' alone, so CI's Windows leg is its test's first real check.
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - The refusal of a sweep's word stands in `run_document`, not where the case is resolved as REV-8.28-5 proposed.
  - `test_backend_registries.py`'s forwarding test compares two solves bit for bit and fails unless the thread counts
    are 1 (RUL-p888-1).
- **Carry to item 22:** after the plan was reviewed, the author wrote of OPM "License is Apache 2.0 it says on the
  site." Asked whether that covers the structure files or only the interface, they chose "Not sure", whose description
  was: "The plan stays as it is. The build looks for the statement on the site when it writes the fetch, and corrects
  the guide if the files are covered."
- **Carry to item 26:** the description of the setting *Charge colours* (`gui/web/settings.py`) still says "In the 3D
  view and the charge map."; it now also covers the signed maps and a saved figure.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
  - The commit hook checks the tree before the command runs, so format in an earlier call than the commit. Another
    hook refuses a whole Bash call that prints a long file, its other commands included.
  - `uv run just web-answers all` takes 87 s and changes about 110 files; keep those whose shape or words changed, and
    restore the rest.
- **Open:** Nothing blocks. The questions of items 24, 38 and 50, and perhaps 27, are asked where the plan places them.
- **Next:** Item 21, by `/np-implement wp 8.19`: read `src/nanopnp/structure/orient.py` (`orient_pore`,
  `PreparationRecord`), `structure/ensemble.py:chain_characters`, `src/nanopnp/gui/web/molecular.py` and
  `gui/workbench/suites/molecular.py`, then *The chains' names* in the plan's *Implementation details*. REV-p973-1
  stays open until item 25 fixes leads 11 and 13.
