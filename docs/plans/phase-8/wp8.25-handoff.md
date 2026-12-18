# WP8.25 hand-off

**Step:** implement; items 1 to 11 built and ticked. Round 1's marks of the `python` digest are collected in
`docs/design/reviews/2026-12-18-python.md`: one `keep`, three `change`. The card `console`'s change is built. The
card `console-output`'s change and the answer to the card `copy-python`'s question are item 12, new; round 2 of the
digest is item 13, new. The question on `copy-python` is with the author (`ASK`). The package's PR is not open yet.

**Done:**

- `47bfcd6` feat: the console's Interrupt and Restart set in its box as icons (WP8.25 item 11).
- This note.

**Measured:**

- `render_workbench.py --kit <r>/frame --json --state-ids console,console-output` at `47bfcd6`'s tree: K1 4 of 4,
  K2 8 of 8, `cut` 8 of 8 and K11 met, no page error.
- `tests/gui/frame/test_gui_frame_console.py`: 2 passed, 14 s. `tests/gui/views/test_gui_views_others.py` and
  `test_gui_views_map.py` (the strip's tooltip now through `tipped`): 74 passed.

**Decided:**

- WB-124, new, holds both console marks and amends WB-123. *Interrupt* is Lucide `Square`, filled, and *Restart* is
  `RefreshCw`, not `RotateCcw`, which is a form's reset. `Escape` in the box interrupts a running source.
- `web/plugins/views/chrome.ts` exports `svgOf(lucide)` and `tipped(button, said)`; the console imports both.
- Item 12's design, for the next helper: a small Python tokenizer, `web/plugins/console/highlight.ts`, that colours
  keywords, strings (prefixes and triple quotes), numbers, comments, builtins and a `def`'s or `class`'s name.
  The box takes it through an `aria-hidden` `pre` under a textarea whose text is transparent, with its caret and
  placeholder coloured, and its scroll followed. Colours must meet 4.5:1 on `--panel` in both themes: new tokens
  `--code-*` in `docs/design/tokens.css`, given titles in `gui/web/theme.py`'s `COLOUR_TITLES`, then
  `design_md.py`. The status tones are not reused. Each source and the lines up to the next form one block, with a
  chevron button (`aria-expanded`) before it where the block has output and a muted "N lines" while folded. Keep
  `.np-console-line[data-kind]` on every line, so the tests' and the states' selectors hold, and trim by lines. The
  output stays plain text.

**Open:** the question handed back, verbatim from the author's note on `copy-python`: "I wonder if these buttons can
be symbols as well? What do you recommend?" (the `ASK` of this step).

**Environment:** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`;
`uv run just web` and `npm ci` in `.claude/scripts/gui/` before a render.

**Next:** with the author's answer, write it into the review record's `copy-python` *Disposition* and into WB-122's
row in `docs/design/workbench.md` as the author's ruling. Build item 12 in `web/plugins/console/` and, for *Export*,
in `src/nanopnp/gui/workbench/suites/analysis.py`'s `_export_section` (or the views strip). Run
`NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui/frame/test_gui_frame_console.py tests/gui/suites/test_gui_analysis.py`
and extend the first with a fold and a coloured keyword. Measure the states `console`, `console-output` and
`copy-python` by `render_workbench.py --kit`, commit, and tick item 12. Then build item 13 by `/np-gui publish`
round 2 with the changed cards alone, and hand back `PUBLISH`.
