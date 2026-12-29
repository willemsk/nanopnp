# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 4 of 8 are built. Part 4 (items 15 to 20) is joined and closed on
  `claude/serene-volta-6tp9jg-part4`; it waits for its land and its pull request.
- **Done:** Lane A's `chore: split io/case and io/models into packages` and `chore: split pipeline/run and pipeline/checks into
  packages`; lane B's `chore: split the project's models into parts` and `chore: split the project's runs and results into
  parts`; the join's `chore: split the sweep's plan into parts` and `docs: join lanes A and B`; and this note with item 20's
  tick. Both lanes' worktrees and branches are removed.
- **Measured:** `same_tree.py ab7738d --moved` finds 606 statements of the eight modules the same, none missing, different or
  held twice, and 39 new, all in `api/project/models/`. The largest part is `api/project/results/results.py`, 913 lines. By
  the commits' times, the lanes took about 15 minutes and the join about as long, against 120 and 10 estimated.
- **Decided:** By the session, none of it a ruling of the author's: the join finished `sweep/plan/`, which lane B had stopped on,
  because the one line it needed was in a file of neither lane; and the site's measurements name a stage set by its part.
- **Open:** Nothing blocks. REV-0.1151-3 waits for the author to start its chore.
- **Next:**
  1. The main session lands part 4, opens its pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`, links it to #1156
     and branches `claude/serene-volta-6tp9jg-part5` from the landed head.
  2. An `np-builder` on that branch starts at item 21, a lane item, so at *The fan-out* in `.claude/workflow/lanes.md`: it checks
     part 5's rows of *The parts* and *The lanes* against the code, corrects them in the plan, and hands back `LANES`.
  3. That check looks for four things that part 4 met:
     - A test that replaces a name on a split module. A list of modules hides one from a search for its full address, and a name
       that the package exports can be replaced there with no error and no effect. At this head, `test_forecast.py` alone builds
       such an address from a list.
     - A constant that no part uses, for which the plan names no part.
     - `src/nanopnp_dev/errors.py` (1,006 lines) and `modularity.py` (1,752), which may not grow, and whose counts in `OVER` the
       join changes if they shrink.
     - A live document that names a file of the part by its path, which the join updates.
  4. For browser tests in this container, Playwright's own browser is absent. Set `NANOPNP_CHROMIUM` to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
