# WP8.17 hand-off

**Step.** Implement: part 3, on `claude/gracious-clarke-cz4b39-part3`. Every item is built but 21, which waits for the
author's marks on its digest. Parts 1 and 2 are reviewed (pull requests 1084 and 1086).

**Done.**

- `31ff69b`, item 26: a write names the project its tab shows, and is refused where another was made in the folder. The
  author chose "Fix the lost-connection gap in part 3 too" (RUL-8.17-9).
- `dfb6feb`, item 20: the route dims by 12 %, and a deleted study leaves the project map.
- `8101a5c`, item 21: the digest `route`, round 1, in `docs/design/route/round-1/`.
- `9aa2c98`, item 20's records.

**Measured.**

- `docs/design/audit/wp8.17.json` and `wp8.17-criteria.md` hold the kit's marks and the walk. The shared views' own
  states file was not run.
- These pass on item 26's code: `test_gui_plugin_side`, `test_gui_frame_side`, `test_gui_workbench`, `test_gui_answers`,
  `test_layering`, `test_error_base` and `test_public_api` of Tier 1; `test_gui_frame.py`, `test_gui_first_study.py` and
  `test_gui_tree.py` of `tests/gui/frame/`; and `project`, `robust`, `settings`, `settings.empty`, `route`,
  `first.empty`, `undo` and `writes` of `web/tests/frame/`. No other browser file was run. `just docs` passes.

**Decided.**

- The 1.07:1 of the hovered fold button is older than this package and is the pointer's hover fill, which needs no 3:1.
  No review item was made; `wp8.17.json` says why.
- The digest's crops were checked by eye, because a helper cannot start the describers of `publish.md`, steps 2 and 6.

**Open.**

- `tests/ci_tests.txt` gained two lines by hand in part 2. `just ci-tests` records the whole list on four idle cores.
- The card `deleted` asks the author about a label that a narrow results tree cuts: *Study charged-tube, deleted*.

**Next.**

1. Collect the marks: once the page is published and the author has marked it, hand back `MARKS`, then follow
   `.claude/skills/np-gui/collect.md` from step 2 with the rows, into `docs/design/reviews/`. Build each change, render
   its screens again, and tick item 21.
2. *Finishing* of `/np-implement`: write `np-pr-title`, `np-pr.md` and `np-pr-base` for part 3, whose base is part 2's
   branch, with the stack's chain and the digest's URL under **Verification**. Then hand back `DONE`.
