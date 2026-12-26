# WP8.18 hand-off, the round's cards

- **Step:** Implement, part 2 of the stack. Item 9 is built: the round's digest waits to be published, and the item
  is ticked once it is. Item 10, the marks and the questions, is next.
- **Done:** `fix: open Equations on a list that names only terms joining another equation`,
  `fix: keep a package's indexed symbol, and name a chip by what it shows`, and the commit of this note,
  `feat: the composer round's states, boards and digest (WP8.18 item 9)`.
- **Measured:** One thread for each linear-algebra library. 85 tests in `test_gui_physics_side.py`; 165 with
  `test_composition.py` and `test_gui_answers.py`; 49 over `test_gui_physics.py`, `test_gui_views_others.py` and the
  static Tier 1 checks; 19 component tests; 14 `records` tests. The seven states, light and dark, hold no K1, K2 or
  cut finding. The boards' only finding is an inline link, which WCAG 2.2 excepts.
- **Decided:** The *Outcome* under *Item 9, the round's cards* holds it. No ruling moved.
- **Open:** Nothing to ask before the marks. The round's questions, of which the cards show all but the last:
  - The design: the chips, drawing A's table or drawing B's builder (cards `chips`, `table`, `builder`).
  - Where a term left out stands, since the list lies below a 900-pixel window's edge (`left-out`).
  - The refusal says "remove Terms", and no field has that name (`refused`).
  - An offered term shows neither its equation nor its package (`offered`).
  - A package's force that joins nothing leaves the momentum shown with a zero force (`force`). The review of part 1
    recommends deciding here whether the door refuses such a term, which would amend §5.5 and VER-127 (d).
  - Each chip is a stop of the Tab key, about 13 in `epnp-ns`. No card shows it.
- **Next:** With the marks (`MARKS`: topic `composer`, round 1, `docs/design/composer/round-1/digest.json`), tick item 9
  in the commit that takes the digest's address, then start item 10 at `/np-gui collect` step 2
  (`.claude/skills/np-gui/collect.md`): the review record goes to `docs/design/reviews/`, then at most two calls of
  questions (D9), handed back as `ASK`. These facts help:
  - Render the states with `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states
    .claude/scripts/gui/physics.states.json --only k1,k2,cut --state-ids <ids> --shots <out>/shots`, all the states of
    a digest in one run, because each run writes `index.json` anew. It needs `uv run just web`, `npm ci` in
    `.claude/scripts/gui/`, and `NODE_PATH=$PWD/web/node_modules`.
  - Shoot the boards with `shoot.cjs` and a manifest without `expand`, because their `data-screen` is empty.
  - Playwright's own browser is absent on this machine. Set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests.
  - `just web-test` takes paths relative to `web/`; the plan's done-criteria now say so.
  - A helper of the build may start `np-surveyor` alone, so the two describers' briefs of `/np-gui publish` were not
    run: every shot and crop was read by the helper itself.
