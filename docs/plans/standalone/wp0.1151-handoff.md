# WP0.1151 hand-off

- **Step:** Implement, part 9 of 10, before its two lanes. The branch is `claude/serene-volta-6tp9jg-part9`, on the base
  `claude/serene-volta-6tp9jg-part8` (#1161, in review). Its pull request is not open: item 52 opens it.
- **Done:** The amendment of the plan with the author's rulings, `docs: plan parts 9 and 10 of WP0.1151, and record the
  author's rulings`, and item 46, `chore: compare a split TypeScript module with its original`.
- **Measured:** `same_tree.mjs` finds the 491 declarations and statements of the seven files the same as themselves, and named
  each of nine deliberate changes. No test of `web/tests/` or `tests/gui/` ran, since no file of `web/` has changed. The strict
  documentation build passed on the first commit, and the `records` tests on the second.
- **Decided:** By the session, none of it a ruling of the author's:
  - Part 9 comes before part 10. A split TypeScript file keeps its path, and its importers name the parts (D11).
  - gemmi 0.7.5 misreads big-endian maps of modes 0, 1, 6 and 12 without an error, so item 53 reads their values with NumPy.
  - By the measured lanes of parts 7 and 8, part 9's lanes save about 10 minutes and not the 90 of the plan's estimate, less
    than RUL-p722-2 asks for. The main session set them, and D10 says so.
- **Open:** Nothing blocks.
- **Next:** The main session starts lanes A (items 47 and 48) and B (items 49 and 50) with the prompts of the hand-back, on this
  branch's head once part 8's fixes are carried up. A fresh helper then joins them, item 51, by *The join* in
  `.claude/workflow/lanes.md`: `git cherry-pick <base>..<lane A's branch>`, then lane B's. After that:
  1. Run `uv run just web`, then `same_tree.mjs` against the lanes' base for all seven files in one call, with `--cut mount` for
     the map in a call of its own, because `table`, `molecule` and `plot` each have a `mount` that stays whole.
  2. Run the whole of `uv run just web-test` in the background, and wait on its log in steps under 4 minutes.
  3. Item 52 writes `np-pr-title`, `np-pr.md` and `np-pr-base` (`claude/serene-volta-6tp9jg-part8`), with the script's findings
     under *Measured*, and hands back `DONE` with `land: yes`. Part 10 starts at item 53, serially.
