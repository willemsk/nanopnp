# WP0.1201 hand-off, implement

- **Step:** Implement, at the checkpoint of item 9. Items 1 to 8 are built and ticked in
  [the plan](wp0.1201-screen-items.md); no pull request is open for the build yet.
- **Done:**
  - `51c477a` feat: the layer list as one line a layer, opened in place (item 6)
  - `2685b2d` feat: a label's technical term explained behind its symbol (item 7)
  - `757e140` feat: Analysis opens on a plot, and two runs' numbers in a table (item 8)
  - then a `test:` commit that shortens the start of each of Analysis's component tests
- **Measured** (four cores):
  - Component tests less those tagged `ci` of `web/tests/frame`, the suites `analysis`, `study`, `meso`, `physics` and
    `continuum`, and the views `table` and `map`: 311 pass, 380 s summed over the tests. After the last commit
    `analysis.test.ts` alone takes 93 s.
  - `cut`, K1 and K2 over `view-layered`, `density-layered`, `outline`, `differences` and `closed`: 0 findings.
  - `uv run just web-answers all`: 110 s.
- **Decided** (no record holds the reason):
  - A switch with no word beside it (`.np-Field-compact .np-Switch`) has a knob, because its fill alone said on or off.
  - The box behind a label's symbol names the term as a glossary marker over its meaning, since *Smoothing* names
    *Outline smoothing*. The helps of *Kernel sharpness*, *Dielectric transition width* and *Continuation* repeated the
    meaning and are gone.
  - New keys of a form (`folds`, `swatch`, `shown`, `term`) and of a glossary entry (`page`) are served only where set,
    or every recorded answer changes.
  - A strip's `select` takes the strip's width and stands under its label where the view is narrow. It cut a run's time.
- **For later items:**
  - Every message and glossary meaning is checked by `tests/tier1/validation/test_error_base.py` (no *may*), and every
    scene is read with no argument by `test_gui_scenes.py`'s `test_ver126_j_…`: run both after a new read or string.
  - `frame.css` fails `just web` on a selector less specific than one before it (`noDescendingSpecificity`). Give a new
    part a class of its own. `npx biome ci --colors=off .` in `web/` shows it.
  - `web/src/platform/workspace.ts` holds 984 of the 1,000 lines allowed (VER-134 (a)).
  - In a component test under 768 px wide, a row picked in the tree folds it: unfold it before the next.
  - Playwright's own Chromium is absent here. Browser tests need
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - `render_workbench.py --kit <dir> --states <file> --only cut,k1,k2 --state-ids <id> --shots <dir>` checks one state.
    `kit.cjs` needs `npm ci` in `.claude/scripts/gui/` once in a worktree.
  - Item 16's changelog also names the served keys `term` and `page`, the tree's `closed` note, and the row keys.
- **Kept outside the checkout:** `<git common dir>/wp0.1201/before/`, today's screens for the digest, and
  `<git common dir>/wp8.08/pore-f41b8e14809d`, the pore's built project.
- **Open:** Nothing blocks.
- **Next:** Start item 10, Meso, at `src/nanopnp/gui/web/meso/map.py:plane` and `web/plugins/views/map/draw.ts`:
  `uv run .claude/scripts/clause.py VER-117`, then the plan's D9 to D11 and *A line over a picture*.
