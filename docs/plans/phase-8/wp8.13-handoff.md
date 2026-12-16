# WP8.13 hand-off, implement to the first checkpoint

- **Step:** Implement. Items 1 to 4 are built and ticked, and the first compaction checkpoint (item 5) is ticked; the
  next item is 6. No package PR is open yet: `finish.md` opens it at the package's end.
- **Done:** `385995e` the list's *Held by* column (item 1), `f8689e5` its tick; `1d3bcd2` About's licence line,
  *Modified only* and the banner of a suite whose plugin did not load (item 2), `1a1917d`; `4d10fef` colour themes of
  your own in the rebuilt Settings (item 3), `c32f809`; `fb00373` the store's size and its two clean-ups (item 4),
  `a772b30`; this note with the checkpoint's tick.
- **Measured:** `test_gui_frame.py` with `test_gui_frame_side.py`, `test_error_base.py` and `test_public_api.py`: 103
  passed in 105 s (`-n 4 --dist load`, `NANOPNP_REQUIRE_BROWSER=1`); `test_layering.py` 29 passed. One earlier run of
  `test_gui_frame.py` under `-n 4` failed `test_ver102_q_a_refused_verdict_in_the_footer_keeps_its_actions` (tone `ok`
  for `error`); it passed alone and in the full rerun, and touches nothing this step changed.
- **Decided:**
  - Item 3 kept `theme.py`'s `dark`, `appearance`, `script_json`, `_VIEWER` and `_MOTION`, because today's shell,
    which item 9 removes, still calls them; item 9 deletes them with `frame.py` and `settings_page.py`. `assets.py`
    re-exports `theme.TOKENS` until then, and the wheel's force-include already targets `nanopnp/gui/web/tokens.css`.
  - `theme.save`'s refusals are now plain words (no `!r`); `COLOUR_TITLES` titles `info` as "Information", so every
    one of the 19 `#rrggbb` tokens has a title.
  - Item 4's clean-ups set `store.set({dialog: "confirm", asking: {…, always: true}})` directly rather than through
    `app:ask`, which honours the confirmations setting; D3 asks whatever it says. Confirming or cancelling reopens
    Settings. `frame:store` joined `TOPICS` and the topics a project switch names.
  - `size_text`'s VER-88 row is `gui/web/numbers.py:size_text`; `settings_page.py` imports it from there until item 9.
  - VER-102 gained (w), (x) and (y) in `specification/07-verification/02-tier-1.md`.
  - This host's Playwright lacks its pinned browser: run browser tests with
    `NANOPNP_CHROMIUM=$(ls -d /opt/pw-browsers/chromium_headless_shell-1243/*/chrome-headless-shell)`.
    `render_workbench.py --only boards` timed out here at 280 s on the `charged-tube` states' `@reset` (waiting for
    `.np-Row[data-item="continuum/charged-tube"]`); item 13's `RUN` should check that the step still finds its row.
- **Open:** None.
- **Next:** The main session lands these commits with `just land <log> --lease 5e36479`. A fresh helper resumes at
  item 6: read the plan's *Implementation details* for item 6, then `src/nanopnp/gui/web/selftest.py`
  (`_exercise_renderer`, `PAYLOADS`), and start with `tests/tier1/gui_server.py` taken from `test_gui_screens.py`'s
  server helpers. Run `uv run just web` before the browser tests.
