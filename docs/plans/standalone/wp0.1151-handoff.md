# WP0.1151 hand-off

- **Step:** Implement, part 1 of 8. Items 1 to 7 are built and ticked. The part closes when it has landed and its pull
  request is open.
- **Done:**
  - `4231ec3` chore: remove the names that item 4's removals left without a caller (item 4, with its tick)
  - `0c58ec0` test: a source file holds at most 1,000 lines, or its listed count (item 5)
  - `f9c30c3` chore: same_tree.py compares a split module with its original (item 6)
- **Measured:**
  - Item 4's tests, with those that reach the further names: 635 passed, 145 s.
  - The size test lists 33 Python and seven TypeScript files. `gui/web/analysis.py` is at 943 lines and off the list.
- **Decided:** By the session.
  - Six names that item 4 orphaned went too. `kit.cjs`'s phases `base`, `full` and `failcheck` stay, although no script runs them
    now, and so does `.claude/scripts/gui/exact.py`, which `render_workbench.py` names.
  - `same_tree.py --moved` also prints a name that a part imports from elsewhere than the old file did.
- **For the splits (items 15 on):** `same_tree.py <ref> --moved <old file> <new folder>` reads `self.<part>.x` as `self.x` only where
  the attribute is assigned in a part's class or the class that is cut up, one name to a statement, and only where the old
  module had no `self.<part>` of its own. So give each part an attribute name that the old module does not use. A method
  that hands a call on is printed as new, and a path taken from `__file__` as different.
- **Open:** Nothing.
- **Next:**
  1. The main session lands this, opens the pull request from `np-pr-title`, `np-pr-base` and `np-pr.md` in the common git
     folder, ticks the body's gate and documentation boxes, branches part 2 from the landed head and starts part 1's review.
  2. The next `np-builder` takes item 8 on part 2's branch: read *The refusals* and *Grounding*, D5, in
     `docs/plans/standalone/wp0.1151-tidy-codebase.md`, then the clauses that item 8 names, and begin with
     `src/nanopnp/io/case.py`. Record the hashes of the 14 tracked cases before rewriting them.
  3. `io/case.py`, `io/models.py` and `api/project/{models,runs,results}.py` are on the size test's list, so each commit that
     shortens one sets its count in `tests/tier1/architecture/test_file_sizes.py`.
  4. Browser and component tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` in this container,
     because Playwright's own build is absent. `PYTHONTRACEMALLOC=12` names where a leaked file was opened.
