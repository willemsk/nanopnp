# WP8.18 hand-off, the screens as ruled

- **Step:** Implement, part 2 of the stack, at the checkpoint of item 13. Items 10, 11, 12, 18 and 19 are built.
- **Done:** `d7cef893b` the round's answers (item 10); `97fce7533` the rulings, WB-156 to WB-158 and VER-129 as ruled
  (item 11); `f88ec4c54` the screens as ruled (item 12); `c25645ec3` a variant refuses a term that can never fit (item 18);
  `ff1d91ee8` the momentum names its forces (item 19); and this note with item 13's tick.
- **Measured:** In the eight states `composer-*`, light and dark, axe-core (K1) has no violation, `checkPage` (K2) no
  finding, and no box is cut. The view is 962 px wide in a window of 1440, and 546 in one of 1024, where the column stands
  above the equations.
- **Decided:** No ruling beyond the author's three answers. These choices are the build's, for the closing digest to show:
  - The column always stands, and says "The model has every term that it can take." where none can be added.
  - The link that puts the terms back is drawn as a button, as every action of a form that writes is.
  - The form's box counts the terms of the list alone. A switch away from its default shows its own mark and reset.
  - Flow, Inertia, Variable density and Dielectric forces stand at Momentum, Density continuity at Velocity continuity. A
    model that never solves the flow has a Momentum card too, for its locked switches.
  - A term that its own switch keeps out is in the column too, with *Go to …* in place of *Add*.
  - The momentum's sentence stands wherever a force is applied, Body force alone included.
- **Open:** None.
- **Next:** Item 14: measure the round's states with K1 to K4 and K11, as criterion 4 and earlier files such as
  `docs/design/audit/wp8.17.json` do, into `docs/design/audit/wp8.18.json`. The states are in
  `.claude/scripts/gui/physics.states.json`; the measure is a `RUN` with `alone: yes`. Then items 15 to 17. These facts help:
  - No key action of the states file reaches the chips yet: K4's walk uses the form's *Log concentrations* as `switch`.
    Add one that takes a term out and puts it back with the keyboard, before measuring.
  - Item 15's guide pages still say nothing of the chips or the column. `EquationsScene.out` and `offered` became `offers`,
    `EquationBlock` gained `switches`, and `EquationTerm` `switch`, for the changelog and `docs/guide/plugins.md`.
  - `uv run just web-answers <folder>` runs every folder's test, about 2 minutes a call. `web-answers all` takes the same
    time; then `git checkout` the recorded files that the change does not reach.
  - Render with `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states
    .claude/scripts/gui/physics.states.json --only k1,k2,cut --state-ids <ids> --shots <out>/shots`, after
    `uv run just web`, `npm ci` in `.claude/scripts/gui/`, and with `NODE_PATH=$PWD/web/node_modules`.
  - Playwright's own browser is absent on this machine. Set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
    and `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests.
  - The commit hook runs before a whole Bash call, so make an edit and its commit in two calls.
