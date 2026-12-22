# WP8.31 hand-off, built, the review next

- **Step:** Implement, finished: items 1 to 10 are ticked and the records say delivered. The package's pull request is
  written, not open: `np-pr-title` and `np-pr.md` in the repository's git directory, for the main session to open after
  the land. The branch is behind `main` by eight commits of the browser tests' reset; `git merge-tree` finds no conflict.
- **Done:** `6dbdfef0` feat: the nanopnp model commands (item 9); `7c226473` docs: the library of models documented,
  WP8.31 delivered (item 10); this commit.
- **Measured:** 338 passed and 1 skipped, `tests/tier1/api`, `cli`, `architecture`, `test_error_base.py`,
  `test_gui_history.py` and `test_gui_molecular_side.py`, 124 s on 4 workers; `uv run just docs` builds; the guide's four
  Python blocks run in order in a fresh folder.
- **Decided:**
  - `nanopnp model fork … --study` refuses a source the study does not name; the plan's Outcome says so.
  - `list --unused` lists the project's models alone and refuses another `--source`.
  - §5.3.5's NOTE gained a sentence on the commands and their `--yes`.
  - The browser files the package reaches ran at item 8 (50 passed) and no file they load changed since but
    `cli/` and `docs/`.
- **Open:** none.
- **Next:** `/np-ship wp 8.31`: once the land has pushed and the pull request is open, tick the gate's line in its body,
  then start the review at `np-ship/wp.md`'s first step. A browser test here needs
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`.
