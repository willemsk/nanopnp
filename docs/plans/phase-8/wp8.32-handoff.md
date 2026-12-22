# WP8.32 hand-off, the red CI, Molecular's kit run and the pictures

- **Step:** Ship. All 12 items are ticked, the review of pull request 989 is done
  ([wp8.32-2](../../code_reviews/wp8.32-2.md)) and its fixes are committed (`700a713`). What CI's red job asked for is
  fixed. Next are the land onto `main`, a review of the new code change's own diff, CI and the merge.
- **Done:** `8dd8920` `fix(gui)`: the window's picture draws no scrollbar the screen does not show (VER-103 (y)). It is
  this step's one commit with code (`web/src/platform/picture.ts`). The commit that holds this note corrects the audit
  files.
- **Measured:**
  - Pixels that differ between the window's picture and the screen, of 1440 x 900, against VER-103 (y)'s 3 %. On CI, in
    its three failed cases: 3.15, 3.33 and 3.27 %, of which the scrollbars are 0.79 to 0.84 % and text the rest. On the
    cloud host: 0.84 to 0.89 % on this branch before the fix, 0.03 % after it, 0.32 to 0.41 % on `main` at `9e1b03c`.
  - Text differs on CI alone, where the browser antialiases the screen's text by subpixels and an image's in greyscale.
    So CI should read about 2.4 to 2.5 % after the fix. No run has confirmed that yet.
  - K1, K2 and `cut` over Molecular's 18 states, after the fix: 36, 72 and 72 runs, none failing, no page error.
  - Browser tests: Comment Mode's file and the four cases of VER-103 (y), 9 passed.
- **Decided:** The picture hides a box's bars only where they take no room on the screen, so a browser with classic bars
  still has them in its picture.
- **Open:**
  - The 3 % leaves about 0.5 points on CI, and the share grows with the text on the screen. A later package that shows
    more text there could reach it again. The knowledge note on the picture gives both parts of the share.
  - The review's findings 15 to 17 are left to the author: *Back* from a cell opened on the map, the shared note's count
    of runs, and Analysis' narrow tree.
  - The tree says that `charged-tube`'s physics is used by 3 studies, counting the one that reads it through a fork. The
    map's cell over the two that name it shows no count.
  - The Library's *Updates* has no shot; VER-120 (e) reads it.
  - Two `test_ver56_…` tests in `tests/tier1/physics/test_model_interface.py` differ in the last digits on this host,
    on `main` too, unless `OMP_NUM_THREADS=1` is set, with which they pass.
  - Browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`; the kit also needs
    `NODE_PATH=/opt/node22/lib/node_modules` and `npm ci` in `.claude/scripts/gui`.
- **Next:** Land onto `main`, then start `np-reviewer` on `git show 8dd8920` alone. Then read the job
  `tests (gui-frame)` on the pushed head: if VER-103 (y) is still red, read the picture out of the job's `trace.zip`, as
  the knowledge note `a-picture-of-the-window-copied-by-snapdom.md` measured it, before any change.
