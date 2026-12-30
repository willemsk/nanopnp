# WP0.1201 hand-off, ship

- **Step:** Ship, at *Drive to green* (`np-ship/SKILL.md` §5). Pull request 1222 is ready and reviewed up to `fdb7a67`.
  The CI fix and three pulled-in review items are pushed as `cf9eb41`, and their review has been handed back.
- **Done:** This note alone. `np-builder`'s four commits are `cf9eb41`, whose parent is `fdb7a67`.
- **Measured:** As the builder reported: `test_gui_analysis.py` with `test_file_sizes.py` and `test_fixed_waits.py`,
  22 passed; the `analysis`, `robust`, `tools` and `dialogs` component tests, 81 passed. `form` passed at the second
  commit and was not rerun. CI run 52839995045 on `9eefbe4` (now `fdb7a67`) failed in `gui-1` alone.
- **Decided:**
  - The `gui-1` failure was a race in `tests/gui/gui_analysis.py:show_analysis`, reproduced locally, and not rerun.
  - The author, verbatim: "Fix the older faults too please." This pulls REV-0.1201-5, REV-0.1201-6 and
    REV-0.1201-7 into pull request 1222 (§4 step 2).
- **Open:** Nothing for the author.
- **Next:** With `np-reviewer`'s reply over `fdb7a67..cf9eb41`, record the CI fix and the three items under
  **Verification** (report link, outcomes, base and head), **Deliberately not done** and *Review items fixed* of pull
  request 1222, delete this note, commit, and hand back `WAIT` with `land: ready`.
