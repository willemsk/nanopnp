# WP8.17 hand-off

**Step.** Implement: part 1 (items 1 to 8) is built and closed. Part 2 starts at item 9.

**Done.** One commit, `docs: WP8.17 hand-off, part 1 closed (WP8.17 item 8)`: the tick, two Outcome annotations in the
plan, and this note.

**Measured.** At `51196a6`: the 114 `ci` tests of the ten Tier 1 files that part 1 reaches passed in 163 s on four
workers, and the 8 browser tests of `test_gui_tree.py` and `test_gui_molecular.py` in 74 s.

**Decided.**

- An imported study starts with nothing held by its name, as a new one and a clone do.
- After a deletion the page may read the closing view once more, which the server refuses with a 422. A model's
  deletion follows the same path. The browser test tolerates that one line.

**Open.** None.

**Next.**

1. On the branch `claude/gracious-clarke-cz4b39-part2`, made from part 1's landed head, run `/np-implement wp 8.17` at
   item 9: `api/project/first.py`, new, after reading its *Implementation details* and VER-126 (a), (g) and (h).
2. Items 9 and 11 call `held.py:move_model` for each item that they make, and record again the answers they change with
   `uv run just web-answers all`. Before items 11 and 14, read `.claude/rules/tests.md` on the recorded answers.
3. In a cloud session, set `NANOPNP_CHROMIUM` to the `chrome-headless-shell` under `/opt/pw-browsers/` before any
   browser test, and run `uv run just web` first. `render_workbench.py --kit` also needs `npm ci` in
   `.claude/scripts/gui/` and `NODE_PATH` set to `web/node_modules`.
4. Part 1's review runs beside this build. Its fixes reach part 2 between two builders, so leave part 1's code as it is
   unless an item needs it.
