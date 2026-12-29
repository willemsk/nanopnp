# WP0.1151 hand-off

- **Step:** Implement, part 2 of 8. Items 8 to 11 are built and ticked. The part closes when it has landed and its pull
  request is open.
- **Done:**
  - `006de45` chore: refuse a case or physics model of an earlier release (item 8)
  - `23ff5a0` chore: refuse a project of an earlier release and drop its conversions (item 9)
  - `1124e74` docs: how to bring files of an earlier version up to date (item 10)
- **Measured:**
  - The 14 rewritten cases give the hashes they gave before, compared by a script.
  - `src/` loses 823 lines and gains 252. `api/project/runs.py` is at 1,225 lines, `results.py` at 1,044, `io/case.py` at 1,230
    and `io/models.py` at 1,283.
  - Every test file that items 8 and 9 name passes, and so do `tests/gui/suites/test_gui_analysis.py` and
    `tests/gui/frame/test_gui_tree.py`.
- **Decided:** By the session, none of it a ruling of the author's.
  - The refusals' words are in a new module, `io/earlier.py`, because `io/case.py` may not grow.
  - A run solved from an earlier case has its own refusal, and `Staleness.unread` lists it as out of date. Without that, one
    such run hid the marks of its whole study in an edited project.
  - A project's refusal also names a comparison among the open and current items.
  - `docs/guide/case-files.md` lost its note on runs without a copy of their correction files, because every such run is older
    than 0.9.0 and no longer opens.
- **Seen once:** a pytest worker crashed in
  `tests/tier1/post/test_names.py::test_ver93_g_a_renamed_case_built_in_memory_keeps_off_its_twins_run_folder`, with no message,
  while part 1's review ran on the machine. It passed in both later runs. The cause is not known.
- **Open:** Nothing.
- **Next:**
  1. The main session lands this, opens the pull request from `np-pr-title`, `np-pr-base` and `np-pr.md` in the common git
     folder, links it to pull request 1153, ticks the body's gate box, and branches part 3 from the landed head. Part 1's
     fixes are carried up first where its review has closed.
  2. The next `np-builder` takes item 12 on part 3's branch: read *The tools under the checks* and *Grounding*, D6, in
     `docs/plans/standalone/wp0.1151-tidy-codebase.md`, then the clauses that item 12 names, and begin with
     `git grep -E "nanopnp[./]validation|cli[./]reference"`.
  3. Browser and component tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` in this
     container, because Playwright's own build is absent.
