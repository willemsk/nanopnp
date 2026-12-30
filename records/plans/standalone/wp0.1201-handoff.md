# WP0.1201 hand-off, ship

- **Step:** Ship, at *Drive to green* (`np-ship/SKILL.md` §5). Pull request 1222 is ready and reviewed. CI run
  52839995045 on `9eefbe4` is red. `np-builder` has the fix, together with three pulled-in review items.
- **Done:** This note alone.
- **Measured:** `tests (gui-1)`: 76 passed, 1 error, at setup of
  `tests/gui/suites/test_gui_analysis.py::test_ver112_k_a_probe_placed_on_the_map_and_moved_moves_its_row_each_value_the_librarys`,
  after a 30,000 ms wait. When last read, `lint`, `docs`, `gui-2`, `web-1` and `tier2` had passed, and `tier1` and
  `web-2` were running.
- **Decided:**
  - The failure is a race in the test helper and not a flaky runner, so it is not rerun.
    `tests/gui/gui_analysis.py:show_analysis` waits for no view after *Reset layout*, while the plan's D6 has
    `web/plugins/analysis/index.ts:layOut` open a plot group after two reads.
  - The author, verbatim: "Fix the older faults too please." This pulls REV-0.1201-5, REV-0.1201-6 and
    REV-0.1201-7 into pull request 1222 (§4 step 2).
- **Open:** Nothing for the author.
- **Next:** When `np-builder`'s commits are in, hand back `REVIEW` for `np-reviewer` at `effort: medium` over those
  commits alone. After it, record the CI fix and the three items under **Verification**, **Deliberately not done**
  and *Review items fixed* of pull request 1222, delete this note, and hand back `WAIT` with `land: ready`.
