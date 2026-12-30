# WP0.1201 hand-off, implement

- **Step:** Implement, at the checkpoint of item 5. Items 1 to 4 are built and ticked in
  [the plan](wp0.1201-screen-items.md); no pull request is open for the build yet.
- **Done:**
  - `46ea54e` feat: one form for the time of a run and of a built stage (item 1)
  - `97adf43` feat: trees that scroll under their head, and choices shown whole (item 2)
  - `6344cc3` feat: the frame in a narrow window (item 3)
  - `63ed201` feat: views stand one under another in a narrow window (item 4)
- **Measured:**
  - Component tests of `web/tests/{frame,suites,views}` at item 4's code: 523 pass in 429 s, on four cores.
  - `tests/gui/frame/test_gui_{frame,frame_robust,tree}.py`: 20 pass in 52 s.
  - `uv run just web-answers all`: 2 min. `cut` over the states rendered: 0.
  - Each area of a column of two at 700 × 1200 px: 473 px or more of the 480 px that the view area holds for it.
- **Decided** (no record holds the reason):
  - VER-142 (h) said "at least 480 px high". It now says that the view area is 480 px high for each area, as VER-102 (q)
    counts them, because an area's margin and the separators stand within that height.
  - An area made or gone in the column evens the heights of all (`dock.ts:evenColumn`). A split halved one area's 480 px.
  - The fold of the tree after a pick is `store.treeFolded`. A suite's icon or command, *Show or hide project tree*, the
    route's step in the tree and a wide window end it. The focus goes to the head's button.
  - A sweep's name in *Runs* takes two lines, and in a tree under 240 px wide a time three or four levels deep is drawn
    in `--text-xs`; else its longer part ran past the row.
  - VER-142 (h) stands in a new file, `web/tests/frame/stacking.test.ts`, as `layout.test.ts` would have passed 1,000
    lines.
- **For later items:**
  - Item 6 takes WB-163 for the layer list. WB-162 is the narrow window's.
  - Item 8: the *Data* choice in a view's strip is the browser's own `select`, which cuts a run's name on one line, now
    before the end of its time (at 320 px before the date). Two runs of one bias then look alike while it is closed.
    `views/table/sheet.ts:timed` breaks a time in a table's names and title; `frame/breaks.tsx:timed` in the frame.
  - `web/src/platform/workspace.ts` holds 984 of the 1,000 lines allowed (VER-134 (a)).
  - In a component test under 768 px wide, a row picked in the tree folds it: unfold it before the next.
  - `just web` stops at Knip on an unused export and leaves the old build, on which a render then shows old screens.
  - Playwright's own Chromium is absent here. Browser tests need
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Kept outside the checkout:** `<git common dir>/wp0.1201/before/`, today's screens for the digest, and
  `<git common dir>/wp8.08/pore-f41b8e14809d`, the pore's built project.
- **Open:** Nothing blocks.
- **Next:** Start item 6, the layer list, at `src/nanopnp/gui/web/forms.py:TableRow` and
  `src/nanopnp/gui/web/layers.py:section`: `uv run .claude/scripts/clause.py VER-116`, then the plan's *A row that folds*.
