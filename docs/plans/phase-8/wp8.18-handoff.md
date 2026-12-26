# WP8.18 hand-off, checkpoint of item 8

- **Step:** Implement, part 2 of the stack. Items 6 to 8 are built: the first cut of the chips works on the server and
  on the page. Item 9, the round's cards, is next.
- **Done:** `feat: the chips of a composed model on the server (WP8.18 item 6)`, and the commit of this note,
  `feat: the terms' chips on the equations (WP8.18 item 7)`, which also ticks item 8.
- **Measured:** Every test file of items 6 and 7 passes, one thread for each linear-algebra library: 84 in
  `test_gui_physics_side.py`, 55 in `test_gui_answers.py`, 22 component tests over the three files, 6 in the browser
  over `test_gui_physics.py` and 5 over `test_gui_views_others.py`. The static Tier 1 checks pass. Four rendered
  states, light and dark, hold no K1, K2 or cut finding.
- **Decided:** The two *Outcome* notes under *Item 6, the scene* and *Item 7, the page* hold it. No ruling moved.
- **Open:** Nothing for the author yet. Three things that the cut shows, for the round's questions:
  - The refusal beside the ladder says "remove Terms", and no field of the form is named *Terms*. A link to
    `physics.terms` finds no field to focus, because the chips are its control.
  - A term pressed out moves to *Terms not used*, which stands below the fold. The view stays where it is, so the chip
    leaves the sight of a mouse user, though it keeps the focus.
  - Each chip is a stop of the Tab key, about 13 in `epnp-ns`.
- **Next:** Item 9 of `docs/plans/phase-8/wp8.18-the-composers-tool.md`: read *Item 9, the round's cards* under its
  *Implementation details*, `.claude/skills/np-gui/{SKILL,render,publish}.md` and D9, and start by adding the six
  states to `.claude/scripts/gui/physics.states.json`. These facts help:
  - A state sends `{"write": "physics/set", "values": {"root": "@root", "item": "physics/charged-tube", "tool":
    "physics:equations", "field": "physics.terms", "value": [names]}}`, then `{"wait": 800}`, on a server of its own.
    The model of `charged-tube` is `pnp-ns`, whose last term is named *No corrections*. Its study takes the
    ladder, so a composed model and the flow off both show *Study blocked* until `numerics.continuation` is `none`.
  - Render with `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states <file> --only k1,k2,cut
    --shots <out>/shots`. It needs `uv run just web`, `npm ci` in `.claude/scripts/gui/`, and
    `NODE_PATH=$PWD/web/node_modules`. The states file must keep the servers that its `keys` and `dock` name.
  - Playwright's own browser is absent on this machine. Set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests.
  - Record a folder of answers with `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -q tests/tier1/gui/test_gui_answers.py
    --record-answers <folder> -k <folder>`, and the writes with `--record-answers writes -k writes`.
