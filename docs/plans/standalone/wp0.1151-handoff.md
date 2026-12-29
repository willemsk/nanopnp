# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 4 of 8 are built and landed; part 4 is pull request #1157, above #1156, and is in review. Part 5
  is started on `claude/serene-volta-6tp9jg-part5`: its seam (item 45) is built, and its two lanes come next.
- **Done:** `356b278` test: read a stage in the parts of its package (WP0.1151 item 45), and this note's commit, which also
  corrects part 5's rows in the plan.
- **Measured:** `modularity.py:undeclared_reads`, with every stage's declaration emptied, finds 36 upstream reads before item 45
  and the same 36 after it. The three test files of item 45 take 87 s together. `modularity.py` is 1,749 lines.
- **Decided:** By the session, none of it a ruling of the author's:
  - Item 45 is new. Both lanes split a stage, and VER-64's walks read a stage in one file, so the walk of undeclared reads
    would have passed without reading any.
  - The plan's rows for part 5 were checked on the syntax tree and stand. *The patches of part 5* in the plan now names the
    part for each name that a test replaces, and lane A also writes `tests/tier2/mesh/test_axis_weight_order.py`.
  - `speedup.py:REV171` needs no change, because the timer replaces a function in every module that holds it.
- **Open:** Nothing blocks. REV-0.1151-3 waits for the author to start its chore.
- **Next:**
  1. Once part 4's review has closed and its fixes are carried up, the main session starts lanes A (items 21 and 22) and B
     (items 23 and 24) as *The fan-out* in `.claude/workflow/lanes.md` says. Their base is then the head of
     `claude/serene-volta-6tp9jg-part5`, and both prompts name it.
  2. A fresh `np-builder`, given both replies, takes *The join* (item 25). It removes the eight files from `OVER` in
     `tests/tier1/architecture/test_file_sizes.py`, sets the counts of `src/nanopnp_dev/errors.py` (1,006) and `modularity.py`
     (1,749) if they shrank, and updates the documents that item 25 names. `docs/project/architecture-survey.md`,
     `docs/project/modularity.md` and `docs/project/ground-up-review/` are dated surveys and stay.
  3. Item 26 is then handed back as a `RUN`.
  4. For browser tests in this container, Playwright's own browser is absent. Set `NANOPNP_CHROMIUM` to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
