# WP8.25 hand-off

**Step:** implement; items 1 to 12 built and ticked. Item 13, round 2 of the `python` digest, is built and committed
under `docs/design/python/round-2/`, and is with the main session to publish (`PUBLISH`). The package's PR is not
open yet.

**Done:**

- `8afb250` feat: console sources coloured and folded; Python icons in a plot's strip (WP8.25 item 12).
- `a8f7b37` docs: tick WP8.25 item 12.
- This note, with round 2's `picks.json`, `digest.json` and three light shots.

**Measured:**

- `render_workbench.py --kit <r>/frame --json --state-ids console,console-output`: K1 4 of 4, K2 8 of 8, `cut` 8 of 8,
  K11 met, no page error. `--kit <r>/analysis --states analysis.states.json --state-ids copy-python`: K1 2 of 2,
  K2 4 of 4, `cut` 4 of 4, K11 met, no page error. Both are recorded in `docs/design/audit/wp8.25.json`'s `item_12`.
- K2's first run failed 4 of 8: the fold chevron was a 19.3 px target. It is now 24 px.
- Browser tests: `test_gui_frame_console.py` 2 passed; `test_gui_analysis.py` 23 passed, with the new
  `test_ver115_m_a_plots_strip_offers_its_python_as_icons_and_its_form_with_their_words`; `tests/gui/views` and
  `test_gui_plugins.py` passed. Tier 1: `test_gui_scenes.py`, `test_gui_settings.py`,
  `test_gui_analysis_side.py`, `test_gui_notebooks.py` and the three static checks gave 176 passed.

**Decided:**

- The author answered the card `copy-python` with "Toolbar icons, form keeps words (Recommended)". The answer is in
  WB-122's row and in the review record's *Disposition*.
- *Copy Python* uses Lucide `CodeXml` and *Open in Marimo* uses `NotebookPen`. Each stands alone after a rule in a
  map's and a line plot's strip, which draws the scene's new `commands` (`scenes.SceneCommand`, added to Analysis's
  plot reads by `_pythoned`). A revolution has neither, because its form has no *Export*.
- The form keeps the words and puts the icons before them through `Action.symbol`. That field is new in
  `forms.py`, `workbench-api.d.ts` (and the example's copy) and `docs/guide/plugins.md`, with the plugin interface
  still at version 0. *Save the figure* and *Save the data* keep their words without icons.
- The code colours are the new tokens `--code-keyword`, `-string`, `-number`, `-comment`, `-builtin` and `-name`.
  Each meets 5.5:1 or more on `--panel` in light and 6.4:1 in dark, and `DESIGN.md` is regenerated from them.
- Round 2 has four detail cards: `console`, `console-output`, `copy-python` and `copy-python-toolbar`. Every card
  except the toolbar card sets the new screen beside round 1's. The dark shots are `unjudged`. Step 6's Haiku crop
  check was replaced by my own inspection of each crop, because a helper starts no agents.

**Open:** none.

**Environment:** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
Run `uv run just web` and `npm ci` in `.claude/scripts/gui/` before a render.

**Next:** the main session publishes round 2 to the existing URL. Then read its marks: hand back `MARKS` with
`url: https://claude.ai/artifact/Mo9cbVUBwLjsHevHP5UrWv`, `topic: python`, `round: 2` and
`digest: docs/design/python/round-2/digest.json`. With the rows, follow `/np-gui collect` step 2 onwards into
`docs/design/reviews/2026-12-18-python.md` (round 2). Tick item 13 once the marks are collected, then finish
(`finish.md`).
